
import asyncio
import os

from aiohttp import web
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from handlers import router
from database import engine, Base
import models


async def health(request):
    return web.Response(text="HUQUQ MAKTABI ishlayapti!")


async def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN sozlanmagan!")

    if engine:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    app = web.Application()
    app.router.add_get("/", health)
    app.router.add_get("/health", health)

    runner = web.AppRunner(app)
    await runner.setup()

    port = int(os.getenv("PORT", "10000"))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
        await runner.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
