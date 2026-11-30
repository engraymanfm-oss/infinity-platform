# -*- coding: utf-8 -*-
"""v25 (تشغيل 8:30 مساءً 2026-11-30): +5 برامج وألعاب جديدة (سياسة #5562).

مصادر موثّقة 2026-11-30:
  · Rayman Legends Retold — Switch 2 — 3 ديسمبر 2026 · Ubisoft · $39.99
    (صفحة Nintendo US: 23.4GB · 1-4 على جهاز واحد · تشمل Rayman Origins: Enhanced Edition)
  · THE ASCENT ULTIMATE EDITION — Switch 2 — 2 ديسمبر 2026 (US) · KRAFTON / Neon Giant
    ($26.99 بخصم 10% حتى 3 ديسمبر ثم $29.99 · تحوي DLC الثلاثة · 1-4 محلي وأونلاين)
  · Arkheron Early Access — PS5 — 27 نوفمبر 2026 · Bonfire Studios · $24.99
    (PS Store: 4.31/5 من 119 تقييمًا · 3 ضد 3 · Steam: Very Positive 85% من 184)
  · Garden by the Drop — أندرويد — 28 نوفمبر 2026 · Tokito Games · مجاني مع إعلانات
    (Google Play: com.tokitogames.dropgarden · 250+ مستوى · يعمل بلا إنترنت · 305MB)
  · Houfy — iOS وأندرويد — 28 نوفمبر 2026 · Houfy · مجاني
    (مدونة Houfy الرسمية: حجز مباشر مع المضيف · بلا عمولة على الحجز · 100 ألف وحدة في 100 دولة)
"""
import json
import re

P = "index.html"
html = open(P, encoding="utf-8").read()


def grab(name, html):
    m = re.search(r"^const " + name + r"=(\[.*\]);[ \t]*$", html, re.M)
    return json.loads(m.group(1))


def put(name, arr, html):
    line = "const " + name + "=" + json.dumps(arr, ensure_ascii=False, separators=(",", ":")) + ";"
    return re.sub(r"^const " + name + r"=\[.*\];[ \t]*$", lambda m: line, html, count=1, flags=re.M)


switch = grab("SWITCH2", html)
ps5 = grab("PS5_GAMES", html)
android = grab("ANDROID_GAMES", html)
existing = {x.get("n") for x in switch + ps5 + android}

new_switch = [
    {
        "n": "Rayman Legends Retold",
        "pub": "Ubisoft",
        "date": "3 ديسمبر 2026",
        "d": "2026-12-03",
        "usd": 39.99,
        "sar": 150,
        "i": ("https://assets.nintendo.com/image/upload/c_fill,w_1200/q_auto/f_auto/dpr_2.0/"
              "store/software/switch2/70010000111542/"
              "02197d7f7c72aa7a6be2e59cd1b05deb881110d0fdba938815645b8fdf8b7bbc"),
        "q": "Rayman Legends Retold Switch 2",
        "g": ["منصات", "عائلي", "لعب جماعي"],
        "b3": [
            "يوبي سوفت · تصدر 3 ديسمبر 2026 بسعر 39.99 دولار (نحو 150 ر.س) وحجمها 23.4GB على Switch 2.",
            "إعادة تصور للعبة المنصات الأصلية بعالم سادس غامض و4 مراحل موسيقية جديدة وقصص بصوت، مع تحسينات الرسوم.",
            "تشمل Rayman Origins: Enhanced Edition بدقة 4K · لعب كامل حتى 4 لاعبين على جهاز واحد · Kung Foot محسّن.",
        ],
    },
    {
        "n": "THE ASCENT ULTIMATE EDITION",
        "pub": "KRAFTON · Neon Giant",
        "date": "2 ديسمبر 2026",
        "d": "2026-12-02",
        "usd": 26.99,
        "sar": 101,
        "i": ("https://assets.nintendo.com/image/upload/c_fill,w_1200/q_auto/f_auto/dpr_2.0/"
              "store/software/switch2/70010000123180/"
              "4a24c6ac20ad0f71e59a50baa6460d221c4c9c0860fe9792580c5812574c01fc"),
        "q": "The Ascent Ultimate Edition Switch 2",
        "g": ["أكشن", "RPG", "تعاوني"],
        "b3": [
            "كرافتون · تصدر 2 ديسمبر 2026 في متجر الولايات المتحدة بسعر 26.99 دولارًا بخصم 10% حتى 3 ديسمبر ثم 29.99 دولار (نحو 101 ر.س).",
            "لعبة أكشن وإطلاق نار بدور تمثيلي في مدينة سايبربانك مكتظة، من منظور مائل، مع بناء شخصية بالأسلحة والقدرات.",
            "النسخة النهائية تضم القصة وثلاث إضافات: Cyber Heist وCyberSec Pack وCyber Warrior Pack · من 1 إلى 4 لاعبين محليًا وأونلاين.",
        ],
    },
]

new_ps5 = [
    {
        "n": "Arkheron Early Access",
        "dev": "Bonfire Studios",
        "y": 2026,
        "i": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3333850/header.jpg",
        "usd": 24.99,
        "note": "PvP جماعي تصاعدي · وصول مبكر 27 نوفمبر 2026",
        "q": "Arkheron Bonfire Studios",
        "b3": [
            "بونفاير ستوديوز · وصلت الوصول المبكر في 27 نوفمبر 2026 على PS5 وXbox Series وSteam بسعر 24.99 دولار (نحو 94 ر.س).",
            "لعبة 3 ضد 3 تصعد فيها الفرق برجًا وتجمع أسلحة وقدرات، وتبني بطلك من 13 «Eternal» لكل منها أربع قطع تصنع بونصًا وتحولًا.",
            "تقييم PS Store 4.31 من 5 من 119 تقييمًا · وSteam Very Positive بنسبة 85% من 184 مراجعة · نسخة الداعم بـ49.99 دولارًا.",
        ],
    },
]

new_android = [
    {
        "n": "Garden by the Drop",
        "pkg": "com.tokitogames.dropgarden",
        "i": "https://play-lh.googleusercontent.com/Q7g2mQQ3A4dMCXiN_k9yXp1FIPVEgcI7-GqxLKJoUoXvSenlUaLFk5zUVpvf7NsatoHKcAZtC991Re0pMqxMgKM=s0-br30",
        "dev": "Tokito Games",
        "price": "مجاني · مع إعلانات",
        "note": "ألغاز أنابيب وسقي حديقة · 28 نوفمبر 2026",
        "l": "https://play.google.com/store/apps/details?id=com.tokitogames.dropgarden",
        "b3": [
            "توكيتو جيمز · صدرت على Google Play في 28 نوفمبر 2026 مجانًا مع إعلانات، وحجمها نحو 305 ميجابايت.",
            "ألغاز أنابيب: أدر القطع لتوصل الماء من السحابة إلى كل زهرة بعدد قطرات محدود، وأكمل ما فاتك بجولة أخرى.",
            "أكثر من 250 مستوى في 13 عالمًا، وتبديل بين 2D المرسوم و3D من الإعدادات بنفس التقدم، وتعمل بلا إنترنت وبلا حساب.",
        ],
    },
]

if new_switch[0]["n"] not in existing:
    switch = [new_switch[0]] + switch
if new_switch[1]["n"] not in existing:
    switch = [new_switch[1]] + switch
if new_ps5[0]["n"] not in existing:
    ps5 = new_ps5 + ps5
if new_android[0]["n"] not in existing:
    android = new_android + android

html = put("SWITCH2", switch, html)
html = put("PS5_GAMES", ps5, html)
html = put("ANDROID_GAMES", android, html)

# ---- APPS_DB: مجموعة جديدة أعلى القوائم
if "v25-new" not in html:
    group = (
        "{id:'v25-new', label:'جديد 30 نوفمبر 2026 — برنامج', items:[\n"
        "  {n:'Houfy', cat:'حجز إقامات مباشر مع المالك', pl:'iOS · أندرويد', pr:'مجاني · بلا عمولة على الحجز', "
        "added:'2026-11-30', why:'تطبيق Houfy الرسمي نزل 28 نوفمبر 2026 على App Store وGoogle Play: تبحث على الخريطة وتشوف السعر الكامل "
        "وتكلم المضيف وتحجز معه مباشرة بلا رسوم خدمة على أغلب الوحدات، وأكثر من 100 ألف وحدة في 100 دولة.', "
        "l:'https://play.google.com/store/apps/details?id=com.houfy', src:'Houfy Blog 29 نوفمبر 2026'}\n"
        " ]},\n "
    )
    anchor = "const APPS_DB={"
    i = html.index(anchor)
    j = html.index("lists:[", i) + len("lists:[")
    html = html[:j] + "\n " + group + html[j:].lstrip()

open(P, "w", encoding="utf-8").write(html)


# ملفات البيانات المرآة
def upd(path, arr):
    try:
        d = json.load(open(path, encoding="utf-8"))
    except Exception:
        d = []
    have = {x.get("n") for x in d}
    for x in arr:
        if x["n"] not in have:
            d.insert(0, x)
    json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


upd("data/switch2-full.json", new_switch)
upd("data/ps5-games.json", new_ps5)
upd("data/android-games.json", new_android)
print("SWITCH2", len(switch), "PS5", len(ps5), "ANDROID", len(android))
