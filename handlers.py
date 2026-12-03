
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
    get_course_lessons,
    get_course,
    enroll_user,
    has_course_access,
    complete_lesson,
    get_course_progress,
)
from profile import get_profile, get_ranking

router = Router()


def course_buttons(courses):
    rows = []

    for course in courses:
        rows.append([
            InlineKeyboardButton(
                text=course.title,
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
                text=f"{lesson.lesson_number}. {lesson.title}",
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


async def find_user(telegram_id):
    return await get_user(telegram_id)


@router.message(CommandStart())
async def start(message: Message):
    try:
        await register_user(
            telegram_id=message.from_user.id,
            full_name=message.from_user.full_name,
            username=message.from_user.username,
        )
    except Exception:
        await message.answer(
            "Platforma ma'lumotlar bazasi sozlanmoqda. "
            "Iltimos, keyinroq qayta urinib ko‘ring."
        )
        return

    await message.answer(
        "🎓 HUQUQ MAKTABI\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "Huquqiy ta'lim platformasiga xush kelibsiz!\n\n"
        "📚 8–11-sinf kurslari\n"
        "🎯 Abituriyentlar tayyorgarligi\n"
        "⚖️ Nazariya va qonunchilik\n"
        "📝 Testlar va imtihonlar\n"
        "🏆 Reyting va sertifikatlar\n\n"
        "Bilim — huquqiy ong — taraqqiyot.\n\n"
        "Kerakli bo‘limni tanlang:",
        reply_markup=main_menu(),
    )


@router.message(F.text == "📚 Barcha kurslar")
@router.message(F.text == "🎓 Maktab kurslari")
async def school_courses(message: Message):
    await message.answer(
        "🎓 KURS YO‘NALISHINI TANLANG:",
        reply_markup=grades_menu(),
    )


@router.message(F.text == "📝 Abituriyentlar")
async def applicants(message: Message):
    await show_grade_courses(message, "applicant")


async def show_grade_courses(message, grade):
    courses = await get_published_courses(grade)

    if not courses:
        await message.answer(
            "Bu yo‘nalishda hozircha e'lon qilingan kurs yo‘q."
        )
        return

    await message.answer(
        "📚 Mavjud kurslardan birini tanlang:",
        reply_markup=course_buttons(courses),
    )


@router.callback_query(F.data.startswith("grade_"))
async def choose_grade(callback: CallbackQuery):
    grade = callback.data.replace("grade_", "")

    if grade == "applicant":
        grade = "applicant"

    courses = await get_published_courses(grade)

    if not courses:
        await callback.answer(
            "Bu yo‘nalishda kurslar hali ochilmagan.",
            show_alert=True,
        )
        return

    await callback.message.edit_text(
        "📚 Mavjud kurslardan birini tanlang:",
        reply_markup=course_buttons(courses),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("course_"))
async def open_course(callback: CallbackQuery):
    course_id = int(callback.data.replace("course_", ""))

    course = await get_course(course_id)

    if course is None:
        await callback.answer("Kurs topilmadi.", show_alert=True)
        return

    user = await find_user(callback.from_user.id)

    if user is None:
        await callback.answer("Avval /start buyrug‘ini bosing.")
        return

    access = await has_course_access(user.id, course_id)

    if not access:
        if course.is_free:
            success, text = await enroll_user(user.id, course_id)

            if not success:
                await callback.answer(text, show_alert=True)
                return
        else:
            await callback.message.answer(
                "💳 Bu kurs pullik. To‘lov bo‘limi orqali "
                "rasmiy to‘lov amalga oshirilishi kerak."
            )
            await callback.answer()
            return

    lessons = await get_course_lessons(course_id)

    if not lessons:
        await callback.message.answer(
            "Bu kursga darslar hali joylashtirilmagan."
        )
        await callback.answer()
        return

    await callback.message.edit_text(
        f"📚 {course.title}\n\n"
        f"{course.description}\n\n"
        f"Jami darslar: {len(lessons)}\n"
        "Kerakli darsni tanlang:",
        reply_markup=lesson_buttons(lessons, course_id),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("lesson_"))
async def open_lesson(callback: CallbackQuery):
    lesson_id = int(callback.data.replace("lesson_", ""))

    user = await find_user(callback.from_user.id)

    if user is None:
        await callback.answer("Avval /start buyrug‘ini bosing.")
        return

    from content import get_student_lesson, format_lesson

    lesson = await get_student_lesson(user.id, lesson_id)

    if lesson is None:
        await callback.answer(
            "Darsga kirish huquqi mavjud emas.",
            show_alert=True,
        )
        return

    keyboard = InlineKeyboardMarkup(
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

    await callback.message.answer(
        format_lesson(lesson),
        reply_markup=keyboard,
    )
    await callback.answer()


@router.callback_query(F.data.startswith("complete_"))
async def mark_lesson_complete(callback: CallbackQuery):
    lesson_id = int(callback.data.replace("complete_", ""))

    user = await find_user(callback.from_user.id)

    if user is None:
        await callback.answer("Foydalanuvchi topilmadi.")
        return

    success = await complete_lesson(user.id, lesson_id)

    if success:
        await callback.answer(
            "Dars bajarilgan deb belgilandi!",
            show_alert=True,
        )
    else:
        await callback.answer(
            "Darsni belgilash amalga oshmadi.",
            show_alert=True,
        )


@router.callback_query(F.data.startswith("grade_back_"))
async def back_to_course(callback: CallbackQuery):
    course_id = int(callback.data.replace("grade_back_", ""))

    course = await get_course(course_id)

    if course is None:
        await callback.answer("Kurs topilmadi.")
        return

    lessons = await get_course_lessons(course_id)

    await callback.message.edit_text(
        f"📚 {course.title}\n\nDarsni tanlang:",
        reply_markup=lesson_buttons(lessons, course_id),
    )
    await callback.answer()


@router.callback_query(F.data == "back_main")
async def back_main(callback: CallbackQuery):
    await callback.message.answer(
        "Asosiy menyu:",
        reply_markup=main_menu(),
    )
    await callback.answer()


@router.message(F.text == "📖 Bepul darslar")
async def free_lessons(message: Message):
    courses = await get_published_courses()

    free_courses = [course for course in courses if course.is_free]

    if not free_courses:
        await message.answer("Hozircha bepul kurslar mavjud emas.")
        return

    await message.answer(
        "📖 BEPUL KURSLAR:",
        reply_markup=course_buttons(free_courses),
    )


@router.message(F.text == "👤 Mening profilim")
async def show_profile(message: Message):
    data = await get_profile(message.from_user.id)

    if data is None:
        await message.answer("Avval /start buyrug‘ini bosing.")
        return

    await message.answer(
        "👤 SHAXSIY KABINET\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        f"Ism: {data['full_name']}\n"
        f"Sinf: {data['grade'] or 'Belgilanmagan'}\n"
        f"Kurslar: {data['course_count']}\n"
        f"Tugatilgan darslar: {data['completed_lessons']}\n"
        f"Testlar: {data['test_attempts']}\n"
        f"O‘rtacha natija: {data['average_score']}%\n"
        f"Sertifikatlar: {data['certificates']}"
    )


@router.message(F.text == "🏆 Reyting")
async def rating(message: Message):
    ranking = await get_ranking()

    if not ranking:
        await message.answer("Reyting uchun natijalar hali mavjud emas.")
        return

    text = "🏆 O‘QUVCHILAR REYTINGI\n━━━━━━━━━━━━━━━━━━\n\n"

    for index, student in enumerate(ranking, start=1):
        text += (
            f"{index}. {student['full_name']} — "
            f"{student['average_score']}%\n"
        )

    await message.answer(text)


@router.message(F.text == "⭐ Test va imtihon")
async def tests(message: Message):
    await message.answer(
        "⭐ TEST VA IMTIHON\n\n"
        "Test tizimi uchun kursga yozilgan bo‘lishingiz kerak. "
        "Testlarni tanlash va topshirish interfeysi "
        "keyingi bosqichda ulanadi."
    )


@router.message(F.text == "📜 Sertifikatlar")
async def certificates(message: Message):
    from certificates import get_user_certificates

    user = await find_user(message.from_user.id)

    if user is None:
        await message.answer("Avval /start buyrug‘ini bosing.")
        return

    items = await get_user_certificates(user.id)

    if not items:
        await message.answer("Sizda hozircha sertifikat mavjud emas.")
        return

    text = "📜 SERTIFIKATLARINGIZ\n\n"

    for item in items:
        text += f"🔖 {item.certificate_code}\n"

    await message.answer(text)


@router.message(F.text == "💳 To‘lovlar")
async def payments(message: Message):
    await message.answer(
        "💳 TO‘LOVLAR\n\n"
        "Pullik kurslar uchun to‘lov tizimi tayyorlanmoqda. "
        "Rasmiy Payme va Click integratsiyasi tekshirilmaguncha "
        "bu yerda to‘lov qabul qilinmaydi."
    )


@router.message(F.text == "☎️ Aloqa")
async def contact(message: Message):
    await message.answer(
        "☎️ HUQUQ MAKTABI\n\n"
        "Ma'muriyat bilan bog‘lanish uchun administratorga murojaat qiling."
    )
