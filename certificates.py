import secrets
from datetime import datetime, timezone

from sqlalchemy import select, func

from database import SessionLocal
from models import (
    Certificate,
    Course,
    Lesson,
    LessonProgress,
    Enrollment,
)


def generate_certificate_code():
    return "HM-" + secrets.token_hex(6).upper()


async def issue_certificate(user_id: int, course_id: int):
    if SessionLocal is None:
        raise RuntimeError("Ma'lumotlar bazasi ulanmagan.")

    async with SessionLocal() as session:
        enrollment_result = await session.execute(
            select(Enrollment).where(
                Enrollment.user_id == user_id,
                Enrollment.course_id == course_id,
                Enrollment.status == "active",
            )
        )

        if enrollment_result.scalar_one_or_none() is None:
            return None

        course_result = await session.execute(
            select(Course).where(
                Course.id == course_id,
                Course.is_published.is_(True),
            )
        )
        course = course_result.scalar_one_or_none()

        if course is None:
            return None

        total_result = await session.execute(
            select(func.count(Lesson.id)).where(
                Lesson.course_id == course_id,
                Lesson.is_published.is_(True),
            )
        )
        total = total_result.scalar_one()

        if total == 0:
            return None

        completed_result = await session.execute(
            select(func.count(LessonProgress.id))
            .join(Lesson, Lesson.id == LessonProgress.lesson_id)
            .where(
                LessonProgress.user_id == user_id,
                Lesson.course_id == course_id,
                LessonProgress.is_completed.is_(True),
                Lesson.is_published.is_(True),
            )
        )
        completed = completed_result.scalar_one()

        if completed < total:
            return None

        existing_result = await session.execute(
            select(Certificate).where(
                Certificate.user_id == user_id,
                Certificate.course_id == course_id,
            )
        )
        existing = existing_result.scalar_one_or_none()

        if existing:
            return existing

        certificate = Certificate(
            user_id=user_id,
            course_id=course_id,
            certificate_code=generate_certificate_code(),
            issued_at=datetime.now(timezone.utc),
        )

        session.add(certificate)
        await session.commit()
        await session.refresh(certificate)

        return certificate


async def verify_certificate(code: str):
    if SessionLocal is None:
        raise RuntimeError("Ma'lumotlar bazasi ulanmagan.")

    async with SessionLocal() as session:
        result = await session.execute(
            select(Certificate).where(
                Certificate.certificate_code == code.strip().upper()
            )
        )
        certificate = result.scalar_one_or_none()

        if certificate is None:
            return None

        return {
            "certificate_code": certificate.certificate_code,
            "user_id": certificate.user_id,
            "course_id": certificate.course_id,
            "issued_at": certificate.issued_at,
        }


async def get_user_certificates(user_id: int):
    if SessionLocal is None:
        raise RuntimeError("Ma'lumotlar bazasi ulanmagan.")

    async with SessionLocal() as session:
        result = await session.execute(
            select(Certificate)
            .where(Certificate.user_id == user_id)
            .order_by(Certificate.issued_at.desc())
        )
        return list(result.scalars().all())
