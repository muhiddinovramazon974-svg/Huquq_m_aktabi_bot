from sqlalchemy import select, func, case

from database import SessionLocal
from models import User, Course, TestAttempt, Certificate


def require_database():
    if SessionLocal is None:
        raise RuntimeError("Ma’lumotlar bazasi ulanmagan.")


async def get_top_students(limit: int = 10):
    """Test natijalariga asoslangan haqiqiy reyting."""
    require_database()

    async with SessionLocal() as session:
        result = await session.execute(
            select(
                User.full_name,
                func.count(TestAttempt.id).label("attempts"),
                func.avg(TestAttempt.percentage).label("average"),
                func.sum(
                    case((TestAttempt.passed.is_(True), 1), else_=0)
                ).label("passed"),
            )
            .join(TestAttempt, TestAttempt.user_id == User.id)
            .where(User.is_active.is_(True), User.role == "student")
            .group_by(User.id, User.full_name)
            .order_by(
                func.avg(TestAttempt.percentage).desc(),
                func.count(TestAttempt.id).desc(),
            )
            .limit(limit)
        )
        rows = result.all()

        return [
            {
                "full_name": row.full_name,
                "attempts": row.attempts or 0,
                "average": round(float(row.average or 0), 1),
                "passed": row.passed or 0,
            }
            for row in rows
        ]


async def get_user_certificates(user_id: int):
    require_database()

    async with SessionLocal() as session:
        result = await session.execute(
            select(Certificate, Course.title)
            .join(Course, Course.id == Certificate.course_id)
            .where(Certificate.user_id == user_id)
            .order_by(Certificate.issued_at.desc())
        )
        return result.all()
