#!/usr/bin/env python3
"""Infinity — سطر حالة آخر دورة في تذييل index.html.

يُنفذ نهاية كل دورة: يكتب حالة آخر تشغيل للوركفلو داخل آخر سطر من التذييل
(«الدورة الأخيرة: …») مع نقطة مضيئة تنبض أخضر عند النجاح وأحمر عند الفشل،
ويبقي ثابت CYCLE_STATUS في <head> للسجل والفحص السريع.

الاستخدام من الوركفلو:
    python3 scripts/cycle_status.py ok "اكتملت بنجاح"
    python3 scripts/cycle_status.py failed "فشلت إحدى خطوات الدورة — راجع السجل"
"""
from __future__ import annotations
import html as htmllib
import json, re, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RIYADH = timezone(timedelta(hours=3))
MONTHS_AR = ('يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
             'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر')

# سطر الحالة داخل التذييل: من <span class="cycleStatus …" id="cycleStatus"> إلى آخر </span></span>
FOOTER_RE = re.compile(
    r'<span class="cycleStatus[^"]*" id="cycleStatus">.*?</span></span>',
    re.S,
)


def message(status: str, reason: str) -> str:
    """نص السطر: سبب الفشل كما ورد من الوركفلو، بلا تكرار كلمة «فشلت»."""
    reason = ' '.join((reason or '').split())
    if status == 'ok':
        return reason or 'اكتملت بنجاح'
    if not reason:
        return 'فشلت — بلا سبب مسجّل'
    return reason if reason.startswith('فشلت') else 'فشلت — ' + reason


def footer_line(status: str, reason: str, when: str) -> str:
    """سطر التذييل كما يراه الزائر؛ when توقيت مقروء بالعربية لا ISO."""
    cls = 'ok' if status == 'ok' else 'failed'
    return (
        f'<span class="cycleStatus {cls}" id="cycleStatus">'
        '<i class="csDot" aria-hidden="true"></i>'
        f'<span class="csTxt">الدورة الأخيرة: <b>{htmllib.escape(message(status, reason), quote=False)}</b>'
        f' · {when} <small>(بالرياض)</small></span></span>'
    )


def main():
    # الحالة تُمرر من الوركفلو كوسائط — إذا فشلت خطوة يكتب سببها
    status = (sys.argv[1] if len(sys.argv) > 1 else 'ok').strip()
    if status not in ('ok', 'failed'):
        status = 'failed' if status else 'ok'
    reason = sys.argv[2] if len(sys.argv) > 2 else ''
    now = datetime.now(RIYADH)
    stamp = now.strftime('%Y-%m-%d %H:%M')                              # للثابت CYCLE_STATUS
    readable = f'{now.day} {MONTHS_AR[now.month - 1]} {now.year}، {now:%H:%M}'   # لسطر التذييل

    idx = ROOT / 'index.html'
    html = idx.read_text(encoding='utf-8')

    # 1) ثابت CYCLE_STATUS في <head> — سجل قابل للفحص
    payload = 'const CYCLE_STATUS=' + json.dumps(
        {'status': status, 'reason': reason, 'at': stamp},
        ensure_ascii=False, separators=(',', ':')) + ';'
    if re.search(r'const CYCLE_STATUS=.*?;', html):
        html = re.sub(r'const CYCLE_STATUS=.*?;', payload, html, count=1)
    else:
        html = html.replace('</head>', '<script>' + payload + '</script></head>', 1)

    # 2) سطر الحالة في آخر التذييل — ما يراه الزائر
    line = footer_line(status, reason, readable)
    html, hits = FOOTER_RE.subn(lambda _m: line, html, count=1)
    if hits == 0:
        print('! STATUS_LINE: لم أجد سطر حالة الدورة في التذييل — أضِف <span id="cycleStatus"> إلى index.html')

    idx.write_text(html, encoding='utf-8')
    print(f'· STATUS_BADGE: {status} {reason} — {stamp}')


if __name__ == '__main__':
    main()
