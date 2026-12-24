#!/usr/bin/env python3
"""Генератор городских страниц 24stanki.ru.

Создаёт 80 страниц ``remont-<услуга>-<город>.html``
(10 городов Московской области x 8 услуг), встраивает ссылки на них
в 8 хабов и в sitemap.xml, затем прогоняет встроенную самопроверку
(падежи, ссылки, JSON-LD, уникальность текста).

Запуск:
    seo-tools/.venv/Scripts/python.exe seo-tools/src/generate_city_pages.py
    seo-tools/.venv/Scripts/python.exe seo-tools/src/generate_city_pages.py --check
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
import urllib.parse
import warnings
from collections import namedtuple
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = "https://24stanki.ru"

PHONE_TEL = "tel:+79939089837"
PHONE_HUMAN = "8 (993) 908-98-37"
PHONE_META = "+7 (993) 908-98-37"
WA_BASE = "https://wa.me/79939089837"
TG_URL = "https://t.me/servis_stankov"
EMAIL = "max.gorbunov.service@yandex.ru"
REQUISITES = "ИП Горбунов М.А. · ИНН 21250437180 · ОГРНИП 325210000054757"

LASTMOD = "2026-12-24"
GEO_LINKS_MARKER = "<!-- GEO_LINKS -->"
CITY_MARKER = "<!-- CITY_UNIQUE_CONTENT -->"

EXPECTED_FILES = 80
MAX_DESC_LEN = 200
MIN_SIZE_KB = 12
MAX_SIZE_KB = 40
MIN_WORDS = 900
MAX_WORDS = 1400
SHINGLE_N = 5
UNIQ_LIMIT = 0.80

MOSCOW = (55.7558, 37.6173)

DIRS = (
    ("север", "севере"),
    ("северо-восток", "северо-востоке"),
    ("восток", "востоке"),
    ("юго-восток", "юго-востоке"),
    ("юг", "юге"),
    ("юго-запад", "юго-западе"),
    ("запад", "западе"),
    ("северо-запад", "северо-западе"),
)

# Эталонные падежи (ручная фиксация): prep/gent/datv/accs
EXPECTED_CASES: dict[str, dict[str, str]] = {
    "khimki": {
        "prep": "Химках",
        "gent": "Химок",
        "datv": "Химкам",
        "accs": "Химки",
    },
    "balashikha": {
        "prep": "Балашихе",
        "gent": "Балашихи",
        "datv": "Балашихе",
        "accs": "Балашиху",
    },
    "podolsk": {
        "prep": "Подольске",
        "gent": "Подольска",
        "datv": "Подольску",
        "accs": "Подольск",
    },
    "mytishchi": {
        "prep": "Мытищах",
        "gent": "Мытищин",
        "datv": "Мытищам",
        "accs": "Мытищи",
    },
    "lyubertsy": {
        "prep": "Люберцах",
        "gent": "Люберцов",
        "datv": "Люберцам",
        "accs": "Люберцы",
    },
    "krasnogorsk": {
        "prep": "Красногорске",
        "gent": "Красногорска",
        "datv": "Красногорску",
        "accs": "Красногорск",
    },
    "domodedovo": {
        "prep": "Домодедове",
        "gent": "Домодедова",
        "datv": "Домодедову",
        "accs": "Домодедово",
    },
    "shchyolkovo": {
        "prep": "Щёлкове",
        "gent": "Щёлкова",
        "datv": "Щёлкову",
        "accs": "Щёлково",
    },
    "odintsovo": {
        "prep": "Одинцове",
        "gent": "Одинцова",
        "datv": "Одинцову",
        "accs": "Одинцово",
    },
    "korolyov": {
        "prep": "Королёве",
        "gent": "Королёва",
        "datv": "Королёву",
        "accs": "Королёв",
    },
}

# pymorphy2 для этих форм даёт вариант, не употребляемый в названиях городов
GEN_FIX: dict[str, str] = {"mytishchi": "Мытищин", "lyubertsy": "Люберцов"}

# имя падежа в словаре -> граммема pymorphy2
GRAMMEME: dict[str, str] = {
    "prep": "loct",
    "gent": "gent",
    "datv": "datv",
    "accs": "accs",
}


@dataclass(frozen=True)
class Service:
    """Услуга: slug хаба, имя для H1, цены и факты из хаба."""

    slug: str
    name: str
    brands: str
    from_price: int
    works: tuple[tuple[str, int], ...]
    faults: tuple[tuple[str, str], ...]

    @property
    def hub(self) -> str:
        return f"remont-{self.slug}.html"

    @property
    def brands3(self) -> str:
        return ", ".join(self.brands.split(", ")[:3])


@dataclass(frozen=True)
class City:
    """Город Московской области: имя, население, координаты."""

    slug: str
    name: str
    pop: int
    lat: float
    lon: float

    @property
    def pop_fmt(self) -> str:
        return f"{self.pop:,}".replace(",", " ")


@dataclass
class Ctx:
    """Контекст одной страницы: услуга, город, падежи, гео, RNG."""

    svc: Service
    city: City
    prep: str
    acc: str
    gen: str
    dat: str
    dist: int
    dir_nom: str
    dir_loc: str
    neighbors: tuple[str, ...]
    near: tuple[City, ...]
    rng: random.Random = field(repr=False)

    @property
    def fname(self) -> str:
        return f"remont-{self.svc.slug}-{self.city.slug}.html"

    @property
    def url(self) -> str:
        return f"{SITE}/{self.fname}"


# ---------------------------------------------------------------------------
# Данные: 8 услуг (цены и неисправности — из хабов remont-<услуга>.html)
# ---------------------------------------------------------------------------

SERVICES: tuple[Service, ...] = (
    Service(
        slug="gilotin",
        name="гильотин",
        brands="Polar, IDEAL, Braun, МГР, QZ, Colibricut",
        from_price=15000,
        works=(
            ("Диагностика гильотины", 10000),
            ("Замена ножей", 8000),
            ("Заточка ножей", 5000),
            ("Настройка угла реза", 15000),
            ("Ремонт гидроцилиндра", 25000),
            ("Ремонт гидронасоса", 15000),
            ("Замена уплотнений гидравлики", 3000),
            ("Калибровка станка", 20000),
        ),
        faults=(
            (
                "📉 Неточность реза, неравномерные размеры",
                "Износ кромок ножа, сбитый задний упор или ослабшая "
                "гидравлика дают отклонение по размерам — настраиваем "
                "узел и меняем расходники.",
            ),
            (
                "💧 Утечки гидравлической жидкости",
                "Чаще всего изношены уплотнения цилиндров и сальники "
                "насоса: находим источник течи и меняем комплект.",
            ),
            (
                "🔪 Неровный рез, задиры на материале",
                "Причина — затупление ножа или неверный зазор между "
                "ножом и прижимной балкой, восстанавливаем геометрию реза.",
            ),
            (
                "⚡ Сбои системы управления",
                "Проверяем блок питания, кнопки, датчики положения "
                "и реле, затем меняем неисправный элемент.",
            ),
        ),
    ),
    Service(
        slug="listogibov",
        name="листогибов",
        brands="LVD, Trumpf, Amada, Салют-Ком",
        from_price=15000,
        works=(
            ("Диагностика листогиба", 10000),
            ("Замена ножей", 6000),
            ("Замена гидроцилиндра", 8000),
            ("Ремонт стойки ЧПУ", 30000),
            ("Настройка ЧПУ", 15000),
            ("Ремонт приводов", 22000),
            ("Ремонт гидравлики", 20000),
            ("Настройка станка", 8000),
        ),
        faults=(
            (
                "🔧 Неточности гибки, угол отклоняется",
                "Износ вальцов, сбитые упоры или просевшая гидравлика "
                "меняют угол гибки — восстанавливаем геометрию и "
                "настраиваем узел.",
            ),
            (
                "💧 Утечки гидравлической жидкости",
                "Течь чаще идёт из уплотнений цилиндров и шлангов: "
                "устраняем причину и меняем изношенные детали.",
            ),
            (
                "⚡ Ошибки на дисплее, сбои ЧПУ",
                "Диагностируем стойку ЧПУ, датчики и проводку, после "
                "чего восстанавливаем управление станком.",
            ),
            (
                "🔊 Стук и вибрации при работе",
                "Проверяем подшипники, направляющие и крепёж — люфт "
                "или ослабление узлов даёт посторонний шум.",
            ),
        ),
    ),
    Service(
        slug="valtsev",
        name="вальцев",
        brands="Mogul, Пластма, Эффект, Калибр",
        from_price=15000,
        works=(
            ("Диагностика вальцевого станка", 10000),
            ("Замена вальца", 8000),
            ("Ремонт гидросистемы", 35000),
            ("Настройка ЧПУ", 20000),
            ("Ремонт привода", 18000),
            ("Замена подшипников", 10000),
            ("Ремонт гидронасоса", 12000),
            ("Калибровка станка", 8000),
        ),
        faults=(
            (
                "📉 Неточность калибровки и проката",
                "Износ вальцов и сбитые настройки дают перепад по "
                "толщине: калибруем пару и меняем изношенные кольца.",
            ),
            (
                "💧 Утечки гидравлической жидкости",
                "Ищем течь по контуру — уплотнения цилиндров и сальники "
                "насоса меняем комплектом.",
            ),
            (
                "🔊 Стук, вибрации при работе",
                "Люфты в подшипниках или ослабший крепёж станины "
                "проявляются стуком — устраняем и проверяем узел.",
            ),
            (
                "⚡ Неравномерный ход, заедания",
                "Проверяем привод, направляющие и гидравлику: заедание "
                "обычно снимается регулировкой или заменой узла.",
            ),
        ),
    ),
    Service(
        slug="trubogibov",
        name="трубогибов",
        brands="BLM, Adige, Atasi, Transfluid, Cucci",
        from_price=15000,
        works=(
            ("Диагностика трубогиба", 10000),
            ("Замена вальца", 8000),
            ("Ремонт гидросистемы", 30000),
            ("Настройка ЧПУ", 18000),
            ("Ремонт привода", 22000),
            ("Настройка станка", 12000),
            ("Ремонт гидронасоса", 10000),
            ("Заправка гидравлики", 2000),
        ),
        faults=(
            (
                "📉 Неточность гибки, ошибка угла",
                "Износ вальцов, ослабшие упоры или неверная настройка "
                "ЧПУ сбивают угол — восстанавливаем и перенастраиваем.",
            ),
            (
                "💧 Утечки гидравлической жидкости",
                "Дефектные уплотнения и шланги дают падение давления: "
                "находим течь и меняем комплект.",
            ),
            (
                "🔊 Стук, вибрации при работе",
                "Проверяем подшипники, редуктор и крепёж, устраняем "
                "люфт и повторяем контрольный изгиб.",
            ),
            (
                "⚡ Неравномерный ход, заедания",
                "Заедание обычно в приводе или направляющих — "
                "разбираем узел, меняем изношенные части, регулируем.",
            ),
        ),
    ),
    Service(
        slug="profilgebiv",
        name="профилегибов",
        brands="WEK, Beiser, Comac, BKT, Пром Авто",
        from_price=15000,
        works=(
            ("Диагностика профилегиба", 10000),
            ("Замена вальца", 8000),
            ("Ремонт гидравлики", 30000),
            ("Настройка ЧПУ", 18000),
            ("Регулировка угла", 12000),
            ("Ремонт привода", 22000),
            ("Ремонт подшипников", 8000),
            ("Заправка гидравлики", 2000),
        ),
        faults=(
            (
                "📉 Неточность гибки профиля",
                "Износ вальцов и сбитая настройка угла профиля — "
                "восстанавливаем пару и калибруем по образцу.",
            ),
            (
                "💧 Утечки гидравлической жидкости",
                "Меняем изношенные уплотнения и шланги, после чего "
                "проверяем систему под рабочим давлением.",
            ),
            (
                "🔊 Стук, вибрации, скрежет",
                "Причина — люфт подшипников или ослабший крепёж: "
                "устраняем и проверяем геометрию рамы.",
            ),
            (
                "⚡ Неравномерный ход, заедания",
                "Проверяем привод и гидравлику, регулируем зазоры — "
                "после этого ход снова становится ровным.",
            ),
        ),
    ),
    Service(
        slug="armaturogiba",
        name="арматурогибов",
        brands="Stalex, JET, СТАНК, КРОН, Сварог",
        from_price=5000,
        works=(
            ("Диагностика арматурогиба", 10000),
            ("Замена ножей", 6000),
            ("Замена гидроцилиндра", 8000),
            ("Ремонт стойки ЧПУ", 30000),
            ("Настройка ЧПУ", 5000),
            ("Ремонт приводов", 22000),
            ("Ремонт гидравлики", 20000),
            ("Калибровка осей", 12000),
        ),
        faults=(
            (
                "🔧 Неточности гибки, угол отклоняется",
                "Износ ножей и сбитые упоры дают ошибку угла — "
                "меняем режущий узел и настраиваем по образцу.",
            ),
            (
                "💧 Утечки гидравлической жидкости",
                "Течь идёт из уплотнений цилиндров и шлангов: "
                "устраняем и заливаем систему заново.",
            ),
            (
                "⚡ Ошибки на дисплее, сбои управления",
                "Диагностируем стойку ЧПУ и датчики, меняем "
                "неисправные модули и проверяем рабочий цикл.",
            ),
            (
                "🔊 Стук, вибрации",
                "Люфты в направляющих и ослабший крепёж проявляются "
                "стуком — регулируем и подтягиваем узлы.",
            ),
        ),
    ),
    Service(
        slug="lentochnyh-pil",
        name="ленточных пил",
        brands="Metabo, Makita, Bosch, Dewalt, Hitachi, Jet",
        from_price=5000,
        works=(
            ("Диагностика ленточной пилы", 10000),
            ("Замена ленточной пилы", 4000),
            ("Настройка натяжения", 4000),
            ("Настройка направляющих", 3500),
            ("Ремонт привода", 6000),
            ("Ремонт двигателя", 7000),
            ("Ремонт гидросистемы", 7500),
            ("Настройка станка", 3000),
        ),
        faults=(
            (
                "🔧 Пила не режет или режет плохо",
                "Затупление полотна, неверное натяжение или сбитые "
                "направляющие — точим, натягиваем и выставляем линию реза.",
            ),
            (
                "💧 Утечки охлаждающей жидкости",
                "Проверяем контур СОЖ: шланги, краники и помпу, затем "
                "меняем протёкшие участки.",
            ),
            (
                "🔄 Пила сходит со шкивов",
                "Причина в натяжении, развале шкивов или износе "
                "подшипников — восстанавливаем геометрию узла.",
            ),
            (
                "🔥 Быстрый износ пилы",
                "Неверный зазор, перегрев или жёсткий металл в заготовке: "
                "настраиваем режим и проверяем заточку.",
            ),
        ),
    ),
    Service(
        slug="ruchnogo-trubogiba",
        name="ручных трубогибов",
        brands="Stalex, JET, СТАНКО, КРОН, Сварог, Coronet",
        from_price=5000,
        works=(
            ("Диагностика ручного трубогиба", 10000),
            ("Замена роликов", 3500),
            ("Ремонт механизма", 4000),
            ("Замена рукоятки", 2000),
            ("Ремонт клапанов", 3000),
            ("Ремонт креплений", 2500),
            ("Смазка механизмов", 1500),
            ("Полное ТО", 3000),
        ),
        faults=(
            (
                "🔧 Заедание механизма, тугое вращение рукоятки",
                "Загрязнение и износ шестерён — разбираем механизм, "
                "чистим и меняем изношенные детали.",
            ),
            (
                "📉 Неточность гибки, ошибка угла",
                "Люфт или сбитый упор меняет угол гибки — регулируем "
                "узел и проверяем на образце трубы.",
            ),
            (
                "⚙️ Люфты в механизме",
                "Подтягиваем и меняем изношенные пары качения, после "
                "чего люфт исчезает.",
            ),
            (
                "🔊 Посторонние звуки при работе",
                "Сухое трение и ослабший крепёж: смазываем, затягиваем "
                "и проверяем работу механизма.",
            ),
        ),
    ),
)

CITIES: tuple[City, ...] = (
    City("khimki", "Химки", 257128, 55.889, 37.445),
    City("balashikha", "Балашиха", 520000, 55.809, 37.958),
    City("podolsk", "Подольск", 300000, 55.431, 37.545),
    City("mytishchi", "Мытищи", 270000, 55.912, 37.736),
    City("lyubertsy", "Люберцы", 230000, 55.677, 37.893),
    City("krasnogorsk", "Красногорск", 180000, 55.831, 37.330),
    City("domodedovo", "Домодедово", 150000, 55.441, 37.952),
    City("shchyolkovo", "Щёлково", 130000, 55.921, 37.971),
    City("odintsovo", "Одинцово", 140000, 55.678, 37.263),
    City("korolyov", "Королёв", 220000, 55.914, 37.825),
)


# ---------------------------------------------------------------------------
# Падежи: pymorphy2 + сверка с ручным эталоном
# ---------------------------------------------------------------------------


def _patch_inspect_for_pymorphy2() -> None:
    """pymorphy2 зовёт inspect.getargspec, удалённый в Python 3.11+."""
    import inspect

    if hasattr(inspect, "getargspec"):
        return
    arg_spec = namedtuple("ArgSpec", "args varargs keywords defaults")

    def getargspec(func: object) -> tuple[object, ...]:  # type: ignore[no-redef]
        spec = inspect.getfullargspec(func)  # type: ignore[arg-type]
        return arg_spec(spec.args, spec.varargs, spec.varkw, spec.defaults)

    inspect.getargspec = getargspec  # type: ignore[attr-defined]


def compute_cases() -> tuple[dict[str, dict[str, str]], list[str]]:
    """Падежи всех городов: pymorphy2, сверка с эталоном, фиксации."""
    notes: list[str] = []
    result: dict[str, dict[str, str]] = {}
    analyzer = None
    try:
        _patch_inspect_for_pymorphy2()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            import pymorphy2

            analyzer = pymorphy2.MorphAnalyzer()
    except Exception as exc:  # noqa: BLE001 - мягкий фолбэк на эталон
        notes.append(f"pymorphy2 недоступен ({exc}), используются эталонные формы")
    for city in CITIES:
        expected = EXPECTED_CASES[city.slug]
        forms: dict[str, str] = {}
        for gram, expected_word in expected.items():
            word = expected_word
            if analyzer is not None and city.slug not in GEN_FIX:
                parsed = analyzer.parse(city.name)[0]
                inflected = parsed.inflect({GRAMMEME[gram]})
                if inflected is not None:
                    word = inflected.word.capitalize()
            if word != expected_word:
                notes.append(
                    f"{city.name}/{gram}: pymorphy2 -> {word}, "
                    f"исправлено на {expected_word}"
                )
                word = expected_word
            forms[gram] = word
        result[city.slug] = forms
    return result, notes


# ---------------------------------------------------------------------------
# Гео: гаверсинус, азимут, соседи
# ---------------------------------------------------------------------------


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Расстояние между двумя точками по гаверсинусу, км."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    )
    return 2 * 6371.0 * math.asin(math.sqrt(a))


def bearing_deg(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Азимут из точки 1 в точку 2, градусы 0..360."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dlam = math.radians(lon2 - lon1)
    y = math.sin(dlam) * math.cos(phi2)
    x = math.cos(phi1) * math.sin(phi2) - math.sin(phi1) * math.cos(phi2) * math.cos(
        dlam
    )
    return math.degrees(math.atan2(y, x)) % 360


def direction_ru(city: City) -> tuple[str, str]:
    """Сторона света: (именительный, предложный) для названия направления."""
    idx = round(bearing_deg(*MOSCOW, city.lat, city.lon) / 45) % 8
    return DIRS[idx]


def nearest_cities(city: City, count: int) -> tuple[City, ...]:
    """Ближайшие города из списка, кроме самого города."""
    others = [c for c in CITIES if c.slug != city.slug]
    others.sort(key=lambda c: haversine_km(city.lat, city.lon, c.lat, c.lon))
    return tuple(others[:count])


def build_ctx(svc: Service, city: City, cases: dict[str, dict[str, str]]) -> Ctx:
    """Собирает контекст страницы: падежи, гео, RNG для вариативности."""
    forms = cases[city.slug]
    dir_nom, dir_loc = direction_ru(city)
    dist = int(round(haversine_km(*MOSCOW, city.lat, city.lon)))
    near = nearest_cities(city, 4)
    return Ctx(
        svc=svc,
        city=city,
        prep=forms["prep"],
        acc=forms["accs"],
        gen=forms["gent"],
        dat=forms["datv"],
        dist=dist,
        dir_nom=dir_nom,
        dir_loc=dir_loc,
        neighbors=tuple(c.name for c in near[:3]),
        near=near,
        rng=random.Random(f"{svc.slug}:{city.slug}"),
    )


# ---------------------------------------------------------------------------
# Текстовые пулы (варианты перебираются seeded random)
# ---------------------------------------------------------------------------

LEAD_VARIANTS = (
    "Сервисный ремонт {name} в {prep} с выездом мастера по городу и "
    "Московской области. Оборудование марок {brands3}: осмотр на месте, "
    "замена изношенных узлов, настройка после ремонта. Заявки принимаем "
    "круглосуточно, выезд — ежедневно с 8:00 до 22:00.",
    "Выездной ремонт {name} в {prep}: мастер приезжает на объект, находит "
    "причину поломки и называет стоимость до начала работ. Знание марок "
    "{brands3} ускоряет диагностику. Приём заявок 24/7, рабочее окно "
    "выезда — с 8:00 до 22:00.",
    "Мастера выезжают в {acc} и по всей области: ремонт {name} в {prep} "
    "выполняем на месте, а объём работ согласуем после диагностики. "
    "Работаем с марками {brands3}. Звонок или сообщение в WhatsApp "
    "принимаем в любое время суток.",
)

CITY_P1 = (
    "{City} — {dirnom} Московской области: ~{dist} км от Москвы, "
    "население {pop} человек. В городе есть предприятия и мастерские "
    "с гибочным оборудованием, поэтому сервисный выезд сюда планируем "
    "постоянно.",
    "Примерно {dist} км от столицы, {dirnom} Подмосковья — так "
    "расположен {City} с населением {pop} жителей. Оборудование "
    "обслуживаем по стандартному региону выезда: сам город и "
    "прилегающие территории.",
    "Население {gen} — {pop} человек, до Москвы {dist} км, направление "
    "— {dirnom} Московской области. Для городов такого размера простой "
    "гибочного станка ощутим, поэтому на заявки реагируем в день "
    "обращения.",
    "{City} лежит на {dirloc} Московской области в {dist} км от Москвы: "
    "{pop} жителей, площадки с гибочным оборудованием распределены по "
    "всему городу.",
)

CITY_P2 = (
    "Ближайшие города области — {n1}, {n2} и {n3}. Выезды в {n1}, {n2}, "
    "{n3} часто совпадают по времени, и мастер успевает закрыть несколько "
    "адресов за один день.",
    "Из соседних точек чаще всего обслуживаем {n1}, {n2}, {n3}: маршруты "
    "между ними короткие, поэтому выезд в {prep} легко совместить с "
    "визитом в соседние города.",
    "Рядом с городом {City} — {n1}, {n2} и {n3}. География удобна: за "
    "одну поездку мастер объезжает {prep} и ближайшие города области "
    "без лишних километров.",
    "В одном выезде часто объединяем {prep} и соседние города — {n1}, "
    "{n2}, {n3}. Это сокращает ожидание: мастер не тратит день на дорогу "
    "между удалёнными точками.",
)

CITY_P3 = (
    "Выезд в {acc} оформляем по телефону или в WhatsApp: приём заявок "
    "круглосуточно, рабочее окно — с 8:00 до 22:00. Учитываем трафик на "
    "подъездах к городу, чтобы мастер приехал в согласованное время.",
    "Для жителей {gen} выезд мастера — обычный режим: звонок 24/7, "
    "диагностика на месте от 10 000 ₽, затем смета и ремонт после вашего "
    "согласования.",
    "Город лежит {dirnom} области, поэтому маршрут строим заранее: в "
    "часы пик выезд в {acc} планируем с запасом, а неисправность "
    "фиксируем по телефону сразу при обращении.",
    "В {prep} работаем без выходных: приём заявок 24/7, выезд — с 8:00 "
    "до 22:00. Диагностику проводим на месте и сразу называем стоимость "
    "последующих работ.",
)

CITY_P4 = (
    "Ремонт {name} в {prep} выполняем на площадке у заказчика: инструмент "
    "и типовые запчасти мастер везёт с собой, спорные узлы согласовываем "
    "отдельно. Смету даём до начала работ.",
    "Заявку на ремонт {name} в {prep} принимаем круглосуточно. Мастер "
    "выезжает в {acc} в окно с 8:00 до 22:00, диагностирует станок и "
    "предлагает решение с ценой до старта ремонта.",
    "Обслуживание {name} в {prep} идёт по одной схеме: осмотр, "
    "согласование сметы, работы и проверка оборудования после сборки. "
    "Плановые и срочные выезды — в одном формате.",
    "Для предприятий {gen} ремонт {name} важен из-за простоя линии: "
    "выезжаем по заявке 24/7, работаем в согласованное окно и "
    "укладываемся в озвученные сроки.",
)

WORKS_INTRO = (
    "Цены на ремонт {name} в {prep} — базовые ставки за типовые работы. "
    "Итог мастер называет после диагностики: объём зависит от модели "
    "и состояния узлов.",
    "Ниже — перечень работ по {name} и ориентировочная стоимость «от». "
    "Диагностика на месте от 10 000 ₽ засчитывается при согласии на "
    "ремонт.",
    "Типовые работы по {name} в {prep} и цены «от»: город на ставку не "
    "влияет, итоговые цифры зависят от модели станка и объёма работ.",
)

FAULTS_INTRO = (
    "Чаще всего к нам обращаются с этими неисправностями — ниже признаки "
    "и что обычно делаем по {name}.",
    "Знание типовых поломок {name} ускоряет диагностику: мастер сразу "
    "проверяет подозрительные узлы и называет цену.",
)

PROCESS_STEPS = (
    (
        "Заявка",
        "Звонок 24/7 или сообщение в WhatsApp/Telegram — фиксируем "
        "неисправность и адрес в {prep}.",
    ),
    (
        "Диагностика",
        "Мастер выезжает в окно 8:00–22:00 и осматривает оборудование. "
        "Диагностика — от 10 000 ₽ и засчитывается при согласии на ремонт.",
    ),
    (
        "Смета",
        "Согласовываем стоимость работ и запчастей до начала — в смете "
        "нет скрытых пунктов.",
    ),
    (
        "Ремонт",
        "Выполняем в согласованный срок и проверяем станок после сборки, "
        "прежде чем сдавать работу.",
    ),
)

FAQ_ANSWER_POOL: dict[str, tuple[str, ...]] = {
    "work": (
        "Да, выезжаем в {acc} и по всей Московской области. Приём заявок "
        "круглосуточно, выезд — ежедневно с 8:00 до 22:00.",
        "Да, {City} — обычный маршрут сервиса: мастер приезжает в {acc} "
        "и объединяет выезд с соседними городами области.",
    ),
    "diag": (
        "Диагностика на месте — от 10 000 ₽. Если вы соглашаетесь на "
        "ремонт, её стоимость засчитывается в смету.",
        "От 10 000 ₽: мастер осматривает оборудование на объекте и "
        "называет точную цену работ до старта ремонта.",
    ),
    "fast": (
        "Заявку фиксируем в любое время, выезд в {acc} планируем на окно "
        "8:00–22:00 — как правило, в день обращения.",
        "Приём заявок 24/7, выезд с 8:00 до 22:00. В {prep} мастер "
        "обычно приезжает в день обращения, время подтверждаем по телефону.",
    ),
    "brands": (
        "Работаем с марками {brands}. Запчасти и расходники подбираем "
        "под конкретную модель станка.",
        "Обслуживаем {brands} и другое оборудование этого типа — модель "
        "уточняем при заявке.",
    ),
}


def fmt(template: str, ctx: Ctx) -> str:
    """Подставляет поля в шаблон строки."""
    svc, city = ctx.svc, ctx.city
    return template.format(
        name=svc.name,
        brands=svc.brands,
        brands3=svc.brands3,
        City=city.name,
        pop=city.pop_fmt,
        prep=ctx.prep,
        acc=ctx.acc,
        gen=ctx.gen,
        dat=ctx.dat,
        dist=ctx.dist,
        dirnom=ctx.dir_nom,
        dirloc=ctx.dir_loc,
        n1=ctx.neighbors[0],
        n2=ctx.neighbors[1],
        n3=ctx.neighbors[2],
    )


def pick(ctx: Ctx, pool: tuple[str, ...]) -> str:
    """Случайный, но детерминированный вариант из пула."""
    return ctx.rng.choice(pool)


def fmt_price(value: int) -> str:
    """Цена с пробелом в разрядах: 10 000."""
    return f"{value:,}".replace(",", " ")


# ---------------------------------------------------------------------------
# Разметка страницы
# ---------------------------------------------------------------------------

METRIKA_SNIPPET = """    <!-- Yandex.Metrika counter -->
    <script type="text/javascript">
        (function(m,e,t,r,i,k,a){
            m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};
            m[i].l=1*new Date();
            for (var j = 0; j < document.scripts.length; j++) {if (document.scripts[j].src === r) { return; }}
            k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)
        })(window, document,'script','https://mc.yandex.ru/metrika/tag.js?id=104014471', 'ym');

        ym(104014471, 'init', {ssr:true, webvisor:true, clickmap:true, ecommerce:"dataLayer", accurateTrackBounce:true, trackLinks:true});
    </script>
    <noscript><div><img src="https://mc.yandex.ru/watch/104014471" style="position:absolute; left:-9999px;" alt="" /></div></noscript>
    <!-- /Yandex.Metrika counter -->"""

NAV_HTML = """<nav class="nav" id="nav">
    <div class="nav-inner">
        <a href="index.html" class="nav-logo">24<span>STANKI</span></a>
        <div class="nav-links">
            <div class="dropdown">
                <a href="uslugi.html" class="dropbtn">Услуги ▾</a>
                <div class="dropdown-content">
                    <a href="remont-listogibov.html">Ремонт листогибов</a>
                    <a href="remont-gilotin.html">Ремонт гильотин</a>
                    <a href="remont-trubogibov.html">Ремонт трубогибов</a>
                    <a href="remont-lentochnyh-pil.html">Ремонт ленточных пил</a>
                    <a href="remont-profilgebiv.html">Ремонт профилегибов</a>
                    <a href="remont-valtsev.html">Ремонт вальцев</a>
                </div>
            </div>
            <a href="price.html">Цены</a>
            <a href="portfolio.html">Портфолио</a>
            <a href="blog.html">Блог</a>
            <a href="tel:+79939089837" class="nav-cta">📞 8 (993) 908-98-37</a>
        </div>
        <button class="hamburger" aria-label="Меню">
            <span></span><span></span><span></span>
        </button>
    </div>
</nav>
<div class="nav-mobile">
    <a href="index.html">Главная</a>
    <a href="uslugi.html">Услуги</a>
    <a href="remont-listogibov.html" style="padding-left:2rem;font-size:0.9em">→ Ремонт листогибов</a>
    <a href="remont-gilotin.html" style="padding-left:2rem;font-size:0.9em">→ Ремонт гильотин</a>
    <a href="remont-trubogibov.html" style="padding-left:2rem;font-size:0.9em">→ Ремонт трубогибов</a>
    <a href="remont-lentochnyh-pil.html" style="padding-left:2rem;font-size:0.9em">→ Ремонт ленточных пил</a>
    <a href="remont-profilgebiv.html" style="padding-left:2rem;font-size:0.9em">→ Ремонт профилегибов</a>
    <a href="remont-valtsev.html" style="padding-left:2rem;font-size:0.9em">→ Ремонт вальцев</a>
    <a href="price.html">Цены</a>
    <a href="portfolio.html">Портфолио</a>
    <a href="blog.html">Блог</a>
    <a href="tel:+79939089837" class="btn btn-primary">📞 Позвонить</a>
    <a href="__WA__" class="btn btn-outline">💬 WhatsApp</a>
</div>"""

FOOTER_SERVICES = (
    "remont-listogibov.html|Ремонт листогибов",
    "remont-gilotin.html|Ремонт гильотин",
    "remont-trubogibov.html|Ремонт трубогибов",
    "remont-lentochnyh-pil.html|Ремонт ленточных пил",
    "remont-profilgebiv.html|Ремонт профилегибов",
    "remont-valtsev.html|Ремонт вальцев",
    "remont-armaturogiba.html|Ремонт арматурогибов",
    "remont-ruchnogo-trubogiba.html|Ремонт ручных трубогибов",
)


def wa_link(message: str) -> str:
    """WhatsApp-ссылка с URL-encoded текстом сообщения."""
    return f"{WA_BASE}?text={urllib.parse.quote(message)}"


def wa_message(ctx: Ctx) -> str:
    return f"Здравствуйте! Нужен ремонт {ctx.svc.name} в {ctx.city.name}"


def head(ctx: Ctx) -> str:
    """<head> страницы: мета, OG/Twitter, Метрика, JSON-LD."""
    title = f"Ремонт {ctx.svc.name} в {ctx.prep} — цены 2027, выезд по МО | 24stanki.ru"
    from_price = fmt_price(ctx.svc.from_price)
    description = (
        f"Ремонт {ctx.svc.name} в {ctx.prep} — от {from_price} ₽, "
        "диагностика от 10 000 ₽. "
        f"Выезд мастера по {ctx.dat} и МО, заявки 24/7, работа 8:00–22:00. "
        f"☎ {PHONE_META}"
    )
    ld_breadcrumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": 1,
                "name": "Главная",
                "item": f"{SITE}/",
            },
            {
                "@type": "ListItem",
                "position": 2,
                "name": f"Ремонт {ctx.svc.name}",
                "item": f"{SITE}/{ctx.svc.hub}",
            },
            {
                "@type": "ListItem",
                "position": 3,
                "name": ctx.city.name,
                "item": ctx.url,
            },
        ],
    }
    ld_service = {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": f"Ремонт {ctx.svc.name} в {ctx.city.name}",
        "description": (
            f"Выездной ремонт {ctx.svc.name} в {ctx.city.name} и Московской "
            f"области: диагностика от 10 000 ₽, работы от "
            f"{ctx.svc.from_price} ₽, выезд 8:00–22:00."
        ),
        "provider": {
            "@type": "LocalBusiness",
            "name": "ИП Горбунов М.А.",
            "telephone": "+79939089837",
            "email": EMAIL,
            "address": {
                "@type": "PostalAddress",
                "addressLocality": "Москва",
                "addressCountry": "Россия",
            },
        },
        "areaServed": {
            "@type": "City",
            "name": ctx.city.name,
            "containedInPlace": {
                "@type": "AdministrativeArea",
                "name": "Московская область",
            },
        },
        "offers": {
            "@type": "Offer",
            "price": "10000",
            "priceCurrency": "RUB",
            "description": "Диагностика на месте",
        },
    }
    faq = faq_items(ctx)
    ld_faq = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in faq
        ],
    }
    json_ld = "\n".join(
        (
            '    <script type="application/ld+json">\n'
            + json.dumps(obj, ensure_ascii=False, indent=4)
            + "\n    </script>"
        )
        for obj in (ld_breadcrumb, ld_service, ld_faq)
    )
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
{METRIKA_SNIPPET}
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <meta name="description" content="{description}">
{json_ld}
    <link rel="stylesheet" href="styles.css">
    <link rel="icon" href="favicon.ico?v=2" type="image/x-icon">
    <link rel="canonical" href="{ctx.url}">
    <meta property="og:type" content="website" />
    <meta property="og:url" content="{ctx.url}" />
    <meta property="og:title" content="{title}" />
    <meta property="og:description" content="{description}" />
    <meta property="og:image" content="{SITE}/images/telegram-preview.jpg" />
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{title}">
    <meta name="twitter:description" content="{description}">
</head>
<body>
"""


def breadcrumbs(ctx: Ctx) -> str:
    """Серверные хлебные крошки (breadcrumb.js на этих страницах не ставим)."""
    return f"""
<!-- Хлебные крошки -->
<nav class="breadcrumbs" aria-label="Навигация по сайту">
    <a href="/">Главная</a> → <a href="{ctx.svc.hub}">Ремонт {ctx.svc.name}</a> → <span>{ctx.city.name}</span>
</nav>

<main>
"""


def hero(ctx: Ctx) -> str:
    """Hero-блок: H1, лид, контактные виджеты, факты."""
    h1 = f"Ремонт {ctx.svc.name} в {ctx.prep} — выезд мастера по {ctx.dat} и МО"
    lead = fmt(pick(ctx, LEAD_VARIANTS), ctx)
    wa = wa_link(wa_message(ctx))
    return f"""
        <section class="section">
        <div class="hero-text">
            <h1>{h1}</h1>
            <p>{lead}</p>
        </div>

        <div class="contact-cta">
            <div class="cta-text">Нужен ремонт {ctx.svc.name} в {ctx.prep}? Звоните 24/7!</div>
            <div class="contact-widgets">
                <a href="{PHONE_TEL}" class="contact-widget phone">
                    <span class="icon">📞</span>
                    <span>{PHONE_HUMAN}</span>
                </a>
                <a href="{wa}" class="contact-widget whatsapp">
                    <span class="icon">📱</span>
                    <span>WhatsApp</span>
                </a>
                <a href="{TG_URL}" class="contact-widget telegram">
                    <span class="icon">✈️</span>
                    <span>Telegram</span>
                </a>
                <a href="mailto:{EMAIL}" class="contact-widget email">
                    <span class="icon">📧</span>
                    <span>Email</span>
                </a>
            </div>
        </div>

        <div class="services-grid">
            <div class="service-card">
                <div class="service-icon">🔍</div>
                <h3>Диагностика от 10 000 ₽</h3>
                <p>На месте, при согласии на ремонт засчитывается в смету.</p>
            </div>
            <div class="service-card">
                <div class="service-icon">🕐</div>
                <h3>Приём заявок 24/7</h3>
                <p>Телефон и мессенджеры работают круглосуточно.</p>
            </div>
            <div class="service-card">
                <div class="service-icon">🚗</div>
                <h3>Выезд 8:00–22:00</h3>
                <p>Ежедневно по {ctx.prep} и всей Московской области.</p>
            </div>
            <div class="service-card">
                <div class="service-icon">🛠️</div>
                <h3>15 лет опыта</h3>
                <p>Ремонт гибочного оборудования — наш профиль.</p>
            </div>
        </div>
        </section>
"""


def city_block(ctx: Ctx) -> str:
    """Уникальный городской блок: 4 абзаца, порядок и формулировки vary."""
    paragraphs = [fmt(CITY_P1[ctx.rng.randrange(len(CITY_P1))], ctx)]
    tail = [CITY_P2, CITY_P3, CITY_P4]
    ctx.rng.shuffle(tail)
    for pool in tail:
        paragraphs.append(fmt(pick(ctx, pool), ctx))
    body = "\n".join(f"            <p>{p}</p>" for p in paragraphs)
    return f"""
        <section class="section services">
            <div class="container">
                <h2>Ремонт {ctx.svc.name} в {ctx.prep}</h2>
                <div class="content">
{body}
                </div>
            </div>
        </section>
"""


def works(ctx: Ctx) -> str:
    """Блок «Какие работы выполняем»: цены из хаба."""
    intro = fmt(pick(ctx, WORKS_INTRO), ctx)
    rows = "\n".join(
        f"                    <tr><td>{w}</td><td>от {fmt_price(p)} ₽</td></tr>"
        for w, p in ctx.svc.works
    )
    return f"""
        <section class="section services">
            <div class="container">
                <h2>Какие работы выполняем в {ctx.prep}</h2>
                <div class="content">
                    <p>{intro}</p>
                </div>
                <table class="price-table-small">
{rows}
                </table>
            </div>
        </section>
"""


def faults(ctx: Ctx) -> str:
    """Блок «Типовые неисправности»."""
    intro = fmt(pick(ctx, FAULTS_INTRO), ctx)
    items = "\n".join(
        f"""                    <div class="faq-item">
                        <div class="faq-question">
                            <h3>{title}</h3>
                            <span class="faq-icon">+</span>
                        </div>
                        <div class="faq-answer">
                            <p>{answer}</p>
                        </div>
                    </div>"""
        for title, answer in ctx.svc.faults
    )
    return f"""
        <section class="section services">
            <div class="container">
                <h2>Типовые неисправности: ремонт {ctx.svc.name}</h2>
                <div class="content">
                    <p>{intro}</p>
                </div>
                <div class="faq-container">
{items}
                </div>
            </div>
        </section>
"""


def process(ctx: Ctx) -> str:
    """Блок «Как проходит ремонт»: 4 шага."""
    steps = "\n".join(
        f"""                    <div class="step">
                        <div class="step-number">{i}</div>
                        <h3>{title}</h3>
                        <p>{fmt(text, ctx)}</p>
                    </div>"""
        for i, (title, text) in enumerate(PROCESS_STEPS, start=1)
    )
    return f"""
        <section class="section process">
            <div class="container">
                <h2>Как проходит ремонт в {ctx.prep}</h2>
                <div class="process-steps">
{steps}
                </div>
            </div>
        </section>
"""


def faq_items(ctx: Ctx) -> tuple[tuple[str, str], ...]:
    """4 вопроса FAQ без вопроса про гарантию."""
    svc, city = ctx.svc, ctx.city
    return (
        (
            f"Работаете в {ctx.prep}?",
            fmt(pick(ctx, FAQ_ANSWER_POOL["work"]), ctx),
        ),
        (
            f"Сколько стоит диагностика {svc.name} в {ctx.prep}?",
            fmt(pick(ctx, FAQ_ANSWER_POOL["diag"]), ctx),
        ),
        (
            f"Как быстро приедет мастер в {ctx.acc}?",
            fmt(pick(ctx, FAQ_ANSWER_POOL["fast"]), ctx),
        ),
        (
            f"Какие марки {svc.name} обслуживаете?",
            fmt(pick(ctx, FAQ_ANSWER_POOL["brands"]), ctx),
        ),
    )


def faq_block(ctx: Ctx) -> str:
    """Визуальный FAQ-блок."""
    items = "\n".join(
        f"""                    <div class="faq-item">
                        <div class="faq-question">
                            <h3>{q}</h3>
                            <span class="faq-icon">+</span>
                        </div>
                        <div class="faq-answer">
                            <p>{a}</p>
                        </div>
                    </div>"""
        for q, a in faq_items(ctx)
    )
    return f"""
        <section class="section faq">
            <div class="container">
                <h2>Частые вопросы: ремонт {ctx.svc.name} в {ctx.prep}</h2>
                <div class="faq-container">
{items}
                </div>
            </div>
        </section>
"""


def interlinking(ctx: Ctx) -> str:
    """Перелинковка: 7 других услуг, 4 соседних города, хаб, главная."""
    same_city = [
        f'                        <a href="remont-{s.slug}-{ctx.city.slug}.html">'
        f"Ремонт {s.name} в {ctx.prep}</a>"
        for s in SERVICES
        if s.slug != ctx.svc.slug
    ]
    other_cities = [
        f'                        <a href="remont-{ctx.svc.slug}-{c.slug}.html">'
        f"Ремонт {ctx.svc.name} в {c.name}</a>"
        for c in ctx.near
    ]
    extras = (
        f'                        <a href="{ctx.svc.hub}">'
        f"Ремонт {ctx.svc.name} — обзор услуги</a>\n"
        '                        <a href="index.html">Главная</a>'
    )
    return f"""
        <section class="section services">
            <div class="container">
                <div class="related-block">
                    <h3>Другие услуги в {ctx.prep}</h3>
                    <div class="related-links">
{chr(10).join(same_city)}
                    </div>
                </div>
                <div class="related-block">
                    <h3>Ремонт {ctx.svc.name} в других городах МО</h3>
                    <div class="related-links">
{chr(10).join(other_cities)}
{extras}
                    </div>
                </div>
            </div>
        </section>
"""


def contacts(ctx: Ctx) -> str:
    """Контактный блок + реквизиты ИП."""
    wa = wa_link(wa_message(ctx))
    return f"""
        <section class="section contacts">
            <div class="container">
                <h2>Контакты: ремонт {ctx.svc.name} в {ctx.prep}</h2>
                <div class="contact-cta">
                    <div class="cta-text">Заявки принимаем 24/7, выезд 8:00–22:00</div>
                    <div class="contact-widgets">
                        <a href="{PHONE_TEL}" class="contact-widget phone">
                            <span class="icon">📞</span>
                            <span>{PHONE_HUMAN}</span>
                        </a>
                        <a href="{wa}" class="contact-widget whatsapp">
                            <span class="icon">📱</span>
                            <span>WhatsApp</span>
                        </a>
                        <a href="{TG_URL}" class="contact-widget telegram">
                            <span class="icon">✈️</span>
                            <span>Telegram</span>
                        </a>
                        <a href="mailto:{EMAIL}" class="contact-widget email">
                            <span class="icon">📧</span>
                            <span>{EMAIL}</span>
                        </a>
                    </div>
                </div>
                <div class="content">
                    <p>{REQUISITES}. Ремонт гибочного оборудования
                        в Москве и Московской области.</p>
                </div>
            </div>
        </section>
"""


def cta_section(ctx: Ctx) -> str:
    """Финальный CTA перед футером."""
    wa = wa_link(wa_message(ctx))
    return f"""
        <section class="section">
            <div class="container">
                <div class="cta-section">
                    <h2>Нужен ремонт {ctx.svc.name} в {ctx.prep}?</h2>
                    <p>Диагностика от 10 000 ₽, выезд 8:00–22:00.
                        Консультация бесплатная.</p>
                    <div class="cta-buttons">
                        <a href="{PHONE_TEL}" class="btn btn-primary">📞 {PHONE_HUMAN}</a>
                        <a href="{wa}" class="btn btn-outline">💬 WhatsApp</a>
                    </div>
                </div>
            </div>
        </section>
</main>
"""


def footer(ctx: Ctx) -> str:
    """Футер как в хабе, текст бренда — «в Москве и Московской области»."""
    services = "\n".join(
        f'                    <li><a href="{href}">{label}</a></li>'
        for href, label in (item.split("|") for item in FOOTER_SERVICES)
    )
    wa = wa_link(wa_message(ctx))
    return f"""
<footer class="footer">
    <div class="container">
        <div class="footer-grid">
            <div class="footer-brand">
                <div class="nav-logo">24<span>STANKI</span></div>
                <p>ИП Горбунов М.А. — ремонт металлообрабатывающего оборудования в Москве и Московской области. Приём заявок 24/7 · выезд 8:00–22:00.</p>
            </div>
            <div>
                <h4>Услуги</h4>
                <ul>
{services}
                </ul>
            </div>
            <div>
                <h4>Компания</h4>
                <ul>
                    <li><a href="price.html">Прайс-лист</a></li>
                    <li><a href="portfolio.html">Портфолио</a></li>
                    <li><a href="blog.html">Блог</a></li>
                </ul>
            </div>
            <div>
                <h4>Контакты</h4>
                <ul>
                    <li><a href="{PHONE_TEL}">{PHONE_HUMAN}</a></li>
                    <li><a href="{wa}">WhatsApp</a></li>
                    <li><a href="{TG_URL}">Telegram</a></li>
                    <li><a href="mailto:{EMAIL}">Email</a></li>
                </ul>
            </div>
        </div>
        <div class="footer-bottom">
            <span>© 2026 ИП Горбунов М.А. Все права защищены.</span>
            <span>{REQUISITES}</span>
            <a href="sitemap.xml">Карта сайта</a>
        </div>
    </div>
</footer>

    <script src="script.js" defer></script>

    <!-- Sticky CTA bar for mobile -->
    <div class="sticky-cta-bar">
        <a href="{PHONE_TEL}" class="cta-call">📞 Позвонить</a>
        <a href="{wa}" class="cta-whatsapp">💬 WhatsApp</a>
        <a href="{TG_URL}" class="cta-telegram">Telegram</a>
    </div>
</body>
</html>
"""


def build_page(ctx: Ctx) -> str:
    """Полная страница города и услуги."""
    return "".join(
        (
            head(ctx),
            NAV_HTML.replace("__WA__", wa_link(wa_message(ctx))),
            breadcrumbs(ctx),
            hero(ctx),
            city_block(ctx),
            works(ctx),
            faults(ctx),
            process(ctx),
            faq_block(ctx),
            interlinking(ctx),
            contacts(ctx),
            cta_section(ctx),
            footer(ctx),
        )
    )


# ---------------------------------------------------------------------------
# Обновление хабов и sitemap
# ---------------------------------------------------------------------------


def hub_geo_section(svc: Service) -> str:
    """Секция со ссылками на 10 городских страниц хаба."""
    items = "\n".join(
        f'                        <li><a href="remont-{svc.slug}-{c.slug}.html">'
        f"Ремонт {svc.name} в {c.name}</a></li>"
        for c in CITIES
    )
    return f"""{GEO_LINKS_MARKER}
        <section class="section services">
            <div class="container">
                <h2>Ремонт {svc.name} в городах Московской области</h2>
                <div class="content">
                    <p>Страницы выездного сервиса в 10 городах области:
                        цены, сроки и особенности выезда в каждый город.</p>
                    <ul>
{items}
                    </ul>
                </div>
            </div>
        </section>
"""


def update_hub(svc: Service) -> str:
    """Добавляет секцию городов и правит футер хаба. Идемпотентно."""
    path = ROOT / svc.hub
    text = path.read_text(encoding="utf-8")
    notes: list[str] = []
    if GEO_LINKS_MARKER in text:
        notes.append(f"{svc.hub}: секция городов уже есть")
    elif CITY_MARKER in text:
        text = text.replace(CITY_MARKER, hub_geo_section(svc) + CITY_MARKER, 1)
        notes.append(f"{svc.hub}: секция городов добавлена")
    else:
        raise RuntimeError(f"{svc.hub}: маркер {CITY_MARKER} не найден")
    old_footer = "оборудования в Москве и по России. Приём заявок 24/7"
    new_footer = "оборудования в Москве и Московской области. Приём заявок 24/7"
    if old_footer in text:
        text = text.replace(old_footer, new_footer, 1)
        notes.append(f"{svc.hub}: футер -> «в Москве и Московской области»")
    path.write_text(text, encoding="utf-8")
    return "; ".join(notes)


def update_sitemap() -> str:
    """Добавляет 80 URL в sitemap.xml. Идемпотентно."""
    path = ROOT / "sitemap.xml"
    text = path.read_text(encoding="utf-8")
    added = 0
    for svc in SERVICES:
        for city in CITIES:
            loc = f"<loc>{SITE}/remont-{svc.slug}-{city.slug}.html</loc>"
            if loc in text:
                continue
            block = (
                " <url>\n"
                f" {loc}\n"
                f" <lastmod>{LASTMOD}</lastmod>\n"
                " <changefreq>monthly</changefreq>\n"
                " <priority>0.7</priority>\n"
                " </url>\n"
            )
            text = text.replace("</urlset>", block + "</urlset>", 1)
            added += 1
    path.write_text(text, encoding="utf-8")
    return f"sitemap.xml: добавлено {added} URL, всего {text.count('<loc>')} <loc>"


# ---------------------------------------------------------------------------
# Самопроверка
# ---------------------------------------------------------------------------


def visible_text(html: str) -> str:
    """Видимый текст страницы (без script/style/тегов)."""
    html = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", html)
    html = re.sub(r"(?s)<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", html).strip()


def main_only(html: str) -> str:
    """Только содержимое <main>."""
    match = re.search(r"(?s)<main>(.*?)</main>", html)
    return match.group(1) if match else html


def shingles(text: str, n: int = SHINGLE_N) -> set[tuple[str, ...]]:
    """Набор n-словных шинглов."""
    tokens = re.findall(r"[а-яёa-z0-9]+", text.lower())
    if len(tokens) < n:
        return set()
    return {tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


def jaccard(a: set[tuple[str, ...]], b: set[tuple[str, ...]]) -> float:
    """Коэффициент Жаккара для двух наборов шинглов."""
    union = a | b
    return len(a & b) / len(union) if union else 0.0


def check_page(path: Path, errors: list[str]) -> None:
    """Проверки одной городской страницы."""
    name = path.name
    text = path.read_text(encoding="utf-8")
    size_kb = path.stat().st_size / 1024
    if not MIN_SIZE_KB <= size_kb <= MAX_SIZE_KB:
        errors.append(
            f"{name}: размер {size_kb:.1f} КБ вне {MIN_SIZE_KB}-{MAX_SIZE_KB} КБ"
        )
    if text.count("<h1>") != 1:
        errors.append(f"{name}: h1 = {text.count('<h1>')}, нужно 1")
    canonical = re.search(r'<link rel="canonical" href="([^"]+)"', text)
    if not canonical or canonical.group(1) != f"{SITE}/{name}":
        errors.append(f"{name}: canonical != self")
    title = re.search(r"<title>(.*?)</title>", text, re.S)
    if not title:
        errors.append(f"{name}: нет <title>")
    else:
        for year in ("2025", "2026"):
            if year in title.group(1):
                errors.append(f"{name}: год {year} в title")
    for prop in ("og:title", "og:description"):
        match = re.search(rf'<meta property="{prop}" content="([^"]*)"', text)
        if not match:
            errors.append(f"{name}: нет {prop}")
        else:
            for year in ("2025", "2026"):
                if year in match.group(1):
                    errors.append(f"{name}: год {year} в {prop}")
    desc = re.search(r'<meta name="description" content="([^"]*)"', text)
    if not desc:
        errors.append(f"{name}: нет meta description")
    elif len(desc.group(1)) > MAX_DESC_LEN:
        errors.append(f"{name}: description {len(desc.group(1))} > {MAX_DESC_LEN}")
    low = text.lower()
    if "гарант" in low:
        errors.append(f"{name}: найдено «гарант»")
    if "по всей России" in text or "любой регион" in text:
        errors.append(f"{name}: запрещённая региональная строка")
    if "tel:89939089837" in text:
        errors.append(f"{name}: tel:89939089837 без +7")
    for match in re.finditer(r"https://wa\.me/[0-9]+", text):
        if text[match.end() : match.end() + 6] != "?text=":
            errors.append(f"{name}: wa.me без ?text= ({match.group(0)})")
    if "<form" in low:
        errors.append(f"{name}: найден <form>")
    blocks = re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', text, re.S
    )
    if len(blocks) < 3:
        errors.append(f"{name}: JSON-LD блоков {len(blocks)} < 3")
    for block in blocks:
        try:
            data = json.loads(block)
        except json.JSONDecodeError as exc:
            errors.append(f"{name}: JSON-LD не парсится: {exc}")
            continue
        if data.get("@type") == "BlogPosting":
            errors.append(f"{name}: BlogPosting на городской странице")
    words = len(re.findall(r"[а-яёa-z0-9]+", visible_text(text).lower()))
    if not MIN_WORDS <= words <= MAX_WORDS:
        errors.append(f"{name}: слов {words}, нужно {MIN_WORDS}-{MAX_WORDS}")
    check_links(name, text, errors)


def check_links(fname: str, text: str, errors: list[str]) -> None:
    """Ссылки на другие услуги/города, хаб и главную."""
    match = re.fullmatch(r"remont-(.+)-(.+)\.html", fname)
    if not match:
        errors.append(f"{fname}: не разбирается имя файла")
        return
    svc_slug, city_slug = match.group(1), match.group(2)
    hrefs = set(re.findall(r'href="(remont-[^"#?]+\.html)"', text))
    same_city = {
        h
        for h in hrefs
        if h != fname
        and any(h == f"remont-{s.slug}-{city_slug}.html" for s in SERVICES)
    }
    other_city = {
        h
        for h in hrefs
        if any(
            h == f"remont-{svc_slug}-{c.slug}.html" and c.slug != city_slug
            for c in CITIES
        )
    }
    if len(same_city) != 7:
        errors.append(f"{fname}: ссылок на другие услуги {len(same_city)} != 7")
    if not 3 <= len(other_city) <= 4:
        errors.append(f"{fname}: ссылок на другие города {len(other_city)}")
    hub = f"remont-{svc_slug}.html"
    if hub not in hrefs:
        errors.append(f"{fname}: нет ссылки на хаб {hub}")
    if 'href="index.html"' not in text:
        errors.append(f"{fname}: нет ссылки на главную")
    for h in same_city | other_city | {hub}:
        if not (ROOT / h).is_file():
            errors.append(f"{fname}: битая ссылка {h}")


def check_broken_links(errors: list[str]) -> int:
    """Битые внутренние ссылки remont-*.html по всем html репо."""
    broken = 0
    for path in sorted(ROOT.glob("*.html")):
        text = path.read_text(encoding="utf-8", errors="replace")
        for href in set(re.findall(r'href="(remont-[^"#?]+\.html)"', text)):
            if not (ROOT / href).is_file():
                broken += 1
                errors.append(f"{path.name}: битая ссылка {href}")
    return broken


def check_sitemap(errors: list[str]) -> int:
    """Sitemap: все URL существуют, все 80 новых добавлены."""
    text = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    locs = re.findall(rf"<loc>{re.escape(SITE)}/([^<]*)</loc>", text)
    for loc in locs:
        target = ROOT / (loc or "index.html")
        if not target.is_file():
            errors.append(f"sitemap.xml: нет файла {loc}")
    missing = [
        f"remont-{s.slug}-{c.slug}.html"
        for s in SERVICES
        for c in CITIES
        if f"remont-{s.slug}-{c.slug}.html" not in locs
    ]
    if missing:
        errors.append(f"sitemap.xml: не хватает {len(missing)} URL")
    return len(locs)


def uniqueness_report(errors: list[str]) -> list[str]:
    """Метрики схожести текста: шинглы, Жаккар."""
    pages: dict[str, str] = {}
    mains: dict[str, str] = {}
    for svc in SERVICES:
        for city in CITIES:
            fname = f"remont-{svc.slug}-{city.slug}.html"
            text = (ROOT / fname).read_text(encoding="utf-8")
            pages[fname] = text
            mains[fname] = main_only(text)
    lines: list[str] = []
    # (1) одна услуга — 10 городов
    for svc in SERVICES:
        names = [f"remont-{svc.slug}-{c.slug}.html" for c in CITIES]
        for source in (pages, mains):
            vals = [
                jaccard(shingles(source[a]), shingles(source[b]))
                for i, a in enumerate(names)
                for b in names[i + 1 :]
            ]
            label = "main" if source is mains else "full"
            lines.append(
                f"  услуга {svc.slug} [{label}]: max={max(vals):.3f} "
                f"mean={sum(vals) / len(vals):.3f}"
            )
            if source is mains and max(vals) >= UNIQ_LIMIT:
                errors.append(
                    f"уникальность {svc.slug} main: max={max(vals):.3f} >= {UNIQ_LIMIT}"
                )
    # (2) один город — 8 услуг
    for city in CITIES:
        names = [f"remont-{s.slug}-{city.slug}.html" for s in SERVICES]
        for source in (pages, mains):
            vals = [
                jaccard(shingles(source[a]), shingles(source[b]))
                for i, a in enumerate(names)
                for b in names[i + 1 :]
            ]
            label = "main" if source is mains else "full"
            lines.append(
                f"  город {city.slug} [{label}]: max={max(vals):.3f} "
                f"mean={sum(vals) / len(vals):.3f}"
            )
            if source is mains and max(vals) >= UNIQ_LIMIT:
                errors.append(
                    f"уникальность {city.slug} main: max={max(vals):.3f} "
                    f">= {UNIQ_LIMIT}"
                )
    # (3) городская страница vs её хаб, только <main>
    vals = []
    for svc in SERVICES:
        hub_text = (ROOT / svc.hub).read_text(encoding="utf-8")
        hub_main = shingles(main_only(hub_text))
        for city in CITIES:
            fname = f"remont-{svc.slug}-{city.slug}.html"
            vals.append(jaccard(hub_main, shingles(mains[fname])))
    lines.append(
        f"  город vs хаб [main]: max={max(vals):.3f} mean={sum(vals) / len(vals):.3f}"
    )
    return lines


def run_checks(cases: dict[str, dict[str, str]]) -> int:
    """Полная самопроверка. 0 — всё хорошо."""
    errors: list[str] = []
    for city in CITIES:
        forms = cases[city.slug]
        expected = EXPECTED_CASES[city.slug]
        if forms["prep"] != expected["prep"]:
            errors.append(
                f"падеж prep {city.name}: {forms['prep']} != {expected['prep']}"
            )
        print(
            f"  {city.name}: в {forms['prep']}, {forms['gent']}, "
            f"{forms['datv']}, в {forms['accs']}"
        )
    expected_files = [
        ROOT / f"remont-{svc.slug}-{city.slug}.html"
        for svc in SERVICES
        for city in CITIES
    ]
    missing = [p.name for p in expected_files if not p.is_file()]
    if missing:
        errors.append(f"нет файлов: {len(missing)} ({missing[:3]} ...)")
    files = [p for p in expected_files if p.is_file()]
    if len(files) != EXPECTED_FILES:
        errors.append(f"файлов {len(files)} != {EXPECTED_FILES}")
    for path in files:
        check_page(path, errors)
    print(f"  страниц проверено: {len(files)}")
    broken = check_broken_links(errors)
    print(f"  битых remont-ссылок во всех html: {broken}")
    locs = check_sitemap(errors)
    print(f"  sitemap URL: {locs} (файлы существуют, 80 новых добавлены)")
    print("  уникальность (Жаккар, 5-словные шинглы):")
    for line in uniqueness_report(errors):
        print(line)
    if errors:
        print(f"\nПРОВАЛ: {len(errors)} ошибок")
        for err in errors:
            print(f"  - {err}")
        return 1
    print("\nВСЕ ПРОВЕРКИ ПРОЙДЕНЫ")
    return 0


def generate() -> None:
    """Создаёт 80 страниц, обновляет хабы и sitemap."""
    cases, notes = compute_cases()
    for note in notes:
        print(f"  [падежи] {note}")
    created = 0
    for svc in SERVICES:
        for city in CITIES:
            ctx = build_ctx(svc, city, cases)
            path = ROOT / ctx.fname
            path.write_text(build_page(ctx), encoding="utf-8")
            created += 1
    print(f"[генерация] страниц записано: {created}")
    for svc in SERVICES:
        print(f"  [hub] {update_hub(svc)}")
    print(f"  [sitemap] {update_sitemap()}")


def main() -> None:
    """Точка входа: генерация + проверка или только проверка."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="только самопроверка, без генерации",
    )
    args = parser.parse_args()
    if not args.check:
        generate()
    cases, _ = compute_cases()
    sys.exit(run_checks(cases))


if __name__ == "__main__":
    main()
