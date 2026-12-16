// Выбор темы оформления. Подключён в <head>, чтобы тема применялась до показа страницы.
// Выбранная тема запоминается в браузере (localStorage).
function applyTheme(name) {
  document.documentElement.setAttribute('data-theme', name);
  if (name === 'dark') {
    document.documentElement.setAttribute('data-bs-theme', 'dark');
  } else {
    document.documentElement.setAttribute('data-bs-theme', 'light');
  }
}

let savedTheme = 'warm';
try {
  const stored = localStorage.getItem('theme');
  if (stored === 'warm' || stored === 'dark' || stored === 'blue') {
    savedTheme = stored;
  }
} catch (error) {
  // localStorage может быть недоступен - тогда остаётся тёплая тема
}
applyTheme(savedTheme);

document.addEventListener('DOMContentLoaded', function () {
  const select = document.getElementById('theme-select');
  if (!select) {
    return;
  }
  select.value = savedTheme;
  select.addEventListener('change', function () {
    applyTheme(select.value);
    try {
      localStorage.setItem('theme', select.value);
    } catch (error) {
      // не получилось сохранить - тема всё равно сменилась на этой странице
    }
  });
});