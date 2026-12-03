
from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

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

free_courses = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(
            text="📖 8-sinf — Davlat va huquq asoslari",
            callback_data="course_8"
        )]
    ]
)

lessons = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(
            text="1-dars. Shaxs tushunchasi",
            callback_data="lesson_1"
        )],
        [InlineKeyboardButton(
            text="2-dars. Davlat tushunchasi",
            callback_data="lesson_2"
        )],
        [InlineKeyboardButton(
            text="3-dars. Jamiyat tushunchasi",
            callback_data="lesson_3"
        )]
    ]
)


@router.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "🎓 HUQUQ MAKTABI platformasiga xush kelibsiz!\n\n"
        "Huquqiy bilimlaringizni biz bilan rivojlantiring!",
        reply_markup=menu
    )


@router.message(F.text == "📚 Barcha kurslar")
async def all_courses(message: Message):
    await message.answer(
        "📚 Barcha kurslar bo‘limi:",
        reply_markup=free_courses
    )


@router.message(F.text == "🆓 Bepul kurslar")
async def free_courses_handler(message: Message):
    await message.answer(
        "🆓 BEPUL KURSLAR\n\n"
        "Quyidagi kursni tanlang:",
        reply_markup=free_courses
    )


@router.callback_query(F.data == "course_8")
async def course_8(callback: CallbackQuery):
    await callback.message.answer(
        "📖 8-SINF — DAVLAT VA HUQUQ ASOSLARI\n\n"
        "Kursdagi darslar bilan tanishing:",
        reply_markup=lessons
    )
    await callback.answer()


@router.callback_query(F.data.startswith("lesson_"))
async def lesson_handler(callback: CallbackQuery):
    lesson_data = {
        "lesson_1": (
            "1-DARS. SHAXS TUSHUNCHASI\n\n"
            "Shaxs — jamiyatda muayyan ijtimoiy munosabatlarda "
            "ishtirok etadigan insondir.\n\n"
            "Inson biologik mavjudot bo‘lish bilan birga, "
            "jamiyatda tarbiya, ta’lim va muloqot orqali "
            "ijtimoiy xususiyatlarni ham egallaydi.\n\n"
            "Asosiy tushunchalar:\n"
            "• Inson\n"
            "• Shaxs\n"
            "• Fuqaro\n"
            "• Huquq va majburiyat"
        ),
        "lesson_2": (
            "2-DARS. DAVLAT TUSHUNCHASI\n\n"
            "Davlat — muayyan hududda jamiyatni boshqaruvchi, "
            "ommaviy hokimiyatga ega bo‘lgan siyosiy tashkilot.\n\n"
            "Davlatning asosiy belgilari:\n"
            "• Hudud\n"
            "• Aholi\n"
            "• Ommaviy hokimiyat\n"
            "• Suverenitet\n"
            "• Huquq tizimi"
        ),
        "lesson_3": (
            "3-DARS. JAMIYAT TUSHUNCHASI\n\n"
            "Jamiyat — tarixan shakllangan, o‘zaro munosabatlar "
            "va hamkorlik asosida yashaydigan insonlar birligidir.\n\n"
            "Jamiyatning asosiy sohalari:\n"
            "• Iqtisodiy soha\n"
            "• Ijtimoiy soha\n"
            "• Siyosiy soha\n"
            "• Ma’naviy soha"
        )
    }

    text = lesson_data.get(callback.data, "Dars topilmadi.")
    await callback.message.answer(text)
    await callback.answer()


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
