# -*- coding: utf-8 -*-
"""D.FIX Partner Monitor — Telethon + D.FIX Parser 0.1.0."""

import asyncio
import logging
import os
import time
from collections import deque

from telethon import TelegramClient, events
from telethon.errors import FloodWaitError, RPCError

from dfix_parser import classify_message, format_notification

# ---------------------------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------------------------
# Before deploying, copy API_ID and API_HASH from your current private bot.py
# into the two values below. Do not commit real credentials to GitHub.
API_ID = 29829466  # INSERT YOUR EXISTING API_ID LOCALLY
API_HASH = "c95497b8e5c18c8c65ea53ee29320ba9"

TARGET_CHANNEL_ID = -1003766420603

# Bothost keeps /app/data across container restarts.
DATA_DIR = os.getenv("DATA_DIR", "/app/data")
os.makedirs(DATA_DIR, exist_ok=True)
SESSION_PATH = os.path.join(DATA_DIR, "session_name")

KEYWORDS = [
    "звукорежиссёр", "звукорежиссер", "звукорежиссура",
    "саунд-дизайн", "саунддизайн", "звуковой дизайн", "композитор",
    "музыка к видео", "озвучка", "дубляж", "закадровый", "чистка звука",
    "шумоподавление", "сведение", "мастеринг", "микширование", "звукомонтаж",
    "постпродакшн", "foley", "синхронизация звука", "звукореж",
    "озвучание", "дизайнер звука",
]
KEYWORDS_LOWER = [kw.lower() for kw in KEYWORDS]

# ---------------------------------------------------------------------------
# LOGGING
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler("bot.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# DUPLICATE PROTECTION
# Message IDs are only unique within a chat, so keep (chat_id, message_id).
# ---------------------------------------------------------------------------
sent_ids = deque(maxlen=2000)
sent_id_set = set()


def remember_sent(key):
    if len(sent_ids) == sent_ids.maxlen:
        oldest = sent_ids[0]
        sent_id_set.discard(oldest)
    sent_ids.append(key)
    sent_id_set.add(key)


# ---------------------------------------------------------------------------
# TELETHON CLIENT
# ---------------------------------------------------------------------------
if not API_ID or API_HASH.startswith("INSERT_"):
    raise RuntimeError(
        "Set your existing API_ID and API_HASH in bot.py before deployment."
    )

client = TelegramClient(
    SESSION_PATH,
    API_ID,
    API_HASH,
    connection_retries=10,
    retry_delay=5,
    auto_reconnect=True,
)


def build_message_link(chat, message_id: int) -> str:
    """Build a Telegram message link for public and private chats."""
    if getattr(chat, "username", None):
        return f"https://t.me/{chat.username}/{message_id}"

    chat_id_str = str(chat.id)
    if chat_id_str.startswith("-100"):
        peer_id = chat_id_str[4:]
    elif chat_id_str.startswith("-"):
        peer_id = chat_id_str[1:]
    else:
        peer_id = chat_id_str
    return f"https://t.me/c/{peer_id}/{message_id}"


def get_author_name(sender):
    if not sender:
        return "", ""
    username = getattr(sender, "username", None) or ""
    first = getattr(sender, "first_name", None) or ""
    last = getattr(sender, "last_name", None) or ""
    title = getattr(sender, "title", None) or ""
    name = " ".join(x for x in (first, last) if x).strip() or title
    return name, username


@client.on(events.NewMessage(incoming=True))
async def handler(event) -> None:
    message = event.message

    if not message or not message.text:
        return

    # Ignore messages older than five minutes.
    if time.time() - message.date.timestamp() > 300:
        return

    chat_id = event.chat_id
    duplicate_key = (chat_id, message.id)
    if duplicate_key in sent_id_set:
        return

    # Keep legacy keyword detection so existing matches are not lost.
    text_lower = message.text.lower()
    matched_keyword = next(
        (kw for kw in KEYWORDS_LOWER if kw in text_lower), None
    )

    # Do not pass chat title or author to the classifier: only message content
    # should determine whether it is an order or a potential partner lead.
    result = classify_message(message.text)
    category = result.get("category", "irrelevant")

    # Legacy keyword matches continue to pass. The parser additionally detects
    # partner-only and order-only messages that the old keyword list missed.
    if matched_keyword is None and category not in ("order", "partner", "both"):
        return

    try:
        chat = await event.get_chat()
        link = build_message_link(chat, message.id)
        source = (
            getattr(chat, "title", None)
            or getattr(chat, "username", None)
            or "Личное сообщение"
        )

        sender = await event.get_sender()
        author, username = get_author_name(sender)

        notification = format_notification(
            message=message.text,
            result=result,
            author=author,
            username=username,
            source=source,
            link=link,
        )

        if matched_keyword:
            notification = (
                f"Ключевое слово: #{matched_keyword.replace(' ', '_')}\n"
                + notification
            )

        await client.send_message(TARGET_CHANNEL_ID, notification)
        remember_sent(duplicate_key)

        logger.info(
            "Переслано: category=%s score=%s chat_id=%s message_id=%s | %s",
            category,
            result.get("score", 0),
            chat_id,
            message.id,
            link,
        )

    except FloodWaitError as e:
        wait = e.seconds + 5
        logger.warning("FloodWaitError: ждём %d сек.", wait)
        await asyncio.sleep(wait)

    except RPCError as e:
        logger.error(
            "Telegram RPC ошибка для сообщения %d: %s", message.id, e
        )

    except Exception as e:
        logger.exception(
            "Неожиданная ошибка при обработке сообщения %d: %s",
            message.id,
            e,
        )


async def main() -> None:
    logger.info("Запуск клиента...")
    logger.info("Telethon session path: %s", SESSION_PATH)
    try:
        await client.start()
        logger.info("D.FIX Partner Monitor запущен.")
        await client.run_until_disconnected()
    except KeyboardInterrupt:
        logger.info("Остановлен пользователем.")
    except Exception as e:
        logger.exception("Критическая ошибка: %s", e)
    finally:
        logger.info("Завершение работы...")
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
