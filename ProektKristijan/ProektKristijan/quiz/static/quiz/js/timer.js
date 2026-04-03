/*
 * Simple countdown timer for the exam page.
 *
 * When invoked, the timer counts down from the specified duration
 * (in seconds) and updates the provided display element every
 * second. When time expires the form is automatically submitted.
 */

function startTimer(duration, display, form) {
  let timer = duration;
  let interval = setInterval(function () {
    const hours = Math.floor(timer / 3600);
    const minutes = Math.floor((timer % 3600) / 60);
    const seconds = Math.floor(timer % 60);
    display.textContent =
      String(hours).padStart(2, '0') + ':' +
      String(minutes).padStart(2, '0') + ':' +
      String(seconds).padStart(2, '0');
    if (--timer < 0) {
      clearInterval(interval);
      // Submit the form automatically when time runs out
      if (form) {
        if (typeof form.requestSubmit === 'function') {
          form.requestSubmit();
        } else {
          form.submit();
        }
      }
    }
  }, 1000);
}

// When the DOM is fully loaded on pages where the timer is present,
// initialise the timer using the data-duration attribute on the
// countdown container. This allows the template to control the
// starting duration without hard‑coding it here.
document.addEventListener('DOMContentLoaded', function () {
  const timerContainer = document.getElementById('countdown-timer');
  if (timerContainer) {
    const duration = parseInt(timerContainer.getAttribute('data-duration'), 10);
    const display = document.getElementById('time');
    const form = document.getElementById('quiz-form');
    startTimer(duration, display, form);
  }
});