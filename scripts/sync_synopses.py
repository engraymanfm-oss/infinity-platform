# -*- coding: utf-8 -*-
"""يزامن ملخصات القصة (data/synopses.json) داخل index.html — كتلة synData.

الملخص يُقصّ إلى 175 حرفًا ويُقرأ في الواجهة من SYNMAP() لتكون النقطة الأولى في
«الزبدة في 3 نقاط» ملخص القصة/الفكرة، ثم التفاصيل.

التشغيل: python3 scripts/sync_synopses.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDX = os.path.join(ROOT, "index.html")
SYN = os.path.join(ROOT, "data", "synopses.json")
ANCHOR = "<!-- v25: كتالوج التطبيقات والألعاب الموحّد"


def trim(t, limit=175):
    t = re.sub(r"\s+", " ", str(t or "")).strip()
    if len(t) <= limit:
        return t
    cut = t[:limit]
    parts = re.split(r"(?<=[.!؟…])\s", cut)
    if len(parts) > 1 and len(parts[0]) > 60:
        cut = parts[0]
    else:
        cut = cut.rsplit(" ", 1)[0]
    return cut.rstrip(" ،؛,") + "…"


def main():
    syn = json.load(open(SYN, encoding="utf-8"))
    payload = {
        "mv": {k: trim(v) for k, v in (syn.get("mv") or {}).items() if v},
        "an": {k: trim(v) for k, v in (syn.get("an") or {}).items() if v},
    }
    blob = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    tag = '<script type="application/json" id="synData">' + blob + "</script>"
    src = open(IDX, encoding="utf-8").read()
    if '<script type="application/json" id="synData">' in src:
        src = re.sub(r'<script type="application/json" id="synData">.*?</script>', tag, src, flags=re.S)
    else:
        assert ANCHOR in src, "موضع الإدراج غير موجود"
        src = src.replace(ANCHOR, tag + "\n" + ANCHOR, 1)
    open(IDX, "w", encoding="utf-8").write(src)
    print("synData:", round(len(blob) / 1e6, 2), "MB ·",
          len(payload["mv"]), "فيلم ·", len(payload["an"]), "أنمي")


if __name__ == "__main__":
    main()
