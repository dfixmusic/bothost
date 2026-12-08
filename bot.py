
# -*- coding: utf-8 -*-
"""
D.FIX Partner Monitor
Telethon + D.FIX Parser
"""

import asyncio
import logging
import os
import time
from collections import deque

from telethon import TelegramClient, events
from telethon.errors import FloodWaitError, RPCError

from dfix_parser import (
    VERSION,
    classify_message,
    format_notification,
)

# ---------------------------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------------------------

# Telegram API credentials задаются через переменные окружения Bothost.
API_ID_RAW = os.getenv("API_ID", "").strip()
API_HASH = os.getenv("API_HASH", "").strip()

try:
    API_ID = int(API_ID_RAW) if API_ID_RAW else 0
except ValueError:
    raise RuntimeError("API_ID должен быть числом.")

TARGET_CHANNEL_ID = -1003766420603

# Постоянное хранилище Bothost.
DATA_DIR = os.getenv('DATA_DIR', '/app/data')
os.makedirs(DATA_DIR, exist_ok=True)

SESSION_PATH = os.path.join(DATA_DIR, "session_name")

# Пересылаем только коммерчески значимые категории.
ALLOWED_CATEGORIES = {
    "order",
    "partner",
    "partner_candidate",
    "adjacent_opportunity",
}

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

if not API_ID or not API_HASH:
    raise RuntimeError(
        "Не заданы API_ID и API_HASH в переменных окружения Bothost."
    )

client = TelegramClient(
    SESSION_PATH,
    API_ID,
    API_HASH,
    connection_retries=10,
    retry_delay=5,
    auto_reconnect=True,
)


# ---------------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------------

def build_message_link(chat, message_id):
    """Создать ссылку на сообщение в публичном или приватном чате."""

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

    name = " ".join(
        x for x in (first, last) if x
    ).strip() or title

    return name, username


# ---------------------------------------------------------------------------
# MESSAGE HANDLER
# ---------------------------------------------------------------------------

@client.on(events.NewMessage(incoming=True))
async def handler(event):

    message = event.message

    if not message or not message.text:
        return

    # Не обрабатываем сообщения старше пяти минут.
    if time.time() - message.date.timestamp() > 300:
        return

    chat_id = event.chat_id
    duplicate_key = (chat_id, message.id)

    if duplicate_key in sent_id_set:
        return

    # Классификация сообщения.
    result = classify_message(message.text)

    category = result.get("category", "irrelevant")

    # Системные сообщения не отправляем.
    if result.get("system_message"):
        logger.info(
            "Системное сообщение пропущено: "
            "chat_id=%s message_id=%s",
            chat_id,
            message.id,
        )
        return

    # Нерелевантные сообщения не отправляем.
    if category not in ALLOWED_CATEGORIES:
        logger.info(
            "Пропущено: category=%s score=%s "
            "chat_id=%s message_id=%s",
            category,
            result.get("score", 0),
            chat_id,
            message.id,
        )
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

        # Parser 0.2.1 принимает author, source и link,
        # но не принимает отдельный аргумент username.
        if username:
            if author:
                author = f"{author} (@{username})"
            else:
                author = f"@{username}"

        notification = format_notification(
            message=message.text,
            result=result,
            author=author,
            source=source,
            link=link,
        )

        await client.send_message(
            TARGET_CHANNEL_ID,
            notification,
        )

        remember_sent(duplicate_key)

        logger.info(
            "Переслано: category=%s score=%s priority=%s "
            "chat_id=%s message_id=%s | %s",
            category,
            result.get("score", 0),
            result.get("priority", "none"),
            chat_id,
            message.id,
            link,
        )

    except FloodWaitError as e:
        wait = e.seconds + 5

        logger.warning(
            "FloodWaitError: ждём %d сек.",
            wait,
        )

        await asyncio.sleep(wait)

    except RPCError as e:
        logger.error(
            "Telegram RPC ошибка для сообщения %d: %s",
            message.id,
            e,
        )

    except Exception as e:
        logger.exception(
            "Ошибка при обработке сообщения %d: %s",
            message.id,
            e,
        )


# ---------------------------------------------------------------------------
# STARTUP
# ---------------------------------------------------------------------------

async def main():

    logger.info(
        "Запуск D.FIX Partner Monitor Parser %s...",
        VERSION,
    )

    logger.info(
        "Telethon session path: %s",
        SESSION_PATH,
    )

    try:
        await client.start()

        logger.info(
            "D.FIX Partner Monitor %s запущен.",
            VERSION,
        )

        await client.run_until_disconnected()

    except KeyboardInterrupt:
        logger.info("Остановлен пользователем.")

    except Exception as e:
        logger.exception(
            "Критическая ошибка: %s",
            e,
        )

    finally:
        logger.info("Завершение работы...")
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
