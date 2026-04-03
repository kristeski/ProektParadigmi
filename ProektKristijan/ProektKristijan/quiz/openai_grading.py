"""Helpers for grading open-answer math questions with the OpenAI API."""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Iterable

from .models import OpenQuestion

OPENAI_RESPONSES_URL = 'https://api.openai.com/v1/responses'
DEFAULT_OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
DEFAULT_TIMEOUT_SECONDS = int(os.getenv('OPENAI_TIMEOUT_SECONDS', '45'))


@dataclass
class OpenQuestionGrade:
    question_id: int
    score: int
    verdict: str
    feedback: str
    extracted_final_answer: str = ''
    used_fallback: bool = False


def _normalize_text(value: str) -> str:
    return re.sub(r'\s+', '', (value or '').strip().lower())


def _fallback_grade(question: OpenQuestion, student_answer: str) -> OpenQuestionGrade:
    student_answer = (student_answer or '').strip()
    if not student_answer:
        return OpenQuestionGrade(
            question_id=question.id,
            score=0,
            verdict='без_одговор',
            feedback='Не е внесен одговор за ова прашање.',
            used_fallback=True,
        )

    expected = _normalize_text(question.expected_final_answer)
    normalized_student = _normalize_text(student_answer)
    matched = bool(expected and expected in normalized_student)

    if matched:
        feedback = (
            'API проверката не беше достапна, па беше искористена основна споредба со '
            'очекуваниот конечен одговор. Финалниот резултат изгледа точен.'
        )
        return OpenQuestionGrade(
            question_id=question.id,
            score=1,
            verdict='точно',
            feedback=feedback,
            extracted_final_answer=question.expected_final_answer,
            used_fallback=True,
        )

    feedback = (
        'API проверката не беше достапна, а основната споредба не најде совпаѓање со '
        'очекуваниот конечен одговор. Провери ги чекорите и конечниот резултат.'
    )
    return OpenQuestionGrade(
        question_id=question.id,
        score=0,
        verdict='неточно',
        feedback=feedback,
        used_fallback=True,
    )


def _extract_output_text(response_payload: dict) -> str:
    output_text = response_payload.get('output_text')
    if isinstance(output_text, str) and output_text.strip():
        return output_text.strip()

    parts: list[str] = []
    for item in response_payload.get('output', []):
        for content in item.get('content', []):
            text_value = content.get('text')
            if isinstance(text_value, str):
                parts.append(text_value)
            elif isinstance(text_value, dict) and isinstance(text_value.get('value'), str):
                parts.append(text_value['value'])
    return '\n'.join(part for part in parts if part).strip()


def _build_prompt(open_questions: Iterable[OpenQuestion], answers_by_id: dict[int, str]) -> str:
    payload = {
        'questions': [
            {
                'question_id': question.id,
                'prompt_text': question.prompt_text,
                'expected_final_answer': question.expected_final_answer,
                'sample_solution': question.sample_solution,
                'grading_rubric': question.grading_rubric,
                'student_answer': (answers_by_id.get(question.id) or '').strip(),
            }
            for question in open_questions
        ]
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def _call_openai_api(prompt_json: str) -> dict:
    api_key = os.getenv('OPENAI_API_KEY', '').strip()
    if not api_key:
        raise RuntimeError('OPENAI_API_KEY is not configured.')

    instructions = (
        'You are grading open-answer mathematics questions. '\
        'Return JSON only. '\
        'For each question, award score 1 only if the final answer is mathematically correct '\
        'and the derivation is coherent enough to justify the result. '\
        'If the final answer is correct but the reasoning is too incomplete or contains major logical errors, award 0. '\
        'If the answer is blank, use verdict "без_одговор" and score 0. '\
        'Allowed verdict values are: "точно", "делумно", "неточно", "без_одговор". '\
        'Feedback must be in Macedonian, concise, and specific. '\
        'Respond with a JSON object containing a key named "results". '\
        'Each item inside "results" must contain: question_id, score, verdict, feedback, extracted_final_answer.'
    )

    request_body = {
        'model': DEFAULT_OPENAI_MODEL,
        'instructions': instructions,
        'input': prompt_json,
        'text': {
            'format': {
                'type': 'json_object',
            }
        },
        'store': False,
    }

    request = urllib.request.Request(
        OPENAI_RESPONSES_URL,
        data=json.dumps(request_body).encode('utf-8'),
        headers={
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
        },
        method='POST',
    )

    with urllib.request.urlopen(request, timeout=DEFAULT_TIMEOUT_SECONDS) as response:
        return json.loads(response.read().decode('utf-8'))


def grade_open_answers(open_questions: list[OpenQuestion], answers_by_id: dict[int, str]) -> dict[int, OpenQuestionGrade]:
    """Grade all open questions in a single OpenAI API call.

    Returns a mapping keyed by question ID. If the API is unavailable, a
    deterministic fallback is used so that the test can still finish.
    """

    if not open_questions:
        return {}

    fallback_map = {
        question.id: _fallback_grade(question, answers_by_id.get(question.id, ''))
        for question in open_questions
    }

    try:
        response_payload = _call_openai_api(_build_prompt(open_questions, answers_by_id))
        response_text = _extract_output_text(response_payload)
        parsed = json.loads(response_text)
        api_results = parsed.get('results', [])
        grades: dict[int, OpenQuestionGrade] = {}

        for item in api_results:
            try:
                question_id = int(item.get('question_id'))
            except (TypeError, ValueError):
                continue

            score = 1 if int(item.get('score', 0)) >= 1 else 0
            verdict = str(item.get('verdict', 'неточно'))[:30]
            feedback = str(item.get('feedback', '')).strip() or 'Нема дополнителен коментар од AI проверката.'
            extracted_final_answer = str(item.get('extracted_final_answer', '')).strip()
            grades[question_id] = OpenQuestionGrade(
                question_id=question_id,
                score=score,
                verdict=verdict,
                feedback=feedback,
                extracted_final_answer=extracted_final_answer,
                used_fallback=False,
            )

        for question in open_questions:
            grades.setdefault(question.id, fallback_map[question.id])
        return grades
    except (RuntimeError, urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError, ValueError):
        return fallback_map
