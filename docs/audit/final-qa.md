# Final QA — 24stanki.ru (W6, 28.12.2026)

Сводный прогон после интеграции W6 (статьи A16–A18) и полной чистки контента.
Проверено по всем 69 HTML в корне (кроме 2 verification-файлов), `sitemap.xml`, `robots.txt`, `breadcrumb.js`.

## Счётчики

| Метрика | Значение |
|---|---|
| HTML всего / контентных (в sitemap) | 69 / 64 (index, uslugi, price, portfolio, blog.html, 15 `remont-*`, 3 сервис-лендинга, 4 SEO-статьи, 37 статей блога) |
| Служебные (не в зачёте) | 404.html, preview.html, blog-remont-listogiba.html (редирект), 2 verification |
| Новых лендингов / новых статей | 10 / 18 (A1–A18, W1–W6) |
| Статей в блоге | 37 (карточек 37, `blogPost` 37, «37 статей» — 10 мест: title/desc/OG/Twitter/FAQ/LD/видимый) |
| sitemap.xml | 64 URL, `lastmod` 2026-12-28 у всех, missing 0, priority 0.8 (кроме `/` = 1.0) |
| JSON-LD | 192 блока, ошибок парсинга 0; FAQ LD == visible, mismatch 0 |
| title / description | title 43–61 (≤62), description 140–165, дублей 0 |
| H1 | ровно 1 на каждой из 64 страниц, длина ≤62; H3 карточек == H1 статей |
| Битые относительные ссылки | 0 |
| Banned | 0: 500+, 98%, с 2011, сертифицирован, по России, 8:00, 2–4/1–2/4–6 час, «бесплатн» |
| «гарант» | 5 вхождений, все — отрицательные фразы A12 (`blog-kak-vybrat-podryadchika.html`) |
| Эмодзи | 0 (★ в index — 15, допустимо) |
| Orphan-страницы | 0 (вне 404/preview) |
| Входящие | каждая статья ≥1 (мин 3), каждый лендинг ≥3 (факт 63 с учётом меню/футера); A16 — 3, A17 — 3, A18 — 4 (без blog.html) |
| robots.txt | `Allow: /`, `Disallow: /seo-tools/`, `/output/`, `/preview.html`, `/docs/`, `/data/`, `Sitemap`; `/images/` удалён |
| Редирект `blog-remont-listogiba.html` | meta refresh + canonical + noindex — на месте |
| `node --check breadcrumb.js` | OK; `pageNames` покрывает все 64 контентных слага (+ редирект) |
| Playwright (file://, chromium) | 18 страниц × 1440×900 и 390×844 = 36 прогонов: overflow 0 px, h1=1, pageerror 0 |

## Новые страницы по неделям

| Неделя | Лендинги | Статьи |
|---|---|---|
| W1 | remont-stankov-chpu.html, remont-gidravliki-stankov.html | A1 blog-oshibka-e19-ermaksan.html; A2 blog-listogib-ne-gnet-90.html; A3 blog-listogib-ne-opuskaet-traversu.html |
| W2 | remont-pressov.html, diagnostika-stankov.html | A4 blog-kak-proverit-davlenie-v-gidrosisteme.html; A5 blog-nozhi-dlya-gilotiny.html; A6 blog-zapchasti-dlya-gilotin.html |
| W3 | tekhnicheskoe-obsluzhivanie-stankov.html, naladka-i-pnr-stankov.html | A7 blog-priznaki-iznosa-gidravliki.html; A8 blog-sled-ot-giba-na-listogibe.html; A9 blog-oshibki-listogiba-kody.html |
| W4 | remont-tokarnyh-stankov.html, remont-frezernyh-stankov.html | A10 blog-e2590-ne-opuskaet-traversu.html; A11 blog-pnevmatika-i-elektrika-stanka.html; A12 blog-kak-vybrat-podryadchika.html |
| W5 | remont-stoek-delem.html, remont-listogibov-ermaksan.html | A13 blog-tokarnye-frezernye-chpu-polomki.html; A14 blog-kapitalnyi-remont-gilotiny.html; A15 blog-gidravlicheskaya-ili-mehanicheskaya-gilotina.html |
| W6 | — | A16 blog-ruchnoy-gibochnyy-stanok-neispravnosti.html (09.02.2027); A17 blog-pilous-bekamak-polomki.html (11.02.2027); A18 blog-listogiby-trumpf-amada-lvd-durma.html (13.02.2027) |

## Что осталось на владельца

- **Метрика (104014471):** завести цели JS-событий (`tel_click`, `wa_click`, `tg_click`), привязать счётчик к Яндекс.Вебмастеру; по желанию — коллтрекинг/UTM.
- **Яндекс Бизнес / 2ГИС:** карточки компании, ссылки на карты, работа с отзывами (сейчас отзывы только на главной, подпись «ИП Васильчев» — D-15).
- **MAX:** ссылка на профиль (`https://max.ru/` — диплинка по номеру +7 993 908-98-37 отсутствует).
- **2-я линия бренд-лендингов:** LVD, Trumpoff, Amada, Durma, Stalex.
- **Сезонность / Wordstat (D-04):** выгрузить «Историю запросов» за 2 года по 10 запросам → `data/season_*.csv`.
- **Открытые решения:** D-08 (выезд/минимальный заказ/зачёт диагностики), D-10 (НДС, оферта/политика ПД).
- `docs/` и `data/` закрыты в `robots.txt`, но GitHub Pages публикует их из main — при желании вынести в отдельную ветку/исключить из публикации.

## Как проверить live (после деплоя)

1. `curl -s https://24stanki.ru/sitemap.xml | grep -c "<loc>"` → `64`; в выдаче есть 3 новых URL с `lastmod` 2026-12-28.
2. `curl -s https://24stanki.ru/robots.txt` → нет `/images/`; есть `Allow: /`, `Disallow: /seo-tools/`, `/output/`, `/preview.html`, `/docs/`, `/data/`, `Sitemap`.
3. Открыть `https://24stanki.ru/blog.html` → 37 карточек, «37 статей», 3 новые карточки (13.02 / 11.02 / 09.02.2027).
4. Открыть новые статьи: `blog-ruchnoy-gibochnyy-stanok-neispravnosti.html`, `blog-pilous-bekamak-polomki.html`, `blog-listogiby-trumpf-amada-lvd-durma.html` — хлебные крошки, FAQ, ссылки «Читайте также / Полезные статьи».
5. Rich Results Test / validator.schema.org: `blog.html` (Blog + blogPost = 37) и 3 новые статьи (BlogPosting + FAQPage + BreadcrumbList).
6. Яндекс.Вебмастер → «Индексирование → Переобход страниц» для 3 новых URL и `blog.html`; проверить «Страницы в поиске» через 1–2 недели; Яндекс.Картинки/Быстрые ответы — после снятия `Disallow: /images/`.
7. Проверка на дубли/битые ссылки: `site:24stanki.ru` + краулер (Screaming Frog) — 0 × 404, все 64 URL из sitemap отвечают 200.
