# -*- coding: utf-8 -*-
"""v23: مراجعة حرب الذكاء ومقارنة الأجهزة من مصادر نوفمبر 2026.

الأدلة (كلها منشورة 17–29 نوفمبر 2026):
  · Arena Text (22–24 نوفمبر): Gemini 4 Carbon 1,527 الأول، Argon 1,520، Neon 1,512،
    Muse Wonder 1,512، Claude Opus 5.5 1,507.
  · Artificial Analysis Intelligence Index v5.0.2: Claude Fable 5.2 = 65 (الأول)،
    Gemini 4 Neon 62، Gemini 4 Carbon 60، Claude Opus 5.5 59، GPT-6.2 Astra الثاني في
    المؤشر بعد Fable 5.2 فوق Carbon وOpus 5.5 (OpenAI · 17 نوفمبر 2026).
  · GPT-6.2 Astra: أفضل في العروض والجداول والمستندات والبرمجة و3D، وأرخص 20%.
  · DXOMARK نوفمبر: Huawei Pura 80 Ultra 175، Motorola Signature 27 173 (الجديد)،
    iPhone 18 Pro 172.
"""
import json
import re

P = "index.html"
html = open(P, encoding="utf-8").read()

# ---------- 1) درجات محاور حرب الذكاء ----------
SCORES = {
    "performance": {"كلود": 96, "جيميناي": 91},
    "chat": {"جيميناي": 96, "شات جي بي تي": 96, "ميتا": 90},
    "research": {"شات جي بي تي": 90},
    "code": {"شات جي بي تي": 94},
}

m = re.search(r"^const SHOWDOWN=(\[.*\]);[ \t]*$", html, re.M)
sd = json.loads(m.group(1))
changed = []
for ax in sd:
    for name, val in SCORES.get(ax["id"], {}).items():
        for item in ax["items"]:
            if item["name"] == name and item.get("score") != val:
                changed.append((ax["id"], name, item.get("score"), val))
                item["score"] = val
html = re.sub(r"^const SHOWDOWN=\[.*\];[ \t]*$",
              lambda _: "const SHOWDOWN=" + json.dumps(sd, ensure_ascii=False, separators=(",", ":")) + ";",
              html, count=1, flags=re.M)

# ---------- 2) ميتا: Muse Wonder في قائمة النماذج ----------
if "Muse Wonder" not in html:
    html = html.replace(
        "{n:'Llama 5',d:'أوزان مفتوحة",
        "{n:'Muse Wonder',d:'مرشح الناس الرابع في Arena (1,512) · نوفمبر 2026'},{n:'Llama 5',d:'أوزان مفتوحة",
        1,
    )

# ---------- 3) مقارنة الأجهزة: هاتفان جديدان + شريحة ----------
if "Motorola Signature 27" not in html:
    phones = (
        "  {n:'Motorola Signature 27', sc:'6.7 بوصة Extreme AMOLED 1.5K · 120Hz تandem · حتى 12,000 nits', "
        "ch:'Snapdragon 8 Elite Extreme Gen 6', ca:'50MP LYTIA L910 + 50MP عريضة + 200MP بيريسكوب 3x · DXOMARK 173', "
        "ba:'—', chg:'—', pr:'$1,599.99', s:{sh:9.5,pe:9.5,ca:9.5,ba:8.5,va:8.5}, "
        "v:'ثاني أفضل كاميرا في DXOMARK نوفمبر 2026 (173 نقطة) وأفضل إضاءة منخفضة في القائمة · يدعم GrapheneOS'},\n"
        "  {n:'iQOO 16', sc:'6.85 بوصة 2K LTPO AMOLED · 165Hz · 2800 nits', "
        "ch:'Snapdragon 8 Elite Extreme Gen 6 (2 نانو · 5.01GHz)', ca:'50MP رئيسية OIS + 50MP عريضة + 50MP بيريسكوب 100x', "
        "ba:'8400 مللي أمبير', chg:'100W سلكي · 40W لاسلكي', pr:'¥5,999 (≈$840)', s:{sh:9,pe:9.5,ca:8.5,ba:9.5,va:8}, "
        "v:'أول هاتف بـOriginOS 7 · IP68/IP69 · بطارية 8400 · صدر في الصين 29 سبتمبر 2026'},\n"
    )
    html = html.replace(" bar: {label:'العادية (Bar)', src:", " bar: {label:'العادية (Bar)', src:", 1)
    i = html.index(" bar: {label:'العادية (Bar)'")
    j = html.index("list:[", i) + len("list:[")
    html = html[:j] + "\n" + phones + html[j:].lstrip("\n")

html = html.replace(
    '"Snapdragon 8 Elite Extreme Gen 6":3900000,',
    '"Snapdragon 8 Elite Extreme Gen 6":3900000,"Snapdragon 8 Elite Gen 6":3850000,',
    1,
)

open(P, "w", encoding="utf-8").write(html)
print("AI scores changed:", changed)
