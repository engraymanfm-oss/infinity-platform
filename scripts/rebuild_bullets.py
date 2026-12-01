# -*- coding: utf-8 -*-
"""إعادة بناء «الزبدة في 3 نقاط» لكل أخبار المنصة داخل index.html.

    python3 scripts/rebuild_bullets.py            # يعيد بناء ما يحتاج فقط
    python3 scripts/rebuild_bullets.py --all      # يعيد بناء كل الأخبار
    python3 scripts/rebuild_bullets.py --report   # يعرض الإحصاء فقط

القاعدة: النقاط الثلاث عربية 100% من نص الخبر، بلا «المصدر:…» ولا «التفاصيل
الكاملة…». ما كان نصه إنجليزيًا يُترجم أولًا بكاش الترجمة نفسه.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import update_news as U          # noqa: E402
import translate_ar as T         # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "index.html"


def grab(html: str, name: str):
    marker = "const %s=" % name
    i = html.find(marker)
    if i < 0:
        return None, html
    j = html.find("\n", i)
    raw = html[i + len(marker):j].rstrip()
    if raw.endswith(";"):
        raw = raw[:-1]
    return json.loads(raw), (i, j)


def put(html: str, name: str, value):
    marker = "const %s=" % name
    i = html.find(marker)
    j = html.find("\n", i)
    block = marker + U.js_json(value).replace("\n", " ") + ";"
    return html[:i] + block + html[j:]


def main() -> int:
    html = PAGE.read_text(encoding="utf-8")
    curated, _ = grab(html, "CURATED")
    snapshot, _ = grab(html, "SNAPSHOT")
    if not curated:
        raise SystemExit("✗ لم أجد CURATED")
    all_flag = "--all" in sys.argv
    report = "--report" in sys.argv
    cache = T.load_cache()
    stat = {"items": 0, "bad": 0, "latin_b": 0, "latin_d": 0, "fixed": 0, "to_translate": 0}
    pending = []

    blocks = [("CURATED", curated)]
    if snapshot:
        blocks.append(("SNAPSHOT", snapshot))
    for _name, block in blocks:
        for key, items in (block or {}).items():
            for it in items or []:
                if not isinstance(it, dict):
                    continue
                stat["items"] += 1
                b = [str(x) for x in (it.get("b") or [])]
                if not b or len(b) < 3 or any(U.BOILER_RE.search(x) for x in b):
                    stat["bad"] += 1
                if any(not U.AR_RE.search(x) for x in b):
                    stat["latin_b"] += 1
                if not U.AR_RE.search(str(it.get("d", ""))) and len(str(it.get("d", ""))) > 20:
                    stat["latin_d"] += 1
                    pending.append(it.get("d", ""))
                if not U.AR_RE.search(str(it.get("t", ""))):
                    pending.append(it.get("t", ""))
    print("· عناصر:", stat["items"], "· b ناقص/قالبي:", stat["bad"], "· b فيه غير عربي:", stat["latin_b"],
          "· d إنجليزي:", stat["latin_d"])
    if report:
        return 0
    if pending:
        T.translate_texts(list(dict.fromkeys(pending))[:400], cache)
        T.save_cache(cache)

    def fix(it):
        t = str(it.get("t", ""))
        d = str(it.get("d", ""))
        if not U.AR_RE.search(d) and len(d) > 20:
            it["d"] = cache.get(d, d)
        if not U.AR_RE.search(t):
            it["t"] = cache.get(t, t)
        b = [str(x) for x in (it.get("b") or [])]
        bad = (not b or len(b) < 3 or any(U.BOILER_RE.search(x) for x in b)
               or any(not U.AR_RE.search(x) for x in b))
        if bad or all_flag:
            when = ""
            if it.get("p"):
                from datetime import datetime, timedelta, timezone
                when = datetime.fromtimestamp(it["p"] / 1000, timezone(timedelta(hours=3))).strftime("%d/%m %H:%M")
            nb = U.bullets3(it.get("t", ""), it.get("d", ""), it.get("s", ""), when)
            if nb:
                it["b"] = nb
                stat["fixed"] += 1
            elif b:
                it["b"] = b

    for _name, block in blocks:
        for key, items in (block or {}).items():
            for it in items or []:
                if isinstance(it, dict):
                    fix(it)
    html = put(html, "CURATED", curated)
    if snapshot:
        html = put(html, "SNAPSHOT", snapshot)
    PAGE.write_text(html, encoding="utf-8")
    print("✓ أُعيد بناء نقاط:", stat["fixed"], "خبرًا")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
