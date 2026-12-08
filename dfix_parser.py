
# -*- coding: utf-8 -*-
"""
D.FIX Partner Monitor
Heuristic message parser 0.2.1

- Standard library only
- No AI
- No external dependencies
- Compatible with Telethon bot
"""

import re

VERSION = "0.2.1"


# ============================================================
# CATEGORIES
# ============================================================

CATEGORIES = {
    "order": "ЗАКАЗ",
    "partner": "ПАРТНЁРСТВО",
    "partner_candidate": "ПОТЕНЦИАЛЬНЫЙ ПАРТНЁР",
    "adjacent_opportunity": "СМЕЖНАЯ ВОЗМОЖНОСТЬ",
    "irrelevant": "НЕ РЕЛЕВАНТНО",
}


# ============================================================
# AUDIO SERVICES
# ============================================================

AUDIO_PATTERNS = {
    "sound_design": [
        r"саунд[\s-]?дизайн",
        r"sound[\s-]?design",
        r"звуков(?:ое|ой)\s+оформлен",
        r"создани[ея]\s+звуков",
        r"звуков(?:ые|ой)\s+эффект",
        r"\bsfx\b",
    ],

    "sound_engineering": [
        r"звукорежисс[её]р",
        r"звукорежиссур",
        r"sound[\s-]?engineer",
        r"audio[\s-]?engineer",
        r"специалист\s+по\s+звуку",
        r"звук(?:овой)?\s+специалист",
    ],

    "audio_post": [
        r"аудио[\s-]?постпродакш[а-яё]*",
        r"постпродакшн[а-яё]*\s+звука",
        r"звукорежисс[её]р[а-яё]*\s+постпродакш[а-яё]*",
        r"sound[\s-]?post",
        r"audio[\s-]?post",
        r"audio[\s-]?post[\s-]?production",
        r"постобработк[а-яё]*\s+звука",
    ],

    "dialogue_cleanup": [
        r"чистк[а-яё]*\s+диалог",
        r"очистк[а-яё]*\s+диалог",
        r"восстановлени[ея]\s+диалог",
        r"обработк[а-яё]*\s+реч",
        r"очистк[а-яё]*\s+реч",
        r"dialogue[\s-]?cleanup",
        r"dialogue[\s-]?editing",
        r"dialogue[\s-]?restoration",
        r"voice[\s-]?cleanup",
    ],

    "audio_sync": [
        r"синхронизац[а-яё]*\s+звука",
        r"синхронизац[а-яё]*\s+аудио",
        r"восстановлени[ея]\s+синхрон",
        r"рассинхрон",
        r"audio[\s-]?sync",
        r"sync[\s-]?audio",
        r"lip[\s-]?sync",
    ],

    "audio_conform": [
        r"аудио[\s-]?конформ",
        r"конформинг",
        r"conform",
        r"audio[\s-]?conform",
        r"подгонк[а-яё]*\s+звуков",
        r"пересборк[а-яё]*\s+аудио",
    ],

    "audio_recovery": [
        r"восстановлени[ея]\s+звуков",
        r"восстановлени[ея]\s+аудио",
        r"реставрац[а-яё]*\s+звука",
        r"реставрац[а-яё]*\s+аудио",
        r"поврежд[её]нн[а-яё]*\s+аудио",
        r"audio[\s-]?recovery",
        r"audio[\s-]?restoration",
    ],

    "foley": [
        r"\bфоли\b",
        r"\bfoley\b",
        r"запис[ьи]\s+шумов",
        r"запис[ьи]\s+звуков\s+для\s+фильм",
        r"предметн(?:ые|ого)\s+шум",
        r"шумов(?:ое|ой)\s+оформлен",
    ],

    "voice_recording": [
        r"озвучк[а-яё]*",
        r"запис[ьи]\s+голос",
        r"запис[ьи]\s+диктор",
        r"дикторск(?:ая|ой)\s+озвуч",
        r"voice[\s-]?over",
        r"voiceover",
        r"voice[\s-]?acting",
        r"voice[\s-]?recording",
        r"дубляж",
        r"закадров(?:ый|ая)\s+голос",
    ],

    "mixing_mastering": [
        r"сведени[ея]\s+(?:трек|музык|композиц|песн|вокал)",
        r"мастеринг",
        r"mixing",
        r"mastering",
        r"mix[\s-]?engineer",
        r"сведение\s+и\s+мастеринг",
    ],

    "music_production": [
        r"написани[ея]\s+музык",
        r"создани[ея]\s+музык",
        r"композитор",
        r"композиц[а-яё]*\s+для\s+видео",
        r"музык(?:а|альное\s+сопровождение)\s+для\s+(?:видео|фильм|ролик|реклам)",
        r"original\s+music",
        r"music\s+production",
        r"music\s+for\s+(?:film|video|advertising)",
    ],
}


# ============================================================
# COMMERCIAL INTENT
# ============================================================

REQUESTER_PATTERNS = [
    r"\bищем\b",
    r"\bищу\b",
    r"\bнужен\b",
    r"\bнужна\b",
    r"\bнужно\b",
    r"\bтребуется\b",
    r"\bтребуются\b",
    r"\bприглашаем\b",
    r"\bищет(?:ся)?\b",
    r"\blooking\s+for\b",
    r"\bwe\s+need\b",
    r"\bneed\s+a\b",
    r"\bseeking\b",
    r"\bhiring\b",
    r"\bto\s+hire\b",
    r"\brequired\b",
]


SELF_PROMO_PATTERNS = [
    r"предлагаю\s+свои\s+услуги",
    r"предлагаю\s+услуги",
    r"оказываю\s+услуги",
    r"мои\s+услуги",
    r"портфолио\s+по\s+ссылке",
    r"ищу\s+проекты",
    r"ищу\s+заказы",
    r"ищу\s+работу",
    r"ищу\s+клиентов",
    r"открыт[а-яё]*\s+к\s+заказам",
    r"готов[а-яё]*\s+к\s+работе",
    r"буду\s+рад[а-яё]*\s+сотрудничеству",
    r"рассмотрю\s+предложени[яй]",
    r"available\s+for\s+work",
    r"open\s+for\s+projects",
    r"offering\s+my\s+services",
    r"my\s+services",
    r"looking\s+for\s+clients",
    r"looking\s+for\s+projects",
]


# Запросы на кастинг актёров — не заказ на аудиопостпродакшн.
CASTING_PATTERNS = [
    r"\bкастинг\b",
    r"акт[её]р[а-яё]*(?:\s+\w+){0,3}\s+(?:дубляж[а-яё]*|озвучк[а-яё]*)",
    r"(?:дубляж[а-яё]*|озвучк[а-яё]*)\s+акт[её]р",
]


# Прямой запрос или предложение именно аудиоподрядчика.
DIRECT_PARTNER_PATTERNS = [
    r"ищем\s+(?:аудио|звуков(?:ого|ого)?|звукорежисс)",
    r"ищем\s+подрядчик[а-яё]*\s+по\s+звуку",
    r"ищем\s+партн[её]р[а-яё]*\s+по\s+звуку",
    r"нужен\s+(?:аудио|звуков(?:ой|ой)?|звукорежисс)",
    r"нужна\s+команда\s+по\s+звуку",
    r"приглашаем\s+(?:аудио|звуков(?:ого|ой)?|звукорежисс)",
    r"сотрудничеств[а-яё]*\s+с\s+аудиоподрядчик",
    r"сотрудничеств[а-яё]*\s+со\s+звукорежисс",
    r"ищем\s+студию\s+(?:звука|постпродакшна)",
    r"looking\s+for\s+(?:an?\s+)?audio\s+(?:team|studio|contractor)",
    r"looking\s+for\s+(?:a\s+)?sound\s+designer",
    r"looking\s+for\s+(?:a\s+)?sound\s+engineer",
    r"audio\s+post[\s-]?production\s+partner",
]


# Общие фразы о сотрудничестве.
# Сами по себе не означают прямой заказ D.FIX.
SOFT_COLLABORATION_PATTERNS = [
    r"открыт[а-яё]*\s+к\s+сотрудничеству",
    r"открыты\s+к\s+сотрудничеству",
    r"будем\s+рады\s+сотрудничеству",
    r"предлагаем\s+сотрудничество",
    r"ищем\s+партнеров",
    r"ищем\s+партнёров",
    r"ищем\s+партнерства",
    r"ищем\s+партнёрства",
    r"готовы\s+к\s+сотрудничеству",
    r"open\s+to\s+collaboration",
    r"open\s+for\s+collaboration",
    r"looking\s+for\s+partners",
]


# ============================================================
# NON-AUDIO ROLES
# ============================================================

NON_AUDIO_ROLE_PATTERNS = [
    r"монтаж[её]р",
    r"видеомонтаж[её]р",
    r"видеограф",
    r"оператор(?:-постановщик)?",
    r"режисс[её]р",
    r"аниматор",
    r"моушн[\s-]?дизайнер",
    r"motion[\s-]?designer",
    r"3d[\s-]?дизайнер",
    r"3d[\s-]?artist",
    r"иллюстратор",
    r"дизайнер",
    r"ретуш[её]р",
    r"фотограф",
    r"смм",
    r"smm",
    r"маркетолог",
    r"таргетолог",
    r"контент[\s-]?менеджер",
    r"копирайтер",
    r"акт[её]р",
    r"модель",
    r"разработчик",
    r"программист",
    r"верстальщик",
    r"менеджер\s+по\s+продажам",
]


# Смежные задачи, где можно отдельно предложить аудиоработу.
ADJACENT_AUDIO_PATTERNS = [
    r"озвучк[а-яё]*",
    r"voice[\s-]?over",
    r"voiceover",
    r"диктор",
    r"голосов(?:ое|ой)\s+сопровожд",
    r"музык\w*",
    r"саундтрек",
    r"soundtrack",
    r"звуков(?:ое|ой)\s+сопровожд",
    r"audio",
    r"звуков(?:ая|ой)\s+дорожк",
]


# ============================================================
# B2B / PRODUCTION CONTEXT
# ============================================================

B2B_PATTERNS = [
    r"продакшн",
    r"видеопродакшн",
    r"кинопроизводств",
    r"кинокомпан",
    r"студи[яи]\s+производств",
    r"production\s+company",
    r"film\s+production",
    r"video\s+production",
    r"продюсер",
    r"режисс[её]р",
    r"оператор-постановщик",
    r"собственн(?:ая|ую)\s+команд",
    r"своя\s+команда",
    r"команда\s+специалистов",
    r"production\s+team",
]

TEAM_PATTERNS = [
    r"своя\s+команда",
    r"собственн(?:ая|ую)\s+команд",
    r"у\s+нас\s+команда",
    r"наша\s+команда",
    r"работаем\s+командой",
    r"собираем\s+команду",
    r"команда\s+специалистов",
    r"production\s+team",
]


# ============================================================
# INFORMATIONAL / SYSTEM MESSAGES
# ============================================================

INFO_PATTERNS = [
    r"\bкурс\b",
    r"\bобучени[ея]\b",
    r"\bвебинар\b",
    r"\bмастер-класс\b",
    r"\bурок\b",
    r"\btutorial\b",
    r"\bwebinar\b",
    r"\bcourse\b",
    r"\btraining\b",
    r"делюсь\s+опытом",
    r"полезный\s+материал",
    r"новост[ьи]",
    r"анонс",
    r"статья",
]

SYSTEM_PATTERNS = [
    r"добро\s+пожаловать",
    r"welcome\s+to",
    r"присоединился\s+к\s+группе",
    r"присоединилась\s+к\s+группе",
    r"закрепил[а-яё]*\s+сообщение",
    r"покинул[а-яё]*\s+группу",
    r"joined\s+the\s+group",
    r"pinned\s+message",
]


# ============================================================
# HELPERS
# ============================================================

def _clean(value):
    if value is None:
        return ""
    return str(value).strip()


def _has(patterns, text):
    for pattern in patterns:
        if re.search(pattern, text, flags=re.IGNORECASE):
            return True
    return False


def _matched(patterns, text):
    found = []

    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            value = match.group(0).strip()
            if value and value not in found:
                found.append(value)

    return found


def _audio_services(text):
    services = []
    matched_terms = []

    for service, patterns in AUDIO_PATTERNS.items():
        matches = _matched(patterns, text)

        if matches:
            services.append(service)
            matched_terms.extend(matches)

    return services, matched_terms


def _priority(category, score):
    if category == "order":
        return "high" if score >= 75 else "medium"

    if category == "partner":
        return "high" if score >= 75 else "medium"

    if category == "partner_candidate":
        return "low" if score < 70 else "medium"

    if category == "adjacent_opportunity":
        return "low" if score < 70 else "medium"

    return "none"


def _confidence(score):
    if score >= 80:
        return "high"
    if score >= 55:
        return "medium"
    return "low"


def _result(
    category,
    score,
    services=None,
    matched_terms=None,
    reasons=None,
    filtered=False,
    partner_roles=None,
    system_message=False,
):
    services = services or []
    matched_terms = matched_terms or []
    reasons = reasons or []
    partner_roles = partner_roles or []

    score = max(0, min(100, int(score)))

    return {
        "version": VERSION,
        "category": category,
        "score": score,
        "confidence": _confidence(score),
        "priority": _priority(category, score),
        "services": services,
        "matched_terms": matched_terms,
        "partner_roles": partner_roles,
        "reasons": reasons,
        "filtered": bool(filtered),
        "duplicate": False,
        "system_message": bool(system_message),
    }


# ============================================================
# MAIN CLASSIFIER
# ============================================================

def classify_message(message, author="", source=""):
    """
    Classifies a Telegram message.

    Parameters:
        message: message text
        author: author name
        source: source/channel name

    Returns:
        dict with category, score, confidence, priority,
        services, matched_terms, reasons and flags.
    """

    text = _clean(message)
    author = _clean(author)
    source = _clean(source)

    if not text:
        return _result(
            "irrelevant",
            0,
            reasons=["Пустое сообщение"],
            filtered=True,
        )

    normalized = text.lower()

    # --------------------------------------------------------
    # 1. System messages
    # --------------------------------------------------------

    if _has(SYSTEM_PATTERNS, normalized):
        return _result(
            "irrelevant",
            0,
            reasons=["Системное сообщение Telegram"],
            filtered=True,
            system_message=True,
        )

    # --------------------------------------------------------
    # 2. Detect signals
    # --------------------------------------------------------

    services, audio_terms = _audio_services(normalized)

    requester = _has(REQUESTER_PATTERNS, normalized)
    self_promo = _has(SELF_PROMO_PATTERNS, normalized)

    direct_partner = _has(
        DIRECT_PARTNER_PATTERNS,
        normalized,
    )

    soft_collaboration = _has(
        SOFT_COLLABORATION_PATTERNS,
        normalized,
    )

    non_audio_role = _has(
        NON_AUDIO_ROLE_PATTERNS,
        normalized,
    )

    adjacent_audio = _has(
        ADJACENT_AUDIO_PATTERNS,
        normalized,
    )

    casting_request = _has(
        CASTING_PATTERNS,
        normalized,
    )

    b2b_context = _has(
        B2B_PATTERNS,
        normalized,
    )

    team_signal = _has(
        TEAM_PATTERNS,
        normalized,
    )

    informational = _has(
        INFO_PATTERNS,
        normalized,
    )

    # --------------------------------------------------------
    # 3. Self-promotion / service provider advertising
    # --------------------------------------------------------

    if self_promo:
        return _result(
            "irrelevant",
            5,
            services=services,
            matched_terms=audio_terms,
            reasons=[
                "Автор рекламирует собственные услуги "
                "или ищет работу/проекты"
            ],
            filtered=True,
        )

    # --------------------------------------------------------
    # 4. Casting requests
    # --------------------------------------------------------

    # Если ищут актёров именно для дубляжа или озвучивания,
    # это кастинг, а не заказ студии постпродакшна.
    # Если одновременно явно запрошены другие аудиоуслуги,
    # например синхронизация или очистка диалогов,
    # сообщение может пройти к проверке прямого заказа.
    if (
        requester
        and casting_request
        and set(services).issubset({"voice_recording"})
    ):
        return _result(
            "irrelevant",
            5,
            services=services,
            matched_terms=audio_terms,
            reasons=[
                "Запрос относится к кастингу актёров дубляжа/озвучивания",
                "Отдельная задача аудиопостпродакшна не обнаружена",
            ],
            filtered=True,
        )

    # --------------------------------------------------------
    # 5. Direct audio order
    # --------------------------------------------------------

    # Если автор ищет специалиста по аудио — это заказ.
    # Если ищет неаудиоспециалиста и лишь упоминает звук,
    # это может быть смежная возможность, но не прямой заказ.
    if (
        services
        and requester
        and not (non_audio_role and adjacent_audio)
    ):
        score = 82

        if len(services) >= 2:
            score += 5

        if _has(
            [
                r"бюджет",
                r"оплат",
                r"гонорар",
                r"за\s+деньги",
                r"коммерческ",
                r"срочно",
                r"проект",
                r"заказ",
                r"ваканси",
                r"hire",
                r"budget",
                r"paid",
            ],
            normalized,
        ):
            score += 5

        reasons = [
            "Автор ищет исполнителя",
            "Задача соответствует услугам D.FIX",
        ]

        return _result(
            "order",
            min(score, 95),
            services=services,
            matched_terms=audio_terms,
            reasons=reasons,
        )

    # --------------------------------------------------------
    # 6. Direct partnership
    # --------------------------------------------------------

    if direct_partner and not self_promo:
        return _result(
            "partner",
            85,
            services=services,
            matched_terms=audio_terms,
            reasons=[
                "Обнаружен прямой запрос или предложение "
                "сотрудничества по аудиоработам"
            ],
        )

    # --------------------------------------------------------
    # 7. Adjacent opportunity
    # --------------------------------------------------------

    if (
        requester
        and non_audio_role
        and adjacent_audio
    ):
        return _result(
            "adjacent_opportunity",
            55,
            services=services,
            matched_terms=audio_terms,
            reasons=[
                "Основная вакансия относится к другой профессии",
                "В сообщении обнаружена потенциальная "
                "отдельная аудиозадача",
            ],
        )

    # Другие смежные задачи с аудиокомпонентом.
    if requester and adjacent_audio and not services:
        return _result(
            "adjacent_opportunity",
            45,
            matched_terms=_matched(
                ADJACENT_AUDIO_PATTERNS,
                normalized,
            ),
            reasons=[
                "Есть смежная задача с возможной "
                "аудиосоставляющей"
            ],
        )

    # --------------------------------------------------------
    # 8. Potential B2B partner
    # --------------------------------------------------------

    if (
        b2b_context
        and soft_collaboration
        and not direct_partner
        and not self_promo
    ):
        return _result(
            "partner_candidate",
            50,
            services=services,
            matched_terms=audio_terms,
            reasons=[
                "Обнаружена студия, продакшн или B2B-команда",
                "Есть сигнал открытости к сотрудничеству",
                "Прямого заказа на аудиоработы нет",
            ],
        )

    if (
        b2b_context
        and team_signal
        and not requester
        and not self_promo
    ):
        return _result(
            "partner_candidate",
            40,
            services=services,
            matched_terms=audio_terms,
            reasons=[
                "Обнаружен потенциальный B2B-контакт",
                "У автора есть собственная команда или продакшн",
                "Прямого запроса на подрядчика пока нет",
            ],
        )

    # --------------------------------------------------------
    # 9. Informational messages
    # --------------------------------------------------------

    if informational and not requester:
        return _result(
            "irrelevant",
            5,
            services=services,
            matched_terms=audio_terms,
            reasons=[
                "Информационный или обучающий материал, "
                "а не коммерческий запрос"
            ],
            filtered=True,
        )

    # --------------------------------------------------------
    # 10. Everything else
    # --------------------------------------------------------

    reasons = []

    if services:
        reasons.append(
            "Есть упоминание аудиопрофессии или услуги, "
            "но нет подтверждённого коммерческого намерения"
        )

    if non_audio_role:
        reasons.append(
            "Основная задача относится к другой профессии"
        )

    if requester and not services:
        reasons.append(
            "Есть поиск исполнителя, но задача не соответствует "
            "услугам D.FIX"
        )

    if not reasons:
        reasons.append(
            "Не обнаружено достаточных признаков "
            "коммерческой возможности"
        )

    return _result(
        "irrelevant",
        0,
        services=services,
        matched_terms=audio_terms,
        reasons=reasons,
        filtered=True,
    )


# ============================================================
# NOTIFICATION FORMATTER
# ============================================================

def format_notification(
    message,
    result,
    author="",
    source="",
    link="",
):
    """
    Formats a Telegram notification.

    Positional arguments:
        message, result, author, source, link
    """

    message = _clean(message)
    author = _clean(author) or "Не указан"
    source = _clean(source) or "Не указан"
    link = _clean(link)

    if not isinstance(result, dict):
        result = classify_message(message, author, source)

    category = result.get("category", "irrelevant")
    category_label = CATEGORIES.get(
        category,
        "НЕ ОПРЕДЕЛЕНО",
    )

    score = result.get("score", 0)
    confidence = result.get("confidence", "low")
    priority = result.get("priority", "none")

    services = result.get("services", [])
    matched_terms = result.get("matched_terms", [])
    reasons = result.get("reasons", [])

    priority_labels = {
        "high": "Высокий",
        "medium": "Средний",
        "low": "Низкий",
        "none": "Нет",
    }

    confidence_labels = {
        "high": "Высокая",
        "medium": "Средняя",
        "low": "Низкая",
    }

    lines = [
        f"🎯 D.FIX PARTNER MONITOR | {category_label}",
        "",
        f"Автор: {author}",
        f"Источник: {source}",
        f"Score: {score}/100",
        f"Приоритет: {priority_labels.get(priority, priority)}",
        f"Уверенность: {confidence_labels.get(confidence, confidence)}",
    ]

    if services:
        lines.extend([
            "",
            "Услуги:",
            ", ".join(services),
        ])

    if matched_terms:
        lines.extend([
            "",
            "Совпадения:",
            ", ".join(matched_terms[:10]),
        ])

    if reasons:
        lines.extend([
            "",
            "Почему:",
        ])

        for reason in reasons:
            lines.append(f"• {reason}")

    lines.extend([
        "",
        "Сообщение:",
        message,
    ])

    if link:
        lines.extend([
            "",
            f"Ссылка: {link}",
        ])

    return "\n".join(lines)
