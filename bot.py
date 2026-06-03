# -*- coding: utf-8 -*-

from telethon import TelegramClient, events
from telethon.errors import FloodWaitError, RPCError
import asyncio
import logging
import time
from collections import deque

# ─── Настройки ────────────────────────────────────────────────────────────────
API_ID = 29829466
API_HASH = "c95497b8e5c18c8c65ea53ee29320ba9"

# ID канала куда пересылать (добавь бота в канал как администратора)
# Формат: -1001234567890
TARGET_CHANNEL_ID = -1003766420603  # ← замени на ID своего канала

KEYWORDS = [
    "звукорежиссёр", "звукорежиссер", "звукорежиссура",
    "саунд-дизайн", "саунддизайн", "звуковой дизайн", "композитор",
    "музыка к видео", "озвучка", "дубляж", "закадровый", "чистка звука",
    "шумоподавление", "сведение", "мастеринг", "микширование", "звукомонтаж",
    "постпродакшн", "foley", "синхронизация звука", "сведение", "мастеринг", "звукореж", "озвучание", "дизайнер звука",
]
KEYWORDS_LOWER = [kw.lower() for kw in KEYWORDS]

# ─── Логирование ──────────────────────────────────────────────────────────────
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

# ─── Защита от дублей ─────────────────────────────────────────────────────────
sent_ids: deque = deque(maxlen=1000)

# ─── Клиент ───────────────────────────────────────────────────────────────────
client = TelegramClient(
    "session_name",
    API_ID,
    API_HASH,
    connection_retries=10,
    retry_delay=5,
    auto_reconnect=True,
)


def build_message_link(chat, message_id: int) -> str:
    """Формирует корректную ссылку на сообщение для любого типа чата."""
    if hasattr(chat, "username") and chat.username:
        return f"https://t.me/{chat.username}/{message_id}"

    chat_id_str = str(chat.id)
    if chat_id_str.startswith("-100"):
        peer_id = chat_id_str[4:]
    elif chat_id_str.startswith("-"):
        peer_id = chat_id_str[1:]
    else:
        peer_id = chat_id_str

    return f"https://t.me/c/{peer_id}/{message_id}"


@client.on(events.NewMessage(incoming=True))
async def handler(event) -> None:
    message = event.message

    if not message or not message.text:
        return

    # Игнорируем сообщения старше 5 минут
    if time.time() - message.date.timestamp() > 300:
        return

    # Защита от дублей
    if message.id in sent_ids:
        return

    # Ищем совпадение с ключевыми словами
    text_lower = message.text.lower()
    matched_keyword = next(
        (kw for kw in KEYWORDS_LOWER if kw in text_lower), None
    )
    if matched_keyword is None:
        return

    logger.info("Найдено «%s» в сообщении %d.", matched_keyword, message.id)

    try:
        chat = await event.get_chat()
        link = build_message_link(chat, message.id)
        chat_title = getattr(chat, "title", None) or getattr(chat, "username", "Личка")

        # Формируем красивое сообщение для канала
        text = (
            f"🔍 Ключевое слово: #{matched_keyword.replace(' ', '_')}\n"
            f"📢 Чат: {chat_title}\n"
            f"─────────────────\n"
            f"{message.text}\n"
            f"─────────────────\n"
            f"🔗 {link}"
        )

        await client.send_message(TARGET_CHANNEL_ID, text)

        sent_ids.append(message.id)
        logger.info("Переслано в канал: сообщение %d | %s", message.id, link)

    except FloodWaitError as e:
        wait = e.seconds + 5
        logger.warning("FloodWaitError: ждём %d сек.", wait)
        await asyncio.sleep(wait)

    except RPCError as e:
        logger.error("Telegram RPC ошибка для сообщения %d: %s", message.id, e)

    except Exception as e:
        logger.exception("Неожиданная ошибка при обработке сообщения %d: %s", message.id, e)


async def main() -> None:
    logger.info("Запуск клиента...")
    try:
        await client.start()
        logger.info("Бот запущен. Нажмите Ctrl+C для выхода.")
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
