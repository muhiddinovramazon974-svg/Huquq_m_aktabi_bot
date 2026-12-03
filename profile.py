from sqlalchemy import select, func

from database import SessionLocal
from models import (
    User,
    Course,
    Enrollment,
    Lesson,
    LessonProgress,
    TestAttempt,
    Certificate,
)


async def get_profile(telegram_id: int):
    if SessionLocal is None:
        raise RuntimeError("Ma'lumotlar bazasi ulanmagan.")

    async with SessionLocal() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        user = result.scalar_one_or_none()

        if user is None:
            return None

        courses_result = await session.execute(
            select(Course)
            .join(Enrollment, Enrollment.course_id == Course.id)
            .where(
                Enrollment.user_id == user.id,
                Enrollment.status == "active",
            )
            .order_by(Course.id)
        )
        courses = list(courses_result.scalars().all())

        completed_result = await session.execute(
            select(func.count(LessonProgress.id))
            .where(
                LessonProgress.user_id == user.id,
                LessonProgress.is_completed.is_(True),
            )
        )
        completed_lessons = completed_result.scalar_one() or 0

        attempts_result = await session.execute(
            select(func.count(TestAttempt.id))
            .where(TestAttempt.user_id == user.id)
        )
        test_attempts = attempts_result.scalar_one() or 0

        average_result = await session.execute(
            select(func.avg(TestAttempt.percentage))
            .where(TestAttempt.user_id == user.id)
        )
        average_score = average_result.scalar_one() or 0

        certificates_result = await session.execute(
            select(func.count(Certificate.id))
            .where(Certificate.user_id == user.id)
        )
        certificates = certificates_result.scalar_one() or 0

        return {
            "full_name": user.full_name,
            "username": user.username,
            "grade": user.grade,
            "role": user.role,
            "created_at": user.created_at,
            "courses": courses,
            "course_count": len(courses),
            "completed_lessons": completed_lessons,
            "test_attempts": test_attempts,
            "average_score": round(average_score, 1),
            "certificates": certificates,
        }


async def update_user_grade(telegram_id: int, grade: str):
    allowed_grades = {"8", "9", "10", "11", "applicant"}

    if grade not in allowed_grades:
        return False

    async with SessionLocal() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        user = result.scalar_one_or_none()

        if user is None:
            return False

        user.grade = grade
        await session.commit()
        return True


async def get_ranking(limit: int = 20):
    if SessionLocal is None:
        raise RuntimeError("Ma'lumotlar bazasi ulanmagan.")

    async with SessionLocal() as session:
        result = await session.execute(
            select(
                User.id,
                User.full_name,
                User.grade,
                func.count(TestAttempt.id).label("attempts"),
                func.avg(TestAttempt.percentage).label("average_score"),
            )
            .outerjoin(TestAttempt, TestAttempt.user_id == User.id)
            .where(User.is_active.is_(True))
            .group_by(User.id, User.full_name, User.grade)
            .order_by(
                func.avg(TestAttempt.percentage).desc().nullslast(),
                func.count(TestAttempt.id).desc(),
                User.id.asc(),
            )
            .limit(limit)
        )

        rows = result.all()

        return [
            {
                "user_id": row.id,
                "full_name": row.full_name,
                "grade": row.grade,
                "attempts": row.attempts or 0,
                "average_score": round(row.average_score or 0, 1),
            }
            for row in rows
        ]
