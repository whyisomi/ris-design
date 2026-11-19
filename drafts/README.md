# Локальные черновики: страницы услуг, блог и форма

Эти файлы **не выгружены на хостинг** и закрыты от индексации (`noindex, nofollow`).
Нужны, чтобы посмотреть структуру, тексты, дизайн и поведение формы до публикации.

## Что внутри

### Страницы услуг

- `index.html` — оглавление черновиков.
- `design-project.html` — «Дизайн-проект квартиры в Самаре».
- `remont-pod-klyuch.html` — «Ремонт квартир под ключ в Самаре».
- `ceny.html` — «Цены на дизайн-проект и ремонт».
- `draft.css` — общие стили черновиков.

### Блог

- `blog/index.html` — оглавление статей.
- `blog/dizayn-proekt-chto-vhodit.html` — что входит в дизайн-проект.
- `blog/remont-pod-klyuch-etapy.html` — этапы ремонта и контроль качества.
- `blog/kak-vybrat-dizaynera.html` — 8 вопросов дизайнеру.
- `blog/s-chego-nachat-remont.html` — порядок действий до демонтажа.
- `blog/blog.css` — стили статей.

### Форма

- `form-preview.html` — прототип основной формы и квиза.
- `mock-form-server.py` — локальный сервер, который принимает заявки и пишет их в `/tmp/opencode/leads.jsonl`.
- `FORM-PLAN.md` — как перенести прототип в `index.html`, как активировать FormSubmit и что проверить.

## Как посмотреть локально

### Страницы и блог

Из корня проекта:

```bash
python3 -m http.server 8099
```

Открыть:

- http://localhost:8099/drafts/
- http://localhost:8099/drafts/blog/
- http://localhost:8099/drafts/design-project.html
- http://localhost:8099/drafts/remont-pod-klyuch.html
- http://localhost:8099/drafts/ceny.html

### Форма и квиз

В отдельном терминале:

```bash
python3 drafts/mock-form-server.py 8100
```

Открыть:

- http://localhost:8100/drafts/form-preview.html?endpoint=/api/lead

Заявки складываются в `/tmp/opencode/leads.jsonl`. Это позволяет проверить отправку, ошибки и мобильную версию без внешних сервисов.

## Перед публикацией

1. Убрать `<meta name="robots" content="noindex, nofollow" />`.
2. Удалить `<div class="draft-bar">…</div>`.
3. Проверить тексты и цены с владельцем.
4. Добавить ссылки на новые страницы в меню и подвал основных страниц.
5. Для страниц услуг: выгрузить файлы в корень `public_html` (не папкой `drafts`).
6. Для блога: создать на хостинге папку `blog/` и выгрузить туда статьи и `blog.css`.
7. Добавить URL в `sitemap.xml`, обновить `sitemap-images.xml` при необходимости.
8. Отправить на переобход в Яндекс.Вебмастере, Google Search Console и IndexNow.
9. Для формы: активировать FormSubmit на рабочую почту и проверить реальную заявку (см. `FORM-PLAN.md`).

## Важно

- Не выгружать папку `drafts/` целиком: на хостинге страницы услуг должны лежать в корне, блог — в `blog/`.
- Стили `draft.css` и `blog/blog.css` при публикации перенести в общие стили или оставить отдельными файлами.
- Цены: «от 1 000 ₽/м²» — только при заказе ремонта под ключ. Смета на ремонт — после замера.
- Не добавлять `aggregateRating` и выдуманные отзывы, пока отзывы не показаны на сайте.
- Не коммитить и не выгружать неиспользуемые файлы из `media/` и `personal.docx`.
