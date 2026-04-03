/*
 * Revised exam interaction logic.
 *
 * Rules:
 * - Selecting an option does NOT change the score.
 * - Score changes only after pressing "Check my answer".
 * - After checking, the selected option is locked in and cannot be changed.
 * - If wrong, the "Show correct answer" button appears.
 * - Pressing "Show correct answer" highlights the correct option.
 *
 * Submit behavior:
 * - On submit, every selected answer is copied into a dedicated hidden field.
 * - This includes both checked/locked answers and unchecked answers.
 * - The server uses this unified payload for the final score.
 */

document.addEventListener('DOMContentLoaded', function () {
  const questionCards = document.querySelectorAll('.question');
  if (!questionCards.length) return;

  const quizForm = document.getElementById('quiz-form');
  const totalQuestions = questionCards.length;
  let score = 0;
  let allowNavigation = false;
  const progressPath = document.querySelector('#score-chart .circle');
  const scoreText = document.querySelector('#score-chart .score-text');

  function updateScoreDisplay() {
    if (!progressPath || !scoreText) return;
    const percent = totalQuestions ? (score / totalQuestions) * 100 : 0;
    progressPath.setAttribute('stroke-dasharray', `${percent},100`);
    scoreText.textContent = `${score}/${totalQuestions}`;
  }

  function getSelectedRadio(radios) {
    return Array.from(radios).find((radio) => radio.checked) || null;
  }

  function markSelected(card, selectedRadio) {
    card.querySelectorAll('.answer-option').forEach((option) => {
      option.classList.remove('answer-option-selected');
    });
    if (selectedRadio) {
      const selectedOption = selectedRadio.closest('.answer-option');
      if (selectedOption) selectedOption.classList.add('answer-option-selected');
    }
  }

  function upsertLockedAnswer(card, selectedRadio) {
    if (!selectedRadio) return;
    const qid = card.dataset.qid;
    let hidden = card.querySelector(`input[type="hidden"][data-locked-answer="${qid}"]`);
    if (!hidden) {
      hidden = document.createElement('input');
      hidden.type = 'hidden';
      hidden.name = `question_${qid}`;
      hidden.setAttribute('data-locked-answer', qid);
      card.appendChild(hidden);
    }
    hidden.value = selectedRadio.value;
  }

  function upsertSubmittedAnswer(card, selectedRadio) {
    const qid = card.dataset.qid;
    let hidden = card.querySelector(`input[type="hidden"][data-submitted-answer="${qid}"]`);

    if (!selectedRadio) {
      if (hidden) hidden.remove();
      return;
    }

    if (!hidden) {
      hidden = document.createElement('input');
      hidden.type = 'hidden';
      hidden.name = `submitted_question_${qid}`;
      hidden.setAttribute('data-submitted-answer', qid);
      card.appendChild(hidden);
    }
    hidden.value = selectedRadio.value;
  }

  questionCards.forEach((card) => {
    const correctValue = parseInt(card.dataset.correct, 10);
    const radios = card.querySelectorAll('input[type="radio"]');
    const checkBtn = card.querySelector('.btn-check-answer');
    const seeAnswerBtn = card.querySelector('.btn-view-answer');
    const feedback = card.querySelector('.question-feedback');

    function showFeedback(message, type) {
      feedback.textContent = message;
      feedback.classList.remove('feedback-correct', 'feedback-wrong', 'feedback-neutral');
      if (type) feedback.classList.add(type);
    }

    function lockQuestion(selectedRadio) {
      radios.forEach((radio) => {
        radio.disabled = true;
      });
      upsertLockedAnswer(card, selectedRadio);
      checkBtn.disabled = true;
      checkBtn.classList.add('disabled');
      card.dataset.checked = 'true';
      card.classList.add('question-locked');
    }

    function revealCorrectAnswer() {
      radios.forEach((radio) => {
        const option = radio.closest('.answer-option');
        const label = card.querySelector(`label[for="${radio.id}"]`);
        if (parseInt(radio.value, 10) === correctValue) {
          if (label) label.classList.add('correct-answer');
          if (option) option.classList.add('answer-option-correct');
        }
      });
      seeAnswerBtn.disabled = true;
      seeAnswerBtn.classList.add('disabled');
      showFeedback('Точниот одговор е прикажан.', 'feedback-neutral');
    }

    radios.forEach((radio) => {
      radio.addEventListener('change', function () {
        if (card.dataset.checked === 'true') return;
        markSelected(card, radio);
      });
    });

    checkBtn.addEventListener('click', function () {
      if (card.dataset.checked === 'true') return;

      const selectedRadio = getSelectedRadio(radios);
      if (!selectedRadio) {
        showFeedback('Избери една опција пред да го провериш одговорот.', 'feedback-neutral');
        return;
      }

      const selectedValue = parseInt(selectedRadio.value, 10);
      const selectedOption = selectedRadio.closest('.answer-option');
      lockQuestion(selectedRadio);
      markSelected(card, selectedRadio);

      if (selectedValue === correctValue) {
        score += 1;
        updateScoreDisplay();
        if (selectedOption) selectedOption.classList.add('answer-option-correct');
        showFeedback('Точно. +1 поен е додаден на тековниот резултат.', 'feedback-correct');
      } else {
        if (selectedOption) selectedOption.classList.add('answer-option-wrong');
        seeAnswerBtn.classList.remove('d-none');
        seeAnswerBtn.setAttribute('aria-hidden', 'false');
        showFeedback('Неточно. Не е додаден поен. Сега можеш да го прикажеш точниот одговор.', 'feedback-wrong');
      }
    });

    seeAnswerBtn.addEventListener('click', function () {
      if (seeAnswerBtn.disabled || seeAnswerBtn.classList.contains('d-none')) return;
      revealCorrectAnswer();
    });
  });

  if (quizForm) {
    quizForm.addEventListener('submit', function () {
      allowNavigation = true;
      questionCards.forEach((card) => {
        const radios = card.querySelectorAll('input[type="radio"]');
        const selectedRadio = getSelectedRadio(radios);
        // Build one explicit submit payload for every selected answer so the
        // final score includes both checked and unchecked correct answers.
        upsertSubmittedAnswer(card, selectedRadio);
        // Keep the locked-answer hidden field as a fallback for checked items.
        if (card.dataset.checked === 'true' && selectedRadio) {
          upsertLockedAnswer(card, selectedRadio);
        }
      });
    });
  }

  document.querySelectorAll('.app-navbar a').forEach((link) => {
    link.addEventListener('click', function (event) {
      if (allowNavigation) return;
      const href = link.getAttribute('href') || '';
      if (!href || href.startsWith('#') || href.startsWith('javascript:')) return;
      event.preventDefault();
      window.alert('Те молиме прво предај ги одговорите за да се зачува твојот тековен обид.');
      window.location.hash = '';
    });
  });

  window.addEventListener('beforeunload', function (event) {
    if (allowNavigation) return;
    event.preventDefault();
    event.returnValue = '';
  });

  updateScoreDisplay();
});
