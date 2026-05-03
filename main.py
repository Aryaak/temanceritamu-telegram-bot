import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import config
from database.database import init_db
from database.migrations import run_migrations
from handlers import common, private_chat, group_chat, donate
from utils.logger import setup_logging, info_logger, error_logger, event_logger

# Initialize Logging
setup_logging()

async def main():
    # Initialize DB
    await init_db()
    await run_migrations()

    # Initialize Storage for FSM
    if config.USE_REDIS:
        info_logger.info("Using RedisStorage for FSM")
        from aiogram.fsm.storage.redis import RedisStorage
        from redis.asyncio import Redis
        redis = Redis.from_url(config.REDIS_URL)
        storage = RedisStorage(redis)
    else:
        info_logger.info("Using MemoryStorage for FSM (Redis disabled)")
        storage = MemoryStorage()

    # Initialize Bot and Dispatcher
    bot = Bot(token=config.BOT_TOKEN.get_secret_value())
    dp = Dispatcher(storage=storage)

    # Register Routers
    dp.include_router(common.router)
    dp.include_router(donate.router)
    dp.include_router(private_chat.router)
    dp.include_router(group_chat.router)

    # Silence verbose library logs (SQLAlchemy & Aiogram)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("aiogram.event").setLevel(logging.WARNING)

    # Register Middlewares
    from middlewares.content_filter import ContentFilterMiddleware
    from middlewares.event_logger import EventLoggerMiddleware
    
    # Daftarkan logger secara spesifik ke pesan dan callback (tombol)
    dp.message.outer_middleware(EventLoggerMiddleware())
    dp.callback_query.outer_middleware(EventLoggerMiddleware())
    
    dp.message.middleware(ContentFilterMiddleware())

    # Global Error Handler
    from aiogram.types import ErrorEvent
    @dp.error()
    async def global_error_handler(event: ErrorEvent):
        error_logger.error(f"Update {event.update.update_id} caused error: {event.exception}", exc_info=True)

    # Start Polling
    info_logger.info("Bot is starting...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
