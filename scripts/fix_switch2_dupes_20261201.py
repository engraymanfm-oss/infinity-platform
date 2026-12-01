# -*- coding: utf-8 -*-
"""إصلاح تكرار Switch 2: حذف النسخ المكررة من المصفوفة الأصلية وإضافة 3 عناوين جديدة.

التكرار جاء لأن SWITCH2.push.apply في آخر الصفحة كان يضيف Eriksholm وRemothered وThief
وAeterna وLayton (تحديث 30 نوفمبر)، والمصفوفة الأصلية صار فيها نفس الأسماء.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
DATA = ROOT / "data"
ADDED = "2026-12-01"

NEW = [
    dict(n="Coral Island", pub="Stairway Games · Humble Games", date="7 ديسمبر 2026", d="2026-12-07",
         usd=29.99, sar=112,
         i="https://assets.nintendo.com/image/upload/c_fill,w_1200/q_auto/f_auto/dpr_2.0/store/software/switch2/70010000128615/0cc2a124aebdd8784ddf5b07df1134641daa3f9cdc2f9f27fff68f7aaa81c8dc",
         q="Coral Island Nintendo Switch 2", g=["محاكاة", "زراعة", "عائلي"], ad=ADDED,
         b3=["مزرعة على جزيرة استوائية: تزرع وتصطاد وتنظّف الشعاب المرجانية وتتعرف على أهل البلدة.",
             "نسخة Switch 2 صدرت 7 ديسمبر 2026 بسعر 29.99 دولار في المتجر الأمريكي.",
             "أسلوبها هادئ بلا وقت ضاغط، وتنافس Stardew Valley بعالم مرجاني وقصة بيئية."]),
    dict(n="Mouse Work", pub="Team Terrible", date="7 ديسمبر 2026", d="2026-12-07",
         usd=19.99, sar=75,
         i="https://assets.nintendo.com/image/upload/c_fill,w_1200/q_auto/f_auto/dpr_2.0/store/software/switch2/70010000115533/8472683dbf4f414f2b187ff0eb7b8a8dedcbffd1ef64067a6593d0fae0f207f6",
         q="Mouse Work Nintendo Switch 2", g=["ألعاب ذهنية", "تعاوني", "عائلي"], ad=ADDED,
         b3=["لعبة ألغاز تعاونية بفأر صغير يعمل في مكاتب بشرية، تفكّ أعطالًا وتوصل أشياء بأدوات بسيطة.",
             "صدرت على Switch 2 في 7 ديسمبر 2026 بـ19.99 دولار، وفيزيائيتها تعتمد على الدفع والسحب.",
             "مناسبة للعب ثنائي على نفس الجهاز، وجلساتها قصيرة."]),
    dict(n="Ancestors: The Humankind Odyssey", pub="Panache Digital Games", date="8 ديسمبر 2026", d="2026-12-08",
         usd=39.99, sar=150,
         i="https://assets.nintendo.com/image/upload/c_fill,w_1200/q_auto/f_auto/dpr_2.0/store/software/switch2/70010000126735/d3e4c16c2c5595a2478536a87f01b72a32454472e3bdfadb71be02cd005fcbf",
         q="Ancestors The Humankind Odyssey Nintendo Switch 2", g=["بقاء", "مغامرات", "استكشاف"], ad=ADDED,
         b3=["بقاء في إفريقيا قبل ملايين السنين: تقود سلالة من أسلاف البشر وتتعلم النار والأدوات جيلًا بعد جيل.",
             "من Patrice Désilets صانع Assassin's Creed الأصلية، ونسخة Switch 2 صدرت 8 ديسمبر 2026 بـ39.99 دولار.",
             "النسخة الجديدة تضيف سردًا وثائقيًا ووضع تصوير وتحسينات في التحكم."]),
]


def load_arr(html, var):
    i = html.index("const " + var + "=")
    st = html.index("=", i) + 1
    depth = 0
    for k in range(st, len(html)):
        c = html[k]
        if c in "[{(":
            depth += 1
        elif c in "]})":
            depth -= 1
        if depth == 0 and k > st:
            return json.loads(html[st:k + 1]), st, k + 1
    raise ValueError(var)


def main():
    html = INDEX.read_text(encoding="utf-8")
    arr, st, end = load_arr(html, "SWITCH2")

    # أسماء تُضاف عبر SWITCH2.push.apply لاحقًا في الصفحة
    push_names = set()
    for m in __import__("re").finditer(r'SWITCH2\.push\.apply\(SWITCH2,\[(\{.*?\})\]\);', html, __import__("re").S):
        try:
            push_names |= {x["n"] for x in json.loads("[" + m.group(1) + "]")}
        except Exception:
            pass
    print("push names:", sorted(push_names))

    before = len(arr)
    seen = set()
    out = []
    for it in arr:
        n = it.get("n")
        if n in push_names or n in seen:
            print("  حُذف مكرر:", n)
            continue
        seen.add(n)
        out.append(it)
    for it in NEW:
        if it["n"] in seen:
            print("  موجود:", it["n"])
            continue
        out.append(it)
        seen.add(it["n"])
    print(f"SWITCH2: {before} → {len(out)}")
    html = html[:st] + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + html[end:]
    INDEX.write_text(html, encoding="utf-8")

    p = DATA / "switch2-full.json"
    lst = json.loads(p.read_text(encoding="utf-8"))
    seen2, clean = set(), []
    for it in lst:
        n = it.get("n")
        if n in seen2:
            continue
        seen2.add(n)
        clean.append(it)
    for it in NEW:
        if it["n"] not in seen2:
            clean.append(it)
            seen2.add(it["n"])
    p.write_text(json.dumps(clean, ensure_ascii=False, indent=1), encoding="utf-8")
    print("switch2-full.json:", len(lst), "→", len(clean))


if __name__ == "__main__":
    main()
