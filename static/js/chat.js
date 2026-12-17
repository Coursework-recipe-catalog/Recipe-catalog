// Страница переписки: отправка сообщений и обновление раз в несколько секунд

const box = document.getElementById('chat-messages');
const form = document.getElementById('chat-form');
const input = document.getElementById('chat-text');
const otherId = document.getElementById('other-id').value;
const recipeId = document.getElementById('recipe-id').value;
const myId = Number(document.getElementById('my-id').value);

// Прокручиваем чат вниз
function scrollDown() {
  box.scrollTop = box.scrollHeight;
}

// Есть ли уже на странице сообщение с таким номером
function hasMessage(id) {
  return box.querySelector('[data-id="' + id + '"]') !== null;
}

// Добавляем одно сообщение (данные приходят из API)
function addMessage(message) {
  if (hasMessage(message.id)) {
    return;  // уже показано
  }
  const div = document.createElement('div');
  div.className = (message.sender === myId) ? 'msg out' : 'msg in';
  div.dataset.id = message.id;
  div.textContent = message.text;  // textContent: текст не станет HTML-кодом

  const time = document.createElement('small');
  time.textContent = message.created;
  div.appendChild(time);

  box.appendChild(div);
  scrollDown();
}

// Отправка сообщения
form.onsubmit = async function (event) {
  event.preventDefault();
  const text = input.value.trim();
  if (text === '') {
    return;
  }

  const body = { recipient: Number(otherId), text: text };
  if (recipeId !== '') {
    body.recipe = Number(recipeId);
  }

  const result = await apiRequest('/api/messages/', 'POST', body);
  if (result.status === 201) {
    input.value = '';
    addMessage(result.data);
  } else {
    alert('Не удалось отправить сообщение');
  }
};

// Раз в 4 секунды спрашиваем у сервера новые сообщения
async function loadMessages() {
  const result = await apiRequest('/api/messages/?with=' + otherId, 'GET');
  if (result.status === 200) {
    for (let i = 0; i < result.data.length; i++) {
      addMessage(result.data[i]);
    }
  }
}

scrollDown();
setInterval(loadMessages, 4000);