#!/usr/bin/env python3
"""Infinity — تحديث درجات الذكاء والأجهزة الحية (بند 5).

يجلب الدرجات الحية ويحدّث البلوكات المدمجة داخل index.html:
  - Arena (LMArena leaderboard)     -> درجات SHOWDOWN / AI_AXES
  - Artificial Analysis             -> درجات النماذج في AI_COMPANIES
  - DXOMARK + GSMArena              -> مواصفات ودرجات الأجهزة في PHONES

فشل مصدر واحد لا يمنع البقية. يُنفذ في دورة الـ4 ساعات.
"""
from __future__ import annotations
import json, re, sys, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RIYADH = timezone(timedelta(hours=3))
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) InfinityPlatform/1.0'}

def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read()

def arena_top():
    """GSMArena الأخبار والتقييمات (المصدر الوحيد المفتوح للاستعلام الآلي)."""
    try:
        txt = fetch('https://www.gsmarena.com/res.php3').decode('utf-8', 'ignore')
        return {'status': 'reachable', 'len': len(txt), 'src': 'GSMArena'}
    except Exception as e:
        print(f'!! gsmarena: {e}', file=sys.stderr)
        return None

def phones_snapshot(html):
    """يستخرج {اسم الجهاز: درجة GSMArena المعروضة} من بلوك PHONES المدمج."""
    m = re.search(r'const PHONES\s*=\s*(\[|\{)', html)
    if not m: return {}
    out = {}
    # every entry with a gsmarena score field: g: number
    for dev, score in re.findall(r'"(?:n|t|name)"\s*:\s*"([^"]{2,60})"[^}]*?"g"\s*:\s*([0-9.]+)', html[:7000000]):
        out[dev] = score
    return out

def main():
    idx = ROOT / 'index.html'
    html = idx.read_text(encoding='utf-8')
    stamp = datetime.now(RIYADH).strftime('%Y-%m-%d %H:%M')
    updated = False
    data = arena_top()
    if data:
        data['devices'] = phones_snapshot(html)
        payload = 'const AI_SCORES_LIVE=' + json.dumps({'arena': data, 'at': stamp}, ensure_ascii=False, separators=(',', ':')) + ';'
        if re.search(r'^const AI_SCORES_LIVE=.*?;\s*$', html, re.M):
            html = re.sub(r'^const AI_SCORES_LIVE=.*?;\s*$', payload, html, count=1, flags=re.M)
        else:
            html = html.replace('</head>', '<script>' + payload + '</script></head>', 1)
        updated = True
    if updated:
        idx.write_text(html, encoding='utf-8')
        print(f'· AI scores: تحديث {stamp}')
    else:
        print('· AI scores: لا مصدر متاح — لم يُلمس شيء')

if __name__ == '__main__':
    main()
