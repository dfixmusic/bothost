
# -*- coding: utf-8 -*-
"""D.FIX Partner Monitor heuristic parser 0.2.0.
Standard library only. No AI or external dependencies.
"""

import re

VERSION = "0.2.0"

# Аудионаправления D.FIX. Само совпадение не означает заказ.
AUDIO_PATTERNS = {
    "sound_engineering": r"\b(?:звукорежисс\w*|звукореж\w*|звукоинженер\w*|sound engineer\w*|audio engineer\w*)\b",
    "sound_design": r"\b(?:саунд[\s-]?дизайн\w*|звуков\w*\s+дизайн\w*|дизайнер\w*\s+звука|sound design\w*|sound designer\w*)\b",
    "audio_post": r"\b(?:аудио[\s-]?постпродакшн\w*|пост[\s-]?продакшн\w*|audio post[\s-]?production|audio post)\b",
    "dialogue_cleanup": r"\b(?:чистк\w*\s+(?:звука|диалог\w*)|обработк\w*\s+диалог\w*|восстановлени\w*\s+(?:звука|аудио|дорожек)|dialogue cleanup|dialogue editing|dialogue restoration)\b",
    "foley_sfx": r"\b(?:фоли|foley|запис\w*\s+(?:шум\w*|звуков\w*|атмосфер\w*)|звуков\w*\s+эффект\w*|sound effects|sfx|ambience)\b",
    "mixing": r"\b(?:сведени\w*|микшировани\w*|mixing|mix engineer)\b",
    "mastering": r"\b(?:мастеринг\w*|mastering)\b",
    "voice_recording": r"\b(?:озвучк\w*|озвучани\w*|запис\w*\s+голос\w*|voice[\s-]?over|voiceover|voice recording|dubbing)\b",
    "audio_sync_conform": r"\b(?:синхронизац\w*\s+(?:звука|аудио|дорожек)|аудио[\s-]?конформ\w*|audio sync|audio conform|sync audio)\b",
    "composition": r"\b(?:композитор\w*|музык\w*\s+(?:к|для)\s+видео|music composition|composer|original music)\b",
}

AUDIO_REGEX = {
    name: re.compile(pattern, re.I)
    for name, pattern in AUDIO_PATTERNS.items()
}

REQUESTER_PATTERNS = [
    r"\b(?:ищу|ищем|ищет|ищут|нужен|нужна|нужно|нужны|требуется|требуются|приглашаем|нанимаем)\b",
    r"\b(?:looking for|need|needs|needed|seeking|hiring|we need|we are looking for)\b",
]

SELF_PROMO_PATTERNS = [
    r"\b(?:предлагаю|оказываю|выполняю)\s+(?:услуг\w*|работ\w*)",
    r"\b(?:мои услуги|портфолио|беру заказы|открыт\w*\s+к\s+заказам|есть свободн\w*\s+слот\w*)\b",
    r"\b(?:ищу|ищем)\s+(?:работу|заказ\w*|проект\w*|клиент\w*|подработк\w*|занятость)\b",
    r"\b(?:ищу проекты|ищу клиентов|ищу работу|в поиске проектов|available for work|available for hire|looking for clients|seeking projects|my services|hire me)\b",
    r"\b(?:я|мы)\s+(?:звукорежисс\w*|саунд[\s-]?дизайнер\w*|видеомонтаж\w*|монтажер\w*|композитор\w*)\b",
]

DIRECT_PARTNER_PATTERNS = [
    r"\b(?:ищу|ищем|ищет|ищут)\s+(?:партн[её]р\w*|подрядчик\w*)\b",
    r"\b(?:готовы|готов|открыты)\s+к\s+(?:сотрудничеств\w*|партн[её]рств\w*)",
    r"\b(?:предлагаем|предлагаю)\s+(?:сотрудничество|партн[её]рство)\b",
    r"\b(?:looking for|seeking)\s+(?:a\s+)?(?:production\s+)?partner\b",
    r"\bopen to (?:partnership|collaboration)\b",
]

NON_AUDIO_ROLE_PATTERNS = [
    r"\b(?:монтажер\w*|монтажёр\w*|видеомонтажер\w*|видеомонтажёр\w*|video editor|аниматор\w*|animator|моушн[\s-]?дизайнер\w*|motion designer|ретушер\w*|ретушёр\w*|ретушь|фотограф\w*|оператор\w*|smm|сторисмейкер\w*|актер\w*|актёр\w*|voice actor|дизайнер\w*)\b",
]

ADJACENT_AUDIO_PATTERNS = [
    r"\b(?:озвучк\w*|озвучани\w*|voice[\s-]?over|voiceover|саунд[\s-]?дизайн\w*|звуков\w*\s+оформлен\w*|sound design|audio post)\b",
    r"\b(?:музык\w*\s+(?:к|для)\s+видео|music for video|original music)\b",
]

SYSTEM_PATTERNS = [
    r"\b(?:приветствуем|добро пожаловать)\b.*\b(?:участник|групп|чат)\b",
    r"\b(?:joined the group|joined the channel|welcome to the group)\b",
]

INFO_PATTERNS = [
    r"\b(?:курс|обучение|вебинар|интенсив|урок|уроки|tutorial|training|webinar|free lesson)\b",
    r"\b(?:разберем|разберём|рассказываю|обзор|сравнение|мнение|объясняю|гайд)\b",
]


def _clean(text):
    text = (text or "").strip().lower().replace("ё", "е")
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"@\w+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _has(patterns, text):
    return any(re.search(p, text, re.I) for p in patterns)


def _audio_services(text):
    return [
        name for name, pattern in AUDIO_REGEX.items()
        if pattern.search(text)
    ]


def _result(category="irrelevant", score=0, confidence="none",
            priority="none", intent="none", direction="none",
            services=None, reasons=None, filter_reason=""):
    return {
        "version": VERSION,
        "category": category,
        "score": score,
        "confidence": confidence,
        "priority": priority,
        "commercial_intent": intent,
        "direction": direction,
        "services": services or [],
        "partner_roles": [],
        "matched_terms": services or [],
        "reasons": reasons or [],
        "filtered": category == "irrelevant",
        "filter_reason": filter_reason,
        "duplicate": False,
        "system_message": False,
    }


def classify_message(message, author="", source=""):
    """Classify a message by commercial intent and D.FIX relevance.

    author/source are retained for backward compatibility.
    They do not determine the category.
    """
    text = _clean(message)

    if not text:
        return _result(
            reasons=["Пустое сообщение"],
            filter_reason="Пустое сообщение",
        )

    if _has(SYSTEM_PATTERNS, text):
        result = _result(
            reasons=["Системное или приветственное сообщение"],
            filter_reason="Системное сообщение",
        )
        result["system_message"] = True
        return result

    services = _audio_services(text)

    requester = _has(REQUESTER_PATTERNS, text)
    self_promo = _has(SELF_PROMO_PATTERNS, text)
    direct_partner = _has(DIRECT_PARTNER_PATTERNS, text)
    non_audio_role = _has(NON_AUDIO_ROLE_PATTERNS, text)
    adjacent_audio = _has(ADJACENT_AUDIO_PATTERNS, text)
    info = _has(INFO_PATTERNS, text)

    # Прямой запрос на аудиоспециалиста — главный приоритет.
    if services and requester:
        return _result(
            category="order",
            score=92,
            confidence="high",
            priority="high",
            intent="seeking_provider",
            direction="client_seeking_audio_contractor",
            services=services,
            reasons=[
                "Автор ищет исполнителя",
                "Запрос относится к аудиоуслугам D.FIX",
            ],
        )

    # Прямое предложение партнёрства.
    if direct_partner and not self_promo:
        return _result(
            category="partner",
            score=82,
            confidence="high",
            priority="medium",
            intent="collaboration",
            direction="explicit_partner_search",
            services=services,
            reasons=["Есть прямое предложение или запрос на сотрудничество"],
        )

    # Самореклама и поиск работы исполнителем.
    if self_promo:
        return _result(
            services=services,
            reasons=["Автор рекламирует собственные услуги или ищет работу/заказы"],
            filter_reason="Самореклама или поиск работы исполнителем",
        )

    # Смежная задача: ищут не аудиоспециалиста, но отдельно присутствует звук.
    if requester and non_audio_role and adjacent_audio:
        return _result(
            category="adjacent_opportunity",
            score=38,
            confidence="low",
            priority="low",
            intent="seeking_adjacent_provider",
            direction="client_seeking_non_audio_contractor",
            services=services,
            reasons=[
                "Основная вакансия относится не к звуку",
                "В описании есть потенциальная отдельная аудиозадача",
            ],
        )

    # Потенциальный B2B-контакт. Одной профессии недостаточно.
    b2b_context = bool(re.search(
        r"\b(?:студи\w*|продакшн\w*|продюсер\w*|production company|"
        r"production studio|своя команда|собственная команда)\b",
        text, re.I
    ))
    soft_collaboration = bool(re.search(
        r"\b(?:открыты к сотрудничеству|открыт к сотрудничеству|"
        r"будем рады сотрудничеству|можем сотрудничать|"
        r"работаем с подрядчиками|собираем команду|набираем команду)\b",
        text, re.I
    ))
    team_signal = bool(re.search(
        r"\b(?:своя команда|собственная команда|собираю команду|"
        r"набираю команду|команда продакшна)\b",
        text, re.I
    ))

    if (b2b_context and soft_collaboration) or (team_signal and not requester):
        return _result(
            category="partner_candidate",
            score=48 if soft_collaboration else 32,
            confidence="medium" if soft_collaboration else "low",
            priority="low",
            intent="potential_b2b_contact",
            direction="potential_referral_or_subcontracting",
            services=services,
            reasons=[
                "Есть признаки потенциального B2B-контакта",
                "Прямого аудиозаказа пока нет",
            ],
        )

    if info:
        return _result(
            services=services,
            reasons=["Информационный или образовательный материал"],
            filter_reason="Информационный пост, не коммерческий запрос",
        )

    if requester and non_audio_role:
        return _result(
            services=services,
            reasons=["Ищут специалиста другой профессии"],
            filter_reason="Запрос не относится к услугам D.FIX",
        )

    if services:
        return _result(
            services=services,
            reasons=["Аудиоуслуги только упомянуты; поиска исполнителя нет"],
            filter_reason="Одного упоминания аудиотермина недостаточно",
        )

    if requester:
        return _result(
            reasons=["Есть поиск исполнителя, но аудиозадача не найдена"],
            filter_reason="Ищут специалиста вне аудионаправления",
        )

    return _result(
        reasons=["Не обнаружено коммерческого намерения, релевантного D.FIX"],
        filter_reason="Нет релевантного коммерческого запроса",
    )


def format_notification(message, result, author="", username="", source="", link=""):
    labels = {
        "order": "[ЗАКАЗ]",
        "partner": "[ПАРТНЁРСТВО]",
        "partner_candidate": "[ПОТЕНЦИАЛЬНЫЙ ПАРТНЁР]",
        "adjacent_opportunity": "[СМЕЖНАЯ ВОЗМОЖНОСТЬ]",
        "irrelevant": "[НЕ РЕЛЕВАНТНО]",
    }

    lines = [labels.get(result.get("category"), "[СООБЩЕНИЕ]")]

    if author:
        author_line = "Автор: " + author
        if username:
            author_line += " (@" + username.lstrip("@") + ")"
        lines.append(author_line)
    elif username:
        lines.append("Автор: @" + username.lstrip("@"))

    if source:
        lines.append("Источник: " + source)

    lines.append(
        "Релевантность: {}/100 · {} · приоритет: {}".format(
            result.get("score", 0),
            result.get("confidence", "none"),
            result.get("priority", "none"),
        )
    )

    if result.get("services"):
        lines.append("Аудионаправления: " + ", ".join(result["services"][:8]))

    if result.get("reasons"):
        lines.append("Основание: " + "; ".join(result["reasons"][:3]))

    excerpt = (message or "").strip()
    if len(excerpt) > 1800:
        excerpt = excerpt[:1797] + "..."

    if excerpt:
        lines.extend(["", excerpt])

    if link:
        lines.extend(["", link])

    return "\n".join(lines)
