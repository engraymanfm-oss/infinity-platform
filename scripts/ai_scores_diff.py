#!/usr/bin/env python3
"""Infinity — مراقب تغير درجات الأجهزة (يُنفذ بعد ai_scores_live.py).

يقارن درجات GSMArena المحفوظة (AI_SCORES_LIVE داخل index.html) بالجديدة،
ويكتب سجل التغييرات في CHANGE_LOG:
  - أي تغيير في الدرجة: {device, old, new, at}
  - يُعرض في قسم الذكاء والأجهزة كـ«تحديثات الدرجات»

يخرج 0 دائمًا — فشل الفحص لا يمنع بقية الدورة.
"""
from __future__ import annotations
import json, re, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RIYADH = timezone(timedelta(hours=3))

def main():
    idx = ROOT / 'index.html'
    html = idx.read_text(encoding='utf-8')
    m = re.search(r'^const AI_SCORES_LIVE=(\{.*\});\s*$', html, re.M)
    if not m:
        print('· diff: لا بلوك AI_SCORES_LIVE — تخطي'); return
    current = json.loads(m.group(1))
    stamp = datetime.now(RIYADH).strftime('%Y-%m-%d %H:%M')

    cm = re.search(r'^const AI_SCORES_CHANGE_LOG=(\[.*?\]);\s*$', html, re.M)
    log = json.loads(cm.group(1)) if cm else []

    snapshot = current.get('devices') or {}
    prev = {e['device']: e for e in log if 'device' in e}
    changed = []
    for dev, new_score in snapshot.items():
        old_score = prev.get(dev, {}).get('new') if dev in prev else None
        if old_score is not None and str(old_score) != str(new_score):
            changed.append({'device': dev, 'old': old_score, 'new': new_score, 'at': stamp})
    if changed:
        log = changed + log  # الأحدث أولًا
        log = log[:50]      # احتفظ بآخر 50 تغييرًا
        # تحديث الدرجة داخل بلوك PHONES المعروض: البطاقة تعيش والقديمة تنحفظ في السجل
        for ch in changed:
            pat = re.compile(r'("n"\s*:\s*"' + re.escape(ch['device']) + r'"[^}]*?"g"\s*:\s*)[0-9.]+')
            html_new = pat.sub(r'\1' + str(ch['new']), html, count=1)
            if html_new != html:
                html = html_new
                ch['applied'] = True
        payload = 'const AI_SCORES_CHANGE_LOG=' + json.dumps(log, ensure_ascii=False, separators=(',', ':')) + ';'
        if cm:
            html = re.sub(r'^const AI_SCORES_CHANGE_LOG=.*?;\s*$', payload, html, count=1, flags=re.M)
        else:
            html = html.replace('</head>', '<script>' + payload + '</script></head>', 1)
        # شارة «حدثت الدرجة» على البطاقات المحدثة
        for ch in changed:
            if ch.get('applied'):
                bp = re.compile(r'("n"\s*:\s*"' + re.escape(ch['device']) + r'"[^}]*?"g"\s*:\s*[0-9.]+)')
                mb = bp.search(html)
                if mb and 'scoreUpd' not in mb.group(0):
                    html = html.replace(mb.group(0), mb.group(0)[:-1] + ', "scoreUpd":"' + ch['at'] + '"}', 1)
        idx.write_text(html, encoding='utf-8')
        print(f'· diff: {len(changed)} تغييرًا في الدرجات — سُجل في CHANGE_LOG')
    else:
        print('· diff: لا تغيير في الدرجات')

if __name__ == '__main__':
    main()
