from sqlalchemy import select, func

from database import SessionLocal
from models import Test, Question, TestAttempt, Enrollment


async def get_test(test_id: int):
    async with SessionLocal() as session:
        result = await session.execute(
            select(Test).where(
                Test.id == test_id,
                Test.is_active.is_(True),
            )
        )
        return result.scalar_one_or_none()


async def get_test_questions(test_id: int):
    async with SessionLocal() as session:
        result = await session.execute(
            select(Question)
            .where(Question.test_id == test_id)
            .order_by(Question.id)
        )
        return list(result.scalars().all())


async def get_available_tests(user_id: int, course_id: int):
    async with SessionLocal() as session:
        enrollment = await session.execute(
            select(Enrollment).where(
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


async def submit_test(
    user_id: int,
    test_id: int,
    answers: dict[int, int],
):
    async with SessionLocal() as session:
        test_result = await session.execute(
            select(Test).where(
                Test.id == test_id,
                Test.is_active.is_(True),
            )
        )
        test = test_result.scalar_one_or_none()

        if test is None:
            return None

        enrollment = await session.execute(
            select(Enrollment).where(
                Enrollment.user_id == user_id,
                Enrollment.course_id == test.course_id,
                Enrollment.status == "active",
            )
        )

        if enrollment.scalar_one_or_none() is None:
            return None

        question_result = await session.execute(
            select(Question).where(Question.test_id == test_id)
        )
        questions = list(question_result.scalars().all())

        if not questions:
            return None

        score = 0
        total_points = 0
        correct_count = 0

        for question in questions:
            points = max(0, question.points)
            total_points += points

            selected_answer = answers.get(question.id)

            if selected_answer == question.correct_answer:
                score += points
                correct_count += 1

        percentage = round(score / total_points * 100) if total_points else 0
        passed = percentage >= test.pass_percent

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
        }


async def get_test_history(user_id: int):
    async with SessionLocal() as session:
        result = await session.execute(
            select(TestAttempt)
            .where(TestAttempt.user_id == user_id)
            .order_by(TestAttempt.completed_at.desc())
        )
        return list(result.scalars().all())


async def get_user_test_statistics(user_id: int):
    async with SessionLocal() as session:
        result = await session.execute(
            select(
                func.count(TestAttempt.id),
                func.avg(TestAttempt.percentage),
                func.sum(TestAttempt.passed.cast(int)),
            ).where(TestAttempt.user_id == user_id)
        )

        count, average, passed = result.one()

        return {
            "attempts": count or 0,
            "average_percentage": round(average or 0, 1),
            "passed": passed or 0,
        }
