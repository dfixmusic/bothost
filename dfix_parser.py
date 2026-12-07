# -*- coding: utf-8 -*-
"""D.FIX Partner Monitor heuristic parser; standard library only."""
import re
VERSION = "0.1.0"

ORDER = [
"ищу звукорежиссера","ищем звукорежиссера","нужен звукорежиссер","нужен звукоинженер",
"ищу саунд-дизайнера","ищем саунд-дизайнера","нужен саунд-дизайн","заказ на сведение",
"нужно сведение","нужен мастеринг","ищу композитора","нужен композитор",
"требуется озвучка","нужна чистка звука","обработка диалогов","звуковое оформление",
"ищу фрилансера по звуку","looking for a sound designer","need a sound designer",
"looking for a sound engineer","need a sound engineer","audio post production","audio post",
"need mixing","looking for a mixing engineer","need mastering","looking for a composer",
"need foley","dialogue cleanup","sound design needed","seeking audio editor"
]
PARTNER = [
"ищу монтажера","ищем монтажера","видеомонтажер","видеограф","режиссер","продюсер",
"постпродакшн","пост-продакшн","моушн-дизайнер","моушен-дизайнер",
"рекламное агентство","студия подкастов","разработка игр","геймдев",
"видеопродакшн","видео продакшн","ищу подрядчика","ищем подрядчика",
"video editor","videographer","film director","producer","post production",
"post-production","motion designer","advertising agency","podcast studio",
"game studio","game developer","video production","looking for a contractor",
"seeking a production partner"
]
SERVICES = [
"сведение","мастеринг","саунд-дизайн","звукорежиссер","звукоинженер","озвучка",
"чистка диалогов","обработка диалогов","фоли","композитор","mixing","mastering",
"sound design","audio post","foley","dialogue cleanup","sound engineer","composer","audio editing"
]
IRRELEVANT = ["курс","обучение","вебинар","интенсив","куплю курс","course","training","webinar","tutorial","free lesson"]

def _norm(s):
    s = (s or "").lower().replace("ё", "е")
    s = re.sub(r"https?://\S+", " ", s)
    s = re.sub(r"[^\w+#.-]+", " ", s, flags=re.UNICODE)
    return re.sub(r"\s+", " ", s).strip()

def _hits(text, terms):
    t = _norm(text)
    return [term for term in terms if _norm(term) in t]

def classify_message(message, author="", source=""):
    raw = (message or "").strip()
    combined = " ".join(x for x in (raw, author, source) if x)
    order_hits = _hits(combined, ORDER)
    partner_hits = _hits(combined, PARTNER)
    service_hits = _hits(raw, SERVICES)
    irrelevant_hits = _hits(raw, IRRELEVANT)
    oscore = min(100, len(order_hits) * 28 + (15 if service_hits else 0))
    pscore = min(100, len(partner_hits) * 24 + (12 if service_hits else 0))
    if irrelevant_hits and not order_hits and not partner_hits:
        category, score, confidence = "irrelevant", 0, "none"
    elif oscore >= 28 and pscore >= 24:
        category, score = "both", max(oscore, pscore)
        confidence = "high" if score >= 55 else "medium"
    elif oscore >= 28:
        category, score = "order", oscore
        confidence = "high" if score >= 55 else "medium"
    elif pscore >= 24:
        category, score = "partner", pscore
        confidence = "high" if score >= 48 else "medium"
    elif service_hits:
        category, score, confidence = "order", 15, "low"
    else:
        category, score, confidence = "irrelevant", 0, "none"
    reasons = []
    if order_hits: reasons.append("Найдены признаки прямого заказа")
    if partner_hits: reasons.append("Найдены признаки потенциального партнёра")
    if service_hits: reasons.append("Упомянуты релевантные аудиоуслуги")
    if irrelevant_hits: reasons.append("Есть образовательный/информационный маркер")
    return {
        "version": VERSION, "category": category, "score": int(score),
        "confidence": confidence, "services": service_hits,
        "partner_roles": partner_hits,
        "matched_terms": list(dict.fromkeys(order_hits + partner_hits)),
        "reasons": reasons, "filtered": category == "irrelevant",
        "filter_reason": "Не найдено достаточных признаков заказа или партнёрства" if category == "irrelevant" else ""
    }

def format_notification(message, result, author="", username="", source="", link=""):
    labels = {"order":"[ЗАКАЗ]", "partner":"[ПАРТНЁР]", "both":"[ЗАКАЗ + ПАРТНЁР]", "irrelevant":"[НЕ РЕЛЕВАНТНО]"}
    lines = [labels.get(result.get("category"), "[СООБЩЕНИЕ]")]
    if author:
        lines.append("Автор: " + author + ((" (@" + username.lstrip("@") + ")") if username else ""))
    elif username:
        lines.append("Автор: @" + username.lstrip("@"))
    if source: lines.append("Источник: " + source)
    lines.append("Релевантность: {}/100 · {}".format(result.get("score", 0), result.get("confidence", "none")))
    if result.get("services"): lines.append("Услуги: " + ", ".join(result["services"][:8]))
    if result.get("partner_roles"): lines.append("Роли: " + ", ".join(result["partner_roles"][:8]))
    excerpt = (message or "").strip()
    if len(excerpt) > 1800: excerpt = excerpt[:1797] + "..."
    if excerpt: lines.extend(["", excerpt])
    if link: lines.extend(["", link])
    return "\n".join(lines)
