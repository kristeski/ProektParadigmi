from __future__ import annotations

from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login, logout
from django.db.models import ExpressionWrapper, F, FloatField
from django.db.utils import OperationalError
from django.shortcuts import redirect, render
from django.utils import timezone

from .forms import SignUpForm
from .models import OpenQuestion, Question, TestResult
from .openai_grading import grade_open_answers

MULTIPLE_CHOICE_COUNT = 20
OPEN_QUESTION_COUNT = 5


def calculate_grade_from_score(score: int, total_questions: int) -> str:
    if total_questions <= 0:
        return '1'

    percentage = score / total_questions
    if percentage >= 0.95:
        return '5'
    if percentage >= 0.85:
        return '4'
    if percentage >= 0.75:
        return '3'
    if percentage >= 0.65:
        return '2'
    return '1'


def _score_percentage_expression():
    return ExpressionWrapper(100.0 * F('score') / F('total_questions'), output_field=FloatField())


def home(request):
    """Render the landing page."""
    top_results = None
    if request.user.is_authenticated:
        try:
            results = (
                TestResult.objects.filter(user__isnull=False)
                .annotate(score_percent=_score_percentage_expression())
                .order_by('-score_percent', 'total_time')
            )
            seen_users: set[int] = set()
            unique_results = []
            for res in results:
                if res.user_id not in seen_users:
                    unique_results.append(res)
                    seen_users.add(res.user_id)
                if len(unique_results) >= 5:
                    break
            top_results = unique_results
        except OperationalError:
            top_results = []
    return render(request, 'quiz/home.html', {'top_results': top_results})


def user_logout(request):
    """Log the user out and redirect to the home page."""
    logout(request)
    return redirect('quiz:home')


def signup(request):
    """Register a new user."""
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрацијата е успешна. Сега си најавен/а.')
            return redirect('quiz:home')
    else:
        form = SignUpForm()
    return render(request, 'quiz/signup.html', {'form': form})


def leaderboard(request):
    """Display the global leaderboard for both guests and logged-in users."""
    cutoff = timezone.now() - timedelta(weeks=4)
    try:
        results = (
            TestResult.objects.filter(user__isnull=False, date_taken__gte=cutoff)
            .annotate(score_percent=_score_percentage_expression())
            .order_by('-score_percent', 'total_time')
        )
        leaderboard_entries = []
        seen_users: set[int] = set()
        for res in results:
            if res.user_id not in seen_users:
                leaderboard_entries.append(res)
                seen_users.add(res.user_id)
            if len(leaderboard_entries) >= 20:
                break
    except OperationalError:
        leaderboard_entries = []
    return render(
        request,
        'quiz/leaderboard.html',
        {
            'leaderboard': leaderboard_entries,
            'guest_notice': not request.user.is_authenticated,
        },
    )


def take_test(request):
    """Start the exam or process submitted answers."""
    if request.method == 'POST':
        question_ids = request.session.get('question_ids')
        open_question_ids = request.session.get('open_question_ids', [])
        start_time_iso = request.session.get('start_time')
        if not question_ids or not start_time_iso:
            messages.error(request, 'Сесијата истече. Започни нов тест.')
            return redirect('quiz:home')

        questions = list(Question.objects.filter(id__in=question_ids))
        open_questions = list(OpenQuestion.objects.filter(id__in=open_question_ids, is_active=True))

        start_time = timezone.datetime.fromisoformat(start_time_iso)
        elapsed = timezone.now() - start_time

        multiple_choice_score = 0
        for q in questions:
            answer = request.POST.get(f'submitted_question_{q.id}') or request.POST.get(f'question_{q.id}')
            if answer and int(answer) == q.correct_option:
                multiple_choice_score += 1

        open_answers = {
            open_question.id: (request.POST.get(f'open_question_{open_question.id}', '') or '').strip()
            for open_question in open_questions
        }
        open_grades = grade_open_answers(open_questions, open_answers)
        open_score = sum(grade.score for grade in open_grades.values())

        total_score = multiple_choice_score + open_score
        total_questions = len(questions) + len(open_questions)
        grade_display = calculate_grade_from_score(total_score, total_questions)

        if request.user.is_authenticated:
            TestResult.objects.create(
                user=request.user,
                score=total_score,
                total_questions=total_questions,
                total_time=elapsed,
                grade=grade_display,
            )

        request.session.pop('question_ids', None)
        request.session.pop('open_question_ids', None)
        request.session.pop('start_time', None)

        request.session['last_result'] = {
            'score': total_score,
            'multiple_choice_score': multiple_choice_score,
            'multiple_choice_total': len(questions),
            'open_score': open_score,
            'open_total': len(open_questions),
            'total_questions': total_questions,
            'grade': grade_display,
            'elapsed_seconds': int(elapsed.total_seconds()),
            'open_results': [
                {
                    'prompt_text': question.prompt_text,
                    'student_answer': open_answers.get(question.id, ''),
                    'score': open_grades[question.id].score,
                    'verdict': open_grades[question.id].verdict,
                    'feedback': open_grades[question.id].feedback,
                    'used_fallback': open_grades[question.id].used_fallback,
                }
                for question in open_questions
                if question.id in open_grades
            ],
        }
        return redirect('quiz:test_result')

    existing_ids = request.session.get('question_ids')
    existing_open_ids = request.session.get('open_question_ids', [])
    existing_start = request.session.get('start_time')
    if existing_ids and existing_start:
        questions_by_id = Question.objects.in_bulk(existing_ids)
        ordered_questions = [questions_by_id[qid] for qid in existing_ids if qid in questions_by_id]
        open_by_id = OpenQuestion.objects.in_bulk(existing_open_ids)
        ordered_open_questions = [open_by_id[qid] for qid in existing_open_ids if qid in open_by_id]
        total_questions = len(ordered_questions) + len(ordered_open_questions)
        return render(
            request,
            'quiz/take_test.html',
            {
                'questions': ordered_questions,
                'open_questions': ordered_open_questions,
                'total_questions': total_questions,
                'multiple_choice_total': len(ordered_questions),
            },
        )

    question_queryset = list(Question.objects.order_by('?')[:MULTIPLE_CHOICE_COUNT])
    open_question_queryset = list(OpenQuestion.objects.filter(is_active=True).order_by('?')[:OPEN_QUESTION_COUNT])
    question_ids = [q.id for q in question_queryset]
    open_question_ids = [q.id for q in open_question_queryset]

    request.session['question_ids'] = question_ids
    request.session['open_question_ids'] = open_question_ids
    request.session['start_time'] = timezone.now().isoformat()

    total_questions = len(question_queryset) + len(open_question_queryset)
    return render(
        request,
        'quiz/take_test.html',
        {
            'questions': question_queryset,
            'open_questions': open_question_queryset,
            'total_questions': total_questions,
            'multiple_choice_total': len(question_queryset),
        },
    )


def test_result(request):
    """Display the results of the most recent test."""
    result = request.session.pop('last_result', None)
    if not result:
        messages.error(request, 'Нема достапен резултат. Прво реши тест.')
        return redirect('quiz:home')

    seconds = result['elapsed_seconds']
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    time_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    return render(
        request,
        'quiz/result.html',
        {
            'score': result['score'],
            'total_questions': result['total_questions'],
            'grade': result['grade'],
            'time_taken': time_str,
            'multiple_choice_score': result['multiple_choice_score'],
            'multiple_choice_total': result['multiple_choice_total'],
            'open_score': result['open_score'],
            'open_total': result['open_total'],
            'open_results': result.get('open_results', []),
        },
    )
