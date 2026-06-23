import logging
import os
from typing import Dict, Any

import aiohttp
from fastapi import HTTPException

from app.bot.dialogue_manager.dialogue_manager import DialogueManager
from app.bot.dialogue_manager.models import UserMessage

logger = logging.getLogger(__name__)

TELEGRAM_API_URL = "https://api.telegram.org/bot{token}/{method}"


class TelegramSender:
    def __init__(self, token: str):
        self.token = token

    async def send_message(self, chat_id: str, text: str):
        url = TELEGRAM_API_URL.format(token=self.token, method="sendMessage")
        payload = {"chat_id": chat_id, "text": text}

        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=payload) as response:
                if response.status != 200:
                    error_data = await response.json()
                    logger.error(f"Telegram send error: {error_data}")
                    raise HTTPException(status_code=500, detail="Failed to send Telegram message")
                return await response.json()

    async def send_lead_notification(self, lead: Dict[str, Any]):
        chat_id = os.getenv("TELEGRAM_CHAT_ID")
        text = (
            "🔔 Nouveau lead !\n"
            f"Nom : {lead.get('name', '...')}\n"
            f"Projet : {lead.get('project', '...')}\n"
            f"Budget : {lead.get('budget', '...')}\n"
            f"Délai : {lead.get('deadline', '...')}\n"
            f"Contact : {lead.get('contact', '...')}"
        )
        await self.send_message(chat_id, text)


class TelegramReceiver:
    def __init__(self, token: str, dialogue_manager: DialogueManager):
        self.sender = TelegramSender(token)
        self.dialogue_manager = dialogue_manager

    async def handle_message(self, chat_id: str, text: str):
        user_message = UserMessage(
            thread_id=chat_id,
            text=text,
            context={"channel": "telegram"},
        )
        new_state = await self.dialogue_manager.process(user_message)

        for message in new_state.bot_message:
            reply_text = message.get("text", "")
            if reply_text:
                await self.sender.send_message(chat_id, reply_text)
