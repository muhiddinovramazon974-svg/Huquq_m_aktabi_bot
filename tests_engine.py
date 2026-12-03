
from sqlalchemy import select, func, case

from database import SessionLocal
from models import Test, Question, TestAttempt, Enrollment


# ==========================================
# BAZA TEKSHIRUVI
# ==========================================

def require_database():
    if SessionLocal is None:
        raise RuntimeError(
            "Ma'lumotlar bazasi ulanmagan. PostgreSQL sozlamalarini tekshiring."
        )


# ==========================================
# TESTNI OLISH
# ==========================================

async def get_test(test_id: int):
    require_database()

    async with SessionLocal() as session:
        result = await session.execute(
            select(Test).where(
                Test.id == test_id,
                Test.is_active.is_(True),
            )
        )

        return result.scalar_one_or_none()


# ==========================================
# TEST SAVOLLARI
# ==========================================

async def get_test_questions(test_id: int):
    require_database()

    async with SessionLocal() as session:
        test_result = await session.execute(
            select(Test.id).where(
                Test.id == test_id,
                Test.is_active.is_(True),
            )
        )

        if test_result.scalar_one_or_none() is None:
            return []

        result = await session.execute(
            select(Question)
            .where(Question.test_id == test_id)
            .order_by(Question.id)
        )

        return list(result.scalars().all())


# ==========================================
# FOYDALANUVCHI UCHUN TESTLAR
# ==========================================

async def get_available_tests(user_id: int, course_id: int):
    require_database()

    async with SessionLocal() as session:
        enrollment = await session.execute(
            select(Enrollment.id).where(
                Enrollment.user_id == user_id,
                Enrollment.course_id == course_id,
                Enrollment.status == "active",
            )
        )

        if enrollment.scalar_one_or_none() is None:
            return []

        result = await session.execute(
            select(Test)
            .where(
                Test.course_id == course_id,
                Test.is_active.is_(True),
            )
            .order_by(Test.id)
        )

        return list(result.scalars().all())


# ==========================================
# TESTNI BAHOLASH VA NATIJANI SAQLASH
# ==========================================

async def submit_test(
    user_id: int,
    test_id: int,
    answers: dict[int, int],
):
    require_database()

    if not isinstance(answers, dict):
        return None

    async with SessionLocal() as session:

        # Faol testni tekshirish
        test_result = await session.execute(
            select(Test).where(
                Test.id == test_id,
                Test.is_active.is_(True),
            )
        )

        test = test_result.scalar_one_or_none()

        if test is None:
            return None

        # Kursga yozilganlikni tekshirish
        enrollment = await session.execute(
            select(Enrollment.id).where(
                Enrollment.user_id == user_id,
                Enrollment.course_id == test.course_id,
                Enrollment.status == "active",
            )
        )

        if enrollment.scalar_one_or_none() is None:
            return None

        # Test savollarini olish
        question_result = await session.execute(
            select(Question)
            .where(Question.test_id == test_id)
            .order_by(Question.id)
        )

        questions = list(question_result.scalars().all())

        if not questions:
            return None

        question_ids = {question.id for question in questions}

        # Savolga tegishli bo'lmagan javoblarni qabul qilmaslik
        if not set(answers.keys()).issubset(question_ids):
            return None

        score = 0
        total_points = 0
        correct_count = 0

        for question in questions:
            points = max(0, question.points or 0)
            total_points += points

            selected_answer = answers.get(question.id)

            # Javob indeksi butun son bo'lishi kerak
            if (
                isinstance(selected_answer, int)
                and not isinstance(selected_answer, bool)
                and selected_answer >= 0
                and selected_answer == question.correct_answer
            ):
                score += points
                correct_count += 1

        if total_points <= 0:
            return None

        percentage = round(
            score / total_points * 100
        )

        pass_percent = test.pass_percent or 0
        passed = percentage >= pass_percent

        # Natijani saqlash
        attempt = TestAttempt(
            user_id=user_id,
            test_id=test_id,
            score=score,
            total_points=total_points,
            percentage=percentage,
            passed=passed,
        )

        session.add(attempt)

        await session.commit()
        await session.refresh(attempt)

        return {
            "attempt_id": attempt.id,
            "score": score,
            "total_points": total_points,
            "percentage": percentage,
            "correct_count": correct_count,
            "question_count": len(questions),
            "passed": passed,
            "pass_percent": pass_percent,
        }


# ==========================================
# TESTLAR TARIXI
# ==========================================

async def get_test_history(user_id: int):
    require_database()

    async with SessionLocal() as session:
        result = await session.execute(
            select(TestAttempt)
            .where(TestAttempt.user_id == user_id)
            .order_by(TestAttempt.completed_at.desc())
        )

        return list(result.scalars().all())


# ==========================================
# TEST STATISTIKASI
# ==========================================

async def get_user_test_statistics(user_id: int):
    require_database()

    async with SessionLocal() as session:
        result = await session.execute(
            select(
                func.count(TestAttempt.id),
                func.avg(TestAttempt.percentage),
                func.sum(
                    case(
                        (TestAttempt.passed.is_(True), 1),
                        else_=0,
                    )
                ),
            ).where(
                TestAttempt.user_id == user_id
            )
        )

        count, average, passed = result.one()

        return {
            "attempts": count or 0,
            "average_percentage": round(average or 0, 1),
            "passed": passed or 0,
            "failed": (count or 0) - (passed or 0),
        }
