from aiogram import BaseMiddleware
from aiogram.types import Message
from typing import Callable, Dict, Any, Awaitable
from utils.filter import content_filter

class ContentFilterMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        if event.text:
            violations = content_filter.get_violations(event.text)
            if violations:
                bad_words = ", ".join(set(violations))
                await event.answer(f"Pesanmu mengandung kata terlarang ({bad_words}) dan tidak dapat diproses.")
                return
        return await handler(event, data)
