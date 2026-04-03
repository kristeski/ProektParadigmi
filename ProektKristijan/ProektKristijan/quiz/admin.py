"""Admin configuration for the quiz app."""

from django import forms
from django.contrib import admin

from .models import OpenQuestion, Question, TestResult

LATEX_HELP = (
    'Може да внесуваш обичен текст заедно со LaTeX формули. '
    'Користи \\( ... \\) за формула во ред и \\[ ... \\] за формула во посебен ред. '
    'Пример: Реши \\(x^2 - 5x + 6 = 0\\) или \\[\\int_0^1 x^2\\,dx\\].'
)


class QuestionAdminForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = '__all__'
        widgets = {
            'question_text': forms.Textarea(attrs={
                'rows': 5,
                'style': 'width: 95%; font-family: Consolas, monospace;',
                'placeholder': 'Пример: Најди го изводот на \\(f(x)=x^3+2x\\).',
            }),
            'option1': forms.Textarea(attrs={'rows': 2, 'style': 'width: 95%; font-family: Consolas, monospace;'}),
            'option2': forms.Textarea(attrs={'rows': 2, 'style': 'width: 95%; font-family: Consolas, monospace;'}),
            'option3': forms.Textarea(attrs={'rows': 2, 'style': 'width: 95%; font-family: Consolas, monospace;'}),
            'option4': forms.Textarea(attrs={'rows': 2, 'style': 'width: 95%; font-family: Consolas, monospace;'}),
        }
        help_texts = {
            'question_text': LATEX_HELP,
            'option1': LATEX_HELP,
            'option2': LATEX_HELP,
            'option3': LATEX_HELP,
            'option4': LATEX_HELP,
        }


class OpenQuestionAdminForm(forms.ModelForm):
    class Meta:
        model = OpenQuestion
        fields = '__all__'
        widgets = {
            'prompt_text': forms.Textarea(attrs={
                'rows': 5,
                'style': 'width: 95%; font-family: Consolas, monospace;',
                'placeholder': 'Пример: Реши ја равенката и образложи ги сите чекори...',
            }),
            'sample_solution': forms.Textarea(attrs={
                'rows': 8,
                'style': 'width: 95%; font-family: Consolas, monospace;',
            }),
            'grading_rubric': forms.Textarea(attrs={
                'rows': 5,
                'style': 'width: 95%; font-family: Consolas, monospace;',
                'placeholder': 'Барај правилна метода, уредна трансформација и точен конечен резултат.',
            }),
        }
        help_texts = {
            'prompt_text': LATEX_HELP,
            'sample_solution': LATEX_HELP,
            'grading_rubric': LATEX_HELP,
        }


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    form = QuestionAdminForm
    list_display = ('id', 'short_question', 'correct_option')
    search_fields = ('question_text', 'option1', 'option2', 'option3', 'option4')

    @admin.display(description='Прашање')
    def short_question(self, obj):
        return str(obj)


@admin.register(OpenQuestion)
class OpenQuestionAdmin(admin.ModelAdmin):
    form = OpenQuestionAdminForm
    list_display = ('id', 'short_question', 'expected_final_answer', 'is_active')
    list_filter = ('is_active', 'created_at')
    search_fields = ('prompt_text', 'expected_final_answer', 'sample_solution', 'grading_rubric')

    @admin.display(description='Отворено прашање')
    def short_question(self, obj):
        return str(obj)


@admin.register(TestResult)
class TestResultAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'score', 'total_questions', 'grade', 'total_time', 'date_taken')
    list_filter = ('date_taken', 'score', 'total_questions')
    search_fields = ('user__username',)
