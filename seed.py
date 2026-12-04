
from sqlalchemy import select

from database import SessionLocal
from models import Course, Lesson, Test, Question

from content import CURRICULUM
from tests_data import TESTS_DATA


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
    added_tests = 0
    added_questions = 0

    async with SessionLocal() as session:

        # 1. KURSLARNI YARATISH
        for item in COURSES:
            result = await session.execute(
                select(Course).where(
                    Course.grade == item["grade"]
                )
            )

            course = result.scalar_one_or_none()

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

        # 2. DARSLARNI YARATISH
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

                if lesson is None:
                    lesson = Lesson(
                        course_id=course.id,
                        title=lesson_data["title"],
                        content=lesson_data["content"],
                        lesson_number=index,
                        duration_minutes=lesson_data.get(
                            "duration", 45
                        ),
                        is_published=True,
                    )
                    session.add(lesson)
                    added_lessons += 1
                else:
                    lesson.title = lesson_data["title"]
                    lesson.content = lesson_data["content"]
                    lesson.is_published = True

        await session.flush()

        # 3. TESTLAR VA SAVOLLARNI YARATISH
        for test_data in TESTS_DATA:
            course_result = await session.execute(
                select(Course).where(
                    Course.grade == test_data["grade"]
                )
            )
            course = course_result.scalar_one_or_none()

            if course is None:
                continue

            lesson_result = await session.execute(
                select(Lesson).where(
                    Lesson.course_id == course.id,
                    Lesson.lesson_number
                    == test_data["lesson_number"],
                )
            )
            lesson = lesson_result.scalar_one_or_none()

            if lesson is None:
                continue

            test_result = await session.execute(
                select(Test).where(
                    Test.course_id == course.id,
                    Test.lesson_id == lesson.id,
                    Test.title == test_data["title"],
                )
            )
            test = test_result.scalar_one_or_none()

            if test is None:
                test = Test(
                    course_id=course.id,
                    lesson_id=lesson.id,
                    title=test_data["title"],
                    description="Mavzuni mustahkamlash testi.",
                    pass_percent=60,
                    time_limit_minutes=15,
                    is_active=True,
                )
                session.add(test)
                await session.flush()
                added_tests += 1
            else:
                test.is_active = True

            # Savollarni faqat bir marta qo'shish
            question_result = await session.execute(
                select(Question).where(
                    Question.test_id == test.id
                )
            )
            existing_questions = list(
                question_result.scalars().all()
            )

            if existing_questions:
                continue

            for question_data in test_data["questions"]:
                question = Question(
                    test_id=test.id,
                    question_text=question_data["question_text"],
                    options=question_data["options"],
                    correct_answer=question_data["correct_answer"],
                    explanation=question_data.get("explanation"),
                    points=question_data.get("points", 1),
                )
                session.add(question)
                added_questions += 1

        await session.commit()

    return {
        "added_courses": added_courses,
        "added_lessons": added_lessons,
        "added_tests": added_tests,
        "added_questions": added_questions,
    }
