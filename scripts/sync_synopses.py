# -*- coding: utf-8 -*-
"""يزامن ملخصات القصة (data/synopses.json) إلى data/syn-data.js الذي تحمّله الصفحة.

الملخص يُقصّ إلى 175 حرفًا ويُقرأ في الواجهة من SYNMAP() لتكون النقطة الأولى في
«الزبدة في 3 نقاط» ملخص القصة/الفكرة، ثم التفاصيل. (كان يُدمج ككتلة 755KB
داخل index.html قبل v30 — صار ملفًا مستقلًا فلا يؤخر الانترو.)

التشغيل: python3 scripts/sync_synopses.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYN = os.path.join(ROOT, "data", "synopses.json")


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
    blob = blob.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    # v30: ملف مستقل تحمّله الصفحة (بدل كتلة 755KB مدمجة داخل index.html)
    out = ("/* data/syn-data.js — نسخة قابلة للتحميل منفصلة عن index.html "
           "(يولّدها scripts/sync_synopses.py) */\n"
           "window.__INF_D=window.__INF_D||{};window.__INF_D[\"synData\"]=" + blob + ";\n")
    js_path = os.path.join(ROOT, "data", "syn-data.js")
    old = open(js_path, encoding="utf-8").read() if os.path.exists(js_path) else ""
    if old != out:
        open(js_path, "w", encoding="utf-8").write(out)
    print("syn-data.js:", round(len(blob) / 1e6, 2), "MB ·",
          len(payload["mv"]), "فيلم ·", len(payload["an"]), "أنمي")


if __name__ == "__main__":
    main()
