from sqlalchemy import select

from database import SessionLocal
from models import Course, Lesson, Enrollment


LESSON_SECTIONS = [
    "Nazariy bayon",
    "Asosiy tushunchalar",
    "Qonunchilik asoslari",
    "LexUZ manbalari",
    "Amaliy kazus",
    "Kazus tahlili",
    "Mustahkamlash savollari",
]


def format_lesson(lesson: Lesson) -> str:
    return (
        f"📚 <b>{lesson.title}</b>\n\n"
        f"{lesson.content}"
    )


async def get_course_content(course_id: int):
    if SessionLocal is None:
        raise RuntimeError("Ma'lumotlar bazasi ulanmagan.")

    async with SessionLocal() as session:
        result = await session.execute(
            select(Course).where(
                Course.id == course_id,
                Course.is_published.is_(True),
            )
        )
        course = result.scalar_one_or_none()

        if course is None:
            return None

        lessons_result = await session.execute(
            select(Lesson)
            .where(
                Lesson.course_id == course_id,
                Lesson.is_published.is_(True),
            )
            .order_by(Lesson.lesson_number)
        )

        lessons = list(lessons_result.scalars().all())

        return {
            "course_id": course.id,
            "title": course.title,
            "description": course.description,
            "grade": course.grade,
            "lessons": lessons,
            "lesson_count": len(lessons),
        }


async def get_student_lesson(
    user_id: int,
    lesson_id: int,
):
    if SessionLocal is None:
        raise RuntimeError("Ma'lumotlar bazasi ulanmagan.")

    async with SessionLocal() as session:
        result = await session.execute(
            select(Lesson)
            .join(Course, Course.id == Lesson.course_id)
            .join(Enrollment, Enrollment.course_id == Course.id)
            .where(
                Lesson.id == lesson_id,
                Lesson.is_published.is_(True),
                Course.is_published.is_(True),
                Enrollment.user_id == user_id,
                Enrollment.status == "active",
            )
        )

        return result.scalar_one_or_none()


def validate_lesson_content(content: str) -> bool:
    if not isinstance(content, str):
        return False

    if len(content.strip()) < 100:
        return False

    return True


def build_lesson_template(
    title: str,
    theory: str,
    terminology: str,
    legislation: str,
    lexuz_sources: str,
    case_study: str,
    case_analysis: str,
    questions: str,
) -> str:
    sections = {
        "Nazariy bayon": theory,
        "Asosiy tushunchalar": terminology,
        "Qonunchilik asoslari": legislation,
        "LexUZ manbalari": lexuz_sources,
        "Amaliy kazus": case_study,
        "Kazus tahlili": case_analysis,
        "Mustahkamlash savollari": questions,
    }

    parts = [f"📖 <b>{title}</b>\n"]

    for heading, text in sections.items():
        if text and text.strip():
            parts.append(
                f"\n<b>{heading}</b>\n{text.strip()}"
            )

    return "\n".join(parts)
