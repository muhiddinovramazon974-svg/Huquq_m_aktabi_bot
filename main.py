
import asyncio
import os

from aiohttp import web
from aiogram import Bot, Dispatcher

from config import BOT_TOKEN, validate_config
from handlers import router
from test_handlers import router as test_router
from database import (
    engine,
    init_database,
    close_database,
)
from seed import seed_courses
import models


async def health(request):
    return web.Response(
        text="HUQUQ MAKTABI ishlayapti!"
    )


async def main():
    validate_config()

    if engine is None:
        raise RuntimeError(
            "DATABASE_URL sozlanmagan. "
            "Avval PostgreSQL bazasini ulang."
        )

    await init_database()
    await seed_courses()

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    # Test routeri avval ulanadi
    dp.include_router(test_router)
    dp.include_router(router)

    app = web.Application()
    app.router.add_get("/", health)
    app.router.add_get("/health", health)

    runner = web.AppRunner(app)

    try:
        await runner.setup()

        port = int(os.getenv("PORT", "10000"))
        site = web.TCPSite(
            runner,
            "0.0.0.0",
            port
        )
        await site.start()

        print("HUQUQ MAKTABI ishga tushdi!")

        await dp.start_polling(bot)

    finally:
        await bot.session.close()
        await runner.cleanup()
        await close_database()


if __name__ == "__main__":
    asyncio.run(main())
