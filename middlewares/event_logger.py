from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from utils.logger import event_logger
from typing import Callable, Dict, Any, Awaitable

class EventLoggerMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Any, Dict[str, Any]], Awaitable[Any]],
        event: Any,
        data: Dict[str, Any]
    ) -> Any:
        user = data.get("event_from_user")
        user_id = user.id if user else "Unknown"
        username = user.username if user else "Unknown"

        if isinstance(event, Message):
            # Log pesan teks atau klik Reply Keyboard
            action = event.text or "[Media/Non-text]"
            event_logger.info(f"USER_ACTION: {user_id} (@{username}) -> Message: {action}")
        
        elif isinstance(event, CallbackQuery):
            # Log klik Inline Button (Callback Data)
            action = event.data
            event_logger.info(f"USER_ACTION: {user_id} (@{username}) -> Callback: {action}")

        return await handler(event, data)
