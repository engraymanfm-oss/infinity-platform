#!/usr/bin/env python3
"""Infinity — TMDB cinema: شباك التذاكر + «فين تشاهده» للأفلام.

يعمل فقط إذا توفر مفتاح TMDB (متغير TMDB_API_KEY أو secret في الوركفلو).
بدون مفتاح يخرج بصمت (exit 0) — ولا يلمس الصفحة.

المخرجات — بلوك DATA_CINEMA داخل index.html:
  { now: [{t,y,id,ov,i,rel}], soon: [...], tv: {provider -> [أفلام]} }
  - now  : Now Playing في المملكة (region=SA)
  - soon : القادم قريبًا بتواريخ إصدار السعودية (region=SA)
  - tv   : فين تشاهد — مزودات المنطقة SA: Netflix (8) · Amazon Prime (119) · Disney+ (339)
"""
from __future__ import annotations
import json, os, re, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RIYADH = timezone(timedelta(hours=3))
API = 'https://api.themoviedb.org/3'
IMG = 'https://image.tmdb.org/t/p/w500'
KEY = os.environ.get('TMDB_API_KEY', '').strip()
UA = {'User-Agent': 'Mozilla/5.0 InfinityPlatform/1.0'}

def get(path, **params):
    params['api_key'] = KEY
    req = urllib.request.Request(f'{API}{path}?{urllib.parse.urlencode(params)}', headers=UA)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read())

def slim(m):
    return {'t': m.get('title') or m.get('original_title',''), 'y': (m.get('release_date') or '')[:4],
            'id': m.get('id'), 'ov': (m.get('overview') or '')[:180],
            'i': (IMG + m['poster_path']) if m.get('poster_path') else '',
            'rel': m.get('release_date',''), 'r': m.get('vote_average')}

def main():
    if not KEY:
        print('· TMDB: لا مفتاح — الـ Secret TMDB_API_KEY غير موجود أو لم يقرأه الوركفلو'); return
    print('· TMDB: المفتاح مقروء من Secret — جلب البيانات...')
    out = {'now': [], 'soon': [], 'tv': {}, 'at': datetime.now(RIYADH).strftime('%Y-%m-%d %H:%M')}
    for name, path, params in (('now', '/movie/now_playing', {'region': 'SA'}),
                               ('soon', '/movie/upcoming', {'region': 'SA'})):
        try:
            out[name] = [slim(m) for m in get(path, **params).get('results', [])[:12]]
        except Exception as e:
            print(f'!! tmdb/{name}: {e}', file=sys.stderr)
    for pid, pname in ((8, 'Netflix'), (119, 'Amazon Prime Video'), (339, 'Disney+')):
        try:
            r = get('/discover/movie', with_watch_provider=pid, watch_region='SA', sort_by='popularity.desc', page='1')
            out['tv'][pname] = [slim(m) for m in r.get('results', [])[:12]]
        except Exception as e:
            print(f'!! tmdb/tv/{pname}: {e}', file=sys.stderr)
    # كتابة/تحديث بلوك DATA_CINEMA داخل index.html
    idx = ROOT / 'index.html'
    html = idx.read_text(encoding='utf-8')
    payload = 'const DATA_CINEMA=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';'
    if re.search(r'^const DATA_CINEMA=.*?;\s*$', html, re.M):
        html = re.sub(r'^const DATA_CINEMA=.*?;\s*$', payload, html, count=1, flags=re.M)
    else:
        html = html.replace('</head>', '<script>' + payload + '</script></head>', 1)
    idx.write_text(html, encoding='utf-8')
    print('· TMDB:', {k: (len(v) if isinstance(v, list) else {p: len(x) for p, x in v.items()}) for k, v in out.items() if k != 'at'})

if __name__ == '__main__':
    main()
