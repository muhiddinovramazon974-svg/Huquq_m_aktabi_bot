
import os

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession,
)
from sqlalchemy.orm import DeclarativeBase


DATABASE_URL = os.getenv("DATABASE_URL", "")

if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgres://",
        "postgresql+asyncpg://",
        1
    )
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgresql://",
        "postgresql+asyncpg://",
        1
    )


engine = None
SessionLocal = None

if DATABASE_URL:
    engine = create_async_engine(
        DATABASE_URL,
        echo=False,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
    )

    SessionLocal = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )


class Base(DeclarativeBase):
    pass


async def get_session():
    if SessionLocal is None:
        raise RuntimeError(
            "DATABASE_URL sozlanmagan. PostgreSQL ulanishini tekshiring."
        )

    async with SessionLocal() as session:
        yield session


async def init_database():
    if engine is None:
        raise RuntimeError(
            "DATABASE_URL mavjud emas. PostgreSQL bazasini ulang."
        )

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)


async def close_database():
    if engine is not None:
        await engine.dispose()
