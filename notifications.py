from aiogram import Bot
from aiogram.exceptions import (
    TelegramForbiddenError,
    TelegramBadRequest,
    TelegramRetryAfter,
)

from sqlalchemy import select

from database import SessionLocal
from models import User, Announcement


async def get_active_users():
    if SessionLocal is None:
        raise RuntimeError("Ma'lumotlar bazasi ulanmagan.")

    async with SessionLocal() as session:
        result = await session.execute(
            select(User.telegram_id).where(
                User.is_active.is_(True)
            )
        )
        return list(result.scalars().all())


async def send_announcement(
    bot: Bot,
    title: str,
    content: str,
):
    if SessionLocal is None:
        raise RuntimeError("Ma'lumotlar bazasi ulanmagan.")

    title = title.strip()
    content = content.strip()

    if not title or not content:
        return {
            "sent": 0,
            "failed": 0,
            "total": 0,
        }

    async with SessionLocal() as session:
        announcement = Announcement(
            title=title,
            content=content,
            is_active=True,
        )
        session.add(announcement)
        await session.commit()

    users = await get_active_users()

    sent = 0
    failed = 0

    message = f"📢 <b>{title}</b>\n\n{content}"

    for telegram_id in users:
        try:
            await bot.send_message(
                chat_id=telegram_id,
                text=message,
                parse_mode="HTML",
            )
            sent += 1

        except TelegramRetryAfter as error:
            failed += 1

        except (
            TelegramForbiddenError,
            TelegramBadRequest,
        ):
            failed += 1

        except Exception:
            failed += 1

    return {
        "sent": sent,
        "failed": failed,
        "total": len(users),
    }


async def send_personal_message(
    bot: Bot,
    telegram_id: int,
    message: str,
):
    try:
        await bot.send_message(
            chat_id=telegram_id,
            text=message,
        )
        return True

    except (
        TelegramForbiddenError,
        TelegramBadRequest,
    ):
        return False

    except Exception:
        return False
