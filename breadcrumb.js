// Хлебные крошки (Breadcrumbs) для 24stanki.ru
// Автоматически генерирует навигационную цепочку на основе текущей страницы

document.addEventListener('DOMContentLoaded', function() {
    const breadcrumbsContainer = document.querySelector('.breadcrumbs');
    if (!breadcrumbsContainer) return;

    const currentUrl = window.location.pathname;
    const currentPage = currentUrl.split('/').pop() || 'index.html';
    
    // Отображаемые названия для страниц
    const pageNames = {
        'index.html': 'Главная',
        'uslugi.html': 'Услуги',
        'price.html': 'Цены',
        'portfolio.html': 'Портфолио',
        'blog.html': 'Блог',
        'remont-listogibov.html': 'Ремонт листогибов',
        'remont-gilotin.html': 'Ремонт гильотин',
        'remont-lentochnyh-pil.html': 'Ремонт ленточных пил',
        'remont-profilgebiv.html': 'Ремонт профилегибов',
        'remont-valtsev.html': 'Ремонт вальцевых станков',
        'remont-trubogibov.html': 'Ремонт трубогибов',
        'remont-stankov-chpu.html': 'Ремонт станков ЧПУ',
        'remont-gidravliki-stankov.html': 'Ремонт гидравлики станков',
        'sravnenie-listogibov-i-gilotin.html': 'Листогибы vs Гильотины',
        'sravnenie-trubogibov-i-profilgebiv.html': 'Трубогибы vs Профилегибы',
        'kakoj-stanok-vybrat-dlya-proizvodstva.html': 'Выбор станка',
        'top-10-luchshih-markov-stankov-2025.html': 'Топ-10 марок 2025',
        'blog-obsluzhivanie-listogibov.html': 'Обслуживание листогибов',
        'blog-remont-listogibov-chpu.html': 'Ремонт листогибов ЧПУ',
        'blog-remont-trubogibov.html': 'Ремонт трубогибов',
        'blog-remont-lentochnyh-pil.html': 'Ремонт ленточных пил',
        'blog-remont-gilotin.html': 'Ремонт гильотин',
        'blog-zapchasti-listogibov.html': 'Запчасти для листогибов',
        'blog-kapitalnyi-remont-pressa.html': 'Капитальный ремонт пресса',
        'blog-remont-profilgebiv.html': 'Ремонт профилегибов',
        'blog-remont-valtsev.html': 'Ремонт вальцевых станков',
        'blog-remont-cpu-stoiki.html': 'Ремонт ЧПУ стойки',
        'blog-remont-listogiba.html': 'Признаки поломки листогиба',
        'remont-armaturogiba.html': 'Ремонт арматурогибов',
        'remont-ruchnogo-trubogiba.html': 'Ремонт ручных трубогибов',
        'blog-avariynyy-remont-oborudovaniya.html': 'Аварийный ремонт оборудования',
        'blog-kak-opredelit-chto-listogibu-nuzhen-remont.html': 'Признаки неисправности листогиба',
        'blog-kapitalnyi-remont-stankov.html': 'Капитальный ремонт станков',
        'blog-obsluzhivanie-lentochnoy-pily-chek-list.html': 'Обслуживание ленточной пилы',
        'blog-remont-chpu-stoyki-delem-instrukciya.html': 'Ошибки стойки Delem',
        'blog-remont-gidravliki-stankov.html': 'Ремонт гидравлики станков',
        'blog-remont-gilotiny-cena-realnie-primeri.html': 'Сколько стоит ремонт гильотины',
        'blog-tekhnicheskoe-obsluzhivanie-chpu.html': 'ТО ЧПУ станков',
        'blog-zapchasti-dlya-listogibov-original-ili-analogi.html': 'Оригинал или аналог запчастей',
        'blog-oshibka-e19-ermaksan.html': 'Ошибка E19 Ermaksan',
        'blog-listogib-ne-gnet-90.html': 'Листогиб не гнёт 90°',
        'blog-listogib-ne-opuskaet-traversu.html': 'Траверса листогиба',
        'remont-pressov.html': 'Ремонт прессов и гидропрессов',
        'diagnostika-stankov.html': 'Диагностика станков',
        'blog-kak-proverit-davlenie-v-gidrosisteme.html': 'Как проверить давление в гидросистеме',
        'blog-nozhi-dlya-gilotiny.html': 'Ножи для гильотины',
        'blog-zapchasti-dlya-gilotin.html': 'Запчасти для гильотин',
        'tekhnicheskoe-obsluzhivanie-stankov.html': 'Техническое обслуживание станков',
        'naladka-i-pnr-stankov.html': 'Наладка и ПНР станков',
        'blog-priznaki-iznosa-gidravliki.html': 'Признаки износа гидравлики',
        'blog-sled-ot-giba-na-listogibe.html': 'След от гиба на листогибе',
        'blog-oshibki-listogiba-kody.html': 'Ошибки листогиба: коды',
        'remont-tokarnyh-stankov.html': 'Ремонт токарных станков',
        'remont-frezernyh-stankov.html': 'Ремонт фрезерных станков',
        'blog-e2590-ne-opuskaet-traversu.html': 'Листогиб E2590: не опускается траверса',
        'blog-pnevmatika-i-elektrika-stanka.html': 'Пневматика и электрика станка',
        'blog-kak-vybrat-podryadchika.html': 'Как выбрать подрядчика',
        'remont-stoek-delem.html': 'Ремонт стоек Delem',
        'remont-listogibov-ermaksan.html': 'Ремонт листогибов Ermaksan',
        'blog-tokarnye-frezernye-chpu-polomki.html': 'Токарные и фрезерные станки с ЧПУ',
        'blog-kapitalnyi-remont-gilotiny.html': 'Капитальный ремонт гильотины',
        'blog-gidravlicheskaya-ili-mehanicheskaya-gilotina.html': 'Гидравлическая или механическая гильотина',
        'blog-ruchnoy-gibochnyy-stanok-neispravnosti.html': 'Ручной гибочный станок: неисправности',
        'blog-pilous-bekamak-polomki.html': 'Ленточнопильные Pilous и Bekamak',
        'blog-listogiby-trumpf-amada-lvd-durma.html': 'Листогибы Trumpf, Amada, LVD, Durma',
    };

    // Определяем родительские страницы
    function getParentPage(page) {
        if (page.startsWith('remont-') && !page.includes('blog')) {
            return { name: 'Услуги', url: 'uslugi.html' };
        } else if (page.startsWith('blog-')) {
            return { name: 'Блог', url: 'blog.html' };
        } else if (page.startsWith('sravnenie-') || page.startsWith('kakoj-') || page.startsWith('top-10-')) {
            return { name: 'Блог', url: 'blog.html' };
        }
        return null;
    }

    // Создаём HTML хлебных крошек
    let breadcrumbHTML = '<ol itemscope itemtype="https://schema.org/BreadcrumbList">';
    let position = 1;
    
    // Главная всегда первая
    breadcrumbHTML += `
        <li itemprop="itemListElement" itemscope itemtype="https://schema.org/ListItem">
            <a itemprop="item" href="index.html"><span itemprop="name">Главная</span></a>
            <meta itemprop="position" content="${position}" />
        </li>
    `;
    
    const pageName = pageNames[currentPage] || currentPage;
    const parentPage = getParentPage(currentPage);

    // Добавляем родительскую страницу
    if (parentPage && currentPage !== 'uslugi.html' && currentPage !== 'blog.html') {
        position++;
        breadcrumbHTML += `
            <li itemprop="itemListElement" itemscope itemtype="https://schema.org/ListItem">
                <a itemprop="item" href="${parentPage.url}"><span itemprop="name">${parentPage.name}</span></a>
                <meta itemprop="position" content="${position}" />
            </li>
        `;
    }

    // Текущая страница
    if (currentPage !== 'index.html') {
        position++;
        breadcrumbHTML += `
            <li itemprop="itemListElement" itemscope itemtype="https://schema.org/ListItem">
                <span itemprop="name" aria-current="page">${pageName}</span>
                <meta itemprop="position" content="${position}" />
            </li>
        `;
    }

    breadcrumbHTML += '</ol>';
    breadcrumbsContainer.innerHTML = breadcrumbHTML;
});
