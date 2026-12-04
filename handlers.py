
from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

from keyboards import main_menu, grades_menu
from services import (
    register_user,
    get_user,
    get_published_courses,
    get_course,
    get_course_lessons,
    get_lesson,
    enroll_user,
    has_course_access,
    complete_lesson,
    get_course_progress,
    get_user_courses,
)

router = Router()


# ==========================================
# KLAVIATURALAR
# ==========================================

def courses_keyboard(courses):
    rows = []

    for course in courses:
        rows.append([
            InlineKeyboardButton(
                text=f"📚 {course.title}"[:60],
                callback_data=f"course_{course.id}",
            )
        ])

    rows.append([
        InlineKeyboardButton(
            text="⬅️ Asosiy menyu",
            callback_data="back_main",
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=rows)


def course_detail_keyboard(course, enrolled=False):
    rows = []

    if enrolled:
        rows.append([
            InlineKeyboardButton(
                text="📖 Darslarni boshlash",
                callback_data=f"course_lessons_{course.id}",
            )
        ])
    elif course.is_free:
        rows.append([
            InlineKeyboardButton(
                text="✅ Bepul kursga yozilish",
                callback_data=f"course_enroll_{course.id}",
            )
        ])
    else:
        rows.append([
            InlineKeyboardButton(
                text="💳 To‘lov haqida",
                callback_data="payments_info",
            )
        ])

    rows.append([
        InlineKeyboardButton(
            text="⬅️ Kurslar",
            callback_data="back_courses",
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=rows)


def lessons_keyboard(lessons, course_id):
    rows = []

    for lesson in lessons:
        rows.append([
            InlineKeyboardButton(
                text=f"📖 {lesson.lesson_number}-dars: {lesson.title}"[:60],
                callback_data=f"lesson_{lesson.id}",
            )
        ])

    rows.append([
        InlineKeyboardButton(
            text="📊 O‘zlashtirish",
            callback_data=f"course_progress_{course_id}",
        )
    ])

    rows.append([
        InlineKeyboardButton(
            text="⬅️ Kursga qaytish",
            callback_data=f"course_{course_id}",
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=rows)


def lesson_actions_keyboard(lesson_id, course_id):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Darsni tugatdim",
                    callback_data=f"lesson_done_{lesson_id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="⬅️ Darslar ro‘yxati",
                    callback_data=f"course_lessons_{course_id}",
                )
            ],
        ]
    )


# ==========================================
# YORDAMCHI FUNKSIYALAR
# ==========================================

async def send_long_text(message, text, reply_markup=None):
    limit = 3900

    parts = [
        text[i:i + limit]
        for i in range(0, len(text), limit)
    ]

    if not parts:
        parts = ["Ma’lumot mavjud emas."]

    for index, part in enumerate(parts):
        if index == len(parts) - 1:
            await message.answer(
                part,
                reply_markup=reply_markup,
            )
        else:
            await message.answer(part)


async def show_courses(message, grade=None):
    courses = await get_published_courses(grade)

    if not courses:
        await message.answer(
            "Hozircha ushbu bo‘limda kurslar mavjud emas.",
            reply_markup=main_menu(),
        )
        return

    await message.answer(
        "📚 KURSLAR RO‘YXATI\n\n"
        "O‘rganmoqchi bo‘lgan kursingizni tanlang:",
        reply_markup=courses_keyboard(courses),
    )


# ==========================================
# START VA RO‘YXATDAN O‘TISH
# ==========================================

@router.message(CommandStart())
async def start_handler(message: Message):
    try:
        user = await register_user(
            telegram_id=message.from_user.id,
            full_name=message.from_user.full_name,
            username=message.from_user.username,
        )

        await message.answer(
            "🎓 HUQUQ MAKTABI BOTIGA XUSH KELIBSIZ!\n\n"
            f"Assalomu alaykum, {user.full_name}!\n\n"
            "Bu platformada siz:\n\n"
            "📚 Davlat va huquq asoslarini o‘rganasiz.\n"
            "📖 Mavzulashtirilgan darslarni o‘qiysiz.\n"
            "📝 Test va imtihonlarda qatnashasiz.\n"
            "📊 O‘zlashtirish darajangizni kuzatasiz.\n"
            "🏆 Bilimlaringizni mustahkamlaysiz.\n\n"
            "Kerakli bo‘limni tanlang:",
            reply_markup=main_menu(),
        )

    except Exception as error:
        print(f"START XATOLIGI: {error}")

        await message.answer(
            "Ro‘yxatdan o‘tishda xatolik yuz berdi.\n"
            "Iltimos, birozdan so‘ng qayta urinib ko‘ring."
        )


# ==========================================
# ASOSIY MENYU
# ==========================================

@router.message(F.text == "📚 Barcha kurslar")
async def all_courses_handler(message: Message):
    await show_courses(message)


@router.message(F.text == "🎓 Maktab kurslari")
async def school_courses_handler(message: Message):
    await message.answer(
        "🎓 MAKTAB KURSLARI\n\n"
        "O‘zingizga mos sinfni tanlang:",
        reply_markup=grades_menu(),
    )


@router.message(F.text == "📝 Abituriyentlar")
async def applicant_handler(message: Message):
    await show_courses(message, "applicant")


@router.message(F.text == "📖 Bepul darslar")
async def free_lessons_handler(message: Message):
    courses = await get_published_courses()

    free_courses = [
        course for course in courses
        if course.is_free
    ]

    if not free_courses:
        await message.answer(
            "Hozircha bepul kurslar mavjud emas."
        )
        return

    await message.answer(
        "📖 BEPUL DARSLAR\n\n"
        "O‘rganmoqchi bo‘lgan kursingizni tanlang:",
        reply_markup=courses_keyboard(free_courses),
    )


# ==========================================
# SINF TANLASH
# ==========================================

@router.callback_query(F.data.startswith("grade_"))
async def grade_handler(callback: CallbackQuery):
    grade = callback.data.replace("grade_", "")

    if grade == "applicant":
        await show_courses(
            callback.message,
            "applicant",
        )
    else:
        await show_courses(
            callback.message,
            grade,
        )

    await callback.answer()


@router.callback_query(F.data == "back_main")
async def back_main_handler(callback: CallbackQuery):
    await callback.message.answer(
        "Asosiy menyu:",
        reply_markup=main_menu(),
    )
    await callback.answer()


@router.callback_query(F.data == "back_courses")
async def back_courses_handler(callback: CallbackQuery):
    await show_courses(callback.message)
    await callback.answer()


# ==========================================
# KURS MA’LUMOTLARI
# ==========================================

@router.callback_query(F.data.startswith("course_"))
async def course_handler(callback: CallbackQuery):
    try:
        course_id = int(callback.data.split("_")[-1])

        course = await get_course(course_id)

        if course is None:
            await callback.answer(
                "Kurs topilmadi.",
                show_alert=True,
            )
            return

        user = await get_user(callback.from_user.id)

        if user is None:
            await callback.answer(
                "Avval /start buyrug‘ini yuboring.",
                show_alert=True,
            )
            return

        enrolled = await has_course_access(
            user.id,
            course.id,
        )

        text = (
            f"📚 {course.title}\n\n"
            f"{course.description}\n\n"
            f"🎓 Sinf: {course.grade}\n"
            f"💰 Narxi: "
            f"{'Bepul' if course.is_free else format(course.price, ',').replace(',', ' ' ) + ' so‘m'}\n\n"
        )

        if enrolled:
            text += "✅ Siz ushbu kursga yozilgansiz."
        elif course.is_free:
            text += "Kursga bepul yozilib, darslarni boshlashingiz mumkin."
        else:
            text += "Ushbu kurs pullik hisoblanadi."

        await callback.message.edit_text(
            text,
            reply_markup=course_detail_keyboard(
                course,
                enrolled,
            ),
        )

        await callback.answer()

    except Exception as error:
        print(f"KURS XATOLIGI: {error}")
        await callback.answer(
            "Kursni ochishda xatolik yuz berdi.",
            show_alert=True,
        )


# ==========================================
# KURSGA YOZILISH
# ==========================================

@router.callback_query(F.data.startswith("course_enroll_"))
async def enroll_handler(callback: CallbackQuery):
    try:
        course_id = int(callback.data.split("_")[-1])

        user = await get_user(callback.from_user.id)

        if user is None:
            await callback.answer(
                "Avval /start buyrug‘ini yuboring.",
                show_alert=True,
            )
            return

        success, result_text = await enroll_user(
            user.id,
            course_id,
        )

        await callback.message.answer(result_text)

        if success:
            await callback.message.answer(
                "Endi darslarni boshlashingiz mumkin.",
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [
                            InlineKeyboardButton(
                                text="📖 Darslarni boshlash",
                                callback_data=f"course_lessons_{course_id}",
                            )
                        ]
                    ]
                ),
            )

        await callback.answer()

    except Exception as error:
        print(f"KURSGA YOZILISH XATOLIGI: {error}")
        await callback.answer(
            "Kursga yozilishda xatolik yuz berdi.",
            show_alert=True,
        )


# ==========================================
# KURS DARSLARI
# ==========================================

@router.callback_query(F.data.startswith("course_lessons_"))
async def course_lessons_handler(callback: CallbackQuery):
    try:
        course_id = int(callback.data.split("_")[-1])

        user = await get_user(callback.from_user.id)

        if user is None:
            await callback.answer(
                "Foydalanuvchi topilmadi.",
                show_alert=True,
            )
            return

        access = await has_course_access(
            user.id,
            course_id,
        )

        if not access:
            await callback.answer(
                "Avval ushbu kursga yoziling.",
                show_alert=True,
            )
            return

        course = await get_course(course_id)
        lessons = await get_course_lessons(course_id)

        if course is None:
            await callback.answer(
                "Kurs topilmadi.",
                show_alert=True,
            )
            return

        if not lessons:
            await callback.message.answer(
                "Ushbu kursda hozircha darslar mavjud emas."
            )
            await callback.answer()
            return

        await callback.message.edit_text(
            f"📚 {course.title}\n\n"
            f"📖 Darslar soni: {len(lessons)}\n\n"
            "O‘rganmoqchi bo‘lgan darsingizni tanlang:",
            reply_markup=lessons_keyboard(
                lessons,
                course_id,
            ),
        )

        await callback.answer()

    except Exception as error:
        print(f"DARSLAR XATOLIGI: {error}")
        await callback.answer(
            "Darslarni yuklashda xatolik yuz berdi.",
            show_alert=True,
        )


# ==========================================
# DARSNI OCHISH
# ==========================================

@router.callback_query(F.data.startswith("lesson_"))
async def lesson_handler(callback: CallbackQuery):
    try:
        lesson_id = int(callback.data.split("_")[-1])

        user = await get_user(callback.from_user.id)
        lesson = await get_lesson(lesson_id)

        if user is None or lesson is None:
            await callback.answer(
                "Dars yoki foydalanuvchi topilmadi.",
                show_alert=True,
            )
            return

        access = await has_course_access(
            user.id,
            lesson.course_id,
        )

        if not access:
            await callback.answer(
                "Ushbu darsni o‘qish uchun kursga yoziling.",
                show_alert=True,
            )
            return

        text = (
            f"📖 {lesson.title}\n"
            f"━━━━━━━━━━━━━━━━━━\n\n"
            f"🎓 Dars raqami: {lesson.lesson_number}\n"
            f"⏱ Davomiyligi: {lesson.duration_minutes} daqiqa\n\n"
            f"{lesson.content}"
        )

        await send_long_text(
            callback.message,
            text,
            lesson_actions_keyboard(
                lesson.id,
                lesson.course_id,
            ),
        )

        await callback.answer()

    except Exception as error:
        print(f"DARSNI OCHISH XATOLIGI: {error}")
        await callback.answer(
            "Darsni ochishda xatolik yuz berdi.",
            show_alert=True,
        )


# ==========================================
# DARSNI YAKUNLASH
# ==========================================

@router.callback_query(F.data.startswith("lesson_done_"))
async def lesson_done_handler(callback: CallbackQuery):
    try:
        lesson_id = int(callback.data.split("_")[-1])

        user = await get_user(callback.from_user.id)

        if user is None:
            await callback.answer(
                "Foydalanuvchi topilmadi.",
                show_alert=True,
            )
            return

        success = await complete_lesson(
            user.id,
            lesson_id,
        )

        if success:
            await callback.answer(
                "Dars yakunlandi! Barakalla!",
                show_alert=True,
            )
        else:
            await callback.answer(
                "Darsni yakunlash imkoni bo‘lmadi.",
                show_alert=True,
            )

    except Exception as error:
        print(f"DARS YAKUNLASH XATOLIGI: {error}")
        await callback.answer(
            "Xatolik yuz berdi.",
            show_alert=True,
        )


# ==========================================
# O‘ZLASHTIRISH DARAJASI
# ==========================================

@router.callback_query(F.data.startswith("course_progress_"))
async def course_progress_handler(callback: CallbackQuery):
    try:
        course_id = int(callback.data.split("_")[-1])

        user = await get_user(callback.from_user.id)

        if user is None:
            await callback.answer(
                "Foydalanuvchi topilmadi.",
                show_alert=True,
            )
            return

        progress = await get_course_progress(
            user.id,
            course_id,
        )

        await callback.message.answer(
            "📊 KURSNI O‘ZLASHTIRISH NATIJASI\n\n"
            f"📖 Jami darslar: {progress['total']}\n"
            f"✅ Tugatilgan darslar: {progress['completed']}\n"
            f"📈 O‘zlashtirish: {progress['percent']}%"
        )

        await callback.answer()

    except Exception as error:
        print(f"O‘ZLASHTIRISH XATOLIGI: {error}")
        await callback.answer(
            "Natijani olishda xatolik yuz berdi.",
            show_alert=True,
        )


# ==========================================
# FOYDALANUVCHI PROFILI
# ==========================================

@router.message(F.text == "👤 Mening profilim")
async def profile_handler(message: Message):
    try:
        user = await get_user(message.from_user.id)

        if user is None:
            await message.answer(
                "Avval /start buyrug‘ini yuboring."
            )
            return

        courses = await get_user_courses(user.id)

        await message.answer(
            "👤 MENING PROFILIM\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            f"Ism: {user.full_name}\n"
            f"Telegram ID: {user.telegram_id}\n"
            f"Foydalanuvchi nomi: "
            f"@{user.username if user.username else 'mavjud emas'}\n"
            f"Holati: {'Faol' if user.is_active else 'Faol emas'}\n\n"
            f"📚 Yozilgan kurslar: {len(courses)}",
            reply_markup=main_menu(),
        )

    except Exception as error:
        print(f"PROFIL XATOLIGI: {error}")
        await message.answer(
            "Profilni yuklashda xatolik yuz berdi."
        )


# ==========================================
# QOLGAN BO‘LIMLAR
# ==========================================

@router.message(F.text == "🏆 Reyting")
async def rating_handler(message: Message):
    await message.answer(
        "🏆 HUQUQ MAKTABI REYTINGI\n\n"
        "Reyting tizimi tayyorlanmoqda.\n"
        "Faol o‘quvchilar va test natijalari asosida "
        "reyting shakllantiriladi."
    )


@router.message(F.text == "📜 Sertifikatlar")
async def certificates_handler(message: Message):
    await message.answer(
        "📜 SERTIFIKATLAR\n\n"
        "Sertifikat kursni muvaffaqiyatli yakunlagan "
        "o‘quvchilarga beriladi."
    )


@router.message(F.text == "💳 To‘lovlar")
async def payments_handler(message: Message):
    await message.answer(
        "💳 TO‘LOVLAR BO‘LIMI\n\n"
        "Kurslar narxi va to‘lov tartibi bo‘yicha "
        "administrator bilan bog‘laning."
    )


@router.callback_query(F.data == "payments_info")
async def payments_callback(callback: CallbackQuery):
    await callback.message.answer(
        "💳 To‘lovlar bo‘yicha ma’lumot olish uchun "
        "administrator bilan bog‘laning."
    )
    await callback.answer()


@router.message(F.text == "☎️ Aloqa")
async def contact_handler(message: Message):
    await message.answer(
        "☎️ ALOQA\n\n"
        "HUQUQ MAKTABI administratoriga murojaat "
        "qilish uchun bot orqali xabar qoldiring."
    )


# ==========================================
# NOTANISH BUYRUQ VA XABARLAR
# ==========================================

@router.message()
async def unknown_message_handler(message: Message):
    await message.answer(
        "Kerakli bo‘limni menyudan tanlang.",
        reply_markup=main_menu(),
    )
