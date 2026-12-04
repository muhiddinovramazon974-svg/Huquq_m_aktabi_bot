
from sqlalchemy import select

from database import SessionLocal
from models import Course, Lesson, Enrollment


# =====================================================
# HUQUQ PRO — DARSLAR BAZASI
# Har bir dars: nazariya, atamalar, qonunchilik,
# LexUZ manbasi, kazus, tahlil va savollar.
# =====================================================

LESSON_SECTIONS = [
    "Nazariy bayon",
    "Asosiy tushunchalar",
    "Qonunchilik asoslari",
    "LexUZ manbalari",
    "Amaliy kazus",
    "Kazus tahlili",
    "Mustahkamlash savollari",
]


CURRICULUM = [
    {
        "grade": "8",
        "lessons": [
            {
                "title": "Davlat tushunchasi va uning belgilari",
                "duration": 45,
                "content": """
📖 DAVLAT TUSHUNCHASI VA UNING BELGILARI

1. NAZARIY BAYON

Davlat — muayyan hududda yashovchi aholi ustidan ommaviy siyosiy hokimiyatni amalga oshiradigan, suverenitetga ega bo‘lgan va umummajburiy qoidalarni belgilaydigan siyosiy tashkilotdir.

Davlat jamiyat hayotini tashkil etish, jamoat tartibini saqlash, inson huquq va erkinliklarini himoya qilish hamda mamlakat xavfsizligini ta’minlash vazifalarini bajaradi.

Davlatning asosiy belgilari:

1. Hudud — davlat hokimiyati amal qiladigan geografik makon.
2. Aholi — davlat hududida yashovchi insonlar.
3. Ommaviy hokimiyat — jamiyatni boshqaruvchi davlat organlari tizimi.
4. Suverenitet — davlatning ichki va tashqi mustaqilligi.
5. Huquq ijodkorligi — umummajburiy huquqiy qoidalarni belgilash vakolati.
6. Soliq va yig‘imlar — davlat vazifalarini moliyalashtirish manbalari.

2. ASOSIY TUSHUNCHALAR

Davlat — siyosiy-hududiy tashkilot.
Suverenitet — davlatning mustaqil oliy hokimiyati.
Hudud — davlat chegaralari doirasidagi makon.
Ommaviy hokimiyat — jamiyat nomidan boshqaruvni amalga oshiruvchi hokimiyat.
Davlat organi — davlat vakolatlarini amalga oshiruvchi tashkilot.

3. QONUNCHILIK ASOSLARI

O‘zbekiston Respublikasi Konstitutsiyasining 1-moddasiga muvofiq, O‘zbekiston boshqaruvning respublika shakliga ega bo‘lgan suveren, demokratik, huquqiy, ijtimoiy va dunyoviy davlatdir.

Konstitutsiyaning 15-moddasi Konstitutsiya va qonunlarning ustunligini belgilaydi.

4. LEXUZ MANBASI

O‘zbekiston Respublikasi Konstitutsiyasi:
https://lex.uz/docs/6445145

5. AMALIY KAZUS

Bir hududda yashovchi aholi o‘z hududida mustaqil boshqaruv organini tashkil etdi. Ushbu organ o‘zini davlat deb e’lon qildi, biroq hudud ustidan mustaqil hokimiyatga, suverenitetga va davlat organlari tizimiga ega emas.

Savol: Mazkur tashkilotni davlat deb hisoblash mumkinmi?

6. KAZUS TAHLILI

Davlat deb tan olish uchun faqat aholi yoki hududning mavjudligi yetarli emas. Davlatning muhim belgilari, jumladan ommaviy hokimiyat va suverenitet ham mavjud bo‘lishi kerak.

Kazusda tashkilot mustaqil hokimiyat va suverenitetga ega emas. Shu sababli uni to‘laqonli davlat deb baholash uchun asos yetarli emas.

7. MUSTAHKAMLASH SAVOLLARI

1. Davlat nima?
2. Davlatning asosiy belgilari qaysilar?
3. Suverenitet deganda nima tushuniladi?
4. Davlat hududi nima uchun muhim?
5. Davlatning jamiyatdagi vazifalari nimalardan iborat?
"""
            },
            {
                "title": "Davlatning funksiyalari",
                "duration": 45,
                "content": """
📖 DAVLATNING FUNKSIYALARI

1. NAZARIY BAYON

Davlat funksiyalari — davlatning jamiyat va mamlakat hayotidagi asosiy faoliyat yo‘nalishlaridir.

Davlat funksiyalari davlatning maqsad va vazifalarini amalga oshirishga xizmat qiladi.

Davlat funksiyalari ikki asosiy guruhga bo‘linadi:

ICHKI FUNKSIYALAR

1. Iqtisodiy — iqtisodiy rivojlanish uchun sharoit yaratish.
2. Ijtimoiy — aholining ijtimoiy himoyasini ta’minlash.
3. Huquqni muhofaza qilish — qonuniylik va jamoat tartibini ta’minlash.
4. Madaniy-ma’rifiy — ta’lim, fan va madaniyatni rivojlantirish.
5. Ekologik — atrof-muhitni muhofaza qilish.

TASHQI FUNKSIYALAR

1. Mudofaa — mamlakat mustaqilligi va xavfsizligini himoya qilish.
2. Xalqaro hamkorlik — boshqa davlatlar bilan aloqalarni rivojlantirish.
3. Tashqi iqtisodiy faoliyat — xalqaro savdo va iqtisodiy munosabatlarda ishtirok etish.

2. ASOSIY TUSHUNCHALAR

Funksiya — faoliyat yo‘nalishi.
Ichki funksiya — mamlakat ichidagi faoliyat.
Tashqi funksiya — xalqaro munosabatlardagi faoliyat.
Ijtimoiy himoya — aholining munosib turmush sharoitini qo‘llab-quvvatlash.
Qonuniylik — qonunlarga rioya etilishi.

3. QONUNCHILIK ASOSLARI

O‘zbekiston Respublikasi Konstitutsiyasida davlatning inson huquqlarini ta’minlash, ijtimoiy davlat tamoyillariga amal qilish, qonuniylikni mustahkamlash va mamlakat xavfsizligini ta’minlashga oid asosiy qoidalar belgilangan.

4. LEXUZ MANBASI

O‘zbekiston Respublikasi Konstitutsiyasi:
https://lex.uz/docs/6445145

5. AMALIY KAZUS

Davlat maktablar ta’lim sifatini yaxshilash uchun yangi dasturlarni joriy etdi, aholining ehtiyojmand qatlamlariga yordam ko‘rsatdi va xalqaro tashkilotlar bilan hamkorlik shartnomasini imzoladi.

Savol: Ushbu faoliyatlar davlatning qaysi funksiyalariga kiradi?

6. KAZUS TAHLILI

Ta’lim sifatini yaxshilash — madaniy-ma’rifiy va ijtimoiy yo‘nalish.
Ehtiyojmand aholiga yordam — ijtimoiy funksiya.
Xalqaro tashkilot bilan hamkorlik — tashqi funksiya.

7. MUSTAHKAMLASH SAVOLLARI

1. Davlat funksiyasi nima?
2. Ichki funksiyalarga misollar keltiring.
3. Tashqi funksiyalarga nimalar kiradi?
4. Ekologik funksiya nimani anglatadi?
5. Ta’limni rivojlantirish qaysi yo‘nalishga kiradi?
"""
            },
        ],
    },

    {
        "grade": "9",
        "lessons": [
            {
                "title": "Huquq tushunchasi va uning belgilari",
                "duration": 45,
                "content": """
📖 HUQUQ TUSHUNCHASI VA UNING BELGILARI

1. NAZARIY BAYON

Huquq — davlat tomonidan belgilangan yoki e’tirof etilgan, umummajburiy xulq-atvor qoidalari tizimidir.

Huquq jamiyatdagi munosabatlarni tartibga soladi, insonlarning huquq va majburiyatlarini belgilaydi hamda nizolarni qonuniy hal qilishga xizmat qiladi.

Huquqning asosiy belgilari:

1. Normativlik — umumiy xulq-atvor qoidalaridan iboratligi.
2. Umummajburiylik — tegishli doiradagi barcha shaxslar uchun majburiyligi.
3. Davlat tomonidan ta’minlanishi.
4. Rasmiy shaklda ifodalanishi.
5. Ijtimoiy munosabatlarni tartibga solishi.

Huquq normalari qonunlar, kodekslar va boshqa normativ-huquqiy hujjatlarda ifodalanadi.

2. ASOSIY TUSHUNCHALAR

Huquq — umummajburiy qoidalar tizimi.
Huquq normasi — muayyan munosabatni tartibga soluvchi qoida.
Qonun — oliy yuridik kuchga ega normativ-huquqiy hujjat.
Qonuniylik — huquq normalariga rioya etish.
Huquqiy munosabat — huquq normalari bilan tartibga solinadigan ijtimoiy munosabat.

3. QONUNCHILIK ASOSLARI

O‘zbekiston Respublikasi Konstitutsiyasining 15-moddasiga muvofiq, O‘zbekiston Respublikasida Konstitutsiya va qonunlarning ustunligi so‘zsiz tan olinadi.

Huquqiy normalar amaldagi qonunchilikka muvofiq qo‘llanadi.

4. LEXUZ MANBASI

O‘zbekiston Respublikasi Konstitutsiyasi:
https://lex.uz/docs/6445145

5. AMALIY KAZUS

Korxona rahbari xodimlarga ichki tartib qoidalarini e’lon qildi. Biroq ushbu qoidalardan biri amaldagi qonunchilikka zid bo‘lib chiqdi.

Savol: Korxona rahbarining ichki qoidasi qonundan ustun turishi mumkinmi?

6. KAZUS TAHLILI

Yo‘q. Korxonaning ichki hujjatlari qonunchilikka zid bo‘lishi mumkin emas. Konstitutsiya va qonunlar ustun hisoblanadi. Ichki qoidalar yuqori yuridik kuchga ega hujjatlarga muvofiq bo‘lishi shart.

7. MUSTAHKAMLASH SAVOLLARI

1. Huquq nima?
2. Huquq normasining asosiy belgisi nima?
3. Huquqning umummajburiyligi nimani anglatadi?
4. Qonun va ichki hujjat o‘rtasida qanday farq bor?
5. Qonuniylik nima?
"""
            },
            {
                "title": "Huquq manbalari",
                "duration": 45,
                "content": """
📖 HUQUQ MANBALARI

1. NAZARIY BAYON

Huquq manbasi — huquq normalari tashqi ifodasini topadigan va rasmiy mustahkamlanadigan shakldir.

Huquq manbalarining asosiy ko‘rinishlari:

1. Normativ-huquqiy hujjat.
2. Huquqiy odat.
3. Normativ shartnoma.
4. Sud precedenti — ayrim huquq tizimlarida muhim manba hisoblanadi.

O‘zbekiston huquq tizimida normativ-huquqiy hujjatlar muhim o‘rin egallaydi.

Normativ-huquqiy hujjatlarga Konstitutsiya, qonunlar, Prezident hujjatlari, Vazirlar Mahkamasi qarorlari va vakolatli organlarning normativ hujjatlari kiradi.

2. ASOSIY TUSHUNCHALAR

Huquq manbasi — huquq normasining rasmiy ifodalanish shakli.
Huquqiy odat — uzoq vaqt davomida takrorlanib, jamiyatda tan olingan va huquqiy ahamiyat kasb etgan qoida.
Normativ shartnoma — umumiy qoidalarni belgilovchi kelishuv.
Normativ-huquqiy hujjat — huquq normalarini belgilash, o‘zgartirish yoki bekor qilishga qaratilgan rasmiy hujjat.

3. QONUNCHILIK ASOSLARI

Normativ-huquqiy hujjatlar tizimi va ularni qabul qilish tartibi O‘zbekiston Respublikasining “Normativ-huquqiy hujjatlar to‘g‘risida”gi Qonuni bilan tartibga solinadi.

4. LEXUZ MANBASI

Normativ-huquqiy hujjatlar to‘g‘risidagi qonunchilik:
https://lex.uz

O‘zbekiston Respublikasi Konstitutsiyasi:
https://lex.uz/docs/6445145

5. AMALIY KAZUS

Mahallada uzoq yillardan beri qo‘llanib kelayotgan odat mavjud. Biroq ushbu odat amaldagi qonunga zid keladi.

Savol: Bunday odatni qo‘llash mumkinmi?

6. KAZUS TAHLILI

Huquqiy odat qonunchilikka zid bo‘lmasligi kerak. Qonunga zid odatni huquqiy asos sifatida qo‘llash mumkin emas. Normativ-huquqiy hujjatlarning ustunligi hisobga olinadi.

7. MUSTAHKAMLASH SAVOLLARI

1. Huquq manbasi nima?
2. Huquqiy odat nima?
3. Normativ-huquqiy hujjatga misol keltiring.
4. Normativ shartnoma nima?
5. Huquqiy odat qonunga zid bo‘lishi mumkinmi?
"""
            },
        ],
    },

    {
        "grade": "10",
        "lessons": [
            {
                "title": "Konstitutsiyaviy huquq asoslari",
                "duration": 45,
                "content": """
📖 KONSTITUTSIYAVIY HUQUQ ASOSLARI

1. NAZARIY BAYON

Konstitutsiyaviy huquq — davlat va jamiyat tuzilishi, davlat hokimiyatini tashkil etish, inson va fuqaroning asosiy huquq hamda erkinliklarini tartibga soluvchi huquq sohasi.

Ushbu huquq sohasi Konstitutsiyaga asoslanadi.

Konstitutsiyaviy huquqning asosiy yo‘nalishlari:

1. Konstitutsiyaviy tuzum asoslari.
2. Inson va fuqaroning huquqiy maqomi.
3. Davlat hokimiyatining tashkil etilishi.
4. Saylov tizimi.
5. Mahalliy davlat hokimiyati.
6. Fuqarolik jamiyati institutlari.

Konstitutsiya davlatning asosiy qonuni bo‘lib, boshqa normativ-huquqiy hujjatlar unga muvofiq bo‘lishi kerak.

2. ASOSIY TUSHUNCHALAR

Konstitutsiya — davlatning asosiy qonuni.
Konstitutsiyaviy tuzum — davlat va jamiyat hayotining asosiy prinsiplari.
Huquqiy maqom — shaxsning huquqlari, erkinliklari va majburiyatlari majmui.
Hokimiyatlar bo‘linishi — davlat hokimiyatining qonun chiqaruvchi, ijro etuvchi va sud hokimiyatiga ajratilishi.

3. QONUNCHILIK ASOSLARI

O‘zbekiston Respublikasi Konstitutsiyasi:
1-modda — davlatning asosiy tavsifi.
11-modda — davlat hokimiyatining bo‘linishi prinsipi.
15-modda — Konstitutsiya va qonunlar ustunligi.

4. LEXUZ MANBASI

O‘zbekiston Respublikasi Konstitutsiyasi:
https://lex.uz/docs/6445145

5. AMALIY KAZUS

Ijro etuvchi hokimiyat organi qonun chiqaruvchi organ vakolatiga kiradigan masala bo‘yicha mustaqil qonun qabul qilganini e’lon qildi.

Savol: Bu holat hokimiyatlar bo‘linishi prinsipiga mos keladimi?

6. KAZUS TAHLILI

Davlat hokimiyati qonun chiqaruvchi, ijro etuvchi va sud hokimiyatiga bo‘linadi. Har bir hokimiyat o‘z vakolatlari doirasida faoliyat yuritishi lozim. Ijro etuvchi organ qonun chiqaruvchi organning konstitutsiyaviy vakolatini o‘zlashtira olmaydi.

7. MUSTAHKAMLASH SAVOLLARI

1. Konstitutsiyaviy huquq nima?
2. Konstitutsiyaning huquqiy maqomi qanday?
3. Hokimiyatlar bo‘linishi nima?
4. Konstitutsiyaviy tuzum deganda nima tushuniladi?
5. Konstitutsiya nima uchun oliy yuridik kuchga ega?
"""
            },
        ],
    },

    {
        "grade": "11",
        "lessons": [
            {
                "title": "Huquqiy davlat va fuqarolik jamiyati",
                "duration": 45,
                "content": """
📖 HUQUQIY DAVLAT VA FUQAROLIK JAMIYATI

1. NAZARIY BAYON

Huquqiy davlat — davlat faoliyati huquq bilan cheklangan, inson huquqlari kafolatlangan, qonun ustuvorligi ta’minlangan davlatdir.

Huquqiy davlatning asosiy belgilari:

1. Qonun ustuvorligi.
2. Inson huquq va erkinliklarining kafolatlanishi.
3. Hokimiyatlar bo‘linishi.
4. Sud mustaqilligi.
5. Davlat organlarining qonun asosida faoliyat yuritishi.
6. Shaxs va davlatning o‘zaro mas’uliyati.

Fuqarolik jamiyati — fuqarolar va ularning birlashmalari davlatdan mustaqil ravishda ijtimoiy, iqtisodiy, madaniy va boshqa manfaatlarini amalga oshiradigan munosabatlar tizimi.

Fuqarolik jamiyati institutlariga nodavlat notijorat tashkilotlari, mahalla, ommaviy axborot vositalari va boshqa jamoat birlashmalari kiradi.

2. ASOSIY TUSHUNCHALAR

Huquqiy davlat — qonun ustuvorligiga asoslangan davlat.
Fuqarolik jamiyati — fuqarolarning erkin ijtimoiy hayoti tizimi.
Qonun ustuvorligi — barcha shaxs va organlarning qonunga rioya qilishi.
Nodavlat notijorat tashkiloti — foyda olishni asosiy maqsad qilmaydigan tashkilot.
Jamoatchilik nazorati — davlat organlari faoliyatini jamoatchilik tomonidan kuzatish va baholash.

3. QONUNCHILIK ASOSLARI

O‘zbekiston Respublikasi Konstitutsiyasining 1-moddasida O‘zbekiston huquqiy va ijtimoiy davlat sifatida belgilangan.

Konstitutsiyada inson huquqlari, davlat hokimiyati, fuqarolik jamiyati institutlari va qonun ustuvorligiga oid normalar mustahkamlangan.

4. LEXUZ MANBASI

O‘zbekiston Respublikasi Konstitutsiyasi:
https://lex.uz/docs/6445145

5. AMALIY KAZUS

Davlat organi fuqarolarning qonuniy murojaatini asossiz ravishda ko‘rib chiqmaslikka qaror qildi. Fuqarolar esa ushbu qaror yuzasidan jamoatchilik nazoratini amalga oshirish va qonuniy tartibda shikoyat qilishni rejalashtirdi.

Savol: Fuqarolarning bu harakati huquqiy davlat va fuqarolik jamiyati prinsiplariga mos keladimi?

6. KAZUS TAHLILI

Ha. Fuqarolar qonuniy murojaat qilish, davlat organlari faoliyati yuzasidan qonunda belgilangan tartibda shikoyat qilish va jamoatchilik nazoratida ishtirok etish huquqiga ega. Davlat organlari qonun doirasida faoliyat yuritishi shart.

7. MUSTAHKAMLASH SAVOLLARI

1. Huquqiy davlat nima?
2. Huquqiy davlatning asosiy belgilari qaysilar?
3. Fuqarolik jamiyati nima?
4. Jamoatchilik nazorati nima?
5. Qonun ustuvorligi qanday ta’minlanadi?
"""
            },
        ],
    },

    {
        "grade": "applicant",
        "lessons": [
            {
                "title": "Davlat va huquq nazariyasiga kirish",
                "duration": 60,
                "content": """
📖 DAVLAT VA HUQUQ NAZARIYASIGA KIRISH

1. NAZARIY BAYON

Davlat va huquq nazariyasi — davlat va huquqning vujudga kelishi, rivojlanishi, amal qilishi hamda umumiy qonuniyatlarini o‘rganuvchi fundamental yuridik fan.

Ushbu fan barcha huquq sohalarini o‘rganish uchun nazariy asos yaratadi.

Fanning asosiy vazifalari:

1. Davlatning kelib chiqishi va mohiyatini o‘rganish.
2. Huquqning vujudga kelishi va rivojlanishini tushuntirish.
3. Huquq normalari va huquqiy munosabatlarni tahlil qilish.
4. Qonuniylik va huquqiy tartibotni o‘rganish.
5. Huquqiy ong va huquqiy madaniyatni rivojlantirish.

Davlat va huquq nazariyasining asosiy metodlari:
- Dialektik metod.
- Tarixiy metod.
- Tizimli metod.
- Qiyosiy-huquqiy metod.
- Formal-yuridik metod.

2. ASOSIY TUSHUNCHALAR

Davlat va huquq nazariyasi — umumiy yuridik fan.
Metod — ilmiy o‘rganish usuli.
Huquqiy hodisa — huquq bilan bog‘liq ijtimoiy hodisa.
Huquqiy tizim — huquq normalari, institutlari va sohalarining yaxlit tizimi.
Qonuniylik — qonunlarga qat’iy rioya qilish rejimi.

3. QONUNCHILIK ASOSLARI

Davlat va huquq nazariyasi umumiy nazariy fan bo‘lib, alohida bitta qonun bilan tartibga solinmaydi. Uning nazariy xulosalari Konstitutsiya va amaldagi qonunchilikni o‘rganishda qo‘llanadi.

4. LEXUZ MANBASI

O‘zbekiston Respublikasi Konstitutsiyasi:
https://lex.uz/docs/6445145

5. AMALIY KAZUS

Talaba huquqiy munosabatni o‘rganishda faqat amaldagi qonun matnini yodlash bilan cheklanish kerakligini aytdi. Boshqa talaba esa huquqiy hodisaning kelib chiqishi, mazmuni va ijtimoiy ahamiyatini ham o‘rganish zarurligini bildirdi.

Savol: Qaysi yondashuv davlat va huquq nazariyasining vazifalariga mos?

6. KAZUS TAHLILI

Ikkinchi yondashuv to‘g‘ri. Davlat va huquq nazariyasi faqat qonun matnini yodlash bilan cheklanmaydi. U davlat va huquqning mohiyati, rivojlanishi, qonuniyatlari va ijtimoiy vazifalarini ham o‘rganadi.

7. MUSTAHKAMLASH SAVOLLARI

1. Davlat va huquq nazariyasi nimani o‘rganadi?
2. Uning asosiy vazifalari nimalardan iborat?
3. Huquqiy metod nima?
4. Formal-yuridik metod nimani anglatadi?
5. Davlat va huquq nazariyasi boshqa yuridik fanlar uchun qanday ahamiyatga ega?
"""
            },
        ],
    },
]


# =====================================================
# MAVZULARNI FORMATLASH
# =====================================================

def format_lesson(lesson: Lesson) -> str:
    return f"📚 <b>{lesson.title}</b>\n\n{lesson.content}"


def validate_lesson_content(content: str) -> bool:
    return isinstance(content, str) and len(content.strip()) >= 100


def build_lesson_template(
    title: str,
    theory: str,
    terminology: str,
    legislation: str,
    lexuz_sources: str,
    case_study: str,
    case_analysis: str,
    questions: str,
) -> str:
    sections = {
        "Nazariy bayon": theory,
        "Asosiy tushunchalar": terminology,
        "Qonunchilik asoslari": legislation,
        "LexUZ manbalari": lexuz_sources,
        "Amaliy kazus": case_study,
        "Kazus tahlili": case_analysis,
        "Mustahkamlash savollari": questions,
    }

    parts = [f"📖 <b>{title}</b>\n"]

    for heading, section_text in sections.items():
        if section_text and section_text.strip():
            parts.append(f"\n<b>{heading}</b>\n{section_text.strip()}")

    return "\n".join(parts)


# =====================================================
# KURS MAZMUNINI OLISH
# =====================================================

async def get_course_content(course_id: int):
    if SessionLocal is None:
        raise RuntimeError("Ma'lumotlar bazasi ulanmagan.")

    async with SessionLocal() as session:
        result = await session.execute(
            select(Course).where(
                Course.id == course_id,
                Course.is_published.is_(True),
            )
        )
        course = result.scalar_one_or_none()

        if course is None:
            return None

        lessons_result = await session.execute(
            select(Lesson)
            .where(
                Lesson.course_id == course_id,
                Lesson.is_published.is_(True),
            )
            .order_by(Lesson.lesson_number)
        )

        lessons = list(lessons_result.scalars().all())

        return {
            "course_id": course.id,
            "title": course.title,
            "description": course.description,
            "grade": course.grade,
            "lessons": lessons,
            "lesson_count": len(lessons),
        }


# =====================================================
# O'QUVCHI UCHUN DARSNI OLISH
# =====================================================

async def get_student_lesson(user_id: int, lesson_id: int):
    if SessionLocal is None:
        raise RuntimeError("Ma'lumotlar bazasi ulanmagan.")

    async with SessionLocal() as session:
        result = await session.execute(
            select(Lesson)
            .join(Course, Course.id == Lesson.course_id)
            .join(Enrollment, Enrollment.course_id == Course.id)
            .where(
                Lesson.id == lesson_id,
                Lesson.is_published.is_(True),
                Course.is_published.is_(True),
                Enrollment.user_id == user_id,
                Enrollment.status == "active",
            )
        )

        return result.scalar_one_or_none()
