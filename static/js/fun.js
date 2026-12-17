// Визуальные дополнения: конфетти
// Логику сайта не меняют: кнопки и API работают как в app.js.

const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// ----- Конфетти из сердечек -----
function heartBurst(element) {
  if (reduceMotion || !element) {
    return;
  }
  const rect = element.getBoundingClientRect();
  const startX = rect.left + rect.width / 2;
  const startY = rect.top + rect.height / 2;
  const symbols = ['♥', '♡', '✦'];
  const colors = ['#d9652b', '#f59f00', '#e64980', '#ff8787'];

  for (let i = 0; i < 14; i++) {
    const particle = document.createElement('span');
    particle.className = 'confetti-piece';
    particle.textContent = symbols[i % symbols.length];
    particle.style.left = startX + 'px';
    particle.style.top = startY + 'px';
    particle.style.color = colors[i % colors.length];
    particle.style.setProperty('--dx', (Math.random() * 200 - 100) + 'px');
    particle.style.setProperty('--dy', -(70 + Math.random() * 110) + 'px');
    particle.style.setProperty('--rot', (Math.random() * 360 - 180) + 'deg');
    document.body.appendChild(particle);
    setTimeout(function () { particle.remove(); }, 1000);
  }
}

// Фаза перехвата: срабатывает раньше обработчика из app.js.
document.addEventListener('click', function (event) {
  const favoriteButton = event.target.closest('.js-favorite-button');
  if (favoriteButton) {
    const form = favoriteButton.closest('.js-favorite-form');
    // Конфетти только при добавлении, не при удалении.
    if (form && !form.dataset.favoriteId) {
      heartBurst(favoriteButton);
    }
    return;
  }
  const star = event.target.closest('.js-star');
  if (star) {
    heartBurst(star);
  }
}, true);
