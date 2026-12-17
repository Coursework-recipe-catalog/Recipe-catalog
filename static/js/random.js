// Рулетка "Что приготовить?". Берёт рецепты из каталога, бэкенд не меняет.

let recipePool = [];

async function loadRecipes() {
  if (recipePool.length > 0) {
    return recipePool;
  }
  const response = await fetch('/', { credentials: 'same-origin' });
  const html = await response.text();
  const doc = new DOMParser().parseFromString(html, 'text/html');
  const cards = doc.querySelectorAll('.recipe-card');

  recipePool = [];
  for (const card of cards) {
    const link = card.querySelector('.card-title a');
    const photo = card.querySelector('.recipe-photo');
    const badge = card.querySelector('.badge');
    const lines = card.querySelectorAll('.text-secondary');
    if (!link) {
      continue;
    }
    let minutes = 0;
    let stars = '';
    for (const line of lines) {
      const text = line.textContent.trim();
      if (text.indexOf('⏱') === 0) {
        minutes = parseInt(text.replace(/\D/g, ''), 10) || 0;
      } else {
        const starSpan = line.querySelector('.stars');
        if (starSpan) {
          stars = starSpan.textContent.trim();
        }
      }
    }
    recipePool.push({
      title: link.textContent.trim(),
      url: link.getAttribute('href'),
      photo: photo ? photo.getAttribute('src') : '',
      category: badge ? badge.textContent.trim() : '',
      minutes: minutes,
      stars: stars
    });
  }
  return recipePool;
}

function pickRandom(list) {
  return list[Math.floor(Math.random() * list.length)];
}

function showResult(recipe) {
  const box = document.getElementById('roulette-result');
  box.innerHTML = '';

  const img = document.createElement('img');
  img.className = 'roulette-photo';
  img.src = recipe.photo;
  img.alt = recipe.title;

  const title = document.createElement('h3');
  title.className = 'mb-1';
  title.textContent = recipe.title;

  const info = document.createElement('div');
  info.className = 'text-secondary mb-2';
  info.textContent = recipe.category + ' · ⏱ ' + recipe.minutes + ' мин ' + recipe.stars;

  const open = document.createElement('a');
  open.className = 'btn btn-primary';
  open.href = recipe.url;
  open.textContent = 'Открыть рецепт';

  box.appendChild(img);
  box.appendChild(title);
  box.appendChild(info);
  box.appendChild(open);
  box.classList.remove('d-none');
}

async function spinRoulette() {
  const reel = document.getElementById('roulette-reel');
  const resultBox = document.getElementById('roulette-result');
  const errorBox = document.getElementById('roulette-error');
  const fastOnly = document.getElementById('roulette-fast');
  const button = document.getElementById('roulette-spin');

  errorBox.textContent = '';
  resultBox.classList.add('d-none');
  button.disabled = true;

  let pool;
  try {
    pool = await loadRecipes();
  } catch (error) {
    errorBox.textContent = 'Не удалось загрузить рецепты. Обновите страницу.';
    button.disabled = false;
    return;
  }

  if (fastOnly.checked) {
    pool = pool.filter(function (item) { return item.minutes > 0 && item.minutes <= 30; });
  }

  if (pool.length === 0) {
    errorBox.textContent = 'Подходящих рецептов нет. Снимите галочку или добавьте рецепты.';
    button.disabled = false;
    return;
  }

  const chosen = pickRandom(pool);
  let step = 0;
  const totalSteps = 20;

  const timer = setInterval(function () {
    reel.textContent = pickRandom(pool).title;
    step++;
    if (step >= totalSteps) {
      clearInterval(timer);
      reel.textContent = chosen.title;
      reel.classList.add('roulette-hit');
      showResult(chosen);
      button.disabled = false;
      setTimeout(function () { reel.classList.remove('roulette-hit'); }, 600);
    }
  }, 70);
}

document.addEventListener('DOMContentLoaded', function () {
  const button = document.getElementById('roulette-spin');
  if (button) {
    button.addEventListener('click', spinRoulette);
  }
});