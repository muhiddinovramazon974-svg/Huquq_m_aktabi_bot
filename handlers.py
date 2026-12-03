
from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton
)

router = Router()

main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="📚 Barcha kurslar"),
            KeyboardButton(text="🎓 Maktab kurslari")
        ],
        [
            KeyboardButton(text="📝 Abituriyentlar"),
            KeyboardButton(text="📖 Bepul darslar")
        ],
        [
            KeyboardButton(text="⭐ Test va imtihon"),
            KeyboardButton(text="👤 Mening profilim")
        ],
        [
            KeyboardButton(text="🏆 Reyting"),
            KeyboardButton(text="☎️ Aloqa")
        ]
    ],
    resize_keyboard=True,
    input_field_placeholder="Kerakli bo‘limni tanlang..."
)


@router.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "🎓 HUQUQ MAKTABI\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "Huquqiy ta'lim platformasiga xush kelibsiz!\n\n"
        "📚 8–11-sinf o‘quvchilari\n"
        "🎯 Abituriyentlar\n"
        "⚖️ Huquqiy bilimlarni rivojlantirish\n\n"
        "Bilim — huquqiy ong — taraqqiyot.\n\n"
        "Quyidagi menyudan kerakli bo‘limni tanlang:",
        reply_markup=main_menu
    )


@router.message(F.text == "📚 Barcha kurslar")
async def all_courses(message: Message):
    await message.answer(
        "📚 BARCHA KURSLAR\n\n"
        "Maktab o‘quvchilari va abituriyentlar uchun "
        "kurslar shu bo‘limda joylashtiriladi."
    )


@router.message(F.text == "🎓 Maktab kurslari")
async def school_courses(message: Message):
    await message.answer(
        "🎓 MAKTAB KURSLARI\n\n"
        "8-sinf\n9-sinf\n10-sinf\n11-sinf"
    )


@router.message(F.text == "📝 Abituriyentlar")
async def applicants(message: Message):
    await message.answer(
        "📝 ABITURIYENTLAR\n\n"
        "Davlat va huquq asoslari fanidan "
        "imtihonga tayyorgarlik bo‘limi."
    )


@router.message(F.text == "📖 Bepul darslar")
async def free_lessons(message: Message):
    await message.answer(
        "📖 BEPUL DARSLAR\n\n"
        "Bepul o‘quv materiallari ushbu bo‘limda joylashtiriladi."
    )


@router.message(F.text == "⭐ Test va imtihon")
async def tests(message: Message):
    await message.answer(
        "⭐ TEST VA IMTIHON\n\n"
        "Mavzuli testlar va bilimni tekshirish tizimi."
    )


@router.message(F.text == "👤 Mening profilim")
async def profile(message: Message):
    await message.answer(
        f"👤 SHAXSIY PROFIL\n\n"
        f"Ism: {message.from_user.full_name}\n"
        f"Telegram ID: {message.from_user.id}\n\n"
        "O‘quv natijalari keyingi bosqichda qo‘shiladi."
    )


@router.message(F.text == "🏆 Reyting")
async def rating(message: Message):
    await message.answer(
        "🏆 O‘QUVCHILAR REYTINGI\n\n"
        "Reyting tizimi keyingi bosqichda ishga tushiriladi."
    )


@router.message(F.text == "☎️ Aloqa")
async def contact(message: Message):
    await message.answer(
        "☎️ ALOQA\n\n"
        "HUQUQ MAKTABI ma'muriyati bilan bog‘lanish."
    )
