# План: рабочая доставка заявок без потерь

Статус: **локальная подготовка**. На хостинг ничего не выгружено, `index.html` на сайте не изменён.

## Проблема

Сейчас в `index.html`:

- `action="https://formspree.io/f/YOUR_FORM_ID"` — заглушка;
- при отправке срабатывает `mailto:ris89171647077@gmail.com`;
- письмо открывается в почтовом клиенте пользователя и часто не отправляется;
- квиз при выборе Telegram/WhatsApp уводит в мессенджер, не сохраняя заявку;
- в WhatsApp подставляется текст «Обращение из Яндекс Карт» даже с сайта.

Итог: часть заявок теряется.

## Решение

1. Отправлять основную форму через **FormSubmit AJAX** на `ris89171647077@gmail.com`.
2. Показывать понятный успех или ошибку, а при ошибке — запасной `mailto:` и ссылки на Telegram/телефон.
3. Квиз **всегда** отправляет заявку на почту, а уже после успеха предлагает открыть выбранный мессенджер.
4. Исправить текст WhatsApp на «Заявка с сайта РИС-Дизайн».

Почему FormSubmit: бесплатно, без регистрации и личного кабинета, работает на статическом сайте. Нужна одноразовая активация адреса.

## Что изменить в `index.html`

### 1. Форма

Было:

```html
<form id="contactForm" action="https://formspree.io/f/YOUR_FORM_ID" method="POST">
  <input type="hidden" name="_subject" value="Заявка с сайта РИС-Дизайн" />
```

Стало:

```html
<form id="contactForm"
      action="https://formsubmit.co/ris89171647077@gmail.com"
      method="POST"
      data-endpoint="https://formsubmit.co/ajax/ris89171647077@gmail.com">
  <input type="hidden" name="_subject" value="Заявка с сайта РИС-Дизайн" />
  <input type="hidden" name="_template" value="table" />
  <input type="hidden" name="_captcha" value="false" />
  <input type="text" name="_honey" class="form-hp" tabindex="-1" autocomplete="off" aria-hidden="true" />
```

`action` нужен для случая без JavaScript, `data-endpoint` — для AJAX.

Кнопке добавить `id="contactSubmit"`, после кнопки — статус:

```html
<button class="btn btn-primary" type="submit" id="contactSubmit">Отправить заявку</button>
<div class="form-status" id="contactStatus" role="status" aria-live="polite"></div>
```

После `</form>` внутри `.contact-card` — блок успеха:

```html
<div class="form-success" id="contactSuccess">
  <h3>Заявка отправлена</h3>
  <p>Спасибо! Свяжемся с вами в рабочее время: Пн–Пт 10:00–18:00.</p>
  <a class="btn btn-primary" href="https://t.me/+79171647077" target="_blank" rel="noopener">Написать в Telegram</a>
  <a class="btn btn-ghost" href="tel:+79171647077">Позвонить</a>
  <button class="btn btn-ghost" type="button" id="contactAgain">Отправить ещё одну</button>
</div>
```

### 2. Стили

Добавить рядом с `.form-note`:

```css
.form-status{display:none;margin-top:10px;padding:12px 14px;border-radius:12px;font-size:14px;line-height:1.45}
.form-status.is-visible{display:block}
.form-status.is-error{background:#fdf0ee;border:1px solid #f0c9c2;color:#7a2e22}
.form-status.is-ok{background:#eef6f0;border:1px solid #c9e2d1;color:#27573a}
.form-status a{text-decoration:underline;text-underline-offset:2px}
.form-success{display:none;margin-top:4px;padding:18px;border:1px solid #c9e2d1;background:#f4faf6;border-radius:14px}
.form-success.is-visible{display:block}
.form-success h3{margin:0 0 6px;font-size:20px;color:#27573a}
.form-success p{margin:0 0 12px;color:#3a5a46;font-size:14px}
.form-success .btn{margin-right:8px;margin-bottom:8px}
.form-hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
```

### 3. Общий помощник отправки

Перед IIFE формы добавить:

```js
window.risLead = (function () {
  const params = new URLSearchParams(location.search);
  const form = document.getElementById('contactForm');
  const endpoint = params.get('endpoint') ||
    (form && form.getAttribute('data-endpoint')) || '';
  const EMAIL = 'ris89171647077@gmail.com';
  const PHONE = '+79171647077';
  const TELEGRAM = 'https://t.me/+79171647077';

  function send(payload) {
    if (!endpoint || endpoint.indexOf('YOUR_') !== -1) {
      return Promise.reject(new Error('Адрес отправки не настроен.'));
    }
    return fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify(payload)
    }).then(function (response) {
      return response.text().then(function (text) {
        let data = {};
        try { data = text ? JSON.parse(text) : {}; } catch (e) { data = { message: text }; }
        if (!response.ok) throw new Error(data.message || ('HTTP ' + response.status));
        if (data.success === false || data.success === 'false') {
          throw new Error(data.message || 'Сервис отклонил заявку.');
        }
        return data;
      });
    });
  }

  function mailto(payload) {
    const labels = { name: 'Имя', phone: 'Телефон', object: 'Объект', message: 'Задача' };
    const lines = Object.keys(labels)
      .filter(function (key) { return payload[key]; })
      .map(function (key) { return labels[key] + ' - ' + payload[key]; });
    return 'mailto:' + EMAIL + '?subject=' +
      encodeURIComponent('Заявка с сайта РИС-Дизайн') +
      '&body=' + encodeURIComponent(lines.join('\n'));
  }

  return { endpoint: endpoint, send: send, mailto: mailto, PHONE: PHONE, TELEGRAM: TELEGRAM };
})();
```

### 4. Обработчик основной формы

Заменить текущий IIFE `contactForm` на:

```js
(function () {
  const form = document.getElementById('contactForm');
  if (!form) return;
  const statusEl = document.getElementById('contactStatus');
  const successEl = document.getElementById('contactSuccess');
  const submitBtn = document.getElementById('contactSubmit');
  const helper = window.risLead;

  function payloadFrom() {
    const data = {};
    new FormData(form).forEach(function (value, key) {
      if (typeof value === 'string' && value.trim() && key !== '_honey') {
        data[key] = value.trim();
      }
    });
    data.source = 'contact-form';
    data.page = location.pathname;
    return data;
  }

  form.addEventListener('submit', function (event) {
    event.preventDefault();
    if (!form.checkValidity()) { form.reportValidity(); return; }

    const payload = payloadFrom();
    const oldText = submitBtn.textContent;
    submitBtn.disabled = true;
    submitBtn.textContent = 'Отправляем…';
    statusEl.className = 'form-status';
    statusEl.textContent = '';

    helper.send(payload).then(function () {
      if (window.risGoal) window.risGoal('contact_submit');
      form.style.display = 'none';
      successEl.classList.add('is-visible');
      successEl.setAttribute('tabindex', '-1');
      successEl.focus();
    }).catch(function (error) {
      const reason = String(error.message || error)
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
      statusEl.className = 'form-status is-visible is-error';
      statusEl.innerHTML =
        'Не удалось отправить автоматически. ' +
        '<a href="' + helper.mailto(payload) + '">Открыть письмо</a> или напишите в ' +
        '<a href="' + helper.TELEGRAM + '" target="_blank" rel="noopener">Telegram</a>, ' +
        'позвоните <a href="tel:' + helper.PHONE + '">' + helper.PHONE + '</a>.' +
        '<br><span class="form-note">Причина: ' + reason + '</span>';
    }).then(function () {
      submitBtn.disabled = false;
      submitBtn.textContent = oldText;
    });
  });

  const again = document.getElementById('contactAgain');
  if (again) {
    again.addEventListener('click', function () {
      successEl.classList.remove('is-visible');
      form.reset();
      form.style.display = '';
      statusEl.className = 'form-status';
      statusEl.textContent = '';
      form.querySelector('input[name="name"]').focus();
    });
  }
})();
```

### 5. Квиз

В разметке квиза убрать лишний `select#qChannel` (он дублирует вопрос «Как удобнее связаться?»), а в `qFinal` добавить статус:

```html
<div class="form-status" id="qStatus" role="status" aria-live="polite"></div>
```

В JS квиза:

- удалить `const qChannel = ...` и функцию `getMailForm`;
- заменить обработчик `qSubmit` на отправку через `window.risLead.send`;
- после успеха показать кнопку мессенджера по `answers.channel`;
- текст WhatsApp: `'Заявка с сайта РИС-Дизайн. ' + ...`, без «Яндекс Карт».

Ключевой фрагмент:

```js
const payload = {
  phone: phone,
  object: answers.object || '',
  service: answers.service || '',
  area: answers.area || '',
  timing: answers.timing || '',
  channel: answers.channel || '',
  source: 'quiz',
  _subject: 'Заявка из квиза — РИС-Дизайн',
  _template: 'table',
  _captcha: 'false',
  page: location.pathname
};

qSubmit.disabled = true;
qSubmit.textContent = 'Отправляем…';

window.risLead.send(payload).then(function () {
  if (window.risGoal) window.risGoal('quiz_submit');
  qSummary.style.display = 'none';
  qFinal.innerHTML =
    '<h3>Заявка отправлена</h3>' +
    '<p>Спасибо! Свяжемся с вами в рабочее время: Пн–Пт 10:00–18:00.</p>' +
    messengerButton(answers.channel, payload.phone);
}).catch(function (error) {
  qStatus.className = 'form-status is-visible is-error';
  qStatus.innerHTML = 'Не удалось отправить. ' +
    '<a href="' + window.risLead.mailto(payload) + '">Открыть письмо</a> или ' +
    '<a href="' + window.risLead.TELEGRAM + '" target="_blank" rel="noopener">напишите в Telegram</a>.';
}).then(function () {
  qSubmit.disabled = false;
  qSubmit.textContent = 'Отправить заявку';
});
```

`messengerButton`:

```js
function messengerButton(channel, phone) {
  const text = 'Заявка с сайта РИС-Дизайн. Телефон: ' + phone;
  if (channel === 'Telegram') {
    return '<a class="btn btn-primary" href="https://t.me/+79171647077?text=' +
      encodeURIComponent(text) + '" target="_blank" rel="noopener">Открыть Telegram</a>';
  }
  if (channel === 'WhatsApp') {
    return '<a class="btn btn-primary" href="https://api.whatsapp.com/send/?phone=79171647077&text=' +
      encodeURIComponent(text) + '" target="_blank" rel="noopener">Открыть WhatsApp</a>';
  }
  if (channel === 'Телефон') {
    return '<a class="btn btn-primary" href="tel:+79171647077">Позвонить</a>';
  }
  return '';
}
```

## Активация FormSubmit

FormSubmit отправляет письмо активации на адрес, указанный в форме.

1. Выгрузить обновлённый `index.html` на хостинг (когда будет разрешено).
2. Отправить тестовую заявку с сайта.
3. Открыть `ris89171647077@gmail.com` (проверить «Спам» и «Промоакции»).
4. Найти письмо от FormSubmit и нажать **Activate Form**.
5. Отправить тестовую заявку ещё раз — письмо должно прийти.
6. Проверить, что заявка не попала в спам, и при необходимости добавить отправителя в контакты.

Пока форма не активирована, FormSubmit возвращает `success: false`. Код покажет запасной вариант с `mailto:`, поэтому заявка не потеряется молча.

### Если нет доступа к рабочей почте

Вариант А: активировать FormSubmit на `isomiwhywhy@gmail.com` и настроить пересылку на рабочую почту (потребуется подтверждение пересылки).

Вариант Б: использовать Formspree/Web3Forms с аккаунтом, к которому есть доступ, и заменить только `data-endpoint` и `action`.

## Проверка

Локально:

```bash
python3 drafts/mock-form-server.py 8100
```

Открыть `http://localhost:8100/index.html?endpoint=/api/lead` (после переноса изменений в `index.html`). Заявки — в `/tmp/opencode/leads.jsonl`.

Проверить:

- [ ] основная форма отправляется и показывает успех;
- [ ] пустые обязательные поля не отправляются;
- [ ] при ошибке виден `mailto:` и ссылки на Telegram/телефон;
- [ ] квиз сохраняет заявку до перехода в мессенджер;
- [ ] в WhatsApp нет текста «Обращение из Яндекс Карт»;
- [ ] на 390 px нет горизонтального переполнения;
- [ ] цели Метрики `contact_submit` и `quiz_submit` срабатывают только при успехе.

## Откат

Если что-то пойдёт не так, вернуть `index.html` из git:

```bash
git checkout -- index.html
```

Перед публикацией сделать резервную копию текущего файла.
