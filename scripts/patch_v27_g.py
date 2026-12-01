# -*- coding: utf-8 -*-
"""v27 · استبدال bullets3 في update_news.py بنسخة تعطي 3 نقاط عربية كلها من نص
الخبر نفسه، بلا عبارات قالبية («المصدر:…» / «التفاصيل الكاملة…»)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "scripts" / "update_news.py"
src = PAGE.read_text(encoding="utf-8")

NEW = '''# ---------------------------------------------------------------- زبدة في 3 نقاط
# v27: ثلاث نقاط عربية كلها من نص الخبر نفسه — النقطة 1 ملخص، والنقطتان 2 و3
# تفاصيل/خلاصات مختلفة، وبلا أي عبارة قالبية أو جملة إنجليزية مقتطعة.
STOP_TAIL = ("اقرأ المزيد", "التفاصيل بعد قليل", "نُشر المقال", "تابعونا", "المصدر:",
             "التفاصيل الكاملة", "الصياغة الأصلية", "اقرأ أيضًا", "شاهد أيضًا")
BOILER_RE = re.compile(r"(المصدر\\s*:|التفاصيل الكاملة|الصياغة الأصلية|نُشر\\s|click here|read more)", re.I)
VERB_RE = re.compile(r"(أعلن|أكد|كشف|قال|أوضح|أشار|وقّع|وقع|دشّن|أطلقت|أطلق|تعتزم|يعتزم|يستعد|أفاد|"
                     r"شهد|سجّل|سجل|رفع|خفض|قرر|يواجه|تواجه|يحاول|يدور|تدور|بحث|ناقش|أضاف|أضافت|"
                     r"حذر|حذّر|طالب|دعا|أصدر|أصدرت|كشفت|أظهرت|بلغ|بلغت|وصل|وصلت|بدأ|بدأت|انتهى|"
                     r"ارتفع|انخفض|تراجع|قفز|هبط|أقر|وافق|رفض|منع|سمح|فرض|ألغى|أعاد|أعادت)")


def _ar_digits(t: str) -> str:
    return (t or "").translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))


def bullets3(title: str, desc: str, source: str = "", when: str = "") -> list[str]:
    """ثلاث نقاط عربية من نص الخبر: ملخص ثم تفصيلان، بلا تكرار وبلا قوالب.

    لا نضيف «المصدر:…» ولا «التفاصيل الكاملة…»؛ ولو كان النص أقصر من ثلاث
    معلومات حقيقية نكمل من تفاصيل العنوان نفسه (بعد «:» أو «|» أو «..»).
    """
    text = plain(desc or "")
    for bad in STOP_TAIL:
        text = text.replace(bad, " ")
    text = _ar_digits(re.sub(r"\\s+", " ", text)).strip()
    title = _ar_digits(re.sub(r"\\s+", " ", plain(title or ""))).strip()
    out: list[str] = []
    seen: list[str] = []

    def add(v: str, limit: int = 150) -> None:
        v = (v or "").strip(" .،؛-\\u200f\\u200e")
        v = re.sub(r"^(عاجل\\s*[:|]\\s*|urgent\\s*[:|-]\\s*)", "", v, flags=re.I)
        if len(v) < 16 or BOILER_RE.search(v):
            return
        # نرفض أي نقطة بلا حروف عربية (منع الاقتطاعات الإنجليزية)
        if not re.search(r"[\\u0600-\\u06FF]", v):
            return
        key = _norm(v)[:34]
        if any(key in s or s in key for s in seen):
            return
        seen.append(key)
        out.append(v if len(v) <= limit else v[:limit - 1].rsplit(" ", 1)[0] + "…")

    body = re.sub(r"\\s+", " ", text)
    sents = [s.strip() for s in re.split(r"(?<=[.!؟?])\\s+", body) if s.strip()]
    clauses = [s.strip() for s in re.split(r"[،؛]\\s+", body) if s.strip()]

    def score(s: str) -> float:
        v = 1.0 if VERB_RE.search(s) else 0.0
        v += 0.6 if re.search(r"\\d", s) else 0.0
        v += min(0.5, len(s) / 260.0)
        return v

    # 1 · الملخص: أول جملة مفيدة (أو أطول مقطع يحمل فعلًا)
    intro = ""
    for s in sents:
        if len(s) >= 25 and re.search(r"[\\u0600-\\u06FF]", s):
            intro = s
            break
    if not intro:
        for s in clauses:
            if len(s) >= 25:
                intro = s
                break
    add(intro or text[:150])
    if not out and title:
        add(title)

    # 2 و3 · تفاصيل مختلفة: نرتّب الباقي بالمعلومة لا بالطول
    pool = [s for s in sents[1:] + clauses if s and s != intro]
    pool = sorted(dict.fromkeys(pool), key=lambda s: -score(s))
    for s in pool:
        if len(out) >= 3:
            break
        add(s)

    # إن لم تكتمل: تفاصيل العنوان بعد الفاصل («:» أو «|» أو «..»)
    if len(out) < 3 and title:
        parts = [p.strip() for p in re.split(r"\\s*[|:]\\s*|\\.\\.+|\\s-\\s", title) if len(p.strip()) > 18]
        for p in parts:
            if len(out) >= 3:
                break
            add(p)

    # أرقام الخبر كفقرة أخيرة إن بقيت خانة (معلومة حقيقية لا حشو)
    if len(out) < 3:
        nums = [n for n in re.findall(r"\\d[\\d,.]*(?:\\s?(?:مليار|مليون|ألف|دولار|ريال|يورو|جنيه|%))?", body)
                if len(re.sub(r"\\D", "", n)) >= 2][:4]
        if len(nums) >= 2:
            add("أرقام الخبر: " + " · ".join(nums), 150)

    # آخر حل: مقطع ثالث من العنوان نفسه بلا تكرار النقطة الأولى
    if len(out) < 3 and title:
        add(title[:150] if len(out) == 0 else title[40:190], 150)
    return out[:3]


def reshape_bullets(items: list[dict]) -> int:
    """يعيد بناء b لكل عنصر بعد الترجمة (النقاط عربية 100%)."""
    n = 0
    for it in items or []:
        if not isinstance(it, dict):
            continue
        when = ""
        if it.get("p"):
            when = datetime.fromtimestamp(it["p"] / 1000, RIYADH).strftime("%d/%m %H:%M")
        b = it.get("b") or []
        bad = (not b or len(b) < 3
               or any(BOILER_RE.search(str(x)) for x in b)
               or any(not re.search(r"[\\u0600-\\u06FF]", str(x)) for x in b))
        if bad:
            it["b"] = bullets3(it.get("t", ""), it.get("d", ""), it.get("s", ""), when)
            n += 1
    return n
'''

start = src.index("# ---------------------------------------------------------------- زبدة في 3 نقاط")
end = src.index("def shape(items: list[dict], with_img: bool) -> list[dict]:")
src = src[:start] + NEW + "\n\n" + src[end:]

# بعد الترجمة: نعيد بناء النقاط عربية
old = """    try:
        translated = translate_ar.arabize_blocks(curated, snapshot)
        print(f"   · ترجمة عربية {translated} نصًا")"""
new = """    try:
        translated = translate_ar.arabize_blocks(curated, snapshot)
        print(f"   · ترجمة عربية {translated} نصًا")
        fixed = 0
        for _block in (curated, snapshot):
            for _k, _items in (_block or {}).items():
                fixed += reshape_bullets(_items)
        print(f"   · نقاط عربية بعد الترجمة: {fixed} خبرًا")"""
if old in src:
    src = src.replace(old, new)
else:
    print("!! لم أجد موضع إعادة بناء النقاط بعد الترجمة")

PAGE.write_text(src, encoding="utf-8")
print("✓ v27-g: bullets3 الجديد في update_news.py")
