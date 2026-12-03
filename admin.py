from sqlalchemy import select, func

from config import is_admin
from database import SessionLocal
from models import (
    User,
    Course,
    Lesson,
    Test,
    Question,
    Payment,
    Announcement,
)


def check_admin(telegram_id: int) -> bool:
    return is_admin(telegram_id)


async def get_dashboard_stats():
    async with SessionLocal() as session:
        users = await session.scalar(
            select(func.count(User.id))
        )
        courses = await session.scalar(
            select(func.count(Course.id))
        )
        lessons = await session.scalar(
            select(func.count(Lesson.id))
        )
        tests = await session.scalar(
            select(func.count(Test.id))
        )
        pending_payments = await session.scalar(
            select(func.count(Payment.id)).where(
                Payment.status == "pending"
            )
        )

        return {
            "users": users or 0,
            "courses": courses or 0,
            "lessons": lessons or 0,
            "tests": tests or 0,
            "pending_payments": pending_payments or 0,
        }


async def get_users(limit: int = 50, offset: int = 0):
    async with SessionLocal() as session:
        result = await session.execute(
            select(User)
            .order_by(User.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())


async def get_all_courses():
    async with SessionLocal() as session:
        result = await session.execute(
            select(Course).order_by(Course.grade, Course.id)
        )
        return list(result.scalars().all())


async def create_course(
    title: str,
    description: str,
    grade: str,
    category: str = "school",
    price: int = 0,
):
    if price < 0:
        raise ValueError("Kurs narxi manfiy bo‘lishi mumkin emas.")

    async with SessionLocal() as session:
        course = Course(
            title=title.strip(),
            description=description.strip(),
            grade=grade.strip(),
            category=category.strip(),
            price=price,
            is_free=(price == 0),
            is_published=False,
        )

        session.add(course)
        await session.commit()
        await session.refresh(course)
        return course


async def add_lesson(
    course_id: int,
    title: str,
    content: str,
    lesson_number: int,
    duration_minutes: int = 30,
):
    if lesson_number < 1 or duration_minutes < 1:
        raise ValueError("Dars raqami va davomiyligi musbat bo‘lishi kerak.")

    async with SessionLocal() as session:
        course = await session.get(Course, course_id)

        if course is None:
            return None

        lesson = Lesson(
            course_id=course_id,
            title=title.strip(),
            content=content.strip(),
            lesson_number=lesson_number,
            duration_minutes=duration_minutes,
            is_published=False,
        )

        session.add(lesson)
        await session.commit()
        await session.refresh(lesson)
        return lesson


async def publish_course(course_id: int):
    async with SessionLocal() as session:
        course = await session.get(Course, course_id)

        if course is None:
            return False

        course.is_published = True
        await session.commit()
        return True


async def publish_lesson(lesson_id: int):
    async with SessionLocal() as session:
        lesson = await session.get(Lesson, lesson_id)

        if lesson is None:
            return False

        lesson.is_published = True
        await session.commit()
        return True


async def create_test(
    course_id: int,
    title: str,
    description: str = "",
    pass_percent: int = 60,
    time_limit_minutes: int = 30,
    lesson_id: int | None = None,
):
    if not 1 <= pass_percent <= 100:
        raise ValueError("O‘tish foizi 1 dan 100 gacha bo‘lishi kerak.")

    if time_limit_minutes < 1:
        raise ValueError("Test vaqti kamida 1 daqiqa bo‘lishi kerak.")

    async with SessionLocal() as session:
        course = await session.get(Course, course_id)

        if course is None:
            return None

        test = Test(
            course_id=course_id,
            lesson_id=lesson_id,
            title=title.strip(),
            description=description.strip(),
            pass_percent=pass_percent,
            time_limit_minutes=time_limit_minutes,
            is_active=False,
        )

        session.add(test)
        await session.commit()
        await session.refresh(test)
        return test


async def add_question(
    test_id: int,
    question_text: str,
    options: list[str],
    correct_answer: int,
    explanation: str = "",
    points: int = 1,
):
    if len(options) < 2:
        raise ValueError("Kamida ikkita javob varianti kerak.")

    if not 0 <= correct_answer < len(options):
        raise ValueError("To‘g‘ri javob indeksi noto‘g‘ri.")

    if points < 1:
        raise ValueError("Savol bali kamida 1 bo‘lishi kerak.")

    async with SessionLocal() as session:
        test = await session.get(Test, test_id)

        if test is None:
            return None

        question = Question(
            test_id=test_id,
            question_text=question_text.strip(),
            options=options,
            correct_answer=correct_answer,
            explanation=explanation.strip(),
            points=points,
        )

        session.add(question)
        await session.commit()
        await session.refresh(question)
        return question


async def activate_test(test_id: int):
    async with SessionLocal() as session:
        test = await session.get(Test, test_id)

        if test is None:
            return False

        count = await session.scalar(
            select(func.count(Question.id)).where(
                Question.test_id == test_id
            )
        )

        if not count:
            return False

        test.is_active = True
        await session.commit()
        return True


async def create_announcement(title: str, content: str):
    async with SessionLocal() as session:
        announcement = Announcement(
            title=title.strip(),
            content=content.strip(),
            is_active=True,
        )

        session.add(announcement)
        await session.commit()
        await session.refresh(announcement)
        return announcement


async def get_pending_payments(limit: int = 50):
    async with SessionLocal() as session:
        result = await session.execute(
            select(Payment)
            .where(Payment.status == "pending")
            .order_by(Payment.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())
