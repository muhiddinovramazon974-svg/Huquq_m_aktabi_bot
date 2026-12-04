from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)


def main_menu():
    """HUQUQ PRO asosiy navigatsiyasi."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="📚 Barcha kurslar"),
                KeyboardButton(text="🎓 Maktab kurslari"),
            ],
            [
                KeyboardButton(text="📝 Abituriyentlar"),
                KeyboardButton(text="📖 Bepul darslar"),
            ],
            [
                KeyboardButton(text="⭐ Test va imtihon"),
                KeyboardButton(text="👤 Mening profilim"),
            ],
            [
                KeyboardButton(text="📈 Testlar tarixi"),
                KeyboardButton(text="📊 Test natijalarim"),
            ],
            [
                KeyboardButton(text="🏆 Reyting"),
                KeyboardButton(text="📜 Sertifikatlar"),
            ],
            [
                KeyboardButton(text="💳 To‘lovlar"),
                KeyboardButton(text="☎️ Aloqa"),
            ],
        ],
        resize_keyboard=True,
        one_time_keyboard=False,
        is_persistent=True,
        input_field_placeholder="HUQUQ PRO — bo‘limni tanlang",
    )


def grades_menu():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📘 8-sinf", callback_data="grade_8"),
                InlineKeyboardButton(text="📗 9-sinf", callback_data="grade_9"),
            ],
            [
                InlineKeyboardButton(text="📙 10-sinf", callback_data="grade_10"),
                InlineKeyboardButton(text="📕 11-sinf", callback_data="grade_11"),
            ],
            [
                InlineKeyboardButton(
                    text="🎯 Abituriyentlar",
                    callback_data="grade_applicant",
                )
            ],
            [
                InlineKeyboardButton(
                    text="🏠 Asosiy menyu",
                    callback_data="back_main",
                )
            ],
        ]
    )


def back_menu(callback_data="back_courses", label="⬅️ Ortga"):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=label, callback_data=callback_data)],
            [InlineKeyboardButton(text="🏠 Asosiy menyu", callback_data="back_main")],
        ]
    )


def confirm_menu():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Tasdiqlash", callback_data="confirm"),
                InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel"),
            ]
        ]
    )
