
from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)


def main_menu():
    return ReplyKeyboardMarkup(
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
                KeyboardButton(text="📜 Sertifikatlar")
            ],
            [
                KeyboardButton(text="💳 To‘lovlar"),
                KeyboardButton(text="☎️ Aloqa")
            ]
        ],
        resize_keyboard=True,
        input_field_placeholder="Kerakli bo‘limni tanlang..."
    )


def grades_menu():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="8-sinf",
                    callback_data="grade_8"
                ),
                InlineKeyboardButton(
                    text="9-sinf",
                    callback_data="grade_9"
                )
            ],
            [
                InlineKeyboardButton(
                    text="10-sinf",
                    callback_data="grade_10"
                ),
                InlineKeyboardButton(
                    text="11-sinf",
                    callback_data="grade_11"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🎯 Abituriyentlar",
                    callback_data="grade_applicant"
                )
            ],
            [
                InlineKeyboardButton(
                    text="⬅️ Asosiy menyu",
                    callback_data="back_main"
                )
            ]
        ]
    )


def back_menu():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⬅️ Ortga",
                    callback_data="back_courses"
                )
            ]
        ]
    )


def confirm_menu():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Tasdiqlash",
                    callback_data="confirm"
                ),
                InlineKeyboardButton(
                    text="❌ Bekor qilish",
                    callback_data="cancel"
                )
            ]
        ]
    )
