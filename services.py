
from datetime import datetime, timezone

from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from database import SessionLocal
from models import (
    User,
    Course,
    Lesson,
    Enrollment,
    LessonProgress,
)


def require_database():
    if SessionLocal is None:
        raise RuntimeError(
            "Ma'lumotlar bazasi ulanmagan. PostgreSQL sozlamalarini tekshiring."
        )


def current_time():
    return datetime.now(timezone.utc)


# ==========================================
# FOYDALANUVCHILAR
# ==========================================

async def register_user(
    telegram_id: int,
    full_name: str,
    username: str | None = None,
):
    require_database()

    async with SessionLocal() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        user = result.scalar_one_or_none()

        if user:
            user.full_name = full_name
            user.username = username
        else:
            user = User(
                telegram_id=telegram_id,
                full_name=full_name,
                username=username,
                is_active=True,
                role="student",
            )
            session.add(user)

        try:
            await session.commit()
            await session.refresh(user)
            return user

        except IntegrityError:
            await session.rollback()

            result = await session.execute(
                select(User).where(User.telegram_id == telegram_id)
            )
            user = result.scalar_one_or_none()

            if user is None:
                raise

            user.full_name = full_name
            user.username = username

            await session.commit()
            await session.refresh(user)
            return user


async def get_user(telegram_id: int):
    require_database()

    async with SessionLocal() as session:
        result = await session.execute(
            select(User).where(
                User.telegram_id == telegram_id
            )
        )
        return result.scalar_one_or_none()


async def is_user_active(user_id: int):
    require_database()

    async with SessionLocal() as session:
        result = await session.execute(
            select(User.is_active).where(User.id == user_id)
        )
        return result.scalar_one_or_none() is True


# ==========================================
# KURSLAR
# ==========================================

async def get_published_courses(grade: str | None = None):
    require_database()

    async with SessionLocal() as session:
        query = select(Course).where(
            Course.is_published.is_(True)
        )

        if grade:
            query = query.where(Course.grade == grade)

        query = query.order_by(Course.grade, Course.id)

        result = await session.execute(query)
        return list(result.scalars().all())


async def get_course(course_id: int):
    require_database()

    async with SessionLocal() as session:
        result = await session.execute(
            select(Course).where(
                Course.id == course_id,
                Course.is_published.is_(True),
            )
        )
        return result.scalar_one_or_none()


async def get_course_lessons(course_id: int):
    require_database()

    async with SessionLocal() as session:
        course_result = await session.execute(
            select(Course.id).where(
                Course.id == course_id,
                Course.is_published.is_(True),
            )
        )

        if course_result.scalar_one_or_none() is None:
            return []

        result = await session.execute(
            select(Lesson)
            .where(
                Lesson.course_id == course_id,
                Lesson.is_published.is_(True),
            )
            .order_by(Lesson.lesson_number)
        )

        return list(result.scalars().all())


async def get_lesson(lesson_id: int):
    require_database()

    async with SessionLocal() as session:
        result = await session.execute(
            select(Lesson)
            .join(Course, Course.id == Lesson.course_id)
            .where(
                Lesson.id == lesson_id,
                Lesson.is_published.is_(True),
                Course.is_published.is_(True),
            )
        )
        return result.scalar_one_or_none()


# ==========================================
# KURSGA YOZILISH
# ==========================================

async def enroll_user(user_id: int, course_id: int):
    require_database()

    async with SessionLocal() as session:
        user_result = await session.execute(
            select(User).where(
                User.id == user_id,
                User.is_active.is_(True),
            )
        )
        user = user_result.scalar_one_or_none()

        if user is None:
            return False, "Foydalanuvchi topilmadi yoki faol emas."

        course_result = await session.execute(
            select(Course).where(
                Course.id == course_id,
                Course.is_published.is_(True),
            )
        )
        course = course_result.scalar_one_or_none()

        if course is None:
            return False, "Kurs topilmadi yoki hali ochilmagan."

        if not course.is_free:
            return False, (
                "Bu pullik kurs. Avval rasmiy to‘lovni amalga oshiring."
            )

        enrollment_result = await session.execute(
            select(Enrollment).where(
                Enrollment.user_id == user_id,
                Enrollment.course_id == course_id,
            )
        )
        enrollment = enrollment_result.scalar_one_or_none()

        if enrollment:
            if enrollment.status == "active":
                return True, "Siz ushbu kursga avval yozilgansiz."

            enrollment.status = "active"
            enrollment.enrolled_at = current_time()
        else:
            session.add(
                Enrollment(
                    user_id=user_id,
                    course_id=course_id,
                    status="active",
                )
            )

        try:
            await session.commit()
            return True, "Kursga muvaffaqiyatli yozildingiz."

        except IntegrityError:
            await session.rollback()

            enrollment_result = await session.execute(
                select(Enrollment).where(
                    Enrollment.user_id == user_id,
                    Enrollment.course_id == course_id,
                )
            )
            enrollment = enrollment_result.scalar_one_or_none()

            if enrollment and enrollment.status == "active":
                return True, "Siz ushbu kursga avval yozilgansiz."

            return False, "Kursga yozilish vaqtida xatolik yuz berdi."


async def has_course_access(user_id: int, course_id: int):
    require_database()

    async with SessionLocal() as session:
        result = await session.execute(
            select(Enrollment.id)
            .join(User, User.id == Enrollment.user_id)
            .join(Course, Course.id == Enrollment.course_id)
            .where(
                Enrollment.user_id == user_id,
                Enrollment.course_id == course_id,
                Enrollment.status == "active",
                User.is_active.is_(True),
                Course.is_published.is_(True),
            )
        )

        return result.scalar_one_or_none() is not None


# ==========================================
# DARSNI YAKUNLASH
# ==========================================

async def complete_lesson(user_id: int, lesson_id: int):
    require_database()

    async with SessionLocal() as session:
        lesson_result = await session.execute(
            select(Lesson)
            .join(Course, Course.id == Lesson.course_id)
            .where(
                Lesson.id == lesson_id,
                Lesson.is_published.is_(True),
                Course.is_published.is_(True),
            )
        )
        lesson = lesson_result.scalar_one_or_none()

        if lesson is None:
            return False

        access_result = await session.execute(
            select(Enrollment.id)
            .join(User, User.id == Enrollment.user_id)
            .where(
                Enrollment.user_id == user_id,
                Enrollment.course_id == lesson.course_id,
                Enrollment.status == "active",
                User.is_active.is_(True),
            )
        )

        if access_result.scalar_one_or_none() is None:
            return False

        progress_result = await session.execute(
            select(LessonProgress).where(
                LessonProgress.user_id == user_id,
                LessonProgress.lesson_id == lesson_id,
            )
        )
        progress = progress_result.scalar_one_or_none()

        if progress and progress.is_completed:
            return True

        now = current_time()

        if progress is None:
            progress = LessonProgress(
                user_id=user_id,
                lesson_id=lesson_id,
                is_completed=True,
                completed_at=now,
            )
            session.add(progress)
        else:
            progress.is_completed = True
            progress.completed_at = now

        try:
            await session.commit()
            return True

        except IntegrityError:
            await session.rollback()

            progress_result = await session.execute(
                select(LessonProgress).where(
                    LessonProgress.user_id == user_id,
                    LessonProgress.lesson_id == lesson_id,
                )
            )
            progress = progress_result.scalar_one_or_none()

            return bool(progress and progress.is_completed)


# ==========================================
# KURS O‘ZLASHTIRISH DARAJASI
# ==========================================

async def get_course_progress(user_id: int, course_id: int):
    require_database()

    async with SessionLocal() as session:
        access_result = await session.execute(
            select(Enrollment.id)
            .join(User, User.id == Enrollment.user_id)
            .join(Course, Course.id == Enrollment.course_id)
            .where(
                Enrollment.user_id == user_id,
                Enrollment.course_id == course_id,
                Enrollment.status == "active",
                User.is_active.is_(True),
                Course.is_published.is_(True),
            )
        )

        if access_result.scalar_one_or_none() is None:
            return {
                "total": 0,
                "completed": 0,
                "percent": 0,
            }

        total_result = await session.execute(
            select(func.count(Lesson.id)).where(
                Lesson.course_id == course_id,
                Lesson.is_published.is_(True),
            )
        )
        total = total_result.scalar_one() or 0

        completed_result = await session.execute(
            select(func.count(LessonProgress.id))
            .join(
                Lesson,
                Lesson.id == LessonProgress.lesson_id,
            )
            .where(
                LessonProgress.user_id == user_id,
                LessonProgress.is_completed.is_(True),
                Lesson.course_id == course_id,
                Lesson.is_published.is_(True),
            )
        )
        completed = completed_result.scalar_one() or 0

        percent = round(completed / total * 100) if total else 0

        return {
            "total": total,
            "completed": completed,
            "percent": percent,
        }


# ==========================================
# FOYDALANUVCHI KURSLARI
# ==========================================

async def get_user_courses(user_id: int):
    require_database()

    async with SessionLocal() as session:
        result = await session.execute(
            select(Course)
            .join(
                Enrollment,
                Enrollment.course_id == Course.id,
            )
            .join(User, User.id == Enrollment.user_id)
            .where(
                Enrollment.user_id == user_id,
                Enrollment.status == "active",
                Course.is_published.is_(True),
                User.is_active.is_(True),
            )
            .order_by(Course.id)
        )

        return list(result.scalars().all())
