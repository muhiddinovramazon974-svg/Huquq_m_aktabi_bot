
import asyncio
import os

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()

menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📚 Kurslar")],
        [KeyboardButton(text="👤 Profil"),
         KeyboardButton(text="ℹ️ Yordam")]
    ],
    resize_keyboard=True
)


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "🎓 HUQUQ MAKTABI botiga xush kelibsiz!\n\n"
        "Huquqiy bilimlaringizni biz bilan oshiring.",
        reply_markup=menu
    )


@dp.message(lambda message: message.text == "📚 Kurslar")
async def courses(message: Message):
    await message.answer(
        "📚 Kurslar bo‘limi tez orada ishga tushadi."
    )


@dp.message(lambda message: message.text == "👤 Profil")
async def profile(message: Message):
    await message.answer(
        f"👤 Ismingiz: {message.from_user.full_name}\n"
        f"🆔 ID: {message.from_user.id}"
    )


@dp.message(lambda message: message.text == "ℹ️ Yordam")
async def help_message(message: Message):
    await message.answer(
        "Savollar bo‘yicha administratorga murojaat qiling."
    )


async def main():
    if not TOKEN:
        raise ValueError("BOT_TOKEN kiritilmagan!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
