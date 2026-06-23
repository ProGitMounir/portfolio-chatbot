import logging
import os

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request

from app.bot.dialogue_manager.dialogue_manager import DialogueManager
from app.dependencies import get_dialogue_manager
from .bot import TelegramReceiver

router = APIRouter(prefix="/telegram", tags=["telegram"])
logger = logging.getLogger(__name__)


@router.post("/webhook")
async def webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    dialogue_manager: DialogueManager = Depends(get_dialogue_manager),
):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise HTTPException(status_code=500, detail="TELEGRAM_BOT_TOKEN not configured")

    try:
        data = await request.json()
        message = data.get("message", {})
        chat_id = str(message.get("chat", {}).get("id", ""))
        text = message.get("text", "")

        if not chat_id or not text:
            return {"ok": True}

        receiver = TelegramReceiver(token, dialogue_manager)
        background_tasks.add_task(receiver.handle_message, chat_id, text)

        return {"ok": True}

    except Exception as e:
        logger.error(f"Error processing Telegram webhook: {str(e)}")
        raise HTTPException(status_code=500, detail="Error processing webhook")
