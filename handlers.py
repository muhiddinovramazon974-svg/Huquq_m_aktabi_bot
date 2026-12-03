
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.exceptions import TelegramBadRequest

from sqlalchemy import select

from keyboards import main_menu, grades_menu
from database import SessionLocal
from models import Course, Lesson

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

from admin import (
    check_admin,
    get_dashboard_stats,
    get_all_courses,
    create_course,
    add_lesson,
    publish_course,
    publish_lesson,
)


router = Router()


# ==========================================
# ADMINISTRATOR HOLATLARI
# ==========================================

class AdminStates(StatesGroup):
    course_title = State()
    course_description = State()
    course_grade = State()
    course_price = State()

    lesson_title = State()
    lesson_number = State()
    lesson_content = State()


# ==========================================
# UMUMIY YORDAMCHI FUNKSIYALAR
# ==========================================

async def safe_answer(callback, text=None, alert=False):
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


async def show_grade_courses_message(message: Message, grade: str):
    courses = await get_published_courses(grade)

    if not courses:
        await message.answer(
            "📚 Bu yo‘nalishda hozircha e’lon qilingan kurs mavjud emas."
        )
        return

    await message.answer(
        "📚 KERAKLI KURSNI TANLANG:",
        reply_markup=course_buttons(courses),
    )


async def admin_check_message(message: Message) -> bool:
    if not check_admin(message.from_user.id):
        await message.answer("⛔ Sizda administrator huquqi mavjud emas.")
        return False

    return True


async def admin_check_callback(callback: CallbackQuery) -> bool:
    if not check_admin(callback.from_user.id):
        await safe_answer(
            callback,
            "⛔ Administrator huquqi mavjud emas.",
            True,
        )
        return False

    return True


# ==========================================
# ADMIN PANEL MENYUSI
# ==========================================

def admin_menu_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📊 Statistika",
                    callback_data="admin_stats",
                )
            ],
            [
                InlineKeyboardButton(
                    text="➕ Kurs yaratish",
                    callback_data="admin_create_course",
                )
            ],
            [
                InlineKeyboardButton(
                    text="📚 Kurslar ro‘yxati",
                    callback_data="admin_courses",
                )
            ],
            [
                InlineKeyboardButton(
                    text="➕ Dars qo‘shish",
                    callback_data="admin_add_lesson",
                )
            ],
            [
                InlineKeyboardButton(
                    text="📢 Kursni e’lon qilish",
                    callback_data="admin_publish_courses",
                )
            ],
            [
                InlineKeyboardButton(
                    text="📖 Darsni e’lon qilish",
                    callback_data="admin_publish_lessons",
                )
            ],
            [
                InlineKeyboardButton(
                    text="❌ Panelni yopish",
                    callback_data="admin_close",
                )
            ],
        ]
    )


async def show_admin_panel(message: Message):
    await message.answer(
        "🛠 HUQUQ MAKTABI — ADMIN PANEL\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "Kerakli boshqaruv bo‘limini tanlang:",
        reply_markup=admin_menu_keyboard(),
    )


@router.message(Command("admin"))
async def admin_command(message: Message, state: FSMContext):
    if not await admin_check_message(message):
        return

    await state.clear()
    await show_admin_panel(message)


@router.callback_query(F.data == "admin_close")
async def admin_close(callback: CallbackQuery):
    if not await admin_check_callback(callback):
        return

    await callback.message.edit_text("Admin panel yopildi.")
    await safe_answer(callback)


@router.callback_query(F.data == "admin_stats")
async def admin_statistics(callback: CallbackQuery):
    if not await admin_check_callback(callback):
        return

    try:
        stats = await get_dashboard_stats()

        text = (
            "📊 PLATFORMА STATISTIKASI\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            f"👥 Foydalanuvchilar: {stats['users']}\n"
            f"📚 Kurslar: {stats['courses']}\n"
            f"📖 Darslar: {stats['lessons']}\n"
            f"📝 Testlar: {stats['tests']}\n"
            f"💳 Kutilayotgan to‘lovlar: "
            f"{stats['pending_payments']}\n"
        )

        await callback.message.edit_text(
            text,
            reply_markup=admin_menu_keyboard(),
        )
        await safe_answer(callback)

    except Exception:
        await safe_answer(
            callback,
            "Statistikani yuklashda xatolik yuz berdi.",
            True,
        )


# ==========================================
# ADMIN — KURSLAR RO‘YXATI
# ==========================================

@router.callback_query(F.data == "admin_courses")
async def admin_courses(callback: CallbackQuery):
    if not await admin_check_callback(callback):
        return

    try:
        courses = await get_all_courses()

        if not courses:
            await callback.message.edit_text(
                "Hozircha kurslar mavjud emas.",
                reply_markup=admin_menu_keyboard(),
            )
            await safe_answer(callback)
            return

        text = "📚 BARCHA KURSLAR\n━━━━━━━━━━━━━━━━━━\n\n"

        for course in courses:
            status = "🟢 E’lon qilingan" if course.is_published else "🟡 Yashirin"

            text += (
                f"ID: {course.id}\n"
                f"Nomi: {course.title}\n"
                f"Yo‘nalish: {course.grade}\n"
                f"Narxi: {course.price}\n"
                f"Holati: {status}\n"
                "━━━━━━━━━━━━━━━━━━\n"
            )

        await callback.message.edit_text(
            text[:4000],
            reply_markup=admin_menu_keyboard(),
        )
        await safe_answer(callback)

    except Exception:
        await safe_answer(
            callback,
            "Kurslarni yuklashda xatolik yuz berdi.",
            True,
        )


# ==========================================
# ADMIN — KURS YARATISH
# ==========================================

@router.callback_query(F.data == "admin_create_course")
async def admin_create_course_start(
    callback: CallbackQuery,
    state: FSMContext,
):
    if not await admin_check_callback(callback):
        return

    await state.clear()
    await state.set_state(AdminStates.course_title)

    await callback.message.answer(
        "➕ YANGI KURS YARATISH\n\n"
        "Kurs nomini yuboring.\n\n"
        "Bekor qilish: /cancel"
    )
    await safe_answer(callback)


@router.message(AdminStates.course_title)
async def admin_course_title(message: Message, state: FSMContext):
    if not await admin_check_message(message):
        await state.clear()
        return

    title = message.text.strip() if message.text else ""

    if len(title) < 3:
        await message.answer("Kurs nomi kamida 3 ta belgidan iborat bo‘lsin.")
        return

    await state.update_data(course_title=title)
    await state.set_state(AdminStates.course_description)

    await message.answer("Kurs haqida qisqacha ma’lumot yuboring.")


@router.message(AdminStates.course_description)
async def admin_course_description(
    message: Message,
    state: FSMContext,
):
    if not await admin_check_message(message):
        await state.clear()
        return

    description = message.text.strip() if message.text else ""

    await state.update_data(course_description=description)
    await state.set_state(AdminStates.course_grade)

    await message.answer(
        "Kurs yo‘nalishini yuboring:\n\n"
        "8\n9\n10\n11\napplicant"
    )


@router.message(AdminStates.course_grade)
async def admin_course_grade(message: Message, state: FSMContext):
    if not await admin_check_message(message):
        await state.clear()
        return

    grade = message.text.strip() if message.text else ""

    if grade not in ["8", "9", "10", "11", "applicant"]:
        await message.answer(
            "Noto‘g‘ri yo‘nalish.\n"
            "8, 9, 10, 11 yoki applicant deb yuboring."
        )
        return

    await state.update_data(course_grade=grade)
    await state.set_state(AdminStates.course_price)

    await message.answer(
        "Kurs narxini so‘mda yuboring.\n\n"
        "Bepul kurs uchun 0 yozing."
    )


@router.message(AdminStates.course_price)
async def admin_course_price(message: Message, state: FSMContext):
    if not await admin_check_message(message):
        await state.clear()
        return

    try:
        price = int(message.text.strip())

        if price < 0:
            raise ValueError

    except (ValueError, AttributeError):
        await message.answer(
            "Narxni faqat musbat butun son yoki 0 ko‘rinishida yuboring."
        )
        return

    data = await state.get_data()

    try:
        course = await create_course(
            title=data["course_title"],
            description=data["course_description"],
            grade=data["course_grade"],
            category=(
                "applicant"
                if data["course_grade"] == "applicant"
                else "school"
            ),
            price=price,
        )

        await state.clear()

        await message.answer(
            "✅ KURS YARATILDI!\n\n"
            f"ID: {course.id}\n"
            f"Nomi: {course.title}\n"
            f"Yo‘nalish: {course.grade}\n"
            f"Narxi: {course.price}\n\n"
            "Kurs hozircha e’lon qilinmagan.\n"
            "Avval unga darslar qo‘shing, keyin e’lon qiling.",
            reply_markup=admin_menu_keyboard(),
        )

    except Exception:
        await state.clear()
        await message.answer(
            "Kurs yaratishda xatolik yuz berdi.",
            reply_markup=admin_menu_keyboard(),
        )


# ==========================================
# ADMIN — DARS QO‘SHISH
# ==========================================

@router.callback_query(F.data == "admin_add_lesson")
async def admin_add_lesson_start(
    callback: CallbackQuery,
    state: FSMContext,
):
    if not await admin_check_callback(callback):
        return

    await state.clear()

    try:
        courses = await get_all_courses()

        if not courses:
            await safe_answer(
                callback,
                "Avval kurs yaratishingiz kerak.",
                True,
            )
            return

        rows = []

        for course in courses:
            rows.append([
                InlineKeyboardButton(
                    text=f"{course.id} — {course.title[:40]}",
                    callback_data=f"admin_lesson_course_{course.id}",
                )
            ])

        rows.append([
            InlineKeyboardButton(
                text="⬅️ Admin panel",
                callback_data="admin_back",
            )
        ])

        await callback.message.answer(
            "📚 Dars qo‘shiladigan kursni tanlang:",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
        )

        await safe_answer(callback)

    except Exception:
        await safe_answer(
            callback,
            "Kurslarni yuklashda xatolik yuz berdi.",
            True,
        )


@router.callback_query(
    F.data.startswith("admin_lesson_course_")
)
async def admin_select_lesson_course(
    callback: CallbackQuery,
    state: FSMContext,
):
    if not await admin_check_callback(callback):
        return

    try:
        course_id = int(
            callback.data.replace("admin_lesson_course_", "", 1)
        )

        course = await get_course(course_id)

        if course is None:
            await safe_answer(callback, "Kurs topilmadi.", True)
            return

        await state.clear()
        await state.update_data(lesson_course_id=course_id)
        await state.set_state(AdminStates.lesson_title)

        await callback.message.answer(
            f"📚 Tanlangan kurs: {course.title}\n\n"
            "Dars nomini yuboring.\n\n"
            "Bekor qilish: /cancel"
        )

        await safe_answer(callback)

    except (ValueError, TypeError):
        await safe_answer(callback, "Kurs ID noto‘g‘ri.", True)


@router.message(AdminStates.lesson_title)
async def admin_lesson_title(message: Message, state: FSMContext):
    if not await admin_check_message(message):
        await state.clear()
        return

    title = message.text.strip() if message.text else ""

    if len(title) < 3:
        await message.answer("Dars nomi kamida 3 ta belgidan iborat bo‘lsin.")
        return

    await state.update_data(lesson_title=title)
    await state.set_state(AdminStates.lesson_number)

    await message.answer("Dars tartib raqamini yuboring. Masalan: 1")


@router.message(AdminStates.lesson_number)
async def admin_lesson_number(message: Message, state: FSMContext):
    if not await admin_check_message(message):
        await state.clear()
        return

    try:
        number = int(message.text.strip())

        if number < 1:
            raise ValueError

    except (ValueError, AttributeError):
        await message.answer("Dars raqamini musbat butun son bilan yuboring.")
        return

    await state.update_data(lesson_number=number)
    await state.set_state(AdminStates.lesson_content)

    await message.answer(
        "📖 Endi darsning to‘liq matnini yuboring.\n\n"
        "Matn ichida quyidagilarni joylashtirishingiz mumkin:\n"
        "• Nazariy ma’lumot\n"
        "• Asosiy tushunchalar\n"
        "• Qonun moddalari\n"
        "• Amaliy kazuslar va tahlil\n"
        "• Rasmiy manbalar\n\n"
        "Barcha matnni bitta xabarda yuboring."
    )


@router.message(AdminStates.lesson_content)
async def admin_lesson_content(message: Message, state: FSMContext):
    if not await admin_check_message(message):
        await state.clear()
        return

    content = message.text.strip() if message.text else ""

    if len(content) < 30:
        await message.answer(
            "Dars matni juda qisqa. To‘liq dars matnini yuboring."
        )
        return

    data = await state.get_data()

    try:
        lesson = await add_lesson(
            course_id=data["lesson_course_id"],
            title=data["lesson_title"],
            content=content,
            lesson_number=data["lesson_number"],
            duration_minutes=30,
        )

        await state.clear()

        if lesson is None:
            await message.answer(
                "Kurs topilmadi. Dars qo‘shilmadi.",
                reply_markup=admin_menu_keyboard(),
            )
            return

        await message.answer(
            "✅ DARS MUVAFFAQIYATLI QO‘SHILDI!\n\n"
            f"Dars ID: {lesson.id}\n"
            f"Dars nomi: {lesson.title}\n"
            f"Tartib raqami: {lesson.lesson_number}\n\n"
            "Dars hozircha yashirin.\n"
            "O‘quvchilarga ko‘rinishi uchun uni admin paneldan e’lon qiling.",
            reply_markup=admin_menu_keyboard(),
        )

    except Exception:
        await state.clear()
        await message.answer(
            "Dars qo‘shishda xatolik yuz berdi.",
            reply_markup=admin_menu_keyboard(),
        )


# ==========================================
# ADMIN — KURSNI E’LON QILISH
# ==========================================

@router.callback_query(F.data == "admin_publish_courses")
async def admin_publish_courses(callback: CallbackQuery):
    if not await admin_check_callback(callback):
        return

    try:
        courses = await get_all_courses()
        unpublished = [
            course for course in courses
            if not course.is_published
        ]

        if not unpublished:
            await safe_answer(
                callback,
                "E’lon qilinmagan kurslar yo‘q.",
                True,
            )
            return

        rows = []

        for course in unpublished:
            rows.append([
                InlineKeyboardButton(
                    text=f"📢 {course.title[:45]}",
                    callback_data=f"admin_publish_course_{course.id}",
                )
            ])

        rows.append([
            InlineKeyboardButton(
                text="⬅️ Admin panel",
                callback_data="admin_back",
            )
        ])

        await callback.message.answer(
            "📢 E’LON QILINADIGAN KURSNI TANLANG:",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
        )

        await safe_answer(callback)

    except Exception:
        await safe_answer(
            callback,
            "Kurslar ro‘yxatini yuklashda xatolik yuz berdi.",
            True,
        )


@router.callback_query(
    F.data.startswith("admin_publish_course_")
)
async def admin_publish_course_handler(callback: CallbackQuery):
    if not await admin_check_callback(callback):
        return

    try:
        course_id = int(
            callback.data.replace("admin_publish_course_", "", 1)
        )

        lessons = await get_course_lessons(course_id)

        if not lessons:
            await safe_answer(
                callback,
                "Kursda hali e’lon qilingan dars yo‘q. "
                "Avval dars qo‘shing va e’lon qiling.",
                True,
            )
            return

        success = await publish_course(course_id)

        if success:
            await callback.message.answer(
                "✅ Kurs muvaffaqiyatli e’lon qilindi."
            )
            await safe_answer(callback)
        else:
            await safe_answer(callback, "Kurs topilmadi.", True)

    except (ValueError, TypeError):
        await safe_answer(callback, "Kurs ID noto‘g‘ri.", True)

    except Exception:
        await safe_answer(
            callback,
            "Kursni e’lon qilishda xatolik yuz berdi.",
            True,
        )


# ==========================================
# ADMIN — DARSNI E’LON QILISH
# ==========================================

async def get_admin_lessons():
    async with SessionLocal() as session:
        result = await session.execute(
            select(Lesson, Course.title)
            .join(Course, Course.id == Lesson.course_id)
            .where(Lesson.is_published.is_(False))
            .order_by(Lesson.course_id, Lesson.lesson_number)
        )

        return result.all()


@router.callback_query(F.data == "admin_publish_lessons")
async def admin_publish_lessons(callback: CallbackQuery):
    if not await admin_check_callback(callback):
        return

    try:
        lessons = await get_admin_lessons()

        if not lessons:
            await safe_answer(
                callback,
                "E’lon qilinmagan darslar mavjud emas.",
                True,
            )
            return

        rows = []

        for lesson, course_title in lessons:
            rows.append([
                InlineKeyboardButton(
                    text=f"📖 {lesson.title[:35]}",
                    callback_data=f"admin_publish_lesson_{lesson.id}",
                )
            ])

        rows.append([
            InlineKeyboardButton(
                text="⬅️ Admin panel",
                callback_data="admin_back",
            )
        ])

        await callback.message.answer(
            "📖 E’LON QILINADIGAN DARSNI TANLANG:",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
        )

        await safe_answer(callback)

    except Exception:
        await safe_answer(
            callback,
            "Darslarni yuklashda xatolik yuz berdi.",
            True,
        )


@router.callback_query(
    F.data.startswith("admin_publish_lesson_")
)
async def admin_publish_lesson_handler(callback: CallbackQuery):
    if not await admin_check_callback(callback):
        return

    try:
        lesson_id = int(
            callback.data.replace("admin_publish_lesson_", "", 1)
        )

        success = await publish_lesson(lesson_id)

        if success:
            await callback.message.answer(
                "✅ Dars muvaffaqiyatli e’lon qilindi."
            )
            await safe_answer(callback)
        else:
            await safe_answer(callback, "Dars topilmadi.", True)

    except (ValueError, TypeError):
        await safe_answer(callback, "Dars ID noto‘g‘ri.", True)

    except Exception:
        await safe_answer(
            callback,
            "Darsni e’lon qilishda xatolik yuz berdi.",
            True,
        )


@router.callback_query(F.data == "admin_back")
async def admin_back(callback: CallbackQuery):
    if not await admin_check_callback(callback):
        return

    await callback.message.answer(
        "🛠 ADMIN PANEL",
        reply_markup=admin_menu_keyboard(),
    )
    await safe_answer(callback)


# ==========================================
# FSM — BEKOR QILISH
# ==========================================

@router.message(Command("cancel"))
async def cancel_admin_action(message: Message, state: FSMContext):
    if not await admin_check_message(message):
        await state.clear()
        return

    await state.clear()

    await message.answer(
        "❌ Amal bekor qilindi.",
        reply_markup=admin_menu_keyboard(),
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
            "Huquqiy ta’lim platformasiga xush kelibsiz!\n\n"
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
            "Platforma vaqtincha ma’lumotlar bazasiga ulana olmadi.\n"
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
                "Bu yo‘nalishda kurslar hali e’lon qilinmagan.",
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
                    await safe_answer(callback, result_text, True)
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
            await safe_answer(callback, "Foydalanuvchi topilmadi.", True)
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
            await message.answer("Hozircha bepul kurslar mavjud emas.")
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
            "Profil ma’lumotlarini yuklashda xatolik yuz berdi."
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
        "📝 Mavzulashtirilgan testlar\n"
        "📚 Aralash testlar\n"
        "🎓 Yakuniy imtihonlar\n"
        "📊 Natijalar va tahlil\n"
        "📈 Testlar tarixi\n\n"
        "Test topshirish interfeysi hali ulanmagan."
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
            await message.answer("Avval /start buyrug‘ini bosing.")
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
            text += f"🔖 Sertifikat kodi: {item.certificate_code}\n"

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
