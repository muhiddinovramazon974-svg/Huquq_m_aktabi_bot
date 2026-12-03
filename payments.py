from datetime import datetime, timezone

from sqlalchemy import select

from database import SessionLocal
from models import Course, Payment, Enrollment, User


SUPPORTED_PROVIDERS = {"payme", "click"}


async def create_payment(
    user_id: int,
    course_id: int,
    provider: str,
):
    provider = provider.lower().strip()

    if provider not in SUPPORTED_PROVIDERS:
        return None, "To‘lov tizimi qo‘llab-quvvatlanmaydi."

    if SessionLocal is None:
        raise RuntimeError("Ma'lumotlar bazasi ulanmagan.")

    async with SessionLocal() as session:
        user = await session.get(User, user_id)
        course = await session.get(Course, course_id)

        if user is None or course is None:
            return None, "Foydalanuvchi yoki kurs topilmadi."

        if not course.is_published:
            return None, "Kurs hozircha ochilmagan."

        if course.is_free or course.price <= 0:
            return None, "Bu kurs uchun to‘lov talab qilinmaydi."

        existing = await session.execute(
            select(Enrollment).where(
                Enrollment.user_id == user_id,
                Enrollment.course_id == course_id,
                Enrollment.status == "active",
            )
        )

        if existing.scalar_one_or_none():
            return None, "Siz bu kursga allaqachon yozilgansiz."

        payment = Payment(
            user_id=user_id,
            course_id=course_id,
            amount=course.price,
            provider=provider,
            status="pending",
        )

        session.add(payment)
        await session.commit()
        await session.refresh(payment)

        return payment, "To‘lov buyurtmasi yaratildi."


async def get_payment(payment_id: int):
    if SessionLocal is None:
        raise RuntimeError("Ma'lumotlar bazasi ulanmagan.")

    async with SessionLocal() as session:
        return await session.get(Payment, payment_id)


async def get_user_payments(user_id: int):
    if SessionLocal is None:
        raise RuntimeError("Ma'lumotlar bazasi ulanmagan.")

    async with SessionLocal() as session:
        result = await session.execute(
            select(Payment)
            .where(Payment.user_id == user_id)
            .order_by(Payment.created_at.desc())
        )
        return list(result.scalars().all())


async def confirm_verified_payment(
    payment_id: int,
    provider: str,
    provider_payment_id: str,
    paid_amount: int,
):
    """
    Faqat Payme yoki Click rasmiy callback imzosi,
    buyurtma IDsi va summasi tekshirilganidan keyin chaqiriladi.
    Bot foydalanuvchisidan kelgan oddiy so‘rov bilan chaqirmang.
    """

    provider = provider.lower().strip()

    if provider not in SUPPORTED_PROVIDERS:
        return False, "Noto‘g‘ri to‘lov provayderi."

    if not provider_payment_id or paid_amount <= 0:
        return False, "To‘lov ma’lumotlari noto‘g‘ri."

    if SessionLocal is None:
        raise RuntimeError("Ma'lumotlar bazasi ulanmagan.")

    async with SessionLocal() as session:
        async with session.begin():
            result = await session.execute(
                select(Payment)
                .where(Payment.id == payment_id)
                .with_for_update()
            )
            payment = result.scalar_one_or_none()

            if payment is None:
                return False, "Buyurtma topilmadi."

            if payment.provider != provider:
                return False, "To‘lov provayderi mos kelmadi."

            if payment.amount != paid_amount:
                return False, "To‘lov summasi mos kelmadi."

            if payment.status == "paid":
                if payment.provider_payment_id == provider_payment_id:
                    return True, "To‘lov avval tasdiqlangan."
                return False, "Buyurtma boshqa to‘lov bilan tasdiqlangan."

            if payment.status != "pending":
                return False, "Buyurtma holati to‘lov uchun mos emas."

            payment.status = "paid"
            payment.provider_payment_id = provider_payment_id
            payment.paid_at = datetime.now(timezone.utc)

            result = await session.execute(
                select(Enrollment).where(
                    Enrollment.user_id == payment.user_id,
                    Enrollment.course_id == payment.course_id,
                )
            )
            enrollment = result.scalar_one_or_none()

            if enrollment is None:
                session.add(
                    Enrollment(
                        user_id=payment.user_id,
                        course_id=payment.course_id,
                        status="active",
                    )
                )
            else:
                enrollment.status = "active"

        return True, "To‘lov tasdiqlandi va kursga ruxsat berildi."
