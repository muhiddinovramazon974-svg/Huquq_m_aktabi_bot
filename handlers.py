
from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.exceptions import TelegramBadRequest

from keyboards import main_menu, grades_menu
from services import (
    register_user,
    get_user,
    get_published_courses,
    get_course_lessons,
    get_course,
    enroll_user,
    has_course_access,
    complete_lesson,
)
from profile import get_profile, get_ranking

router = Router()


# ==========================================
# UMUMIY YORDAMCHI FUNKSIYALAR
# ==========================================

async def safe_answer(callback, text, alert=False):
    try:
        await callback.answer(text, show_alert=alert)
    except TelegramBadRequest:
        pass


async def find_user(telegram_id):
    return await get_user(telegram_id)


def course_buttons(courses):
    rows = []

    for course in courses:
        rows.append([
            InlineKeyboardButton(
                text=course.title[:60],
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


def lesson_buttons(lessons, course_id):
    rows = []

    for lesson in lessons:
        rows.append([
            InlineKeyboardButton(
                text=f"{lesson.lesson_number}. {lesson.title}"[:60],
                callback_data=f"lesson_{lesson.id}",
            )
        ])

    rows.append([
        InlineKeyboardButton(
            text="⬅️ Kurslar",
            callback_data=f"grade_back_{course_id}",
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=rows)


def lesson_action_buttons(lesson):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Darsni tugatdim",
                    callback_data=f"complete_{lesson.id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="⬅️ Kursga qaytish",
                    callback_data=f"grade_back_{lesson.course_id}",
                )
            ],
        ]
    )


async def show_grade_courses_message(message, grade):
    courses = await get_published_courses(grade)

    if not courses:
        await message.answer(
            "📚 Bu yo‘nalishda hozircha e'lon qilingan kurs mavjud emas."
        )
        return

    await message.answer(
        "📚 KERAKLI KURSNI TANLANG:",
        reply_markup=course_buttons(courses),
    )


# ==========================================
# START VA ASOSIY MENYU
# ==========================================

@router.message(CommandStart())
async def start(message: Message):
    try:
        await register_user(
            telegram_id=message.from_user.id,
            full_name=message.from_user.full_name,
            username=message.from_user.username,
        )

        await message.answer(
            "🎓 HUQUQ MAKTABI\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            "Huquqiy ta'lim platformasiga xush kelibsiz!\n\n"
            "📚 8–11-sinf o‘quv kurslari\n"
            "🎯 Abituriyentlar uchun tayyorgarlik\n"
            "⚖️ Huquqiy bilim va qonunchilik\n"
            "📝 Testlar va yakuniy imtihonlar\n"
            "🏆 Reyting va sertifikatlar\n"
            "👤 Shaxsiy kabinet\n\n"
            "Bilim — huquqiy ong — taraqqiyot.\n\n"
            "Kerakli bo‘limni tanlang:",
            reply_markup=main_menu(),
        )

    except Exception:
        await message.answer(
            "Platforma vaqtincha ma'lumotlar bazasiga ulana olmadi.\n"
            "Iltimos, keyinroq qayta urinib ko‘ring."
        )


# ==========================================
# KURSLAR
# ==========================================

@router.message(F.text.in_([
    "📚 Barcha kurslar",
    "🎓 Maktab kurslari",
]))
async def all_school_courses(message: Message):
    await message.answer(
        "🎓 O‘QUV YO‘NALISHINI TANLANG:",
        reply_markup=grades_menu(),
    )


@router.message(F.text == "📝 Abituriyentlar")
async def applicant_courses(message: Message):
    await show_grade_courses_message(message, "applicant")


@router.callback_query(
    F.data.regexp(r"^grade_(8|9|10|11|applicant)$")
)
async def choose_grade(callback: CallbackQuery):
    grade = callback.data.replace("grade_", "", 1)

    try:
        courses = await get_published_courses(grade)

        if not courses:
            await safe_answer(
                callback,
                "Bu yo‘nalishda kurslar hali e'lon qilinmagan.",
                True,
            )
            return

        await callback.message.edit_text(
            "📚 MAVJUD KURSLAR:\n\nKerakli kursni tanlang:",
            reply_markup=course_buttons(courses),
        )
        await safe_answer(callback, "Kurslar ochildi.")

    except Exception:
        await safe_answer(
            callback,
            "Kurslarni yuklashda xatolik yuz berdi.",
            True,
        )


@router.callback_query(F.data.startswith("course_"))
async def open_course(callback: CallbackQuery):
    try:
        course_id = int(callback.data.split("_", 1)[1])

        course = await get_course(course_id)

        if course is None or not course.is_published:
            await safe_answer(
                callback,
                "Kurs topilmadi yoki hali ochilmagan.",
                True,
            )
            return

        user = await find_user(callback.from_user.id)

        if user is None:
            await safe_answer(
                callback,
                "Avval /start buyrug‘ini bosing.",
                True,
            )
            return

        access = await has_course_access(user.id, course_id)

        if not access:
            if course.is_free:
                success, result_text = await enroll_user(
                    user.id,
                    course_id,
                )

                if not success:
                    await safe_answer(
                        callback,
                        result_text,
                        True,
                    )
                    return
            else:
                await callback.message.answer(
                    "💳 Ushbu kurs pullik.\n\n"
                    "Kursga kirish uchun rasmiy to‘lov tizimi "
                    "orqali to‘lov amalga oshirilishi kerak."
                )
                await safe_answer(callback)
                return

        lessons = await get_course_lessons(course_id)

        if not lessons:
            await callback.message.edit_text(
                f"📚 {course.title}\n\n"
                "Ushbu kursga darslar hali joylashtirilmagan.",
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[[
                        InlineKeyboardButton(
                            text="⬅️ Kurslarga qaytish",
                            callback_data="back_courses",
                        )
                    ]]
                ),
            )
            await safe_answer(callback)
            return

        await callback.message.edit_text(
            f"📚 {course.title}\n\n"
            f"{course.description or ''}\n\n"
            f"📖 Jami darslar: {len(lessons)}\n\n"
            "O‘rganish uchun darsni tanlang:",
            reply_markup=lesson_buttons(lessons, course_id),
        )

        await safe_answer(callback)

    except (ValueError, TypeError):
        await safe_answer(callback, "Noto‘g‘ri kurs raqami.", True)

    except Exception:
        await safe_answer(
            callback,
            "Kursni ochishda xatolik yuz berdi.",
            True,
        )


# ==========================================
# DARS TIZIMI
# ==========================================

@router.callback_query(F.data.startswith("lesson_"))
async def open_lesson(callback: CallbackQuery):
    try:
        lesson_id = int(callback.data.split("_", 1)[1])

        user = await find_user(callback.from_user.id)

        if user is None:
            await safe_answer(
                callback,
                "Avval /start buyrug‘ini bosing.",
                True,
            )
            return

        from content import get_student_lesson, format_lesson

        lesson = await get_student_lesson(user.id, lesson_id)

        if lesson is None:
            await safe_answer(
                callback,
                "Bu darsga kirish huquqingiz mavjud emas.",
                True,
            )
            return

        await callback.message.answer(
            format_lesson(lesson),
            reply_markup=lesson_action_buttons(lesson),
        )

        await safe_answer(callback)

    except (ValueError, TypeError):
        await safe_answer(callback, "Dars raqami noto‘g‘ri.", True)

    except Exception:
        await safe_answer(
            callback,
            "Darsni ochishda xatolik yuz berdi.",
            True,
        )


@router.callback_query(F.data.startswith("complete_"))
async def complete_lesson_handler(callback: CallbackQuery):
    try:
        lesson_id = int(callback.data.split("_", 1)[1])

        user = await find_user(callback.from_user.id)

        if user is None:
            await safe_answer(
                callback,
                "Foydalanuvchi topilmadi.",
                True,
            )
            return

        success = await complete_lesson(user.id, lesson_id)

        if success:
            await safe_answer(
                callback,
                "Dars muvaffaqiyatli bajarildi!",
                True,
            )
        else:
            await safe_answer(
                callback,
                "Darsni yakunlash amalga oshmadi.",
                True,
            )

    except (ValueError, TypeError):
        await safe_answer(callback, "Dars raqami noto‘g‘ri.", True)

    except Exception:
        await safe_answer(
            callback,
            "Darsni yakunlashda xatolik yuz berdi.",
            True,
        )


@router.callback_query(F.data.startswith("grade_back_"))
async def back_to_course(callback: CallbackQuery):
    try:
        course_id = int(callback.data.split("_", 2)[2])

        course = await get_course(course_id)

        user = await find_user(callback.from_user.id)

        if course is None or user is None:
            await safe_answer(
                callback,
                "Kurs yoki foydalanuvchi topilmadi.",
                True,
            )
            return

        access = await has_course_access(user.id, course_id)

        if not access:
            await safe_answer(
                callback,
                "Bu kursga kirish huquqingiz mavjud emas.",
                True,
            )
            return

        lessons = await get_course_lessons(course_id)

        await callback.message.edit_text(
            f"📚 {course.title}\n\n"
            f"📖 Jami darslar: {len(lessons)}\n\n"
            "Kerakli darsni tanlang:",
            reply_markup=lesson_buttons(lessons, course_id),
        )

        await safe_answer(callback)

    except (ValueError, TypeError):
        await safe_answer(callback, "Kurs raqami noto‘g‘ri.", True)

    except Exception:
        await safe_answer(
            callback,
            "Kursga qaytishda xatolik yuz berdi.",
            True,
        )


# ==========================================
# BEPUL KURSLAR
# ==========================================

@router.message(F.text == "📖 Bepul darslar")
async def free_courses(message: Message):
    try:
        courses = await get_published_courses()

        free_courses_list = [
            course for course in courses
            if course.is_free
        ]

        if not free_courses_list:
            await message.answer(
                "Hozircha bepul kurslar mavjud emas."
            )
            return

        await message.answer(
            "📖 BEPUL KURSLAR\n\n"
            "Quyidagi kurslardan birini tanlang:",
            reply_markup=course_buttons(free_courses_list),
        )

    except Exception:
        await message.answer(
            "Bepul kurslarni yuklashda xatolik yuz berdi."
        )


# ==========================================
# SHAXSIY KABINET
# ==========================================

@router.message(F.text == "👤 Mening profilim")
async def show_profile(message: Message):
    try:
        data = await get_profile(message.from_user.id)

        if data is None:
            await message.answer(
                "Profil topilmadi. Avval /start buyrug‘ini bosing."
            )
            return

        await message.answer(
            "👤 SHAXSIY KABINET\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            f"👤 Ism: {data['full_name']}\n"
            f"🎓 Sinf: {data['grade'] or 'Belgilanmagan'}\n"
            f"📚 Kurslar: {data['course_count']}\n"
            f"✅ Tugatilgan darslar: {data['completed_lessons']}\n"
            f"📝 Testlar: {data['test_attempts']}\n"
            f"📊 O‘rtacha natija: {data['average_score']}%\n"
            f"📜 Sertifikatlar: {data['certificates']}"
        )

    except Exception:
        await message.answer(
            "Profil ma'lumotlarini yuklashda xatolik yuz berdi."
        )


# ==========================================
# REYTING
# ==========================================

@router.message(F.text == "🏆 Reyting")
async def show_ranking(message: Message):
    try:
        ranking = await get_ranking()

        if not ranking:
            await message.answer(
                "🏆 Reyting hozircha shakllanmagan.\n"
                "Testlarni topshirganingizdan keyin natijalar ko‘rinadi."
            )
            return

        text = (
            "🏆 O‘QUVCHILAR REYTINGI\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
        )

        for index, student in enumerate(ranking, start=1):
            text += (
                f"{index}. {student['full_name']} — "
                f"{student['average_score']}%\n"
            )

        await message.answer(text)

    except Exception:
        await message.answer(
            "Reytingni yuklashda xatolik yuz berdi."
        )


# ==========================================
# TEST VA IMTIHONLAR
# ==========================================

@router.message(F.text == "⭐ Test va imtihon")
async def test_menu(message: Message):
    await message.answer(
        "⭐ TEST VA IMTIHONLAR\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "Bu bo‘limda quyidagi imkoniyatlar rejalashtirilgan:\n\n"
        "📝 Mavzulashtirilgan testlar\n"
        "📚 Aralash testlar\n"
        "🎓 Yakuniy imtihonlar\n"
        "📊 Natijalar va tahlil\n"
        "📈 Testlar tarixi\n\n"
        "Test topshirish interfeysi hali to‘liq ulanmagan."
    )


# ==========================================
# SERTIFIKATLAR
# ==========================================

@router.message(F.text == "📜 Sertifikatlar")
async def certificates_menu(message: Message):
    try:
        from certificates import get_user_certificates

        user = await find_user(message.from_user.id)

        if user is None:
            await message.answer(
                "Avval /start buyrug‘ini bosing."
            )
            return

        certificates = await get_user_certificates(user.id)

        if not certificates:
            await message.answer(
                "📜 Sizda hozircha sertifikat mavjud emas.\n\n"
                "Kurs talablarini bajarganingizdan keyin "
                "sertifikat olish imkoniyati ochiladi."
            )
            return

        text = "📜 SERTIFIKATLARINGIZ\n━━━━━━━━━━━━━━━━━━\n\n"

        for item in certificates:
            text += (
                f"🔖 Sertifikat kodi: {item.certificate_code}\n"
            )

        await message.answer(text)

    except Exception:
        await message.answer(
            "Sertifikatlarni yuklashda xatolik yuz berdi."
        )


# ==========================================
# TO‘LOVLAR
# ==========================================

@router.message(F.text == "💳 To‘lovlar")
async def payment_menu(message: Message):
    await message.answer(
        "💳 TO‘LOVLAR\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "Pullik kurslar uchun rasmiy to‘lov tizimi "
        "tayyorlanmoqda.\n\n"
        "Payme va Click integratsiyasi to‘liq tekshirilmaguncha "
        "ushbu bot orqali to‘lov qabul qilinmaydi."
    )


# ==========================================
# ALOQA
# ==========================================

@router.message(F.text == "☎️ Aloqa")
async def contact(message: Message):
    await message.answer(
        "☎️ HUQUQ MAKTABI — ALOQA\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "Platforma bo‘yicha savol va takliflaringizni "
        "administratorga yuborishingiz mumkin."
    )


# ==========================================
# ASOSIY MENYU VA ORQAGA QAYTISH
# ==========================================

@router.callback_query(F.data == "back_main")
async def back_main(callback: CallbackQuery):
    await callback.message.answer(
        "🏠 ASOSIY MENYU\n\n"
        "Kerakli bo‘limni tanlang:",
        reply_markup=main_menu(),
    )
    await safe_answer(callback)


@router.callback_query(F.data == "back_courses")
async def back_courses(callback: CallbackQuery):
    await callback.message.edit_text(
        "🎓 O‘QUV YO‘NALISHINI TANLANG:",
        reply_markup=grades_menu(),
    )
    await safe_answer(callback)
