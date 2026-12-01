# -*- coding: utf-8 -*-
"""تطبيع «الزبدة في 3 نقاط»: الملخص أولًا ثم التفاصيل.

يُطبَّق على b3 في كتالوج التطبيقات والألعاب (data/apps-platforms.json والنسخة
المدمجة في index.html) وعلى b في الأخبار إن وُجد. القاعدة: النقطة الأولى قصة/فكرة،
ولا تُقدَّم عليها أرقام أو ناشر أو سعر أو تاريخ.

يُستدعى من build_apps_v25.py قبل الكتابة، ويمكن تشغيله منفردًا:
    python3 scripts/normalize_bullets.py            # يطبّع الملفات ويكتبها
    python3 scripts/normalize_bullets.py --check    # يعرض ما سيُغيّر فقط
"""
import json
import re
import sys

META_RE = re.compile(
    r"(دولار|ريال|ر\.س|مجان|السعر|سعر|بسعر|تقييم|نقاط|%|/5|/10|\$\d|صدرت|نزلت|أُضيف|أضيف|"
    r"المصدر:|App Store|Google Play|GitHub|PlayStation|Steam|Xbox|Nintendo|متجر)")
VERB_RE = re.compile(
    r"(يدور|تدور|يحكي|تحكي|يتبع|تتبع|يجمع|تجمع|يعود|تعود|يواجه|تواجه|يحاول|تحاول|بعد أن|"
    r"عندما|قصة|فكرة|عالم|مغامرة|يبدأ|تبدأ|يلعب|تلعب|يتحكم|تبني|يبني|يستكشف|يصنع|تصنع|"
    r"تقاتل|يقاتل|تبني|يحمي|تحمي|يركب|تركب|تسافر|يسافر|يصل|تصل|تعيش|يعيش)")


def looks_summary(text: str) -> bool:
    t = (text or "").strip()
    if len(t) < 45:
        return False
    if VERB_RE.search(t):
        return True
    return len(t) > 70 and not META_RE.search(t)


def order_bullets(arr):
    """يرجع (قائمة مرتبة، هل تغيّر الترتيب)."""
    if not isinstance(arr, list) or len(arr) < 2:
        return arr, False
    a = [str(x or "").strip() for x in arr]
    if looks_summary(a[0]):
        return a, False
    for i in range(1, len(a)):
        if looks_summary(a[i]):
            out = [a[i]] + a[:i] + a[i + 1:]
            return out, True
    return a, False


def walk_catalog(data):
    changed = 0
    seen = 0
    samples = []
    for pl in data.get("platforms") or []:
        for sub in pl.get("subs") or []:
            for it in sub.get("items") or []:
                if "b3" in it:
                    seen += 1
                    new, ch = order_bullets(it["b3"])
                    if ch:
                        changed += 1
                        if len(samples) < 6:
                            samples.append((it.get("n"), it["b3"][0][:70], new[0][:70]))
                        it["b3"] = new
    return seen, changed, samples


def fix_news(root):
    """v27: يضمن أن أول نقطة في كل خبر ملخص لا رقم/مصدر، ويزيل العبارات القالبية."""
    import json
    from pathlib import Path
    page = Path(root) / "index.html"
    html = page.read_text(encoding="utf-8")
    changed = seen = 0
    for name in ("CURATED", "SNAPSHOT"):
        marker = "const %s=" % name
        i = html.find(marker)
        if i < 0:
            continue
        j = html.find("\n", i)
        raw = html[i + len(marker):j].rstrip().rstrip(";")
        data = json.loads(raw)
        for items in data.values():
            for it in items:
                b = it.get("b")
                if not isinstance(b, list) or not b:
                    continue
                seen += 1
                clean = [x for x in (str(v).strip() for v in b)
                         if x and "المصدر:" not in x and "التفاصيل الكاملة" not in x]
                new, ch = order_bullets(clean) if clean else (b, False)
                if ch or len(new) != len(b):
                    it["b"] = new
                    changed += 1
        html = html[:i] + marker + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";" + html[j:]
    if changed:
        page.write_text(html, encoding="utf-8")
    return seen, changed


def main():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    path = root / "data" / "apps-platforms.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    seen, changed, samples = walk_catalog(data)
    print(f"عناصر فيها b3: {seen} · أُعيد ترتيبها: {changed}")
    for n, before, after in samples:
        print("·", n, "\n   قبل:", before, "\n   بعد:", after)
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    n_seen, n_changed = fix_news(root)
    print(f"أخبار: {n_seen} خبرًا · نُظّمت نقاطها: {n_changed}")
    if "--check" not in sys.argv:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        print("حُفظ", path)


if __name__ == "__main__":
    main()
