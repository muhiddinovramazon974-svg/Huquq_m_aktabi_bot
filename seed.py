from sqlalchemy import select

from database import SessionLocal
from models import Course


COURSES = [
    {
        "title": "8-sinf — Davlat va huquq asoslari",
        "description": (
            "8-sinf o‘quvchilari uchun davlat, jamiyat, shaxs, "
            "huquq va qonuniylik asoslarini o‘rgatuvchi kurs."
        ),
        "grade": "8",
        "category": "school",
        "price": 0,
        "is_free": True,
    },
    {
        "title": "9-sinf — Davlat va huquq asoslari",
        "description": (
            "Huquq sohalari, konstitutsiyaviy huquq, "
            "fuqarolik va boshqa huquqiy bilimlar kursi."
        ),
        "grade": "9",
        "category": "school",
        "price": 0,
        "is_free": True,
    },
    {
        "title": "10-sinf — Davlat va huquq asoslari",
        "description": (
            "Davlat boshqaruvi, huquq tizimi, qonunchilik "
            "va huquqiy munosabatlarni chuqur o‘rganish."
        ),
        "grade": "10",
        "category": "school",
        "price": 0,
        "is_free": True,
    },
    {
        "title": "11-sinf — Davlat va huquq asoslari",
        "description": (
            "Huquqiy bilimlarni mustahkamlash, amaliy kazuslar "
            "va yakuniy imtihonlarga tayyorgarlik."
        ),
        "grade": "11",
        "category": "school",
        "price": 0,
        "is_free": True,
    },
    {
        "title": "Abituriyentlar — Huquq fanidan tayyorgarlik",
        "description": (
            "Huquq fanidan kirish imtihonlariga tayyorgarlik: "
            "nazariya, qonunchilik, kazuslar va sinov testlari."
        ),
        "grade": "applicant",
        "category": "applicant",
        "price": 0,
        "is_free": True,
    },
]


async def seed_courses():
    if SessionLocal is None:
        raise RuntimeError("DATABASE_URL sozlanmagan.")

    added = 0

    async with SessionLocal() as session:
        for item in COURSES:
            result = await session.execute(
                select(Course).where(
                    Course.title == item["title"],
                    Course.grade == item["grade"],
                )
            )

            if result.scalar_one_or_none() is not None:
                continue

            session.add(
                Course(
                    **item,
                    is_published=False,
                )
            )
            added += 1

        await session.commit()

    return added
