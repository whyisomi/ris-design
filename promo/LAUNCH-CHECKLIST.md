# Чек-лист публикации (только после разрешения)

Ничего из этого **не выполнено на сайте**. Все файлы готовятся локально.

## 0. Решения до публикации

- [x] Адрес: решено — **ул. Буянова, 16**. Осталось поправить карточку 2ГИС (там Рабочая, 69), нужен доступ.
- [ ] Цена дизайн-проекта: «от 1 000 ₽/м²» на сайте против 1 250 ₽/м² в Яндекс Картах.
- [x] Заявки идут на `ris89171647077@gmail.com` через Web3Forms. Копии на `isomiwhywhy@gmail.com` не нужны.
- [x] `mailto:` убран из формы и квиза.
- [ ] Публиковать ли уточнение в политике конфиденциальности про Web3Forms (`drafts/personal-patch.md`, нужен юрист из-за трансграничной передачи).

## 1. Форма

- [ ] Внести патч из `drafts/FORM-PLAN.md` в `index.html`: `action/data-endpoint`, скрытый `access_key`, `subject`, `from_name`, `botcheck`, блоки статуса и успеха, обработчики основной формы и квиза.
- [x] Ключ Web3Forms: `6da33a92-86fb-4628-af5c-cb4ba747fe95` (единственный, привязан к `ris89171647077@gmail.com`).
- [x] Форма и квиз перенесены в `index.html` и выгружены.
- [ ] Прогнать `drafts/form-preview.html` через мок (`?endpoint=/api/lead`) и реальную отправку локально — уже пройдено 20 ноября 2026.
- [ ] После выгрузки отправить реальную заявку с production и проверить письмо.

## 2. Готовые файлы

Сгенерировать:

```bash
python3 tools/prepare_publish.py
```

Результат — папка `publish-ready/` с исправленными относительными путями. **Не выгружать папку целиком**, а только файлы по списку ниже.

### В корень `public_html`

- `index.html` — с патчом формы из шага 1;
- `design-project.html`;
- `remont-pod-klyuch.html`;
- `ceny.html`;
- `draft.css`;
- `sitemap.xml` — добавить URL из шага 3;
- `sitemap-images.xml` — при желании добавить URL блога и новые страницы.

Уже есть на хостинге и трогать не нужно: `yandex_68aa29f804b4db8e.html`, `googlea877b29f1c6462d9.html`, `robots.txt`, `portfolio.html`, `personal.html`.

### В папку `public_html/blog/`

- `index.html`, `dizayn-proekt-chto-vhodit.html`, `remont-pod-klyuch-etapy.html`, `kak-vybrat-dizaynera.html`, `s-chego-nachat-remont.html`, `blog.css`.

**Не выгружать:** `form-preview.html`, `mock-form-server.py`, `drafts/`, `publish-ready/`, `FORM-PLAN.md`, `personal-patch.md`, `promo/`.

## 3. URL для sitemap.xml

```
https://ris-design63.ru/design-project.html
https://ris-design63.ru/remont-pod-klyuch.html
https://ris-design63.ru/ceny.html
https://ris-design63.ru/blog/
https://ris-design63.ru/blog/dizayn-proekt-chto-vhodit.html
https://ris-design63.ru/blog/remont-pod-klyuch-etapy.html
https://ris-design63.ru/blog/kak-vybrat-dizaynera.html
https://ris-design63.ru/blog/s-chego-nachat-remont.html
```

## 4. После выгрузки

- [ ] `curl -I https://ris-design63.ru/` — заголовки кэша/безопасности на месте.
- [ ] В `index.html` уже добавлен рабочий номер +7 (987) 955-32-36: в контактах и подвале через запятую с +7 (917) 164-70-77, в popup на карте — новый номер, в JSON-LD — оба. Кнопка «Позвонить» в шапке и модальное окно пока звонят на старый номер.
- [ ] Проверить форму и квиз реальной отправкой; письмо должно прийти на `ris89171647077@gmail.com`.
- [ ] GSC: «Файлы Sitemap» → перепроверить `sitemap.xml`; «Проверка URL» → запросить индексирование новых страниц.
- [ ] Yandex.Вебмастер: отправить `sitemap.xml` на переобход (если раздел снова доступен).
- [ ] IndexNow: отправить новые URL.
- [ ] Метрика `114378335`: проверить цели `contact_submit` и `quiz_submit` (при successes).
- [ ] W3C/axe/overflow 390 px на 8 новых страницах.
- [ ] Добавить в подвал сайта ссылки на Telegram-канал `https://t.me/ris_design_samara` и на канал MAX после его создания.
- [ ] В `sameAs` JSON-LD главной добавить карточку 2ГИС: `https://2gis.ru/samara/firm/70000001027967281`.
- [ ] Анонсировать новые страницы в Telegram-канале.

## 5. Откат

```bash
git checkout -- index.html
```

Остальные файлы удалить с хостинга вручную. **Не делать `git push` в `main`** — это запускает GitHub Pages deploy (`.github/workflows/deploy.yml`).
