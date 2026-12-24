# Технический / SEO-аудит: факты от @explore (24.12.2026)

Источник: read-only прогон по 41 HTML, `robots.txt`, `sitemap.xml`, `data/*.csv` (Яндекс.Вебмастер), `seo-tools/reports/*`.
Дополнено прогоном dev-lead: вес страниц, H2/H3, img-атрибуты, скрипты, инлайн-стили, трекаемые файлы в корне.

## Инвентаризация
- 41 HTML: 1 главная (`index`), 1 хаб услуг (`uslugi`), 8 `remont-*`, 1 `price`, 1 `portfolio`, 1 хаб блога, 20 `blog-*`, 4 статьи (`kakoj-stanok-vybrat`, `sravnenie-listogibov-i-gilotin`, `sravnenie-trubogibov-i-profilgebiv`, `top-10-luchshih-markov-stankov-2025`), `404`, `preview`, 2 верификации (`google*`, `yandex*`).
- 39/39 контентных: ровно 1 H1; canonical + og — 37/37; JSON-LD — 37/37 (LocalBusiness/Service/FAQPage/Breadcrumb/BlogPosting). Дублей title/desc/H1 нет. `noindex` только `404`. В sitemap 37 URL, `lastmod 2026-12-24`.

## Блокеры
- **Удалённые гео-страницы = 2863/4933 показов (58%) и 40/87 кликов (46%)** за 23.07–23.08.2026. Топ: `/remont-gilotin-murino.html` 1046/0, `/remont-gilotin-petergof.html` 804/0, `/remont-gilotin-shlisselburg.html` 374/0, `/remont-listogibov-sankt-peterburg.html` 192/2, `-lomonosov` 124/0, `-sertolovo` 85/0. Внутренних ссылок на них нет; редиректов нет — GitHub Pages (`CNAME`, `.htaccess`/`_redirects`/`vercel.json`/`netlify.toml` отсутствуют) серверных 301 не даёт.
- **Публичный корень = весь репозиторий**: `data/*.csv` (выгрузки Вебмастера), `seo-tools/` (32 файла), `output/`, `templates/`, `node_modules/`, `*.py`, `*.mjs`, `TODO.md`, `SEO-PLAN-24STANKI.md`, `REPORT-SEO-IMPROVEMENT.md`. `robots.txt` закрывает только `/seo-tools/`, `/images/`, `/output/`, `/preview.html`.
- **`robots.txt` `Disallow: /images/`** — 28 изображений закрыты от индексации Картинками.
- Удалённая `/about.html` (7 показов / 1 клик) — файла нет.
- Тяжёлые медиа в git: `stanki_compressed.mp4` (~?), `stanki.mp4` (146 МБ — в .gitignore, но на диске), `stanki_optimized.webm/mp4`, неиспользуемые `script-optimized.js`, `blog-script.js`; на диске 41 HTML = 2064 КБ (50–84 КБ на услугу/статью).

## Важно
- **Google Fonts только на 3 из 37 страниц** (`index.html:67-69`, `price.html:25-27`, `portfolio.html:25-27`) → остальные 34 на fallback.
- Каннибализация «услуга ↔ блог»: `remont-gilotin` ↔ `blog-remont-gilotin`, `remont-trubogibov` ↔ `blog-remont-trubogibov`, `remont-profilgebiv` ↔ `blog-remont-profilgebiv`, `remont-valtsev` ↔ `blog-remont-valtsev`, `remont-lentochnyh-pil` ↔ `blog-remont-lentochnyh-pil`; пары статей: `blog-zapchasti-listogibov` ↔ `blog-zapchasti-dlya-listogibov-original-ili-analogi`, `blog-remont-listogiba` ↔ `blog-kak-opredelit-chto-listogibu-nuzhen-remont`, `blog-remont-cpu-stoiki` ↔ `blog-remont-chpu-stoyki-delem-instrukciya`; `top-10-…-2025` (slug 2025, title 2027) ↔ `kakoj-stanok-vybrat`.
- Битый H1 `blog-remont-listogiba.html:125`: «5 признаков того, что вашему листогибу срочный ремонт» (пропущено «нужен»).
- Неконсистентный футер: main/service — `footer-grid`; блоги — другой шаблон (`h3 style="color:#f60909"`, инлайн-стили до 1.1–4.8 КБ на страницу: `related-services`, CTA).
- Дубль URL главной: `/` (295 показов, 9 кликов) и `/index.html` (18/0); ссылки вида `index.html#portfolio` встречаются.
- Год: все title/H1 зашиты на 2027; slug `top-10-...-2025` с title 2027.
- `blog-tekhnicheskoe-obsluzhivanie-chpu.html`: старый отчёт — `unclosed <div> x3; stray </section>` (перепроверить скриптом).
- Inline-стили: `price.html:256` H1; `top-10` 3919 Б; `related-services` дублируется на ≥6 блогах.

## Измерено (скрипт dev-lead)
- 41 страница, HTML всего 2064 КБ; max 84 КБ (`remont-gilotin.html`), 80–81 КБ — 4 `remont-*`.
- H2/H3: `blog-remont-listogiba.html` всего 3 H2/2 H3 (17 КБ — недоделанная статья?), `uslugi` 7/16, `index` 9/24, услуги 16–17 H2 / 32–50 H3.
- Внутренних `.html`-ссылок 41–50 на услугах, 43–49 на блогах.
- Изображения: на `portfolio.html` 23 img, у всех 23 нет width/height (CLS); на 4 страницах по 3–5 img без width/height; `loading` не проставлен у части.
- Скрипты без `defer`/`async`: по 2–3 на страницу.
- Google Fonts подключены только на `index`, `price`, `portfolio`.

## Данные Вебмастера (23.07–23.08.2026)
- Итого: 4933 показа, 87 кликов, CTR 1.76%, ср. позиция 7.12. Позиции: 1 — 61/18 (29.51%); 2–3 — 650/30 (4.62%); 4–10 — 3796/36 (0.95%); 11–50 — 426/3 (0.70%).
- Топ запросов: «гильотина polar ремонт спб» 544/0; «ремонт гильотины в спб» 449/0; «ремонт гильотины спб» 425/0; «ремонт советских гильотин в спб» 324/0; «ремонт то гильотинных ножниц в спб» 223/0; «отремонтировать ножницы листовые гильотину в спб» 205/0; «ремонт гильотины по металлу srfatlant» 195/0; «ремонт гильотины» 172/1; «ремонт листогибочного станка» 144/0; «ermaksan ремонт» 52/1; «sahinler ремонт» 41/0; «ремонт вальцовочный станок» 62/0; «ремонт трубогиба цена» 14/0 (поз. 2.64).
- Топ страниц: `/remont-gilotin-murino` 1046/0 (удалена); `/blog-remont-gilotiny-cena-realnie-primeri` 1032/6 (0.58%, поз. 7.47); `/remont-gilotin-petergof` 804/0; `/remont-gilotin-shlisselburg` 374/0; `/` 295/9 (3.05%, поз. 12.93); `/remont-gilotin.html` 195/6 (3.08%); `/blog-kak-opredelit-chto-listogibu-nuzhen-remont` 186/9 (4.84%); `/remont-listogibov-sankt-peterburg` 192/2; `/blog-remont-chpu-stoyki-delem-instrukciya` 85/7 (8.24%); `/remont-valtsev` 67/2; `/remont-lentochnyh-pil` 37/3 (8.11%); `/remont-trubogibov` 30/1.
- Лучший CTR у точных информационных интентов (Delem 8.24%, лентопилы 8.11%, «как определить…» 4.84%).
- Не покрыты бренды/формулировки: «листогибочного станка» (144), «вальцовочный станок» (62), «гильотины для рубки металла» (33+29), «диагностика выезд и восстановление станка» (30), «ремонт станков» (25, поз. 37), `ermaksan` (52), `sahinler` (41), `durma`, `delem`, «ремонт ручных профилегибов/ручного листогиба».
- Удалённые гео-URL в индексе Яндекса остаются (Murino/Petergof/…); показы есть, ссылок в HTML нет, 301 нет → уйдёт в 404.
- Старые отчёты `seo-tools/output/reports/*` (broken_links 328 строк, duplicate_titles/descs, meta_analysis) устарели: много ложных срабатываний на якоря; реальный внешний флаг — `https://нормконтроль.рф` HTTP 405.

## Ограничения
- Постраничный вес/H2/img-атрибуты сняты dev-lead скриптом (не входит в Handoff @explore); длины title/desc у @explore — ручной подсчёт ±3.
- Логи/полные выгрузки: `data/*.csv` — 3 файла, 622 строки запросов, 124 пути.
