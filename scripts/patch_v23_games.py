# -*- coding: utf-8 -*-
"""v23: +5 برامج وألعاب جديدة في قسم التطبيقات والألعاب (سياسة #5562).

مصادر موثّقة 2026-11-30:
  · Monster Hunter Wilds على Switch 2 — 4 ديسمبر 2026 · Nintendo Store · $39.99 (عرض 29.99)
  · Attack on Titan 3 — 10 ديسمبر 2026 · Koei Tecmo · $69.99
  · GrimKeep — PS5 · 30 نوفمبر 2026 · Resolution Games · $14.99 (صفحة PS Store)
  · Monster Hunter Outlanders — أندرويد · Level Infinite/TiMi · مجاني + مشتريات (Google Play com.tencent.mhadv)
  · Chatterfly — Tencent · 30 نوفمبر 2026 · ويندوز/ماك/أندرويد/iOS · مجاني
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

nintendo = ("https://assets.nintendo.com/image/upload/c_scale,w_360/q_auto/f_auto/dpr_2.0/"
            "store/software/switch2/")

new_switch = [
    {
        "n": "Monster Hunter Wilds – Nintendo Switch 2 Edition",
        "pub": "Capcom",
        "date": "4 ديسمبر 2026",
        "d": "2026-12-04",
        "usd": 39.99,
        "sar": 150,
        "i": nintendo + "70010000102602/5cc769a61c646305041e9a10c884ae3c7900e01d6daacb603c50f0667f0bb49a",
        "q": "Monster Hunter Wilds Switch 2",
        "g": ["أكشن", "RPG", "تعاوني"],
        "b3": [
            "كابكوم · إصدار Switch 2 يصدر 4 ديسمبر 2026 بسعر 39.99 دولار، ونحو 29.99 دولار للحجز المسبق حتى 3 ديسمبر.",
            "نسخة محمولة كاملة من لعبة الصيد الضخمة بنمط لعب حتى 4 لاعبين ودعم وحدة التحكم.",
            "نحو 150 ر.س في السعودية بحساب 3.75 · لا يوجد سعر رسمي سعودي منشور بعد.",
        ],
    },
    {
        "n": "Attack on Titan 3",
        "pub": "Koei Tecmo",
        "date": "10 ديسمبر 2026",
        "d": "2026-12-10",
        "usd": 69.99,
        "sar": 262,
        "i": nintendo + "70010000104377/ff5a2a4afa6e452b02c846bc83327edfeeac7d56c2b1155a687e4612d88afb16",
        "q": "Attack on Titan 3",
        "g": ["أكشن", "مغامرة"],
        "b3": [
            "كوي تيكمو · الإصدار الثالث يصدر 10 ديسمبر 2026 على Switch 2 وPS5 بسعر 69.99 دولار.",
            "قتال بحرية ضد العمالقة مع فريق من الشخصيات، ونسخة Switch 2 لا تشمل مفتاح الوصول المبكر.",
            "نحو 262 ر.س تقديريًا بحساب 3.75 · السعر السعودي الرسمي يُعلن في المتجر.",
        ],
    },
]

new_ps5 = [
    {
        "n": "GrimKeep",
        "dev": "Resolution Games",
        "y": 2026,
        "i": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3509380/header.jpg",
        "usd": 14.99,
        "note": "روجلايت نرد داكن · 30 نوفمبر 2026",
        "q": "GrimKeep",
        "b3": [
            "Resolution Games · صدر 30 نوفمبر 2026 على PS5 والكمبيوتر بسعر 14.99 دولار (نحو 56 ر.س).",
            "باني نرد روجلايت في مدينة ملعونة: اجمع العناصر ورمِ النرد ورتّب بناءك قبل الأميرة والوحوش.",
            "تقييم PS Store 4.63 من 5 من 16 تقييمًا · لعب فردي وأوفلاين.",
        ],
    },
]

new_android = [
    {
        "n": "Monster Hunter Outlanders",
        "pkg": "com.tencent.mhadv",
        "i": "https://play-lh.googleusercontent.com/B4uYewhDjtnfuwQShUr2EMiptP5GlTOFk6tlWtVMXucGz9GBWboePEzEVVHm_lM16BZLIpi9cRbhZikcrxjmQQ=s0-br30",
        "dev": "Level Infinite · TiMi Studio Group",
        "price": "مجاني · مشتريات داخلية",
        "note": "صيد وتعاون حتى 4 لاعبين · 4.6★",
        "l": "https://play.google.com/store/apps/details?id=com.tencent.mhadv",
        "b3": [
            "مستوحاة رسميًا من Monster Hunter ورخصة كابكوم · Level Infinite وTiMi · أطلقت 29 أكتوبر 2026.",
            "ثمانية أسلحة كلاسيكية ورفاق ثلاثة ووحوش جديدة في جزيرة Aesoland، وصيد جماعي حتى 4 لاعبين.",
            "مجاني بمشتريات داخلية · 4.6 من 5 من 31 ألف تقييم و1M+ تنزيل على Google Play.",
        ],
    },
]

if new_switch[0]["n"] not in existing:
    switch = new_switch + switch      # الأحدث أولًا في القسم
if new_switch[1]["n"] not in existing:
    switch = [switch[0], new_switch[1]] + switch[1:]
ps5 = new_ps5 + ps5
android = new_android + android

html = put("SWITCH2", switch, html)
html = put("PS5_GAMES", ps5, html)
html = put("ANDROID_GAMES", android, html)

# ---- APPS_DB: مجموعة جديدة في أعلى القوائم (كائن JS لا JSON، فالإدراج نصي)
if "v23-new" not in html:
    group = (
        "{id:'v23-new', label:'جديد 30 نوفمبر 2026 — برامج وألعاب', items:[\n"
        "  {n:'Chatterfly', cat:'مساعد صوتي ذكي', pl:'ويندوز · ماك · أندرويد · iOS', pr:'مجاني', "
        "added:'2026-11-30', why:'مساعد تنسيقي من تينسنت: تملي أفكارك غير المرتبة فيرتّبها نصًا جاهزًا، "
        "بمهارات لتقارير العمل ومحاضر الاجتماعات والترجمة والكتابة.', "
        "l:'https://chatterfly.tencent.com/', src:'Tencent · IT之家 30 نوفمبر 2026'}\n"
        " ]},\n "
    )
    anchor = "const APPS_DB={"
    i = html.index(anchor)
    j = html.index("lists:[", i) + len("lists:[")
    html = html[:j] + "\n " + group + html[j:].lstrip()
    apps = {"lists": [1]}
else:
    apps = {"lists": [1]}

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
print("SWITCH2", len(switch), "PS5", len(ps5), "ANDROID", len(android), "APPS lists", len(apps["lists"]))
