
from datetime import datetime, timezone

from sqlalchemy import (
    BigInteger,
    Integer,
    String,
    Text,
    Boolean,
    ForeignKey,
    DateTime,
    UniqueConstraint,
    CheckConstraint,
    Index,
    JSON,
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


def current_time():
    return datetime.now(timezone.utc)


# 1. FOYDALANUVCHILAR
class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        Index("ix_users_role_active", "role", "is_active"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    telegram_id: Mapped[int] = mapped_column(
        BigInteger, unique=True, index=True
    )
    full_name: Mapped[str] = mapped_column(String(255))
    username: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    phone: Mapped[str | None] = mapped_column(
        String(30), nullable=True
    )
    grade: Mapped[str | None] = mapped_column(
        String(30), nullable=True
    )
    role: Mapped[str] = mapped_column(
        String(30), default="student"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=current_time
    )


# 2. KURSLAR
class Course(Base):
    __tablename__ = "courses"
    __table_args__ = (
        CheckConstraint("price >= 0", name="ck_course_price"),
        Index("ix_courses_grade_published", "grade", "is_published"),
        Index("ix_courses_category_published", "category", "is_published"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text)
    grade: Mapped[str] = mapped_column(String(30))
    category: Mapped[str] = mapped_column(
        String(50), default="school"
    )
    price: Mapped[int] = mapped_column(Integer, default=0)
    is_free: Mapped[bool] = mapped_column(Boolean, default=True)
    is_published: Mapped[bool] = mapped_column(
        Boolean, default=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=current_time
    )


# 3. DARSLAR
class Lesson(Base):
    __tablename__ = "lessons"
    __table_args__ = (
        UniqueConstraint(
            "course_id", "lesson_number",
            name="uq_course_lesson_number"
        ),
        CheckConstraint(
            "lesson_number > 0",
            name="ck_lesson_number_positive"
        ),
        CheckConstraint(
            "duration_minutes > 0",
            name="ck_lesson_duration_positive"
        ),
        Index("ix_lessons_course_published", "course_id", "is_published"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"),
        index=True
    )
    title: Mapped[str] = mapped_column(String(255))
    content: Mapped[str] = mapped_column(Text)
    lesson_number: Mapped[int] = mapped_column(Integer)
    duration_minutes: Mapped[int] = mapped_column(
        Integer, default=30
    )
    is_published: Mapped[bool] = mapped_column(
        Boolean, default=False
    )


# 4. KURSGA YOZILISH
class Enrollment(Base):
    __tablename__ = "enrollments"
    __table_args__ = (
        UniqueConstraint(
            "user_id", "course_id",
            name="uq_user_course"
        ),
        Index("ix_enrollments_user_status", "user_id", "status"),
        Index("ix_enrollments_course_status", "course_id", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE")
    )
    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE")
    )
    status: Mapped[str] = mapped_column(
        String(30), default="active"
    )
    enrolled_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=current_time
    )


# 5. DARSLARNI O‘ZLASHTIRISH
class LessonProgress(Base):
    __tablename__ = "lesson_progress"
    __table_args__ = (
        UniqueConstraint(
            "user_id", "lesson_id",
            name="uq_user_lesson_progress"
        ),
        Index("ix_progress_user_completed", "user_id", "is_completed"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE")
    )
    lesson_id: Mapped[int] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE")
    )
    is_completed: Mapped[bool] = mapped_column(
        Boolean, default=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


# 6. TESTLAR
class Test(Base):
    __tablename__ = "tests"
    __table_args__ = (
        CheckConstraint(
            "pass_percent >= 0 AND pass_percent <= 100",
            name="ck_test_pass_percent"
        ),
        CheckConstraint(
            "time_limit_minutes > 0",
            name="ck_test_time_limit"
        ),
        Index("ix_tests_course_active", "course_id", "is_active"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE")
    )
    lesson_id: Mapped[int | None] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"),
        nullable=True
    )
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )
    pass_percent: Mapped[int] = mapped_column(
        Integer, default=60
    )
    time_limit_minutes: Mapped[int] = mapped_column(
        Integer, default=30
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=False
    )


# 7. TEST SAVOLLARI
class Question(Base):
    __tablename__ = "questions"
    __table_args__ = (
        CheckConstraint(
            "points > 0",
            name="ck_question_points_positive"
        ),
        Index("ix_questions_test", "test_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    test_id: Mapped[int] = mapped_column(
        ForeignKey("tests.id", ondelete="CASCADE"),
        index=True
    )
    question_text: Mapped[str] = mapped_column(Text)
    options: Mapped[list] = mapped_column(JSON)
    correct_answer: Mapped[int] = mapped_column(Integer)
    explanation: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )
    points: Mapped[int] = mapped_column(Integer, default=1)


# 8. TEST TOPSHIRISH NATIJALARI
class TestAttempt(Base):
    __tablename__ = "test_attempts"
    __table_args__ = (
        CheckConstraint(
            "score >= 0 AND total_points >= 0",
            name="ck_attempt_points"
        ),
        CheckConstraint(
            "percentage >= 0 AND percentage <= 100",
            name="ck_attempt_percentage"
        ),
        Index("ix_attempts_user_date", "user_id", "completed_at"),
        Index("ix_attempts_test_user", "test_id", "user_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE")
    )
    test_id: Mapped[int] = mapped_column(
        ForeignKey("tests.id", ondelete="CASCADE")
    )
    score: Mapped[int] = mapped_column(Integer, default=0)
    total_points: Mapped[int] = mapped_column(
        Integer, default=0
    )
    percentage: Mapped[int] = mapped_column(
        Integer, default=0
    )
    passed: Mapped[bool] = mapped_column(
        Boolean, default=False
    )
    completed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=current_time
    )


# 9. TO‘LOVLAR
class Payment(Base):
    __tablename__ = "payments"
    __table_args__ = (
        UniqueConstraint(
            "provider", "provider_payment_id",
            name="uq_payment_provider_transaction"
        ),
        CheckConstraint(
            "amount > 0",
            name="ck_payment_amount_positive"
        ),
        Index("ix_payments_user_status", "user_id", "status"),
        Index("ix_payments_course_status", "course_id", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )
    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id")
    )
    amount: Mapped[int] = mapped_column(Integer)
    provider: Mapped[str] = mapped_column(String(30))
    provider_payment_id: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    status: Mapped[str] = mapped_column(
        String(30), default="pending"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=current_time
    )
    paid_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


# 10. SERTIFIKATLAR
class Certificate(Base):
    __tablename__ = "certificates"
    __table_args__ = (
        UniqueConstraint(
            "user_id", "course_id",
            name="uq_certificate_user_course"
        ),
        Index("ix_certificates_user", "user_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )
    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id")
    )
    certificate_code: Mapped[str] = mapped_column(
        String(100), unique=True
    )
    issued_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=current_time
    )


# 11. E'LONLAR
class Announcement(Base):
    __tablename__ = "announcements"
    __table_args__ = (
        Index("ix_announcements_active_date", "is_active", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(255))
    content: Mapped[str] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=current_time
    )


# 12. ESKI BUYURTMALAR BILAN MOSLIK
class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )
    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id")
    )
    amount: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(
        String(50), default="pending"
    )
    payment_method: Mapped[str] = mapped_column(
        String(30)
    )
