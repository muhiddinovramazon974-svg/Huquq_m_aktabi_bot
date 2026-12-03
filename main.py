
import asyncio

from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from handlers import router
from database import engine, Base
import models


async def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN sozlanmagan!")

    if engine:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())

