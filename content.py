from sqlalchemy import select

from database import SessionLocal
from models import Course, Lesson, Enrollment


# HUQUQ PRO — KENGAYTIRILGAN DARSLAR BAZASI
# Har bir mavzu uchun nazariya, atamalar, qonunchilik,
# amaliy kazus, tahlil va mustahkamlash savollari yaratiladi.

LEXUZ = "https://lex.uz/docs/6445145"

TOPICS = {
    "8": [
        ("O‘zbekiston Respublikasi — mustaqil davlat", "Mustaqil davlat o‘z hududida oliy hokimiyatni mustaqil amalga oshiradi va xalqaro munosabatlarda mustaqil ishtirok etadi. O‘zbekiston 1991-yil 31-avgustda davlat mustaqilligini e’lon qilgan. Mustaqillik davlat suvereniteti, o‘z Konstitutsiyasi, davlat ramzlari va mustaqil siyosat yuritish imkoniyatini anglatadi.", "Mustaqillik, suverenitet, davlat ramzlari, davlat chegarasi", "Konstitutsiyaning 1-moddasi O‘zbekistonni suveren davlat deb belgilaydi. Davlat ramzlari va hududiy yaxlitlik Konstitutsiyada mustahkamlangan.", "O‘quvchi davlat mustaqilligi faqat bayroq va gerbga ega bo‘lishdan iborat deb hisoblaydi. Bu fikr to‘g‘rimi?", "Yo‘q. Davlat ramzlari mustaqillik belgilaridan faqat ayrimlaridir. Suveren hokimiyat, hudud, aholi, qonunchilik va xalqaro munosabatlarda mustaqil ishtirok etish ham muhim."),
        ("Shaxs", "Shaxs — jamiyatda muayyan ijtimoiy munosabatlarga kirishadigan, huquq va majburiyatlarga ega inson. Shaxsning huquqiy holati uning huquqlari, erkinliklari, qonuniy manfaatlari, burchlari va javobgarligidan tarkib topadi. Inson tug‘ilganidan boshlab asosiy huquqlarga ega bo‘ladi. Ayrim huquqlarni amalga oshirish uchun qonunda belgilangan yosh yoki boshqa shartlar talab etiladi.", "Inson, shaxs, fuqaro, huquqiy maqom, huquq layoqati, muomala layoqati", "Konstitutsiyada insonning huquq va erkinliklari, tengligi va davlat tomonidan himoya qilinishi belgilangan.", "Maktab ma’muriyati o‘quvchining fikrini eshitmasdan, unga tegishli masala bo‘yicha qaror chiqardi. Qaysi huquqiy yondashuvga amal qilinishi kerak?", "O‘quvchining sha’ni, qadr-qimmati va qonuniy manfaatlari hurmat qilinishi, uning fikri yoshiga va masalaning xususiyatiga mos ravishda tinglanishi lozim."),
        ("Jamiyat", "Jamiyat — tarixan shakllangan, umumiy manfaatlar, qadriyatlar, munosabatlar va institutlar orqali birlashgan insonlar tizimi. Jamiyat oila, ta’lim, iqtisodiyot, davlat, fuqarolik jamiyati institutlari kabi tarkibiy qismlardan iborat. Inson jamiyatda yashab, ta’lim oladi, mehnat qiladi va boshqa shaxslar bilan munosabatga kirishadi.", "Jamiyat, ijtimoiy munosabat, ijtimoiy institut, oila, jamoa", "Konstitutsiyada oila, ta’lim, fuqarolik jamiyati institutlari va ijtimoiy hayotning boshqa asoslari tartibga solingan.", "Mahalla aholisi umumiy hududdagi ekologik muammoni hal etish uchun birlashdi. Bu jamiyat hayotining qaysi jihatini ko‘rsatadi?", "Bu ijtimoiy hamkorlik va fuqarolarning umumiy manfaat yo‘lida birlashishini ko‘rsatadi."),
        ("Davlat va uning belgilari", "Davlat — muayyan hududda ommaviy siyosiy hokimiyatni amalga oshiradigan suveren siyosiy tashkilot. Uning asosiy belgilari hudud, aholi, ommaviy hokimiyat, suverenitet, qonunchilik tizimi va soliqlardir. Davlat jamiyatda tartibni ta’minlaydi, inson huquqlarini himoya qiladi va umumiy vazifalarni bajaradi.", "Davlat, hudud, aholi, ommaviy hokimiyat, suverenitet, soliq", "Konstitutsiyaning 1-moddasi davlatning konstitutsiyaviy tavsifini belgilaydi.", "Bir tashkilot aholiga ega, lekin mustaqil hududi va suveren hokimiyati yo‘q. Uni davlat deb bo‘ladimi?", "Davlatning muhim belgilari birgalikda mavjud bo‘lishi kerak. Aholining o‘zi davlat maqomini yuzaga keltirmaydi."),
        ("Davlat funksiyalari", "Davlat funksiyalari — davlatning ichki va tashqi hayotdagi asosiy faoliyat yo‘nalishlari. Ichki funksiyalarga iqtisodiyotni tartibga solish, ijtimoiy himoya, ta’lim va madaniyatni rivojlantirish, qonuniylikni ta’minlash hamda ekologik muhofaza kiradi. Tashqi funksiyalarga mudofaa, xalqaro hamkorlik va tashqi iqtisodiy aloqalar kiradi.", "Funksiya, ichki funksiya, tashqi funksiya, ijtimoiy himoya, mudofaa", "Konstitutsiya davlatning inson huquqlarini ta’minlash, ijtimoiy davlat va xavfsizlikka oid vazifalarini belgilaydi.", "Davlat yangi maktablar qurdi va boshqa davlat bilan ta’lim bo‘yicha bitim tuzdi. Qaysi funksiyalar amalga oshirildi?", "Maktab qurilishi ichki ijtimoiy-ma’rifiy faoliyat, xalqaro bitim esa tashqi hamkorlik funksiyasidir."),
        ("Davlat shakllari", "Davlat shakli davlat hokimiyati qanday tashkil etilishi va amalga oshirilishini ifodalaydi. U boshqaruv shakli, davlat tuzilish shakli va siyosiy rejimdan tarkib topadi. Boshqaruv shakli monarxiya yoki respublika bo‘lishi mumkin. Davlat tuzilishi unitar yoki federativ bo‘ladi. Siyosiy rejim demokratik yoki nodemokratik ko‘rinishlarda namoyon bo‘ladi.", "Davlat shakli, monarxiya, respublika, unitar davlat, federatsiya, siyosiy rejim", "O‘zbekiston Konstitutsiyasida respublika boshqaruv shakli belgilangan.", "Mamlakatda davlat rahbari saylov orqali muayyan muddatga lavozimga keladi. Bu qaysi boshqaruv shakliga xos?", "Bu respublika boshqaruv shakliga xos belgi. Bunda davlat rahbarining vakolati va saylanish tartibi konstitutsiya bilan belgilanadi."),
        ("Davlat hokimiyati tizimi", "Davlat hokimiyati xalq manfaatlari yo‘lida davlat organlari orqali amalga oshiriladi. Hokimiyatlar bo‘linishi prinsipi qonun chiqaruvchi, ijro etuvchi va sud hokimiyatining vakolatlarini ajratadi. Bu tizim hokimiyatning bir qo‘lda jamlanishining oldini olishga, o‘zaro tiyib turish va muvozanatni ta’minlashga xizmat qiladi.", "Qonun chiqaruvchi hokimiyat, ijro etuvchi hokimiyat, sud hokimiyati, vakolat", "Konstitutsiyaning 11-moddasida davlat hokimiyatining bo‘linishi prinsipi mustahkamlangan.", "Ijro organi sudning o‘rniga aybdorlik haqida yakuniy qaror chiqarmoqchi. Bu to‘g‘rimi?", "Yo‘q. Odil sudlov sud hokimiyatining vakolatidir. Har bir organ o‘z vakolati doirasida ish yuritishi kerak."),
        ("Davlat organlari", "Davlat organi — davlat nomidan muayyan vakolatlarni amalga oshiruvchi, qonun bilan tashkil etilgan tuzilma. Davlat organlari vakolatiga, tuzilish tartibiga va faoliyat yo‘nalishiga ko‘ra farqlanadi. Ular qonuniylik, vakolat doirasida ish yuritish va fuqarolar huquqlarini hurmat qilish talablariga rioya etishi shart.", "Davlat organi, vakolat, davlat apparati, mansabdor shaxs", "Davlat organlarining vakolatlari Konstitutsiya va tegishli qonunlarda belgilanadi.", "Mansabdor shaxs qonunda ko‘rsatilmagan talabni fuqaroga qo‘ydi. Fuqaro qanday yo‘l tutishi mumkin?", "Fuqaro talabning huquqiy asosini so‘rashi va qonunda belgilangan tartibda yuqori turuvchi organ yoki sudga shikoyat qilishi mumkin."),
        ("Fuqarolik jamiyati", "Fuqarolik jamiyati — fuqarolar, jamoat birlashmalari va boshqa nodavlat institutlar o‘z manfaatlarini erkin amalga oshiradigan ijtimoiy munosabatlar tizimi. Uning institutlariga mahalla, nodavlat notijorat tashkilotlari, kasaba uyushmalari, ommaviy axborot vositalari va boshqa birlashmalar kiradi. Fuqarolik jamiyati davlat organlari faoliyati ustidan jamoatchilik nazoratini rivojlantiradi.", "Fuqarolik jamiyati, NNT, jamoat birlashmasi, jamoatchilik nazorati", "Konstitutsiyada fuqarolik jamiyati institutlari va jamoatchilik ishtirokiga oid qoidalar mavjud.", "Fuqarolar ekologik muammo yuzasidan jamoat birlashmasi tuzdi. Bu fuqarolik jamiyatining qaysi belgisidir?", "Bu fuqarolarning ixtiyoriy birlashishi va umumiy manfaatlarni qonuniy himoya qilishidir."),
        ("Huquqiy davlat", "Huquqiy davlatda davlat organlari ham, fuqarolar ham qonunga rioya qiladi. Qonun ustuvorligi, inson huquqlarining kafolatlanishi, hokimiyatlar bo‘linishi, mustaqil sud va davlat organlarining javobgarligi huquqiy davlatning asosiy belgilaridir. Davlat o‘z vakolatlarini huquq doirasida amalga oshiradi.", "Huquqiy davlat, qonun ustuvorligi, sud mustaqilligi, huquq kafolati", "Konstitutsiyaning 1-moddasida O‘zbekiston huquqiy davlat deb e’tirof etilgan.", "Davlat organi o‘z qarorini qonunga zid bo‘lsa ham bajarishni talab qildi. Huquqiy davlatda bu talab qonuniymi?", "Yo‘q. Davlat organlari ham Konstitutsiya va qonunlarga bo‘ysunadi."),
        ("Axloq va huquq", "Axloq jamiyatda ezgulik, adolat, vijdon va odob haqidagi qarashlarni ifodalaydi. Huquq esa davlat tomonidan belgilangan yoki e’tirof etilgan umummajburiy normalar tizimidir. Axloq va huquq ko‘pincha bir-birini to‘ldiradi, biroq ularning ta’minlanish usullari farq qiladi: huquq davlat kafolatiga, axloq esa jamoatchilik fikri va ichki e’tiqodga tayanadi.", "Axloq, huquq, norma, vijdon, jamoatchilik fikri", "Huquq normalari normativ-huquqiy hujjatlarda mustahkamlanadi; Konstitutsiya va qonunlar ustuvor hisoblanadi.", "Bir shaxs boshqasiga qo‘pol muomala qildi, lekin qonunbuzarlik tarkibi mavjud emas. Bu holat axloqiy baholanishi mumkinmi?", "Ha. Har bir axloqiy nomaqbul xatti-harakat avtomatik ravishda huquqbuzarlik bo‘lavermaydi."),
        ("Huquq manbalari", "Huquq manbasi huquq normasining tashqi ifodalanish shaklidir. O‘zbekiston huquq tizimida normativ-huquqiy hujjatlar muhim o‘rin tutadi. Ularga Konstitutsiya, qonunlar va qonunchilikda nazarda tutilgan boshqa hujjatlar kiradi. Huquqiy odat va normativ shartnoma ham huquq manbalarining nazariy ko‘rinishlaridir.", "Huquq manbasi, normativ-huquqiy hujjat, huquqiy odat, normativ shartnoma", "Normativ-huquqiy hujjatlar to‘g‘risidagi qonun hujjatlari hujjatlarni qabul qilish va qo‘llash tartibini belgilaydi.", "Mahalliy odat qonun talabiga zid. Uni qo‘llash mumkinmi?", "Qonunga zid odat qo‘llanmaydi. Huquqiy tartibda yuqori yuridik kuchga ega hujjatlar ustuvor."),
        ("Huquq normasi", "Huquq normasi — davlat tomonidan belgilangan yoki e’tirof etilgan, umummajburiy xulq-atvor qoidasidir. Huquq normasining klassik tarkibi gipoteza, dispozitsiya va sanksiyadan iborat deb tushuntiriladi. Gipoteza normaning qo‘llanish shartini, dispozitsiya xulq-atvor qoidasini, sanksiya esa buzilish oqibatini ifodalaydi.", "Huquq normasi, gipoteza, dispozitsiya, sanksiya, umummajburiylik", "Huquq normalari tegishli normativ-huquqiy hujjatlarda belgilanadi.", "Qoidada muayyan shart yuz bersa qanday xatti-harakat qilish kerakligi ko‘rsatilgan. Bu normaning qaysi qismi?", "Xulq-atvor qoidasini belgilaydigan qism dispozitsiya hisoblanadi."),
        ("Huquq sohalari", "Huquq tizimi o‘zaro bog‘liq huquq normalari, institutlari va sohalaridan iborat. Huquq sohalari tartibga soladigan munosabatlar predmetiga va qo‘llaydigan usuliga ko‘ra farqlanadi. Konstitutsiyaviy, fuqarolik, jinoyat, ma’muriy, mehnat, oila va boshqa huquq sohalari mavjud.", "Huquq tizimi, huquq sohasi, huquq instituti, tartibga solish predmeti", "Har bir huquq sohasi tegishli kodekslar va qonunlar bilan tartibga solinadi.", "Ish beruvchi va xodim o‘rtasidagi ish haqi nizosi qaysi huquq sohasi bilan bog‘liq?", "Bu, avvalo, mehnat huquqi bilan bog‘liq; ayrim holatlarda fuqarolik-huquqiy masalalar ham yuzaga kelishi mumkin."),
        ("Huquqiy munosabatlar", "Huquqiy munosabat — huquq normalari bilan tartibga solinadigan, ishtirokchilari subyektiv huquq va yuridik majburiyatlarga ega bo‘lgan ijtimoiy munosabat. Uning subyektlari jismoniy va yuridik shaxslar, ayrim hollarda davlat organlari bo‘lishi mumkin. Obyekt munosabat qaratilgan moddiy yoki nomoddiy manfaatdir.", "Huquqiy munosabat, subyekt, obyekt, subyektiv huquq, yuridik majburiyat", "Huquqiy munosabatlar tegishli huquq sohasi normalari asosida vujudga keladi.", "Do‘kondan mahsulot sotib olgan xaridor va sotuvchi o‘rtasida qanday munosabat yuzaga keladi?", "Oldi-sotdi bilan bog‘liq fuqarolik-huquqiy munosabat yuzaga keladi."),
        ("Huquqiy xulq-atvor", "Huquqiy xulq-atvor — shaxsning huquq normalariga mos keladigan ijtimoiy ahamiyatli xatti-harakati. U faol qonuniy xulq-atvor yoki odatiy qonuniy rioya etish shaklida namoyon bo‘lishi mumkin. Qonuniy xulq-atvor jamiyatda barqarorlik va huquqiy tartibni ta’minlaydi.", "Qonuniy xulq-atvor, huquqiy faollik, huquqiy tartibot", "Konstitutsiya va qonunlarga rioya etish har bir shaxsning konstitutsiyaviy burchidir.", "Fuqaro yo‘l harakati qoidalariga ongli ravishda amal qildi. Bu qanday xulq-atvor?", "Bu qonuniy huquqiy xulq-atvordir."),
        ("Huquqbuzarlik va yuridik javobgarlik", "Huquqbuzarlik — huquqqa xilof, aybli va qonunda javobgarlik nazarda tutilgan qilmish. Huquqbuzarlik tarkibida obyekt, obyektiv tomon, subyekt va subyektiv tomon ajratiladi. Yuridik javobgarlik sodir etilgan huquqbuzarlik uchun qonunda belgilangan tartibda qo‘llanadi.", "Huquqbuzarlik, ayb, qasd, ehtiyotsizlik, yuridik javobgarlik", "Javobgarlik turi va asoslari tegishli qonun hamda kodekslarda belgilanadi.", "Shaxs qonunda taqiqlangan harakatni bilmasdan sodir etdi. Ayb masalasi qanday aniqlanadi?", "Aybning shakli va mavjudligi ishning barcha holatlari hamda qonun talablariga muvofiq vakolatli organ tomonidan aniqlanadi."),
        ("Voyaga yetmaganlarning huquq va burchlari", "Voyaga yetmaganlar qonun bilan alohida himoya qilinadi. Ular ta’lim olish, sog‘lig‘ini saqlash, oilada tarbiyalanish, fikr bildirish va zo‘ravonlikdan himoyalanish huquqlariga ega. Yoshga qarab fuqarolik muomala layoqati, mehnatga oid huquqlar va javobgarlikning o‘ziga xos qoidalari qo‘llanadi.", "Voyaga yetmagan, bola huquqlari, ota-ona mas’uliyati, muomala layoqati", "Konstitutsiya, Oila kodeksi, Mehnat kodeksi va Bola huquqlariga oid qonunchilik qo‘llanadi.", "O‘quvchini ta’lim olishdan asossiz chetlatishdi. Qaysi huquqiy manfaat buzilishi mumkin?", "Bolaning ta’lim olish huquqi va qonuniy manfaatlari buzilishi mumkin. Holat vakolatli ta’lim organlariga qonuniy tartibda bildirilishi lozim."),
    ],
    "9": [
        ("Konstitutsiya — davlatning asosiy qonuni", "Konstitutsiya davlat va jamiyat tuzilishining asoslarini, inson huquq va erkinliklarini hamda davlat hokimiyati organlari tizimini belgilovchi oliy yuridik kuchga ega asosiy qonundir. Boshqa normativ-huquqiy hujjatlar Konstitutsiyaga zid bo‘lmasligi kerak.", "Konstitutsiya, oliy yuridik kuch, konstitutsiyaviy tuzum, qonun ustuvorligi", "O‘zbekiston Respublikasi Konstitutsiyasi 2023-yil 30-aprel referendumida qabul qilingan yangi tahrirda amal qiladi.", "Idora ichki yo‘riqnomasi Konstitutsiyaga zid talab qo‘ydi. Qaysi hujjat ustun?", "Konstitutsiya oliy yuridik kuchga ega. Ichki yo‘riqnoma unga muvofiqlashtirilishi kerak."),
        ("O‘zbekiston Respublikasi Konstitutsiyasining qabul qilinishi", "Konstitutsiya davlat mustaqilligi sharoitida yangi davlat-huquqiy tizimning asoslarini belgilash uchun qabul qilingan. U davlat suvereniteti, xalq hokimiyatchiligi, inson huquqlari, hokimiyatlar bo‘linishi va qonun ustuvorligi prinsiplarini mustahkamlaydi.", "Referendum, konstitutsiyaviy islohot, muqaddima, konstitutsiyaviy prinsip", "Konstitutsiyaning amaldagi tahriri rasmiy LexUZ bazasida e’lon qilingan.", "Konstitutsiyaga o‘zgartirish kiritish oddiy idoraviy xat bilan amalga oshirilishi mumkinmi?", "Yo‘q. Konstitutsiyaga o‘zgartirish kiritish faqat Konstitutsiyada belgilangan maxsus tartibda amalga oshiriladi."),
        ("Davlat suvereniteti va xalq hokimiyatchiligi", "Davlat suvereniteti mamlakatning ichki va tashqi mustaqilligini anglatadi. Xalq davlat hokimiyatining birdan-bir manbai hisoblanadi. Xalq hokimiyatchiligi bevosita referendum va saylovlar, shuningdek vakillik organlari orqali amalga oshiriladi.", "Suverenitet, xalq hokimiyatchiligi, referendum, saylov, vakillik", "Konstitutsiyada xalq hokimiyatchiligi va davlat suvereniteti asoslari mustahkamlangan.", "Fuqarolar muhim davlat masalasi bo‘yicha referendumda ovoz berdi. Bu hokimiyatning qaysi shakli?", "Bu xalqning bevosita hokimiyatni amalga oshirish shaklidir."),
        ("Inson va fuqaroning asosiy huquqlari", "Inson huquqlari har bir insonga tegishli bo‘lgan asosiy huquq va erkinliklardir. Fuqarolik esa shaxsning muayyan davlat bilan barqaror siyosiy-huquqiy aloqasini anglatadi. Shaxsiy, siyosiy, iqtisodiy, ijtimoiy va madaniy huquqlar farqlanadi.", "Inson huquqlari, fuqaro, shaxsiy huquqlar, siyosiy huquqlar, ijtimoiy huquqlar", "Konstitutsiyaning inson va fuqaroning huquq, erkinlik va burchlariga bag‘ishlangan normalari qo‘llanadi.", "Chet el fuqarosi O‘zbekistonda inson sha’ni va qadr-qimmatiga hurmat talab qilishi mumkinmi?", "Ha. Asosiy inson huquqlari fuqarolikdan qat’i nazar insonga tegishli bo‘ladi, qonunda belgilangan istisnolar bundan mustasno."),
        ("O‘zbekiston Respublikasida fuqarolik", "Fuqarolik shaxsning davlat bilan doimiy siyosiy-huquqiy aloqasidir. U o‘zaro huquq, burch va mas’uliyatlarda namoyon bo‘ladi. Fuqarolikni olish, tiklash va tugatish asoslari qonun bilan belgilanadi. Fuqarolik masalalarida tenglik va yagona fuqarolik prinsiplari muhimdir.", "Fuqarolik, fuqarolikni olish, tiklash, tugatish, yagona fuqarolik", "O‘zbekiston Respublikasining fuqarolik to‘g‘risidagi qonunchiligi qo‘llanadi.", "Shaxs fuqarolik masalasini og‘zaki kelishuv bilan hal qilmoqchi. Bu yetarlimi?", "Yo‘q. Fuqarolik masalalari qonunda belgilangan tartib va vakolatli organlar orqali hal qilinadi."),
        ("Fuqarolarning shaxsini tasdiqlovchi hujjatlar", "Shaxsni tasdiqlovchi hujjatlar fuqaroning shaxsini aniqlash, davlat xizmatlaridan foydalanish va huquqiy munosabatlarda ishtirok etish uchun xizmat qiladi. Hujjatlarni berish, almashtirish va ulardan foydalanish tartibi qonunchilik bilan belgilanadi.", "Shaxsni tasdiqlovchi hujjat, identifikatsiya, biometrik pasport, ID-karta", "Shaxsni tasdiqlovchi hujjatlar va migratsiya jarayonlariga oid qonunchilik qo‘llanadi.", "Fuqaro hujjati yo‘qolgani haqida xabar bermasdan undan foydalanishda davom etdi. Qanday muammo yuzaga kelishi mumkin?", "Shaxsni tasdiqlash va noqonuniy foydalanish xavfi paydo bo‘ladi. Fuqaro hujjat yo‘qolgani haqida vakolatli organga xabar berishi kerak."),
        ("O‘zbekiston Respublikasining tashqi siyosati", "Tashqi siyosat davlatning boshqa mamlakatlar va xalqaro tashkilotlar bilan munosabatlarini belgilaydi. U suveren tenglik, kuch ishlatmaslik, chegaralar daxlsizligi, nizolarni tinch yo‘l bilan hal etish va xalqaro hamkorlik prinsiplariga asoslanadi.", "Tashqi siyosat, diplomatiya, xalqaro huquq, shartnoma, suveren tenglik", "Konstitutsiyada O‘zbekiston tashqi siyosatining asosiy prinsiplari mustahkamlangan.", "Ikki davlat o‘rtasidagi nizo muzokaralar orqali hal qilindi. Bu qaysi prinsipga mos?", "Bu xalqaro nizolarni tinch yo‘l bilan hal etish prinsipiga mos."),
        ("Huquqiy munosabatlar va yuridik faktlar", "Huquqiy munosabatlar huquq normalari asosida vujudga keladi, o‘zgaradi yoki tugaydi. Bunga sabab bo‘ladigan hayotiy holatlar yuridik faktlar deyiladi. Yuridik faktlar hodisa va harakatlarga bo‘linadi; harakatlar qonuniy yoki noqonuniy bo‘lishi mumkin.", "Yuridik fakt, hodisa, harakat, huquqiy munosabat", "Fuqarolik, oila, mehnat va boshqa qonunchilik yuridik faktlarning oqibatlarini belgilaydi.", "Shaxsning tug‘ilishi muayyan huquqiy oqibatlarni keltirib chiqaradimi?", "Ha. Tug‘ilish shaxsning huquq layoqati bilan bog‘liq muhim yuridik faktdir."),
        ("Huquqbuzarlik va yuridik javobgarlik", "Huquqbuzarlik qonunga xilof va aybli qilmish bo‘lib, qonunda javobgarlik nazarda tutiladi. Javobgarlik intizomiy, fuqaroviy, ma’muriy yoki jinoiy bo‘lishi mumkin. Javobgarlikni qo‘llashda qonuniylik, aybni aniqlash va protsessual kafolatlarga rioya qilinadi.", "Huquqbuzarlik, ayb, javobgarlik, sanksiya, huquqbuzarlik tarkibi", "Tegishli javobgarlik asoslari kodekslar va maxsus qonunlarda belgilanadi.", "Shaxsga aybi isbotlanmasdan jazo tayinlandi. Bu qonuniylikka mosmi?", "Yo‘q. Javobgarlik qonunda belgilangan asos va tartibda, ayb isbotlangandan keyin qo‘llanadi."),
        ("Voyaga yetmaganlarning fuqarolik-huquqiy maqomi", "Voyaga yetmaganlarning bitim tuzish, mol-mulkka egalik qilish va majburiyatlarni bajarish imkoniyatlari yoshiga hamda qonunda belgilangan muomala layoqatiga bog‘liq. Ayrim bitimlar ota-ona yoki qonuniy vakil roziligini talab qiladi. Bolaning manfaatlari ustuvor hisoblanadi.", "Muomala layoqati, bitim, qonuniy vakil, mulkiy huquq", "Fuqarolik kodeksi va bola huquqlariga oid qonunchilik qo‘llanadi.", "Voyaga yetmagan shaxs qonunda mustaqil amalga oshirishi mumkin bo‘lmagan bitimni ota-onasining roziligisiz tuzdi. Nima tekshiriladi?", "Bitimning turi, shaxsning yoshi va qonunda belgilangan rozilik talablari tekshiriladi."),
        ("Oila huquqi va bola huquqlari", "Oila huquqi nikoh, er-xotin, ota-ona va bolalar o‘rtasidagi shaxsiy hamda mulkiy munosabatlarni tartibga soladi. Bola oilada yashash, tarbiyalanish, ta’lim olish, himoyalanish va o‘z fikrini bildirish huquqlariga ega. Ota-onalar bolalarning manfaatlarini ta’minlashi shart.", "Nikoh, oila, ota-ona, bola huquqlari, aliment", "Oila kodeksi va bola huquqlariga oid qonunchilik qo‘llanadi.", "Ota-ona farzandining ta’lim olishini asossiz chekladi. Qaysi manfaat buzilishi mumkin?", "Bolaning ta’lim olish va rivojlanish huquqi buzilishi mumkin."),
    ],
    "10": [
        ("Jamiyatda inson huquqlarining o‘rni", "Inson huquqlari jamiyatda erkinlik, tenglik, adolat va inson qadr-qimmatini ta’minlaydi. Huquqlar shaxsning davlat va jamiyat bilan munosabatlarida mezon bo‘lib xizmat qiladi. Davlat inson huquqlarini hurmat qilishi, himoya qilishi va ularni amalga oshirish uchun sharoit yaratishi lozim.", "Inson huquqlari, qadr-qimmat, tenglik, kafolat, erkinlik", "Konstitutsiyaning inson huquqlari va erkinliklariga oid normalari qo‘llanadi.", "Davlat xizmati barcha fuqarolar uchun bir xil shartlarda taqdim etilmayapti. Qaysi prinsip buzilishi mumkin?", "Tenglik va kamsitmaslik prinsiplari buzilishi mumkin."),
        ("Shaxsning huquqiy maqomi va tenghuquqlilik", "Shaxsning huquqiy maqomi huquqlar, erkinliklar, burchlar, qonuniy manfaatlar va javobgarlikdan iborat. Tenghuquqlilik barcha insonlarning qonun oldida tengligini anglatadi. Gender tenglik ayol va erkaklarning teng huquq hamda imkoniyatlarga ega bo‘lishini nazarda tutadi.", "Huquqiy maqom, tenghuquqlilik, gender tenglik, kamsitish", "Konstitutsiya va gender tenglikka oid qonunchilik qo‘llanadi.", "Ishga qabul qilishda nomzodning kasbiy malakasi emas, jinsi sababli rad javobi berildi. Bu qonuniymi?", "Bunday kamsitish qonunchilikka zid bo‘lishi mumkin. Ishga qabul qilish kasbiy mezonlar va qonuniy talablar asosida amalga oshirilishi kerak."),
        ("Inson huquqlari va huquq ustuvorligi", "Huquq ustuvorligi barcha shaxslar va davlat organlari qonunga bo‘ysunishini anglatadi. Inson huquqlarining real himoyasi mustaqil sud, adolatli protseduralar, huquqiy aniqlik va davlat organlari mas’uliyatiga bog‘liq.", "Huquq ustuvorligi, qonuniylik, adolatli sudlov, huquqiy aniqlik", "Konstitutsiya va sud-huquq tizimiga oid qonunchilik qo‘llanadi.", "Mansabdor shaxs qonundan tashqari ko‘rsatma berdi. Xodim nima qilishi kerak?", "Xodim qonuniylikka rioya etishi, noqonuniy ko‘rsatmani bajarmaslik va belgilangan tartibda xabar berish masalasini ko‘rib chiqishi kerak."),
        ("Inson huquqlari va ijtimoiy himoya", "Ijtimoiy himoya aholining ehtiyojmand qatlamlarini qo‘llab-quvvatlash, ijtimoiy xizmatlar va yordam ko‘rsatish tizimidir. U pensiya, nafaqa, tibbiy xizmat, bandlikka ko‘maklashish va boshqa choralarni qamrab oladi. Ijtimoiy davlat insonning munosib hayot kechirishi uchun sharoit yaratishga intiladi.", "Ijtimoiy himoya, ijtimoiy xizmat, nafaqa, ijtimoiy davlat", "Konstitutsiyada O‘zbekiston ijtimoiy davlat ekani belgilangan; tegishli ijtimoiy qonunchilik qo‘llanadi.", "Ehtiyojmand oila qonunda belgilangan yordam uchun murojaat qildi, ammo murojaati sababsiz rad etildi. Qanday huquqiy yo‘l mavjud?", "Rad etish asosini yozma olish va qonunda belgilangan shikoyat tartibidan foydalanish mumkin."),
        ("Inson huquqlari bo‘yicha milliy qonunchilik", "Milliy qonunchilik inson huquqlarini tan olish, kafolatlash va himoya qilish mexanizmlarini belgilaydi. Konstitutsiya asosiy kafolatlarni mustahkamlaydi, kodekslar va maxsus qonunlar esa alohida sohalarni batafsil tartibga soladi. Xalqaro shartnomalar ham milliy huquq tizimida muhim ahamiyatga ega.", "Milliy qonunchilik, xalqaro shartnoma, huquqiy kafolat, normativ hujjat", "Konstitutsiya va O‘zbekiston ishtirok etgan xalqaro shartnomalar, tegishli qonunlar qo‘llanadi.", "Shaxs huquqi buzilganda faqat bitta idoraga murojaat qilish mumkin deb o‘ylaydi. Bu to‘g‘rimi?", "Yo‘q. Huquq buzilishining turiga qarab ma’muriy organ, prokuratura, sud yoki boshqa vakolatli institutlarga qonuniy tartibda murojaat qilish mumkin."),
        ("Inson huquqlarini himoya qiluvchi organlar", "Inson huquqlarini himoya qilishda sudlar, prokuratura, Ombudsman, bolalar huquqlari bo‘yicha vakil, inson huquqlari bo‘yicha milliy institutlar va boshqa vakolatli organlar ishtirok etadi. Har bir organning vakolati qonun bilan belgilanadi.", "Ombudsman, sud, prokuratura, milliy institut, murojaat", "Tegishli organlar faoliyati Konstitutsiya va maxsus qonunlar bilan tartibga solinadi.", "Fuqaro davlat organining qaroridan norozi. U sudga murojaat qilish huquqiga egami?", "Qonunda belgilangan shart va tartibda shaxs o‘z huquq va erkinliklarini sud orqali himoya qilishi mumkin."),
        ("Jamiyatda oilaning o‘rni", "Oila jamiyatning asosiy bo‘g‘ini bo‘lib, unda tarbiya, o‘zaro g‘amxo‘rlik va avlodlar davomiyligi ta’minlanadi. Davlat oilani, onalik, otalik va bolalikni muhofaza qiladi. Oilaviy munosabatlar o‘zaro hurmat, tenglik va ixtiyoriylikka asoslanadi.", "Oila, nikoh, ota-onalik, oilani muhofaza qilish", "Konstitutsiya va Oila kodeksi oilaviy munosabatlarning asoslarini belgilaydi.", "Oila a’zolaridan biri boshqasining huquq va manfaatlarini muntazam e’tiborsiz qoldirdi. Oilaviy munosabatlarda qaysi prinsip muhim?", "O‘zaro hurmat, tenglik va oila a’zolarining qonuniy manfaatlarini hisobga olish muhim."),
        ("Nikohni tuzish va tugatish asoslari", "Nikoh qonunda belgilangan tartibda tuziladigan, er-xotin o‘rtasida huquq va majburiyatlarni vujudga keltiradigan ixtiyoriy ittifoqdir. Nikoh tuzish uchun qonunda nazarda tutilgan shartlar bajarilishi kerak. Nikohni tugatish FHDYO organi yoki sud orqali, qonunda belgilangan holatlarda amalga oshiriladi.", "Nikoh, nikoh yoshi, ixtiyoriylik, FHDYO, nikohni tugatish", "Oila kodeksining nikoh tuzish va tugatishga oid normalari qo‘llanadi.", "Shaxs bosim ostida nikohga rozilik berdi. Nikohning ixtiyoriyligi talabi bajarilganmi?", "Bosim ostidagi rozilik nikohning ixtiyoriyligi prinsipiga zid. Holat qonuniy tartibda baholanishi lozim."),
        ("Er-xotinning huquq va majburiyatlari", "Er-xotin oilada teng huquq va majburiyatlarga ega. Ular yashash joyi, kasb va mashg‘ulot tanlash, oilaviy masalalarni birgalikda hal qilish huquqiga ega. Nikoh davomida orttirilgan mol-mulkning huquqiy rejimi qonunchilik bilan belgilanadi.", "Er-xotin tengligi, umumiy mol-mulk, shaxsiy mol-mulk, nikoh shartnomasi", "Oila kodeksining er-xotinning shaxsiy va mulkiy huquqlariga oid qoidalari qo‘llanadi.", "Turmush o‘rtog‘i ikkinchisiga kasb tanlashni taqiqladi. Bu tenglik prinsipiga mosmi?", "Yo‘q. Er-xotin shaxsiy huquqlarda teng va kasb tanlash masalasini mustaqil hal qilish huquqiga ega."),
        ("Oilada bolalarning huquq va majburiyatlari", "Bola oilada yashash va tarbiyalanish, ota-onasi bilan muloqot qilish, ta’lim olish, fikrini bildirish va himoyalanish huquqlariga ega. Bola o‘z ota-onasiga hurmat bilan munosabatda bo‘lishi, yoshiga mos oilaviy va ijtimoiy burchlarni bajarishi lozim. Bolaning manfaatlari ustuvor hisoblanadi.", "Bola, bolaning manfaatlari, tarbiya, fikr bildirish, himoya", "Oila kodeksi va bola huquqlariga oid qonunchilik qo‘llanadi.", "Ota-ona bolaning fikrini umuman tinglamasdan uning manfaatiga taalluqli qaror qabul qildi. Qaysi yondashuv muhim?", "Bolaning yoshi va yetukligini hisobga olib, uning fikrini tinglash va eng yaxshi manfaatlarini ta’minlash zarur."),
        ("Ota-ona va bolalarning aliment huquqi va majburiyatlari", "Aliment — qonunda belgilangan hollarda oila a’zolarini moddiy ta’minlash uchun to‘lanadigan mablag‘. Ota-onalar voyaga yetmagan bolalarini ta’minlashi shart. Aliment miqdori va undirish tartibi kelishuv yoki sud tartibida belgilanadi.", "Aliment, ta’minot majburiyati, aliment kelishuvi, undirish", "Oila kodeksining aliment majburiyatlariga oid normalari qo‘llanadi.", "Ota-ona farzandini moddiy ta’minlashdan bosh tortdi. Qonunda qanday mexanizm mavjud?", "Aliment to‘lash to‘g‘risida kelishuv tuzish yoki sudga murojaat qilish mumkin."),
    ],
    "11": [
        ("Mehnat huquqi va mehnat munosabatlari", "Mehnat huquqi xodim va ish beruvchi o‘rtasidagi mehnat munosabatlarini tartibga soladi. Mehnat munosabatlari odatda mehnat shartnomasi asosida yuzaga keladi. Xodim mehnat vazifasini bajaradi, ish beruvchi esa xavfsiz sharoit yaratish va ish haqini o‘z vaqtida to‘lash majburiyatini oladi.", "Mehnat huquqi, xodim, ish beruvchi, mehnat shartnomasi, mehnat vazifasi", "O‘zbekiston Respublikasi Mehnat kodeksi qo‘llanadi.", "Xodim ishga qabul qilindi, lekin mehnat shartnomasi rasmiylashtirilmadi. Qanday xavf yuzaga keladi?", "Mehnat huquqlari va majburiyatlarini isbotlash hamda himoya qilish qiyinlashadi. Mehnat munosabatlari qonuniy rasmiylashtirilishi lozim."),
        ("Aholini ishga joylashtirish", "Ish bilan bandlik siyosati fuqarolarga munosib ish topishda ko‘maklashish, kasbga tayyorlash va qayta tayyorlash, ishsizlikdan himoya qilishga qaratiladi. Ishga joylashtirishda teng imkoniyatlar va kamsitmaslik prinsipi muhim.", "Bandlik, ishsiz, vakansiya, kasbga yo‘naltirish, mehnat bozori", "Aholi bandligi va mehnatga oid qonunchilik qo‘llanadi.", "Ish beruvchi nomzodni faqat uning nogironligi sababli, ishni bajarish imkoniyati baholanmasdan rad etdi. Qanday masala yuzaga keladi?", "Kamsitish ehtimoli yuzaga keladi. Ishga qabul qilishda ishning zarur talablari va teng imkoniyatlar hisobga olinishi kerak."),
        ("Mehnat shartnomasi", "Mehnat shartnomasi xodim va ish beruvchi o‘rtasidagi kelishuv bo‘lib, unda ish vazifasi, ish joyi, mehnat sharoitlari, ish haqi va boshqa shartlar belgilanadi. Shartnoma qonunda nazarda tutilgan tartibda rasmiylashtiriladi. Shartlarni o‘zgartirish va bekor qilish ham qonuniy asos va tartibga rioya etgan holda amalga oshiriladi.", "Mehnat shartnomasi, taraflar, ish vazifasi, ish haqi, bekor qilish", "Mehnat kodeksining mehnat shartnomasiga oid normalari qo‘llanadi.", "Ish beruvchi xodimning roziligisiz shartnomadagi muhim shartlarni o‘zgartirdi. Bu qanday baholanadi?", "Shartlarni o‘zgartirish Mehnat kodeksida belgilangan asos va tartibga muvofiq bo‘lishi kerak."),
        ("Ish vaqti va dam olish vaqti", "Ish vaqti xodim mehnat vazifalarini bajarishi lozim bo‘lgan vaqt hisoblanadi. Dam olish vaqti xodim mehnat majburiyatlaridan ozod bo‘lgan davrdir. Ish haftasi, kunlik ish vaqti, tanaffuslar, dam olish va bayram kunlari qonunchilik bilan tartibga solinadi.", "Ish vaqti, dam olish vaqti, tanaffus, ish haftasi, ortiqcha ish", "Mehnat kodeksining ish vaqti va dam olish vaqtiga oid normalari qo‘llanadi.", "Xodimga qonundagi cheklovlarga rioya qilmasdan muntazam ortiqcha ish yuklandi. Qanday huquqiy masala yuzaga keladi?", "Ish vaqti me’yorlari va ortiqcha ishga jalb qilish tartibi buzilgan bo‘lishi mumkin."),
        ("Mehnatga haq to‘lash", "Ish haqi xodimning mehnati uchun to‘lanadigan haqdir. Ish haqi miqdori mehnat shartnomasi, tarif tizimi va qonunchilik talablariga muvofiq belgilanadi. Ish beruvchi ish haqini belgilangan muddatlarda va to‘liq to‘lashi shart.", "Ish haqi, tarif, ustama, kompensatsiya, eng kam mehnat haqi kafolatlari", "Mehnat kodeksi va mehnatga haq to‘lashga oid normativ hujjatlar qo‘llanadi.", "Ish beruvchi ish haqini asossiz ravishda kechiktirdi. Xodim qanday huquqiy chorani ko‘rishi mumkin?", "Xodim ish beruvchiga yozma murojaat qilishi va qonunda belgilangan tartibda mehnat inspeksiyasi yoki sudga murojaat qilishi mumkin."),
        ("Intizomiy va moddiy javobgarlik", "Intizomiy javobgarlik xodim mehnat intizomini buzganida qonunda belgilangan tartibda qo‘llanadi. Moddiy javobgarlik mehnat munosabatlari doirasida yetkazilgan zarar uchun qonuniy asoslar mavjud bo‘lganda yuzaga keladi. Jazo yoki undirish chorasi protsessual kafolatlarga rioya etgan holda qo‘llanishi shart.", "Mehnat intizomi, intizomiy jazo, moddiy zarar, javobgarlik", "Mehnat kodeksining intizomiy va moddiy javobgarlikka oid normalari qo‘llanadi.", "Xodimdan zarar miqdori aniqlanmasdan pul undirishdi. Bu to‘g‘rimi?", "Zarar, ayb, sababiy bog‘lanish va undirish tartibi qonunga muvofiq aniqlanishi kerak."),
        ("Ayrim toifadagi xodimlar mehnatini tartibga solish", "Voyaga yetmaganlar, homilador ayollar, oilaviy majburiyatlari bor shaxslar, nogironligi bo‘lgan shaxslar va ayrim kasb egalari uchun mehnat qonunchiligida maxsus kafolatlar belgilanishi mumkin. Bu kafolatlar tenglikni cheklash emas, balki mehnat huquqlarini samarali himoya qilishga xizmat qiladi.", "Maxsus kafolat, voyaga yetmagan xodim, qisqartirilgan ish vaqti, mehnat muhofazasi", "Mehnat kodeksining alohida toifadagi xodimlar mehnatiga oid normalari qo‘llanadi.", "Ish beruvchi voyaga yetmagan xodimni qonunda taqiqlangan og‘ir ishga jalb qildi. Bu qonuniymi?", "Yo‘q. Voyaga yetmaganlar mehnati uchun maxsus cheklov va kafolatlar mavjud."),
        ("Mehnat muhofazasi", "Mehnat muhofazasi xodimning hayoti va sog‘lig‘ini mehnat jarayonida saqlashga qaratilgan huquqiy, tashkiliy va texnik choralar tizimidir. Ish beruvchi xavfsiz ish sharoitlarini yaratishi, yo‘riqnoma berishi va zarur himoya vositalari bilan ta’minlashi shart.", "Mehnat muhofazasi, xavfsiz sharoit, yo‘riqnoma, kasb kasalligi", "Mehnat kodeksi va mehnatni muhofaza qilishga oid qonunchilik qo‘llanadi.", "Xodimga xavfli uskuna bilan ishlashdan oldin yo‘riqnoma berilmadi. Ish beruvchining majburiyati bajarilganmi?", "Yo‘q. Xavfsizlik bo‘yicha o‘qitish va yo‘riqnoma berish ish beruvchining muhim majburiyatidir."),
        ("Ma’muriy huquq tushunchasi", "Ma’muriy huquq davlat boshqaruvi sohasidagi munosabatlarni, davlat organlari va fuqarolar o‘rtasidagi ayrim munosabatlarni tartibga soladi. U davlat boshqaruvi vakolatlari, ma’muriy tartib-taomillar va ma’muriy javobgarlik bilan bog‘liq masalalarni qamrab oladi.", "Ma’muriy huquq, davlat boshqaruvi, ma’muriy organ, ma’muriy tartib-taomil", "Ma’muriy tartib-taomillar to‘g‘risidagi qonun va Ma’muriy javobgarlik to‘g‘risidagi kodeks qo‘llanadi.", "Davlat xizmati ko‘rsatuvchi organ arizani qonunda ko‘rsatilmagan sabab bilan rad etdi. Qaysi soha qoidalari muhim?", "Ma’muriy huquq va ma’muriy tartib-taomillar qoidalari muhim."),
        ("Davlat xizmatlaridan foydalanish", "Davlat xizmatlari fuqarolar va tashkilotlarga davlat organlari tomonidan ko‘rsatiladigan xizmatlardir. Ular elektron yoki an’anaviy shaklda taqdim etilishi mumkin. Xizmat ko‘rsatishda ochiqlik, qulaylik, qonuniylik, ortiqcha hujjat talab qilmaslik va belgilangan muddatlarga rioya etish muhim.", "Davlat xizmati, elektron xizmat, ariza, ma’muriy reglament", "Davlat xizmatlari va ma’muriy tartib-taomillarga oid qonunchilik qo‘llanadi.", "Xizmat ko‘rsatuvchi organ arizachidan reglamentda nazarda tutilmagan hujjat talab qildi. Bu to‘g‘rimi?", "Talabning qonuniy asosi bo‘lishi kerak. Reglamentda nazarda tutilmagan hujjatni asossiz talab qilish mumkin emas."),
        ("Ma’muriy-huquqiy nizolar", "Ma’muriy-huquqiy nizo davlat organi yoki mansabdor shaxs qarori, harakati yoki harakatsizligi yuzasidan kelib chiqishi mumkin. Shaxs o‘z huquqi yoki qonuniy manfaatiga ta’sir qilgan qaror ustidan yuqori turuvchi organga yoki sudga qonunda belgilangan tartibda shikoyat qilishi mumkin.", "Ma’muriy nizo, ma’muriy shikoyat, harakat, harakatsizlik, sud nazorati", "Ma’muriy sud ishlarini yuritish kodeksi va ma’muriy tartib-taomillar qonunchiligi qo‘llanadi.", "Fuqaro litsenziya berishni rad etish qaroridan norozi. Qanday himoya usuli mavjud?", "Qaror ustidan qonunda belgilangan tartibda ma’muriy shikoyat yoki sudga murojaat qilish mumkin."),
        ("Ma’muriy huquqbuzarlik va javobgarlik", "Ma’muriy huquqbuzarlik — qonunchilikda ma’muriy javobgarlik nazarda tutilgan aybli, g‘ayrihuquqiy harakat yoki harakatsizlik. Ma’muriy jazo faqat vakolatli organ yoki sud tomonidan qonunda belgilangan tartibda qo‘llanadi. Shaxsning huquqlari va himoyalanish imkoniyati ta’minlanishi shart.", "Ma’muriy huquqbuzarlik, ma’muriy jazo, bayonnoma, vakolatli organ", "Ma’muriy javobgarlik to‘g‘risidagi kodeks qo‘llanadi.", "Shaxsga huquqbuzarlik mazmuni tushuntirilmasdan ma’muriy jazo tayinlandi. Qanday talab buzilishi mumkin?", "Ish yuritishdagi protsessual huquqlar, jumladan tushuntirish berish va himoyalanish huquqi buzilgan bo‘lishi mumkin."),
        ("Huquqbuzarliklarning oldini olish", "Huquqbuzarliklarning oldini olish huquqbuzarlik sabab va shart-sharoitlarini aniqlash, huquqiy tarbiya, ijtimoiy profilaktika va qonuniy choralarni amalga oshirishdan iborat. Profilaktika inson huquqlari va qonuniylikka rioya qilgan holda olib borilishi kerak.", "Profilaktika, huquqiy tarbiya, xavf omili, qonuniylik", "Huquqbuzarliklar profilaktikasiga oid qonunchilik qo‘llanadi.", "Maktabda huquqiy savodxonlik mashg‘ulotlari va maslahatlar tashkil etildi. Bu qanday faoliyat?", "Bu huquqiy tarbiya va huquqbuzarliklarning oldini olishga qaratilgan profilaktik faoliyatdir."),
    ],
    "applicant": [
        ("Davlat va huquq nazariyasiga kirish", "Davlat va huquq nazariyasi davlat va huquqning vujudga kelishi, rivojlanishi, mohiyati, vazifalari va amal qilish qonuniyatlarini o‘rganuvchi fundamental yuridik fandir. U tarmoq yuridik fanlari uchun umumiy nazariy asos yaratadi.", "Davlat va huquq nazariyasi, predmet, metod, qonuniyat, yuridik fan", "Konstitutsiya va amaldagi qonunchilik nazariy tushunchalarni amaliy tahlil qilishda asosiy manbadir.", "Talaba faqat qonun matnini yodlash huquqshunoslik uchun yetarli deb hisoblaydi. Bu fikr to‘g‘rimi?", "Yo‘q. Huquqshunos qonun matnini bilish bilan birga uning mazmuni, maqsadi, tizimi va qo‘llanishini ham tushunishi kerak."),
        ("Davlatning kelib chiqishi va mohiyati", "Davlatning kelib chiqishi haqida turli nazariyalar mavjud: teologik, patriarxal, ijtimoiy shartnoma, zo‘ravonlik, psixologik va sinfiy yondashuvlar. Har bir nazariya davlatning paydo bo‘lish sabablarini turlicha izohlaydi. Davlat mohiyati uning ijtimoiy vazifalari va hokimiyat tabiatida namoyon bo‘ladi.", "Teologik nazariya, patriarxal nazariya, ijtimoiy shartnoma, sinfiy yondashuv", "Bu nazariyalar ilmiy-nazariy qarashlar bo‘lib, alohida normativ hujjat bilan belgilanmaydi.", "Bir nazariya davlatni odamlar o‘rtasidagi kelishuv natijasi deb tushuntiradi. Bu qaysi nazariya?", "Bu ijtimoiy shartnoma nazariyasidir."),
        ("Davlat shakli", "Davlat shakli davlat hokimiyatini tashkil etish usulini ifodalaydi va boshqaruv shakli, davlat tuzilishi hamda siyosiy rejimni o‘z ichiga oladi. Ushbu elementlar davlatning konstitutsiyaviy tuzilishini kompleks tavsiflaydi.", "Boshqaruv shakli, davlat tuzilishi, siyosiy rejim, monarxiya, respublika", "Davlat shakli har bir mamlakat konstitutsiyasi va tegishli qonunchiligida mustahkamlanadi.", "Mamlakat respublika, federativ va demokratik deb tavsiflandi. Bu uch tavsif nimani bildiradi?", "Respublika — boshqaruv shakli; federativ — davlat tuzilishi; demokratik — siyosiy rejim."),
        ("Huquqning tushunchasi va mohiyati", "Huquq davlat tomonidan belgilangan yoki e’tirof etilgan umummajburiy normalar tizimidir. Huquq ijtimoiy munosabatlarni tartibga soladi, erkinlik chegaralarini belgilaydi, nizolarni hal etish va adolatni ta’minlash vositasi bo‘lib xizmat qiladi.", "Huquq, normativlik, umummajburiylik, formal aniqlik, davlat kafolati", "Konstitutsiya va normativ-huquqiy hujjatlar huquqning amaldagi ifodasini tashkil etadi.", "Jamiyatda odat tusiga kirgan qoida davlat tomonidan tan olinmagan. U avtomatik ravishda huquq normasiga aylanadimi?", "Yo‘q. Odatning huquqiy manba sifatida tan olinishi tegishli huquq tizimi va qonuniy shartlarga bog‘liq."),
        ("Huquq manbalari va normativ-huquqiy hujjatlar", "Huquq manbalari huquq normalarining tashqi ifoda shakllaridir. O‘zbekiston huquq tizimida normativ-huquqiy hujjatlar asosiy o‘rin tutadi. Hujjatlar yuridik kuchi, qabul qiluvchi subyekti va tartibga solish doirasiga ko‘ra farqlanadi.", "Huquq manbasi, normativ-huquqiy hujjat, yuridik kuch, qonun, kodeks", "Normativ-huquqiy hujjatlar to‘g‘risidagi qonunchilik qo‘llanadi.", "Quyi turuvchi idora hujjati qonunga zid norma belgiladi. Qaysi hujjat qo‘llanishi kerak?", "Yuqori yuridik kuchga ega qonun ustuvor bo‘ladi; zid quyi hujjat qonunchilikda belgilangan tartibda bartaraf etilishi kerak."),
        ("Huquq normasi va uning tarkibi", "Huquq normasi umummajburiy xulq-atvor qoidasidir. Nazariyada uning tarkibi gipoteza, dispozitsiya va sanksiyaga ajratiladi. Normativ matnda bu elementlar bitta moddada yoki turli normalarda ifodalangan bo‘lishi mumkin.", "Gipoteza, dispozitsiya, sanksiya, huquq normasi", "Huquq normalari tegishli qonun va kodekslarda ifodalanadi.", "Normada qoidani buzganlik uchun oqibat ko‘rsatilgan. Bu qaysi tarkibiy qism?", "Bu sanksiya hisoblanadi."),
        ("Huquqiy munosabat va yuridik fakt", "Huquqiy munosabat huquq normasi asosida yuzaga keladigan, ishtirokchilari huquq va majburiyatlarga ega bo‘lgan ijtimoiy munosabatdir. Uning tarkibiga subyekt, obyekt va mazmun kiradi. Yuridik faktlar huquqiy munosabatni vujudga keltiradi, o‘zgartiradi yoki tugatadi.", "Subyekt, obyekt, mazmun, yuridik fakt, huquq layoqati", "Tegishli tarmoq qonunchiligi huquqiy munosabatlarning yuzaga kelish asoslarini belgilaydi.", "Oldi-sotdi shartnomasi tuzildi. Qaysi yuridik fakt huquqiy munosabatni yuzaga keltirdi?", "Taraflarning qonuniy shartnoma tuzish harakati yuridik fakt hisoblanadi."),
        ("Huquqni amalga oshirish va qo‘llash", "Huquqni amalga oshirish huquq normalaridagi talablarni hayotga tatbiq etishdir. U rioya qilish, bajarish, foydalanish va huquqni qo‘llash shakllarida namoyon bo‘ladi. Huquqni qo‘llash vakolatli davlat organining muayyan ish bo‘yicha individual qaror chiqarish faoliyatidir.", "Rioya qilish, bajarish, foydalanish, huquqni qo‘llash, individual akt", "Huquqni qo‘llash tartibi tegishli protsessual va moddiy qonunchilik bilan belgilanadi.", "Fuqaro o‘ziga berilgan huquqdan foydalanib ariza topshirdi. Bu huquqni amalga oshirishning qaysi shakli?", "Bu huquqdan foydalanish shaklidir."),
        ("Huquqiy ong va huquqiy madaniyat", "Huquqiy ong shaxs va jamiyatning huquqqa, qonuniylikka hamda huquqiy hodisalarga munosabatini ifodalaydi. Huquqiy madaniyat huquqiy bilim, qonunga hurmat, qonuniy xulq-atvor va huquqiy faoliyat darajasida namoyon bo‘ladi.", "Huquqiy ong, huquqiy mafkura, huquqiy psixologiya, huquqiy madaniyat", "Huquqiy tarbiya va qonuniylikni mustahkamlashga oid davlat siyosati hujjatlari qo‘llanadi.", "Shaxs qonunni biladi, lekin ataylab unga rioya qilmaydi. Huquqiy madaniyatning qaysi jihati yetishmayapti?", "Huquqiy bilimni qonuniy xulq-atvorga aylantirish va qonunga hurmat jihati yetishmayapti."),
        ("Qonuniylik va huquqiy tartibot", "Qonuniylik barcha davlat organlari, mansabdor shaxslar, tashkilotlar va fuqarolarning qonunlarga aniq hamda bir xilda rioya etish rejimidir. Huquqiy tartibot qonuniylik natijasida shakllanadigan ijtimoiy munosabatlarning tartibli holatidir.", "Qonuniylik, huquqiy tartibot, intizom, kafolat", "Konstitutsiya va qonunlarning ustunligi qonuniylikning konstitutsiyaviy asosidir.", "Davlat organi o‘zi chiqargan qarorni qonunga zid ekanini bilsa ham bajartirdi. Bu qonuniylikka mosmi?", "Yo‘q. Davlat organi ham qonun doirasida ish yuritishi shart."),
        ("Huquqbuzarlik tarkibi va yuridik javobgarlik", "Huquqbuzarlik tarkibi obyekt, obyektiv tomon, subyekt va subyektiv tomondan iborat. Yuridik javobgarlik huquqbuzarlik sodir etilganda qonunda belgilangan tartibda qo‘llanadigan davlat majburlov choralaridir. Javobgarlik turi qilmishning xususiyati va qonun talablariga bog‘liq.", "Obyekt, obyektiv tomon, subyekt, subyektiv tomon, ayb, sanksiya", "Jinoyat, ma’muriy, fuqarolik va mehnat qonunchiligi qo‘llanadi.", "Qilmishda ayb mavjudligi aniqlanmasdan javobgarlik qo‘llandi. Bu qonuniy hisoblanadimi?", "Javobgarlik uchun qonunda belgilangan tarkib va protsessual shartlar aniqlanishi kerak."),
    ],
}


def make_lesson_content(title, theory, terms, law, case, analysis):
    questions = [
        f'"{title}" tushunchasini izohlang.',
        "Mavzuning asosiy belgilari va tarkibiy qismlarini sanab bering.",
        "Ushbu mavzuga oid qonunchilik normalari qanday ahamiyatga ega?",
        "Mavzuni kundalik hayotdan misol bilan tushuntiring.",
        "Amaliy vaziyatda shaxs o‘z huquq va qonuniy manfaatlarini qanday himoya qilishi mumkin?",
    ]
    return f"""📘 {title.upper()}

1. NAZARIY BAYON

{theory}

MAVZUNING AMALIY AHAMIYATI

Mazkur mavzu huquqiy savodxonlikni shakllantirish, kundalik hayotda uchraydigan vaziyatlarni qonuniy baholash va o‘z huquq hamda majburiyatlarini anglash uchun muhimdir. Har qanday huquqiy masalada avvalo voqeaning faktik holatlari aniqlanadi, so‘ng tegishli huquq normasi topiladi va shu norma holatga tatbiq etiladi.

2. ASOSIY TUSHUNCHALAR

{terms}

3. QONUNCHILIK ASOSLARI

{law}

Huquqiy qoidani qo‘llashda normativ hujjatning amaldagi tahririni tekshirish, uning yuridik kuchi va tegishli moddasini aniqlash zarur. Qonun normalari taxmin yoki norasmiy izohga emas, rasmiy matnga tayangan holda qo‘llanadi.

4. LEXUZ MANBASI

O‘zbekiston Respublikasi Konstitutsiyasi:
{LEXUZ}

Rasmiy qonunchilik bazasi:
https://lex.uz

5. AMALIY KAZUS

{case}

6. KAZUS TAHLILI

{analysis}

Kazusni yechish tartibi:
1) Vaziyatdagi muhim faktlarni ajrating.
2) Qaysi huquqiy munosabat yuzaga kelganini aniqlang.
3) Tegishli huquq sohasi va normativ hujjatni toping.
4) Huquq normasini faktlarga tatbiq eting.
5) Qonuniy xulosa chiqaring.

7. MUSTAHKAMLASH SAVOLLARI

""" + "\n".join(f"{i}. {q}" for i, q in enumerate(questions, 1))


CURRICULUM = [
    {
        "grade": grade,
        "lessons": [
            {
                "title": item[0],
                "duration": 45,
                "content": make_lesson_content(*item),
            }
            for item in items
        ],
    }
    for grade, items in TOPICS.items()
]


def format_lesson(lesson: Lesson) -> str:
    return f"📚 <b>{lesson.title}</b>\n\n{lesson.content}"


def validate_lesson_content(content: str) -> bool:
    return isinstance(content, str) and len(content.strip()) >= 300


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
