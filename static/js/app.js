// Общие функции для запросов к API (ПЗ 7)
function getCookie(name) {
  const parts = document.cookie.split(';');
  for (const part of parts) {
    const item = part.trim();
    if (item.startsWith(name + '=')) {
      return decodeURIComponent(item.substring(name.length + 1));
    }
  }
  return '';
}

async function apiRequest(url, method, body) {
  const options = {
    method: method,
    headers: {
      'X-CSRFToken': getCookie('csrftoken'),
      'Content-Type': 'application/json'
    },
    credentials: 'same-origin'
  };
  if (body) {
    options.body = JSON.stringify(body);
  }
  const response = await fetch(url, options);
  let data = null;
  if (response.status !== 204) {
    data = await response.json();
  }
  return { status: response.status, data: data };
}

// Превращает ответ с ошибкой в понятный текст
function formatError(error) {
  if (error instanceof TypeError) {
    return 'Сервер временно недоступен. Проверьте подключение к интернету и попробуйте позже.';
  }
  return 'Что-то пошло не так. Обновите страницу и попробуйте ещё раз.';
}

function formatApiErrors(data) {
  if (!data) {
    return 'Не удалось выполнить действие.';
  }
  if (data.detail) {
    return data.detail;
  }
  const messages = [];
  for (const key in data) {
    const value = data[key];
    if (Array.isArray(value)) {
      messages.push(value.join(' '));
    }
  }
  if (messages.length === 0) {
    return 'Не удалось выполнить действие.';
  }
  return messages.join(' ');
}

// ----- Избранное без перезагрузки страницы -----
const favoriteForm = document.querySelector('.js-favorite-form');
if (favoriteForm) {
  const button = favoriteForm.querySelector('.js-favorite-button');
  const errorBox = document.getElementById('favorite-error');

  favoriteForm.addEventListener('submit', async function (event) {
    event.preventDefault();
    errorBox.textContent = '';
    const recipeId = Number(favoriteForm.dataset.recipeId);
    const favoriteId = favoriteForm.dataset.favoriteId;
    try {
      if (favoriteId) {
        const result = await apiRequest('/api/favorites/' + favoriteId + '/', 'DELETE');
        if (result.status === 204) {
          favoriteForm.dataset.favoriteId = '';
          button.textContent = '♡ В любимые';
        } else {
          errorBox.textContent = formatApiErrors(result.data);
        }
      } else {
        const result = await apiRequest('/api/favorites/', 'POST', { recipe: recipeId });
        if (result.status === 201) {
          favoriteForm.dataset.favoriteId = result.data.id;
          button.textContent = '♥ В любимых (убрать)';
        } else {
          errorBox.textContent = formatApiErrors(result.data);
        }
      }
    } catch (error) {
      errorBox.textContent = formatError(error);
    }


     });
}

// ----- Оценка звёздами (отдельно от отзыва) -----
const ratingBox = document.getElementById('rating-box');
if (ratingBox) {
  const ratingError = document.getElementById('rating-error');
  const stars = ratingBox.querySelectorAll('.js-star');

  for (const star of stars) {
    star.addEventListener('click', async function () {
      ratingError.textContent = '';
      const body = {
        recipe: Number(ratingBox.dataset.recipeId),
        score: Number(star.dataset.value)
      };
      try {
        const result = await apiRequest('/api/ratings/', 'POST', body);
        if (result.status === 201) {
          location.reload();
        } else {
          ratingError.textContent = formatApiErrors(result.data);
        }
      } catch (error) {
        ratingError.textContent = formatError(error);
      }
    });
  }

  const ratingDelete = ratingBox.querySelector('.js-rating-delete');
  if (ratingDelete) {
    ratingDelete.addEventListener('click', async function () {
      try {
        const result = await apiRequest('/api/ratings/' + ratingBox.dataset.ratingId + '/', 'DELETE');
        if (result.status === 204) {
          location.reload();
        } else {
          ratingError.textContent = formatApiErrors(result.data);
        }
      } catch (error) {
        ratingError.textContent = formatError(error);
      }
    });
  }
}

// ----- Отправка отзыва (только текст) -----
const reviewForm = document.getElementById('review-form');
if (reviewForm) {
  const reviewError = document.getElementById('review-error');

  reviewForm.addEventListener('submit', async function (event) {
    event.preventDefault();
    reviewError.textContent = '';
    const body = {
      recipe: Number(reviewForm.dataset.recipeId),
      text: document.getElementById('review-text').value
    };
    try {
      const result = await apiRequest('/api/reviews/', 'POST', body);
      if (result.status === 201) {
        location.reload();
      } else {
        reviewError.textContent = formatApiErrors(result.data);
      }
    } catch (error) {
      reviewError.textContent = formatError(error);
    }
  });
}

// ----- Удаление отзыва (с подтверждением) -----
const deleteButtons = document.querySelectorAll('.js-review-delete');
for (const deleteButton of deleteButtons) {
  deleteButton.addEventListener('click', async function () {
    if (!confirm('Удалить отзыв?')) {
      return;
    }
    try {
      const result = await apiRequest('/api/reviews/' + deleteButton.dataset.reviewId + '/', 'DELETE');
      if (result.status === 204) {
        location.reload();
      } else {
        alert(formatApiErrors(result.data));
      }
    } catch (error) {
      alert(formatError(error));
    }
  });
}

// Счётчик непрочитанных сообщений в меню
async function updateUnreadBadge() {
  const badge = document.getElementById('unread-badge');
  if (!badge) {
    return;  // гость: в меню нет пункта «Сообщения»
  }
  try {
    const result = await apiRequest('/api/messages/?unread=1', 'GET');
    if (result.status === 200 && result.data.length > 0) {
      badge.textContent = result.data.length;
      badge.classList.remove('d-none');
    } else {
      badge.classList.add('d-none');
    }
  } catch (error) {
    // нет связи с сервером: счётчик просто не обновится
  }
}

document.addEventListener('DOMContentLoaded', function () {
  updateUnreadBadge();
  setInterval(updateUnreadBadge, 15000);  // раз в 15 секунд
});