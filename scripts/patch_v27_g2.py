# -*- coding: utf-8 -*-
"""v27 · تنقيح bullets3: بلا تكرار، بلا اقتطاع منتصف الكلمة، وبلا حشو."""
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
AR_RE = re.compile(r"[\\u0600-\\u06FF]")


def _ar_digits(t: str) -> str:
    return (t or "").translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))


def _clip(v: str, limit: int) -> str:
    v = (v or "").strip()
    if len(v) <= limit:
        return v
    cut = v[:limit]
    return (cut.rsplit(" ", 1)[0] if " " in cut else cut).rstrip(" .،؛-") + "…"


def bullets3(title: str, desc: str, source: str = "", when: str = "") -> list[str]:
    """ثلاث نقاط عربية من نص الخبر: ملخص ثم تفصيلان مختلفان، بلا قوالب.

    لا نضيف «المصدر:…» ولا «التفاصيل الكاملة…»؛ ولو لم يكن في النص إلا معلومتان
    حقيقيتان نعرض اثنتين بدل حشو الثالثة بكلام لا خبر فيه.
    """
    text = plain(desc or "")
    for bad in STOP_TAIL:
        text = text.replace(bad, " ")
    text = _ar_digits(re.sub(r"\\s+", " ", text)).strip()
    title = _ar_digits(re.sub(r"\\s+", " ", plain(title or ""))).strip()
    title = re.sub(r"^(عاجل\\s*[:|]\\s*|urgent\\s*[:|-]\\s*)", "", title, flags=re.I)
    out: list[str] = []
    seen: list[str] = []

    def add(v: str, limit: int = 150) -> None:
        v = (v or "").strip(" .،؛-\\u200f\\u200e")
        if len(v) < 18 or BOILER_RE.search(v) or not AR_RE.search(v):
            return
        k = _norm(v)
        if any(k in s or s in k for s in seen):          # منع التكرار ولو بترتيب مختلف
            return
        seen.append(k)
        out.append(_clip(v, limit))

    body = re.sub(r"\\s+", " ", text)
    sents = [s.strip() for s in re.split(r"(?<=[.!؟?])\\s+", body) if s.strip()]
    clauses = [s.strip() for s in re.split(r"[،؛]\\s+", body) if s.strip()]

    def score(s: str) -> float:
        v = 1.0 if VERB_RE.search(s) else 0.0
        v += 0.6 if re.search(r"\\d", s) else 0.0
        v += min(0.5, len(s) / 260.0)
        return v

    intro = ""
    for s in sents + clauses:
        if len(s) >= 25 and AR_RE.search(s):
            intro = s
            break
    if intro:
        add(intro, 230)
    elif title:
        add(title, 230)

    pool = [s for s in sents + clauses if s and s != intro]
    for s in sorted(dict.fromkeys(pool), key=lambda s: -score(s)):
        if len(out) >= 3:
            break
        add(s, 190)

    if len(out) < 3 and title:
        segs = [p.strip() for p in re.split(r"\\s*[|]\\s*|\\.\\.+|\\s-\\s", title) if len(p.strip()) >= 25]
        for p in segs:
            if len(out) >= 3:
                break
            add(p, 190)

    if len(out) < 3:
        nums = [n for n in dict.fromkeys(re.findall(
            r"\\d[\\d,.]*\\s?(?:مليار|مليون|ألف|دولار|ريال|يورو|جنيه|%)?", body))
            if len(re.sub(r"\\D", "", n)) >= 2][:3]
        if len(nums) >= 2:
            add("أرقام الخبر: " + " · ".join(nums), 150)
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
               or any(not AR_RE.search(str(x)) for x in b))
        if bad:
            nb = bullets3(it.get("t", ""), it.get("d", ""), it.get("s", ""), when)
            if nb:
                it["b"] = nb
                n += 1
    return n
'''

start = src.index("# ---------------------------------------------------------------- زبدة في 3 نقاط")
end = src.index("def shape(items: list[dict], with_img: bool) -> list[dict]:")
src = src[:start] + NEW + "\n\n" + src[end:]
PAGE.write_text(src, encoding="utf-8")
print("✓ bullets3 منقّح")
