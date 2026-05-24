import asyncio
import logging

from vkbottle.bot import Bot

from config import load_settings
from database import GameDatabase
from handlers import register_handlers

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("vk-games-bot")


async def main() -> None:
    settings = load_settings()
    database = GameDatabase()
    await database.init()
    logger.info("База данных инициализирована: %s", database.path)

    bot = Bot(token=settings.token)
    register_handlers(bot)

    logger.info("Бот запущен (group_id=%s). Ожидание сообщений…", settings.group_id)
    await bot.run_polling()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Остановка бота")
