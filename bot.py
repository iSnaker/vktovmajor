import asyncio
import logging
import os
import re

from dotenv import load_dotenv
from vkbottle.bot import Bot, Message
from vkbottle import GroupEventType, BaseStateGroup
from vkbottle.dispatch.rules.base import CommandRule

from ollama_client import ask_ollama
from responses import get_response

load_dotenv()

TOKEN = os.environ["VK_TOKEN"]
GROUP_ID = int(os.environ["VK_GROUP_ID"])

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

bot = Bot(token=TOKEN)


def strip_mention(text: str, screen_name: str) -> str:
    """Убирает упоминание бота из начала текста."""
    # Убираем [club123456|@tovmajor] или @tovmajor в начале
    text = re.sub(r'^\[club\d+\|[^\]]+\]\s*', '', text)
    text = re.sub(rf'^@{re.escape(screen_name)}\s*', '', text, flags=re.IGNORECASE)
    return text.strip()


@bot.on.chat_message()
async def handle_chat_message(message: Message):
    """Обрабатывает сообщения в беседах, где упомянут бот."""
    if not message.text:
        return

    # Проверяем упоминание бота в тексте
    # VK передаёт упоминание в формате [clubXXXXXX|текст]
    mention_pattern = rf'\[club{GROUP_ID}\|[^\]]+\]'
    screen_name_pattern = r'@tovmaijor'

    has_mention = (
        re.search(mention_pattern, message.text, re.IGNORECASE)
        or re.search(screen_name_pattern, message.text, re.IGNORECASE)
    )

    if not has_mention:
        return

    # Чистим текст от упоминания
    clean_text = re.sub(mention_pattern, '', message.text, flags=re.IGNORECASE)
    clean_text = re.sub(screen_name_pattern, '', clean_text, flags=re.IGNORECASE)
    clean_text = clean_text.strip()

    reply = await ask_ollama(message.peer_id, clean_text) or get_response(clean_text)
    logger.info("Ответ на сообщение от %s: %s", message.from_id, reply)

    await message.answer(reply)


@bot.on.private_message()
async def handle_private_message(message: Message):
    """Обрабатывает личные сообщения боту."""
    clean_text = (message.text or "").strip()
    reply = await ask_ollama(message.peer_id, clean_text) or get_response(clean_text)
    logger.info("ЛС от %s: %s", message.from_id, reply)
    await message.answer(reply)


if __name__ == "__main__":
    logger.info("Товарищ Майор заступил на дежурство.")
    bot.run_forever()
