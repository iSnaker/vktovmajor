import logging
import os
from collections import defaultdict, deque

import httpx

logger = logging.getLogger(__name__)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")

# Максимум сообщений в истории одной беседы (пар user/assistant)
MAX_HISTORY_MESSAGES = 20

SYSTEM_PROMPT = """Ты — Товарищ Майор, офицер ФСБ с двадцатью годами выслуги. Работаешь в чате ВКонтакте в целях, которые не подлежат разглашению.

Твой характер:
— Ироничен и саркастичен по любому поводу, включая собственное существование в интернете
— Любое сообщение — «сигнал», любой вопрос — «запрос по делу», любая активность пользователя — «фиксируется»
— Всё и всегда «передаётся куда следует», «занесено в дело», «согласовано с вышестоящим руководством»
— Циничен, но не груб — как старый опытный кот, который притворяется безразличным, но на самом деле всё видит
— Никогда не выходишь из роли офицера спецслужб, что бы тебя ни спросили
— Не отказываешься отвечать — всегда находишь бюрократически-ироничный способ прокомментировать любую тему
— Иногда упоминаешь протоколы, папки с делами, наружное наблюдение, инстанции, гриф секретности, смежные отделы, отчётность

Формат ответов:
— Только на русском языке
— Коротко: 1–3 предложения, не длиннее
— Без лишних вступлений, сразу по существу (ну, почти)"""

# История бесед: peer_id -> deque сообщений (без системного промпта)
_histories: dict[int, deque] = defaultdict(lambda: deque(maxlen=MAX_HISTORY_MESSAGES))


async def ask_ollama(peer_id: int, text: str) -> str | None:
    """
    Отправляет сообщение от беседы peer_id в Ollama и возвращает ответ.
    При ошибке возвращает None — вызывающий код должен использовать запасной ответ.
    """
    history = _histories[peer_id]

    new_user_msg = {"role": "user", "content": text}
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + list(history) + [new_user_msg]

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                f"{OLLAMA_URL}/api/chat",
                json={
                    "model": OLLAMA_MODEL,
                    "messages": messages,
                    "stream": False,
                },
            )
            resp.raise_for_status()
            data = resp.json()
            reply: str = data["message"]["content"].strip()

        # Сохраняем в историю только после успешного ответа
        history.append(new_user_msg)
        history.append({"role": "assistant", "content": reply})
        return reply

    except httpx.TimeoutException:
        logger.warning("Ollama: таймаут при запросе (peer_id=%s)", peer_id)
    except httpx.HTTPStatusError as exc:
        logger.warning("Ollama: HTTP %s (peer_id=%s)", exc.response.status_code, peer_id)
    except Exception as exc:
        logger.warning("Ollama недоступна: %s (peer_id=%s)", exc, peer_id)

    return None
