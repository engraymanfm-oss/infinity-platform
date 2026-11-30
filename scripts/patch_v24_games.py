# -*- coding: utf-8 -*-
"""v24 (تشغيل 4 مساءً 2026-11-30): +5 برامج وألعاب جديدة (سياسة #5562).

مصادر موثّقة 2026-11-30:
  · DRAGON QUEST MONSTERS: The Withered World — Switch 2 — 3 ديسمبر 2026 · Square Enix · $59.99
    (صفحة Nintendo US الرسمية: 11.7GB · فردي و أونلاين 1-4 · بونص الشراء المبكر حتى 4 يناير 2027)
  · Hela: of Mice & Magic — Switch 2 — 1 ديسمبر 2026 · MY.GAMES · $29.99
    (صفحة Nintendo UK: جهاز واحد 1-2 · أونلاين 1-4 · 5.6GB)
  · Winx Club – Moonlight Quest — PS5 — 30 نوفمبر 2026 · Balio Studio · $39.99
    (PS Store: 4.63/5 من 35 تقييمًا · 1-4 لاعبين · 32 تحديًا و24 شخصية · Steam appid 5189950)
  · Hard Shutdown — أندرويد — 28 نوفمبر 2026 · GameForever · com.hardshutdown.game
    (Google Play: الفصل الأول مجاني · فتح كامل اللعبة بشراء واحد 2.99€ في الوصول المبكر ثم 4.99€)
  · Proton Lumo Desktop — ويندوز/ماك/لينكس — 17 نوفمبر 2026 · Proton
    (مدونة Proton: Connectors وSchedules وSkills · مجاني وPlus بـ9.99$ شهريًا)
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

# إزالة التكرار الحاصل في v23 (Attack on Titan 3 مرتين)
seen = set()
dedup = []
for x in switch:
    k = (x.get("n"), x.get("date"))
    if k in seen:
        continue
    seen.add(k)
    dedup.append(x)
switch = dedup

existing = {x.get("n") for x in switch + ps5 + android}

nintendo = ("https://assets.nintendo.com/image/upload/c_fill,w_1200/q_auto/f_auto/dpr_2.0/"
            "store/software/switch2/")

new_switch = [
    {
        "n": "DRAGON QUEST MONSTERS: The Withered World",
        "pub": "Square Enix",
        "date": "3 ديسمبر 2026",
        "d": "2026-12-03",
        "usd": 59.99,
        "sar": 225,
        "i": nintendo + "70010000111167/e43f94d70499abe451f3bc452e47d3ca85c4ba7d0d55f89a976135620c2c3e90",
        "q": "Dragon Quest Monsters The Withered World Switch 2",
        "g": ["RPG", "ألعاب الأدوار", "وحوش"],
        "b3": [
            "سكوير إنكس · صادر 3 ديسمبر 2026 على Switch 2 وحدها (11.7GB) بسعر 59.99 دولار، ونحو 225 ر.س بحساب 3.75.",
            "تصاحب الوحوش وتدرّبها وتدمج اثنين لتوليد وحوش أقوى، مع أونلاين من 1 إلى 4 لاعبين وبطولة عالمية.",
            "بونص الشراء المبكر (حزمة المشيئة) حتى 4 يناير 2027، وحزمة لحم إضافية لنسخة التحميل.",
        ],
    },
    {
        "n": "Hela: of Mice & Magic",
        "pub": "MY.GAMES",
        "date": "1 ديسمبر 2026",
        "d": "2026-12-01",
        "usd": 29.99,
        "sar": 112,
        "i": "https://assets.nintendo.eu/image/private/f_auto,q_auto/uuw3lhbx9qbe3fmnvinw",
        "q": "Hela of Mice Magic Switch 2",
        "g": ["مغامرة", "عائلي", "تعاوني"],
        "b3": [
            "ماي جيمز · مغامرة ثلاثية الأبعاد بعالم مفتوح صدرت 1 ديسمبر 2026 بسعر 29.99 دولار (نحو 112 ر.س) وحجمها 5.6GB.",
            "تلعب فأرًا صغيرًا يبحث عن أعشاب ويحضّر علاجات سحرية لساحرة عجوز، بمستوحى من طبيعة شمال السويد.",
            "لعب فردي أو محلي لشخصين بشاشة مقسومة، وأونلاين حتى 4 لاعبين · تصنيف PEGI 3.",
        ],
    },
]

new_ps5 = [
    {
        "n": "Winx Club – Moonlight Quest",
        "dev": "Balio Studio",
        "y": 2026,
        "i": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/5189950/a88e7eae1eaf0b47c56b4e0ede9b2a24f618ec1d/header.jpg?t=1795992929",
        "usd": 39.99,
        "note": "عالم مفتوح وعائلي · 30 نوفمبر 2026",
        "q": "Winx Club Moonlight Quest",
        "b3": [
            "بالو ستوديو · صدرت 30 نوفمبر 2026 على PS5 وPS4 وSwitch وSwitch 2 والحاسب بسعر 39.99 دولار (نحو 150 ر.س).",
            "لعبة أكشن ومغامرة بعالم مفتوح تلعب فيها بلوم وتتحول وتطير فوق 8 مناطق من عالم ماجيكس، مع 70 مهمة و24 شخصية.",
            "تقييم PS Store 4.63 من 5 من 35 مالكًا · من 1 إلى 4 لاعبين · زي Bloom Cardix مجاني حتى 14 ديسمبر 2026.",
        ],
    },
]

new_android = [
    {
        "n": "Hard Shutdown",
        "pkg": "com.hardshutdown.game",
        "i": "https://play-lh.googleusercontent.com/pcsb/AEecphbwymmMI1W7drrN1ytbiGKRgM3E3VNlOfr7lhxhaCFuGLb_0fyVsqi_hVeRIZrD8isOE6Y1ySXNPte8uSdYn2VF6uDbzMM=s0-br30",
        "dev": "GameForever",
        "price": "الفصل الأول مجاني · فتح كامل اللعبة 2.99€",
        "note": "أكشن روجلايت HD-2D · وصول مبكر 28 نوفمبر 2026",
        "l": "https://play.google.com/store/apps/details?id=com.hardshutdown.game",
        "b3": [
            "جيم فوريفر · صدرت في الوصول المبكر على Google Play يوم 28 نوفمبر 2026 لأندرويد 7.0 فما فوق.",
            "الفصل الأول مجاني (5 مراحل و5 زعماء)، وشراء واحد بـ2.99 يورو يفتح بقية القصة و15 زعيمًا وطور Expedition اللانهائي.",
            "تعمل بلا إنترنت وبلا إعلانات · 9 أسلحة و4 ندرات loot · الحجم نحو 56 ميجابايت.",
        ],
    },
]

if new_switch[1]["n"] not in existing:
    switch = [new_switch[1]] + switch
if new_switch[0]["n"] not in existing:
    switch = [new_switch[0]] + switch
if new_ps5[0]["n"] not in existing:
    ps5 = new_ps5 + ps5
if new_android[0]["n"] not in existing:
    android = new_android + android

html = put("SWITCH2", switch, html)
html = put("PS5_GAMES", ps5, html)
html = put("ANDROID_GAMES", android, html)

# ---- APPS_DB: مجموعة جديدة أعلى القوائم
if "v24-new" not in html:
    group = (
        "{id:'v24-new', label:'جديد 30 نوفمبر 2026 — برنامج', items:[\n"
        "  {n:'Lumo Desktop', cat:'مساعد ذكاء اصطناعي خاص', pl:'ويندوز · ماك · لينكس', pr:'مجاني · Plus بـ9.99$ شهريًا', "
        "added:'2026-11-30', why:'بروتون أصدرت نسخة سطح المكتب من لومو في 17 نوفمبر 2026: موصلات للملفات والأوامر وProton Mail وDrive وMCP، "
        "وجدولة مهام متكررة، ومهارات محفوظة، مع تشفير صفري الوصول ولا تدريب على بياناتك.', "
        "l:'https://proton.me/lumo/download', src:'Proton Blog 17 نوفمبر 2026 · PCWorld'}\n"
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
