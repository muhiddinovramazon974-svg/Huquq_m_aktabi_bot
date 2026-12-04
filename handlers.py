from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

from keyboards import main_menu, grades_menu, back_menu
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
from tests_engine import get_user_test_statistics
from dashboard_services import get_top_students, get_user_certificates

router = Router()


# -------------------- UI yordamchilari --------------------

def progress_bar(percent: int, width: int = 10) -> str:
    percent = max(0, min(100, int(percent or 0)))
    filled = round(percent / 100 * width)
    return "▰" * filled + "▱" * (width - filled)


def courses_keyboard(courses):
    rows = []
    for course in courses:
        title = f"📚 {course.title}"
        rows.append([
            InlineKeyboardButton(
                text=title[:60],
                callback_data=f"course_{course.id}",
            )
        ])
    rows.append([
        InlineKeyboardButton(text="🏠 Asosiy menyu", callback_data="back_main")
    ])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def course_detail_keyboard(course, enrolled=False):
    rows = []
    if enrolled:
        rows.append([
            InlineKeyboardButton(
                text="▶️ O‘qishni davom ettirish",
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
            InlineKeyboardButton(text="💳 To‘lov haqida", callback_data="payments_info")
        ])
    rows.extend([
        [InlineKeyboardButton(text="⬅️ Kurslar", callback_data="back_courses")],
        [InlineKeyboardButton(text="🏠 Asosiy menyu", callback_data="back_main")],
    ])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def lessons_keyboard(lessons, course_id):
    rows = []
    for lesson in lessons:
        label = f"{lesson.lesson_number:02d}. {lesson.title}"
        rows.append([
            InlineKeyboardButton(
                text=("📖 " + label)[:60],
                callback_data=f"lesson_{lesson.id}",
            )
        ])
    rows.extend([
        [InlineKeyboardButton(text="📊 O‘zlashtirish", callback_data=f"course_progress_{course_id}")],
        [InlineKeyboardButton(text="⬅️ Kursga qaytish", callback_data=f"course_{course_id}")],
        [InlineKeyboardButton(text="🏠 Asosiy menyu", callback_data="back_main")],
    ])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def lesson_actions_keyboard(lesson_id, course_id):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Darsni tugatdim", callback_data=f"lesson_done_{lesson_id}")],
            [InlineKeyboardButton(text="📚 Barcha darslar", callback_data=f"course_lessons_{course_id}")],
        ]
    )


async def send_long_text(message, text, reply_markup=None):
    # Telegram xabar limiti 4096 belgi. Dars matni xavfsiz bo‘laklarga ajratiladi.
    limit = 3800
    parts = []
    remaining = text
    while remaining:
        if len(remaining) <= limit:
            parts.append(remaining)
            break
        split_at = remaining.rfind("\n", 0, limit)
        if split_at < limit // 2:
            split_at = limit
        parts.append(remaining[:split_at])
        remaining = remaining[split_at:].lstrip()
    if not parts:
        parts = ["Ma’lumot mavjud emas."]
    for index, part in enumerate(parts):
        await message.answer(
            part,
            reply_markup=reply_markup if index == len(parts) - 1 else None,
        )


async def show_courses(message, grade=None, free_only=False):
    courses = await get_published_courses(grade)
    if free_only:
        courses = [course for course in courses if course.is_free]
    if not courses:
        await message.answer(
            "Hozircha bu bo‘limda e’lon qilingan kurslar mavjud emas.",
            reply_markup=main_menu(),
        )
        return
    heading = "📖 BEPUL KURSLAR" if free_only else "📚 KURSLAR KATALOGI"
    await message.answer(
        f"{heading}\n━━━━━━━━━━━━━━━━━━\n"
        f"Topilgan kurslar: {len(courses)}\n\n"
        "Kurs haqida batafsil ma’lumot olish uchun tanlang:",
        reply_markup=courses_keyboard(courses),
    )


# -------------------- Start / bosh sahifa --------------------

@router.message(CommandStart())
async def start_handler(message: Message):
    try:
        user = await register_user(
            telegram_id=message.from_user.id,
            full_name=message.from_user.full_name,
            username=message.from_user.username,
        )
        await message.answer(
            "⚖️ HUQUQ PRO\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"Assalomu alaykum, {user.full_name}!\n\n"
            "Huquqiy bilimlaringizni tizimli rivojlantiring. "
            "Kurslarni o‘rganing, test topshiring va natijalaringizni kuzating.\n\n"
            "🎓 8–11-sinflar uchun kurslar\n"
            "🎯 Abituriyentlar uchun tayyorgarlik\n"
            "📖 Mavzulashtirilgan darslar\n"
            "📝 Test va imtihonlar\n"
            "🏆 Natijalar va reyting\n\n"
            "Boshlash uchun bo‘limni tanlang:",
            reply_markup=main_menu(),
        )
    except Exception as error:
        print(f"START XATOLIGI: {error}")
        await message.answer("Ro‘yxatdan o‘tishda xatolik yuz berdi. Keyinroq qayta urinib ko‘ring.")


# -------------------- Asosiy menyu --------------------

@router.message(F.text == "📚 Barcha kurslar")
async def all_courses_handler(message: Message):
    await show_courses(message)


@router.message(F.text == "🎓 Maktab kurslari")
async def school_courses_handler(message: Message):
    await message.answer(
        "🎓 MAKTAB KURSLARI\n━━━━━━━━━━━━━━━━━━\n"
        "Kerakli sinfni tanlang:",
        reply_markup=grades_menu(),
    )


@router.message(F.text == "📝 Abituriyentlar")
async def applicant_handler(message: Message):
    await show_courses(message, "applicant")


@router.message(F.text == "📖 Bepul darslar")
async def free_lessons_handler(message: Message):
    await show_courses(message, free_only=True)


@router.callback_query(F.data.startswith("grade_"))
async def grade_handler(callback: CallbackQuery):
    grade = callback.data.removeprefix("grade_")
    await show_courses(callback.message, grade)
    await callback.answer()


@router.callback_query(F.data == "back_main")
async def back_main_handler(callback: CallbackQuery):
    await callback.message.answer("⚖️ HUQUQ PRO — asosiy menyu", reply_markup=main_menu())
    await callback.answer()


@router.callback_query(F.data == "back_courses")
async def back_courses_handler(callback: CallbackQuery):
    await show_courses(callback.message)
    await callback.answer()


# -------------------- Kurs tafsilotlari --------------------

@router.callback_query(F.data.regexp(r"^course_[0-9]+$"))
async def course_handler(callback: CallbackQuery):
    try:
        course_id = int(callback.data.removeprefix("course_"))
        course = await get_course(course_id)
        user = await get_user(callback.from_user.id)
        if course is None:
            await callback.answer("Kurs topilmadi.", show_alert=True)
            return
        if user is None:
            await callback.answer("Avval /start buyrug‘ini yuboring.", show_alert=True)
            return
        enrolled = await has_course_access(user.id, course.id)
        price = "Bepul" if course.is_free else f"{course.price:,}".replace(",", " ") + " so‘m"
        lessons = await get_course_lessons(course.id)
        description = (course.description or "Tavsif kiritilmagan.").strip()
        text = (
            f"📚 {course.title}\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            f"{description[:1800]}\n\n"
            f"🎓 Yo‘nalish: {course.grade}\n"
            f"📖 Darslar: {len(lessons)} ta\n"
            f"💳 Narxi: {price}\n"
            f"📌 Holat: {'Siz kursga yozilgansiz' if enrolled else 'Kurs ochiq'}"
        )
        await callback.message.edit_text(text, reply_markup=course_detail_keyboard(course, enrolled))
        await callback.answer()
    except Exception as error:
        print(f"KURS XATOLIGI: {error}")
        await callback.answer("Kursni ochishda xatolik yuz berdi.", show_alert=True)


@router.callback_query(F.data.startswith("course_enroll_"))
async def enroll_handler(callback: CallbackQuery):
    try:
        course_id = int(callback.data.removeprefix("course_enroll_"))
        user = await get_user(callback.from_user.id)
        if user is None:
            await callback.answer("Avval /start buyrug‘ini yuboring.", show_alert=True)
            return
        success, result_text = await enroll_user(user.id, course_id)
        await callback.message.answer(
            ("✅ " if success else "⚠️ ") + result_text,
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(
                    text="▶️ Darslarni boshlash" if success else "📚 Kurslarga qaytish",
                    callback_data=f"course_lessons_{course_id}" if success else "back_courses",
                )]
            ]) if success else None,
        )
        await callback.answer()
    except Exception as error:
        print(f"KURSGA YOZILISH XATOLIGI: {error}")
        await callback.answer("Kursga yozilishda xatolik yuz berdi.", show_alert=True)


# -------------------- Darslar --------------------

@router.callback_query(F.data.startswith("course_lessons_"))
async def course_lessons_handler(callback: CallbackQuery):
    try:
        course_id = int(callback.data.removeprefix("course_lessons_"))
        user = await get_user(callback.from_user.id)
        course = await get_course(course_id)
        if user is None or course is None:
            await callback.answer("Kurs yoki foydalanuvchi topilmadi.", show_alert=True)
            return
        if not await has_course_access(user.id, course_id):
            await callback.answer("Avval kursga yoziling.", show_alert=True)
            return
        lessons = await get_course_lessons(course_id)
        if not lessons:
            await callback.message.answer("Bu kursda hozircha darslar mavjud emas.")
            await callback.answer()
            return
        progress = await get_course_progress(user.id, course_id)
        await callback.message.edit_text(
            f"📖 {course.title}\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"📚 Jami darslar: {len(lessons)}\n"
            f"✅ Tugatilgan: {progress['completed']}\n"
            f"📈 O‘zlashtirish: {progress['percent']}%\n"
            f"{progress_bar(progress['percent'])}\n\n"
            "O‘qishni davom ettirish uchun mavzuni tanlang:",
            reply_markup=lessons_keyboard(lessons, course_id),
        )
        await callback.answer()
    except Exception as error:
        print(f"DARSLAR XATOLIGI: {error}")
        await callback.answer("Darslarni yuklashda xatolik yuz berdi.", show_alert=True)


@router.callback_query(F.data.regexp(r"^lesson_[0-9]+$"))
async def lesson_handler(callback: CallbackQuery):
    try:
        lesson_id = int(callback.data.removeprefix("lesson_"))
        user = await get_user(callback.from_user.id)
        lesson = await get_lesson(lesson_id)
        if user is None or lesson is None:
            await callback.answer("Dars topilmadi.", show_alert=True)
            return
        if not await has_course_access(user.id, lesson.course_id):
            await callback.answer("Ushbu darsga kirish uchun kursga yoziling.", show_alert=True)
            return
        course = await get_course(lesson.course_id)
        body = (
            f"⚖️ HUQUQ PRO | DARS\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"📚 {course.title if course else 'Kurs'}\n"
            f"📍 {lesson.lesson_number}-dars\n"
            f"⏱ {lesson.duration_minutes} daqiqa\n\n"
            f"{lesson.title}\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            f"{lesson.content or 'Dars mazmuni tez orada joylanadi.'}"
        )
        await send_long_text(
            callback.message,
            body,
            lesson_actions_keyboard(lesson.id, lesson.course_id),
        )
        await callback.answer()
    except Exception as error:
        print(f"DARS XATOLIGI: {error}")
        await callback.answer("Darsni ochishda xatolik yuz berdi.", show_alert=True)


@router.callback_query(F.data.startswith("lesson_done_"))
async def lesson_done_handler(callback: CallbackQuery):
    try:
        lesson_id = int(callback.data.removeprefix("lesson_done_"))
        user = await get_user(callback.from_user.id)
        if user is None:
            await callback.answer("Foydalanuvchi topilmadi.", show_alert=True)
            return
        if await complete_lesson(user.id, lesson_id):
            await callback.answer("Dars muvaffaqiyatli yakunlandi!", show_alert=True)
        else:
            await callback.answer("Darsni yakunlash imkoni bo‘lmadi.", show_alert=True)
    except Exception as error:
        print(f"DARS YAKUNLASH XATOLIGI: {error}")
        await callback.answer("Xatolik yuz berdi.", show_alert=True)


@router.callback_query(F.data.startswith("course_progress_"))
async def course_progress_handler(callback: CallbackQuery):
    try:
        course_id = int(callback.data.removeprefix("course_progress_"))
        user = await get_user(callback.from_user.id)
        if user is None:
            await callback.answer("Foydalanuvchi topilmadi.", show_alert=True)
            return
        progress = await get_course_progress(user.id, course_id)
        await callback.message.answer(
            "📊 KURS NATIJALARI\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            f"📖 Jami darslar: {progress['total']}\n"
            f"✅ Tugatilgan: {progress['completed']}\n"
            f"📈 Natija: {progress['percent']}%\n"
            f"{progress_bar(progress['percent'])}"
        )
        await callback.answer()
    except Exception as error:
        print(f"PROGRESS XATOLIGI: {error}")
        await callback.answer("Natijani olishda xatolik yuz berdi.", show_alert=True)


# -------------------- Shaxsiy kabinet --------------------

@router.message(F.text == "👤 Mening profilim")
async def profile_handler(message: Message):
    try:
        user = await get_user(message.from_user.id)
        if user is None:
            await message.answer("Avval /start buyrug‘ini yuboring.")
            return
        courses = await get_user_courses(user.id)
        stats = await get_user_test_statistics(user.id)
        total_lessons = 0
        completed_lessons = 0
        course_lines = []
        for course in courses:
            p = await get_course_progress(user.id, course.id)
            total_lessons += p["total"]
            completed_lessons += p["completed"]
            course_lines.append(
                f"• {course.title[:35]} — {p['percent']}%"
            )
        overall = round(completed_lessons / total_lessons * 100) if total_lessons else 0
        course_text = "\n".join(course_lines[:5]) if course_lines else "Hozircha kursga yozilmagansiz."
        await message.answer(
            "👤 SHAXSIY KABINET\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            f"👨‍🎓 Ism: {user.full_name}\n"
            f"🆔 ID: {user.telegram_id}\n"
            f"📚 Kurslar: {len(courses)} ta\n"
            f"📖 Tugatilgan darslar: {completed_lessons}/{total_lessons}\n"
            f"📈 Umumiy o‘zlashtirish: {overall}%\n"
            f"{progress_bar(overall)}\n\n"
            "📝 TEST NATIJALARI\n"
            f"Urinishlar: {stats['attempts']}\n"
            f"O‘rtacha natija: {stats['average_percentage']}%\n"
            f"Muvaffaqiyatli testlar: {stats['passed']}\n\n"
            "📘 KURSLARINGIZ\n"
            f"{course_text}",
            reply_markup=main_menu(),
        )
    except Exception as error:
        print(f"PROFIL XATOLIGI: {error}")
        await message.answer("Profilni yuklashda xatolik yuz berdi.")


# -------------------- Test natijalari / reyting --------------------

@router.message(F.text == "📊 Test natijalarim")
async def test_stats_handler(message: Message):
    user = await get_user(message.from_user.id)
    if user is None:
        await message.answer("Avval /start buyrug‘ini yuboring.")
        return
    stats = await get_user_test_statistics(user.id)
    await message.answer(
        "📊 TEST STATISTIKASI\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        f"📝 Jami urinishlar: {stats['attempts']}\n"
        f"✅ O‘tilgan testlar: {stats['passed']}\n"
        f"❌ Qayta tayyorlanish kerak: {stats['failed']}\n"
        f"📈 O‘rtacha natija: {stats['average_percentage']}%\n\n"
        "Natijalar har bir test yakunida avtomatik saqlanadi."
    )


@router.message(F.text == "📈 Testlar tarixi")
async def test_history_handler(message: Message):
    from tests_engine import get_test_history
    user = await get_user(message.from_user.id)
    if user is None:
        await message.answer("Avval /start buyrug‘ini yuboring.")
        return
    history = await get_test_history(user.id)
    if not history:
        await message.answer("📈 Hozircha test topshirmagansiz.")
        return
    lines = ["📈 TESTLAR TARIXI", "━━━━━━━━━━━━━━━━━━"]
    for index, item in enumerate(history[:10], 1):
        status = "✅ O‘tdi" if item.passed else "❌ O‘tmadi"
        lines.append(
            f"{index}. Test #{item.test_id} — {item.percentage}% | {status}"
        )
    await message.answer("\n".join(lines))


@router.message(F.text == "🏆 Reyting")
async def rating_handler(message: Message):
    try:
        top = await get_top_students(10)
        if not top:
            await message.answer(
                "🏆 HUQUQ PRO REYTINGI\n━━━━━━━━━━━━━━━━━━\n\n"
                "Hozircha reytingni shakllantirish uchun test natijalari yetarli emas."
            )
            return
        lines = ["🏆 HUQUQ PRO — TOP 10", "━━━━━━━━━━━━━━━━━━"]
        for index, item in enumerate(top, 1):
            medal = "🥇" if index == 1 else "🥈" if index == 2 else "🥉" if index == 3 else "🔹"
            lines.append(
                f"{medal} {index}. {item['full_name'][:25]}\n"
                f"   O‘rtacha: {item['average']}% | Testlar: {item['attempts']}"
            )
        await message.answer("\n\n".join(lines))
    except Exception as error:
        print(f"REYTING XATOLIGI: {error}")
        await message.answer("Reytingni yuklashda xatolik yuz berdi.")


@router.message(F.text == "📜 Sertifikatlar")
async def certificates_handler(message: Message):
    user = await get_user(message.from_user.id)
    if user is None:
        await message.answer("Avval /start buyrug‘ini yuboring.")
        return
    certificates = await get_user_certificates(user.id)
    if not certificates:
        await message.answer(
            "📜 SERTIFIKATLARIM\n━━━━━━━━━━━━━━━━━━\n\n"
            "Sizga hozircha sertifikat berilmagan. "
            "Kursni yakunlash va belgilangan talablarni bajarish orqali sertifikat olish imkoniyati ochiladi."
        )
        return
    lines = ["📜 SIZNING SERTIFIKATLARINGIZ", "━━━━━━━━━━━━━━━━━━"]
    for certificate, course_title in certificates:
        issued = certificate.issued_at.strftime("%d.%m.%Y") if certificate.issued_at else "—"
        lines.append(
            f"🎓 {course_title}\n"
            f"🔐 Kod: {certificate.certificate_code}\n"
            f"📅 Sana: {issued}"
        )
    await message.answer("\n\n".join(lines))


# -------------------- To‘lov / aloqa --------------------

@router.message(F.text == "💳 To‘lovlar")
async def payments_handler(message: Message):
    await message.answer(
        "💳 TO‘LOVLAR\n━━━━━━━━━━━━━━━━━━\n\n"
        "Pullik kurslar bo‘yicha to‘lov tartibi administrator orqali tasdiqlanadi. "
        "Bot hozircha avtomatik karta to‘lovini qabul qilmaydi."
    )


@router.callback_query(F.data == "payments_info")
async def payments_callback(callback: CallbackQuery):
    await callback.message.answer(
        "💳 To‘lov bo‘yicha ma’lumot olish uchun administrator bilan bog‘laning."
    )
    await callback.answer()


@router.message(F.text == "☎️ Aloqa")
async def contact_handler(message: Message):
    await message.answer(
        "☎️ ALOQA\n━━━━━━━━━━━━━━━━━━\n\n"
        "Savol yoki taklifingizni shu yerga yozib qoldiring. "
        "Administrator bilan bog‘lanish tartibi alohida sozlanadi."
    )


@router.message()
async def unknown_message_handler(message: Message):
    await message.answer(
        "Kerakli bo‘limni pastdagi menyudan tanlang yoki /start buyrug‘ini yuboring.",
        reply_markup=main_menu(),
    )
