"""Database models for the quiz application.

The app now supports two question types:

* ``Question`` for standard multiple-choice tasks.
* ``OpenQuestion`` for harder free-response tasks that are graded by the
  OpenAI API (with a small deterministic fallback when the API is not
  configured or temporarily unavailable).

``TestResult`` stores the aggregate outcome of an exam attempt.
"""

from __future__ import annotations

from django.contrib.auth import get_user_model
from django.db import models
from django.utils import timezone


class Question(models.Model):
    """A multiple-choice question for the mathematics exam."""

    question_text = models.TextField()
    option1 = models.TextField()
    option2 = models.TextField()
    option3 = models.TextField()
    option4 = models.TextField()
    correct_option = models.PositiveSmallIntegerField(
        choices=[(1, 'Опција 1'), (2, 'Опција 2'), (3, 'Опција 3'), (4, 'Опција 4')],
        help_text='Избери го бројот на точниот одговор (1–4).',
    )

    def __str__(self) -> str:
        return f"{self.question_text[:75]}..." if len(self.question_text) > 75 else self.question_text


class OpenQuestion(models.Model):
    """A harder open-answer question graded after submission.

    ``expected_final_answer`` is used both as grading guidance for the API
    and as a basic fallback comparator when the API cannot be reached.
    ``sample_solution`` and ``grading_rubric`` give the model extra context
    for stricter and more useful feedback.
    """

    prompt_text = models.TextField(verbose_name='Текст на отвореното прашање')
    expected_final_answer = models.CharField(
        max_length=255,
        blank=True,
        verbose_name='Очекуван конечен одговор',
        help_text='Краток конечен одговор, на пример: x = 3, 5/2, 12 cm².',
    )
    sample_solution = models.TextField(
        blank=True,
        verbose_name='Референтно решение',
        help_text='Пример за целосно точно решение чекор по чекор.',
    )
    grading_rubric = models.TextField(
        blank=True,
        verbose_name='Рубрика за оценување',
        help_text='На што треба да внимава AI проверката.',
    )
    is_active = models.BooleanField(default=True, verbose_name='Активно прашање')
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = 'Отворено прашање'
        verbose_name_plural = 'Отворени прашања'

    def __str__(self) -> str:
        return f"Отворено: {self.prompt_text[:70]}..." if len(self.prompt_text) > 70 else self.prompt_text


class TestResult(models.Model):
    """Stores the result of a completed exam attempt."""

    user = models.ForeignKey(
        get_user_model(),
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text='Корисник што го решил тестот. Остава празно за гостин.',
    )
    score = models.PositiveIntegerField()
    total_questions = models.PositiveIntegerField(
        default=20,
        help_text='Вкупен број на прашања што биле оценети во тој обид.',
    )
    total_time = models.DurationField()
    grade = models.CharField(max_length=10)
    date_taken = models.DateTimeField(default=timezone.now)

    def __str__(self) -> str:
        username = self.user.username if self.user else 'Гостин'
        return f"{username} освоил/а {self.score}/{self.total_questions} на {self.date_taken:%Y-%m-%d}"
