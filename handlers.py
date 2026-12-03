
from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

router = Router()

menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📚 Barcha kurslar")],
        [KeyboardButton(text="🆓 Bepul kurslar")],
        [KeyboardButton(text="👤 Mening profilim")],
        [KeyboardButton(text="☎️ Aloqa")]
    ],
    resize_keyboard=True
)


@router.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "🎓 HUQUQ MAKTABI platformasiga xush kelibsiz!\n\n"
        "Bu yerda huquqiy bilimlarni o‘rganishingiz mumkin.",
        reply_markup=menu
    )


@router.message(F.text == "📚 Barcha kurslar")
async def all_courses(message: Message):
    await message.answer("📚 Barcha kurslar tez orada joylanadi.")


@router.message(F.text == "🆓 Bepul kurslar")
async def free_courses(message: Message):
    await message.answer("🆓 Bepul kurslar tez orada joylanadi.")


@router.message(F.text == "👤 Mening profilim")
async def profile(message: Message):
    await message.answer(
        f"👤 Ism: {message.from_user.full_name}\n"
        f"🆔 ID: {message.from_user.id}"
    )


@router.message(F.text == "☎️ Aloqa")
async def contact(message: Message):
    await message.answer(
        "Savollaringiz bo‘lsa, administratorga murojaat qiling."
    )
