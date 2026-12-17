// Режим готовки: шаги, таймер и звуковой сигнал

const steps = document.querySelectorAll('.cook-step');
const progressBar = document.getElementById('progress-bar');
const btnPrev = document.getElementById('btn-prev');
const btnNext = document.getElementById('btn-next');
const soundCheck = document.getElementById('sound-check');

let current = 0;        // номер текущего шага (с нуля)
let timerId = null;     // номер интервала, пока таймер идёт
let secondsLeft = 0;    // сколько секунд осталось
let secondsTotal = 0;   // сколько секунд было всего
let audioContext = null;

// ---------- Звук ----------

// Запоминаем в браузере, включён ли звук
if (localStorage.getItem('sound') === 'off') {
  soundCheck.checked = false;
}
soundCheck.onchange = function () {
  localStorage.setItem('sound', soundCheck.checked ? 'on' : 'off');
};

// Короткий «бип» без звуковых файлов
function beep() {
  if (!soundCheck.checked) {
    return;
  }
  if (audioContext === null) {
    audioContext = new AudioContext();
  }
  const oscillator = audioContext.createOscillator();
  oscillator.frequency.value = 880;
  oscillator.connect(audioContext.destination);
  oscillator.start();
  oscillator.stop(audioContext.currentTime + 0.3);
}

// Три сигнала подряд
function alarm() {
  beep();
  setTimeout(beep, 500);
  setTimeout(beep, 1000);
}

// ---------- Шаги ----------

function showStep(number) {
  stopTimer();
  current = number;

  for (let i = 0; i < steps.length; i++) {
    if (i === current) {
      steps[i].classList.remove('d-none');
    } else {
      steps[i].classList.add('d-none');
    }
  }

  // полоса прогресса и кнопки
  progressBar.style.width = ((current + 1) / steps.length * 100) + '%';
  btnPrev.disabled = (current === 0);
  btnNext.textContent = (current === steps.length - 1) ? 'Готово ✓' : 'Дальше →';

  // сбрасываем таймер нового шага
  resetTimer();
}

btnNext.onclick = function () {
  if (current < steps.length - 1) {
    showStep(current + 1);
  } else {
    window.history.back();  // последний шаг: возвращаемся на страницу рецепта
  }
};

btnPrev.onclick = function () {
  if (current > 0) {
    showStep(current - 1);
  }
};

// ---------- Таймер ----------

// Находим элементы таймера внутри текущего шага
function timerParts() {
  const step = steps[current];
  return {
    time: step.querySelector('.timer-time'),
    ring: step.querySelector('.timer-ring'),
    box: step.querySelector('.timer-box'),
  };
}

// Рисуем оставшееся время и кольцо
function drawTimer() {
  const parts = timerParts();
  if (parts.time === null) {
    return;
  }
  const minutes = Math.floor(secondsLeft / 60);
  const seconds = secondsLeft % 60;
  parts.time.textContent = minutes + ':' + (seconds < 10 ? '0' : '') + seconds;

  // кольцо постепенно «съедается»: 326.7 — длина окружности
  const part = secondsLeft / secondsTotal;
  parts.ring.style.strokeDashoffset = 326.7 * (1 - part);
}

function stopTimer() {
  if (timerId !== null) {
    clearInterval(timerId);
    timerId = null;
  }
}

function resetTimer() {
  stopTimer();
  secondsTotal = Number(steps[current].dataset.minutes) * 60;
  secondsLeft = secondsTotal;
  const parts = timerParts();
  if (parts.box !== null) {
    parts.box.classList.remove('finished');
  }
  drawTimer();
}

function startTimer() {
  if (timerId !== null || secondsLeft <= 0) {
    return;  // уже идёт или уже закончился
  }
  // браузер разрешает звук только после нажатия: создаём его здесь
  if (audioContext === null) {
    audioContext = new AudioContext();
  }
  timerId = setInterval(function () {
    secondsLeft = secondsLeft - 1;
    drawTimer();
    if (secondsLeft <= 0) {
      stopTimer();
      timerParts().box.classList.add('finished');
      alarm();
    }
  }, 1000);
}

// Кнопки таймера есть в каждом шаге, где указано время
for (let i = 0; i < steps.length; i++) {
  const start = steps[i].querySelector('.btn-start');
  if (start !== null) {
    start.onclick = startTimer;
    steps[i].querySelector('.btn-pause').onclick = stopTimer;
    steps[i].querySelector('.btn-reset').onclick = resetTimer;
  }
}

// Запускаем с первого шага
if (steps.length > 0) {
  showStep(0);
}