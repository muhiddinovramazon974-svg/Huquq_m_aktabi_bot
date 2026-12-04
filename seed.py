
from sqlalchemy import select

from database import SessionLocal
from models import Course, Lesson
from content import CURRICULUM


COURSES = [
    {
        "title": "8-sinf — Davlat va huquq asoslari",
        "description": "8-sinf uchun davlat, jamiyat va huquq asoslari.",
        "grade": "8",
        "category": "school",
        "price": 0,
        "is_free": True,
    },
    {
        "title": "9-sinf — Davlat va huquq asoslari",
        "description": "9-sinf uchun huquqiy bilimlar va qonunchilik asoslari.",
        "grade": "9",
        "category": "school",
        "price": 0,
        "is_free": True,
    },
    {
        "title": "10-sinf — Davlat va huquq asoslari",
        "description": "10-sinf uchun konstitutsiyaviy va huquqiy bilimlar.",
        "grade": "10",
        "category": "school",
        "price": 0,
        "is_free": True,
    },
    {
        "title": "11-sinf — Davlat va huquq asoslari",
        "description": "11-sinf uchun chuqurlashtirilgan huquqiy bilimlar.",
        "grade": "11",
        "category": "school",
        "price": 0,
        "is_free": True,
    },
    {
        "title": "Abituriyentlar — Huquq fanidan tayyorgarlik",
        "description": "Abituriyentlar uchun nazariya, qonunchilik va kazuslar.",
        "grade": "applicant",
        "category": "applicant",
        "price": 0,
        "is_free": True,
    },
]


async def seed_courses():
    if SessionLocal is None:
        raise RuntimeError("DATABASE_URL sozlanmagan.")

    added_courses = 0
    added_lessons = 0

    async with SessionLocal() as session:
        # 1. Kurslarni yaratish
        for item in COURSES:
            result = await session.execute(
                select(Course).where(
                    Course.grade == item["grade"]
                )
            )

            course = result.scalars().first()

            if course is None:
                course = Course(
                    **item,
                    is_published=True,
                )
                session.add(course)
                await session.flush()
                added_courses += 1
            else:
                course.is_published = True
                course.description = item["description"]

        await session.flush()

        # 2. Har bir kursga darslarni kiritish
        for curriculum_item in CURRICULUM:
            result = await session.execute(
                select(Course).where(
                    Course.grade == curriculum_item["grade"]
                )
            )

            course = result.scalar_one_or_none()

            if course is None:
                continue

            for index, lesson_data in enumerate(
                curriculum_item["lessons"],
                start=1,
            ):
                existing_result = await session.execute(
                    select(Lesson).where(
                        Lesson.course_id == course.id,
                        Lesson.lesson_number == index,
                    )
                )

                lesson = existing_result.scalar_one_or_none()

                if lesson is not None:
                    continue

                lesson = Lesson(
                    course_id=course.id,
                    title=lesson_data["title"],
                    content=lesson_data["content"],
                    lesson_number=index,
                    duration_minutes=lesson_data.get(
                        "duration",
                        45,
                    ),
                    is_published=True,
                )

                session.add(lesson)
                added_lessons += 1

        await session.commit()

    return {
        "added_courses": added_courses,
        "added_lessons": added_lessons,
    }
