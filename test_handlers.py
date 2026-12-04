
from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

from sqlalchemy import select

from database import SessionLocal
from models import Course, Enrollment
from services import get_user
from tests_engine import (
    get_available_tests,
    get_test,
    get_test_questions,
    submit_test,
    get_test_history,
    get_user_test_statistics,
)


router = Router()


class TestStates(StatesGroup):
    answering = State()


def courses_keyboard(courses):
    rows = []

    for course in courses:
        rows.append([
            InlineKeyboardButton(
                text=course.title[:55],
                callback_data=f"student_tests_course_{course.id}",
            )
        ])

    return InlineKeyboardMarkup(inline_keyboard=rows)


def tests_keyboard(tests):
    rows = []

    for test in tests:
        rows.append([
            InlineKeyboardButton(
                text=f"📝 {test.title}"[:55],
                callback_data=f"student_test_start_{test.id}",
            )
        ])

    return InlineKeyboardMarkup(inline_keyboard=rows)


def question_keyboard(question, question_number, total):
    rows = []

    for index, option in enumerate(question.options):
        rows.append([
            InlineKeyboardButton(
                text=f"{index + 1}. {str(option)[:45]}",
                callback_data=f"student_answer_{question.id}_{index}",
            )
        ])

    return InlineKeyboardMarkup(inline_keyboard=rows)


async def get_enrolled_courses(user_id):
    if SessionLocal is None:
        return []

    async with SessionLocal() as session:
        result = await session.execute(
            select(Course)
            .join(
                Enrollment,
                Enrollment.course_id == Course.id,
            )
            .where(
                Enrollment.user_id == user_id,
                Enrollment.status == "active",
                Course.is_published.is_(True),
            )
            .order_by(Course.id)
        )

        return list(result.scalars().all())


@router.message(F.text == "⭐ Test va imtihon")
async def student_test_menu(message: Message, state: FSMContext):
    await state.clear()

    user = await get_user(message.from_user.id)

    if user is None:
        await message.answer(
            "Avval /start buyrug‘i orqali ro‘yxatdan o‘ting."
        )
        return

    courses = await get_enrolled_courses(user.id)

    if not courses:
        await message.answer(
            "Siz hali birorta kursga yozilmagansiz.\n\n"
            "Avval kursni tanlang va unga yoziling."
        )
        return

    await message.answer(
        "⭐ TEST VA IMTIHONLAR\n\n"
        "Test topshirmoqchi bo‘lgan kursingizni tanlang:",
        reply_markup=courses_keyboard(courses),
    )


@router.callback_query(
    F.data.startswith("student_tests_course_")
)
async def student_course_tests(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)

    if user is None:
        await callback.answer(
            "Foydalanuvchi topilmadi.",
            show_alert=True,
        )
        return

    try:
        course_id = int(
            callback.data.rsplit("_", 1)[1]
        )

        tests = await get_available_tests(
            user.id,
            course_id,
        )

        if not tests:
            await callback.answer(
                "Bu kursda hozircha faol test yo‘q.",
                show_alert=True,
            )
            return

        await callback.message.edit_text(
            "📝 MAVZULASHTIRILGAN TESTLAR\n\n"
            "Topshirmoqchi bo‘lgan testingizni tanlang:",
            reply_markup=tests_keyboard(tests),
        )

        await callback.answer()

    except Exception:
        await callback.answer(
            "Testlarni yuklashda xatolik yuz berdi.",
            show_alert=True,
        )


async def show_question(
    message,
    questions,
    index,
):
    question = questions[index]

    text = (
        f"📝 TEST SAVOLI\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"📍 Savol: {index + 1}/{len(questions)}\n\n"
        f"{question.question_text}\n\n"
        "Javob variantini tanlang:"
    )

    await message.edit_text(
        text,
        reply_markup=question_keyboard(
            question,
            index + 1,
            len(questions),
        ),
    )


@router.callback_query(
    F.data.startswith("student_test_start_")
)
async def student_test_start(
    callback: CallbackQuery,
    state: FSMContext,
):
    user = await get_user(callback.from_user.id)

    if user is None:
        await callback.answer(
            "Foydalanuvchi topilmadi.",
            show_alert=True,
        )
        return

    try:
        test_id = int(
            callback.data.rsplit("_", 1)[1]
        )

        test = await get_test(test_id)

        if test is None:
            await callback.answer(
                "Bu test faol emas.",
                show_alert=True,
            )
            return

        # Kursga yozilganlikni tekshirish
        available = await get_available_tests(
            user.id,
            test.course_id,
        )

        if not any(item.id == test_id for item in available):
            await callback.answer(
                "Bu testga kirish huquqingiz yo‘q.",
                show_alert=True,
            )
            return

        questions = await get_test_questions(test_id)

        if not questions:
            await callback.answer(
                "Test savollari mavjud emas.",
                show_alert=True,
            )
            return

        await state.clear()

        await state.set_state(TestStates.answering)

        await state.update_data(
            test_id=test_id,
            question_index=0,
            answers={},
            question_ids=[q.id for q in questions],
        )

        await show_question(
            callback.message,
            questions,
            0,
        )

        await callback.answer()

    except Exception:
        await callback.answer(
            "Testni boshlashda xatolik yuz berdi.",
            show_alert=True,
        )


@router.callback_query(
    TestStates.answering,
    F.data.startswith("student_answer_"),
)
async def student_answer(
    callback: CallbackQuery,
    state: FSMContext,
):
    data = await state.get_data()

    if not data:
        await callback.answer(
            "Test sessiyasi tugagan.",
            show_alert=True,
        )
        return

    try:
        parts = callback.data.split("_")
        question_id = int(parts[-2])
        answer_index = int(parts[-1])

        question_ids = data.get("question_ids", [])
        question_index = data.get("question_index", 0)

        if question_index >= len(question_ids):
            await callback.answer(
                "Test yakunlangan.",
                show_alert=True,
            )
            return

        expected_question_id = question_ids[question_index]

        if question_id != expected_question_id:
            await callback.answer(
                "Bu savol uchun javob qabul qilinmaydi.",
                show_alert=True,
            )
            return

        questions = await get_test_questions(
            data["test_id"]
        )

        if question_index >= len(questions):
            await state.clear()
            await callback.answer(
                "Savollar topilmadi.",
                show_alert=True,
            )
            return

        question = questions[question_index]

        if not 0 <= answer_index < len(question.options):
            await callback.answer(
                "Javob varianti noto‘g‘ri.",
                show_alert=True,
            )
            return

        answers = data.get("answers", {})
        answers[str(question_id)] = answer_index

        next_index = question_index + 1

        await state.update_data(
            answers=answers,
            question_index=next_index,
        )

        if next_index < len(questions):
            await show_question(
                callback.message,
                questions,
                next_index,
            )

            await callback.answer(
                "Javob qabul qilindi."
            )
            return

        # Barcha savollar tugadi
        final_answers = {
            int(key): value
            for key, value in answers.items()
        }

        result = await submit_test(
            user_id=(await get_user(callback.from_user.id)).id,
            test_id=data["test_id"],
            answers=final_answers,
        )

        await state.clear()

        if result is None:
            await callback.message.edit_text(
                "Test natijasini saqlashda xatolik yuz berdi."
            )
            await callback.answer()
            return

        status = (
            "🎉 TABRIKLAYMIZ! TESTDAN O‘TDINGIZ."
            if result["passed"]
            else "📚 Testdan o‘tish uchun natijani yaxshilash kerak."
        )

        await callback.message.edit_text(
            "🏁 TEST YAKUNLANDI\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            f"{status}\n\n"
            f"✅ To‘g‘ri javoblar: "
            f"{result['correct_count']}/{result['question_count']}\n"
            f"📊 Natija: {result['percentage']}%\n"
            f"⭐ Ball: {result['score']}/{result['total_points']}\n"
            f"🎯 O‘tish chegarasi: {result['pass_percent']}%\n\n"
            "Natijangiz shaxsiy kabinetingizga saqlandi."
        )

        await callback.answer("Test yakunlandi!")

    except Exception:
        await callback.answer(
            "Javobni qayta ishlashda xatolik yuz berdi.",
            show_alert=True,
        )


@router.message(F.text == "📈 Testlar tarixi")
async def student_test_history(message: Message):
    user = await get_user(message.from_user.id)

    if user is None:
        await message.answer("Avval /start buyrug‘ini bosing.")
        return

    history = await get_test_history(user.id)

    if not history:
        await message.answer(
            "📈 Siz hali test topshirmagansiz."
        )
        return

    text = (
        "📈 TESTLAR TARIXI\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
    )

    for index, attempt in enumerate(history[:10], start=1):
        status = "✅ O‘tdi" if attempt.passed else "❌ O‘tmadi"

        text += (
            f"{index}. Test ID: {attempt.test_id}\n"
            f"Natija: {attempt.percentage}%\n"
            f"Holat: {status}\n"
            "━━━━━━━━━━━━━━━━━━\n"
        )

    await message.answer(text[:4000])


@router.message(F.text == "📊 Test natijalarim")
async def student_test_statistics(message: Message):
    user = await get_user(message.from_user.id)

    if user is None:
        await message.answer("Avval /start buyrug‘ini bosing.")
        return

    stats = await get_user_test_statistics(user.id)

    await message.answer(
        "📊 TEST NATIJALARI\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        f"📝 Jami urinishlar: {stats['attempts']}\n"
        f"✅ Muvaffaqiyatli: {stats['passed']}\n"
        f"❌ Muvaffaqiyatsiz: {stats['failed']}\n"
        f"📈 O‘rtacha natija: "
        f"{stats['average_percentage']}%"
    )
