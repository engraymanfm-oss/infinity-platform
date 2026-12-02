#!/usr/bin/env python3
"""Infinity — مؤشر حالة آخر دورة (STATUS_BADGE داخل index.html).

يُنفذ نهاية كل دورة: يكتب بلوكًا صغيرًا يعرض حالة آخر تشغيل للوركفلو،
وسبب فشل إن حدث (من سجلات الدورة نفسها). الصفحة تقرأه وتعرضه كشريط حالة.
"""
from __future__ import annotations
import json, re, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RIYADH = timezone(timedelta(hours=3))

def main():
    # الحالة تُمرر من الوركفلو كمتغيرات بيئة — إذا فشلت خطوة يكتب سببها
    status = sys.argv[1] if len(sys.argv) > 1 else 'ok'
    reason = sys.argv[2] if len(sys.argv) > 2 else ''
    stamp = datetime.now(RIYADH).strftime('%Y-%m-%d %H:%M')
    payload = 'const CYCLE_STATUS=' + json.dumps(
        {'status': status, 'reason': reason, 'at': stamp},
        ensure_ascii=False, separators=(',', ':')) + ';'
    idx = ROOT / 'index.html'
    html = idx.read_text(encoding='utf-8')
    if re.search(r'const CYCLE_STATUS=.*?;', html):
        html = re.sub(r'const CYCLE_STATUS=.*?;', payload, html, count=1)
    else:
        html = html.replace('</head>', '<script>' + payload + '</script></head>', 1)
    idx.write_text(html, encoding='utf-8')
    print(f'· STATUS_BADGE: {status} {reason} — {stamp}')

if __name__ == '__main__':
    main()
