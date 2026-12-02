#!/usr/bin/env python3
"""Infinity — auto catalog grower (v2).

كل دورة تحديث (كل 4 ساعات مع وركفلو الأخبار) يضيف 15 عنصرًا جديدًا لكل كتالوج
من مصادره الحقيقية بلا مفاتيح API، دون تكرار العناصر الموجودة:

  - الأفلام  : IMDb عبر Cinemeta        -> data/movies-top30.json  (تصنيف «أحدث الأفلام»)
  - الأنمي   : AniList + MyAnimeList    -> data/anime-top30.json   (تصنيف «أحدث الأنمي»)
  - التطبيقات: Apple RSS السعودية       -> data/apps-platforms.json (قسم iOS/تطبيقات)

TMDB (شباك التذاكر + فين أشاهد فيلمًا) يُنفذ من tmdb_cinema.py إذا توفر المفتاح.
الخروج: 0 حتى لو فشل مصدر واحد (يتجاوز بتحذير).
"""
from __future__ import annotations
import json, sys, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RIYADH = timezone(timedelta(hours=3))
N = 15
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) InfinityPlatform/1.0'}

def fetch(u, data=None, hdrs=None):
    h = dict(UA)
    if hdrs: h.update(hdrs)
    req = urllib.request.Request(u, headers=h, data=data)
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read()

def now(): return datetime.now(RIYADH).strftime('%Y-%m-%d')

def load(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p, d): Path(p).write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')

def grow_genre(path, genre_key, new_items, label):
    if not new_items: return 0
    d = load(path)
    g = d['genres']
    bucket = g.setdefault(genre_key, {'ar': label, 'en': genre_key, 'kind': 'auto', 'items': [], 'src': label})
    if isinstance(bucket, dict) and 'items' not in bucket: bucket['items'] = []
    seen = {it.get('u') or it.get('id') for it in bucket['items']}
    added = 0
    for it in new_items:
        if it['u'] in seen: continue
        bucket['items'].append(it); seen.add(it['u']); added += 1
    d['updated'] = now()
    save(path, d)
    return added

def grow_movies():
    out = []
    for cat in ('top', 'upcoming'):
        try:
            metas = json.loads(fetch(f'https://v3-cinemeta.strem.io/catalog/movie/{cat}.json'))['metas']
        except Exception as e:
            print(f"   !! cinemeta/{cat}: {e}", file=sys.stderr); continue
        for m in metas:
            if len(out) >= N: break
            out.append({'t': m.get('name',''), 'a': '', 'y': (m.get('released') or '')[:4],
                        'r': m.get('imdb_rating'), 'u': m.get('imdb_link') or f"https://www.imdb.com/title/{m.get('imdb_id')}/",
                        'id': m.get('imdb_id'), 'i': m.get('poster'), 'src': 'IMDb/Cinemeta'})
    return out[:N]

def grow_anime():
    q = json.dumps({'query': 'query{Page(perPage:%d){media(sort:POPULARITY_DESC,type:ANIME,isAdult:false){id title{romaji english} genres isAdult averageScore episodes seasonYear format coverImage{large} siteUrl}}}' % (N * 3)}).encode()
    try:
        d = json.loads(fetch('https://graphql.anilist.co', data=q, hdrs={'Content-Type': 'application/json'}))
        media = d['data']['Page']['media']
    except Exception as e:
        print(f"   !! anilist: {e}", file=sys.stderr); return []
    # لا عمل للبالغين ولا هنتاي — الأعمال الجادة (R 17+/R+) تمر عادي
    media = [m for m in media if not m.get('isAdult') and 'Hentai' not in (m.get('genres') or [])]
    return [{'t': m['title'].get('romaji',''), 'e': m['title'].get('english') or m['title'].get('romaji',''),
             'sc': m.get('averageScore'), 'ep': m.get('episodes'), 'y': m.get('seasonYear'),
             'f': m.get('format',''), 'u': m.get('siteUrl') or f"https://anilist.co/anime/{m['id']}",
             'i': m['coverImage']['large'], 'src': 'AniList'} for m in media][:N]

def grow_anime_mal():
    try:
        d = json.loads(fetch('https://api.jikan.moe/v4/seasons/upcoming?limit=25&sfw'))
        media = d.get('data') or []
    except Exception as e:
        print(f"   !! jikan: {e}", file=sys.stderr); return []
    # sfw + استبعاد تصنيف Rx/Hentai صراحةً
    media = [m for m in media if m.get('rating') != 'Rx - Hentai'
             and not any((g.get('name') == 'Hentai') for g in (m.get('genres') or []))
             and not any((t.get('name') == 'Hentai') for t in (m.get('themes') or []))]
    return [{'t': m.get('title',''), 'e': m.get('title_english') or m.get('title',''),
             'sc': m.get('score'), 'ep': m.get('episodes'), 'y': (m.get('year') or ''),
             'f': (m.get('type') or ''), 'u': m.get('url') or '',
             'i': (m.get('images') or {}).get('jpg', {}).get('image_url',''),
             'src': 'MyAnimeList/Jikan'} for m in media][:N]

def grow_apps():
    out = []
    for rss in ('topfreeapplications', 'topgrossingapplications'):
        try:
            entries = json.loads(fetch(f'https://itunes.apple.com/sa/rss/{rss}/limit=25/json'))['feed']['entry']
        except Exception as e:
            print(f"   !! apple/{rss}: {e}", file=sys.stderr); continue
        for e in entries:
            out.append({'n': e['im:name']['label'], 'cat': 'Apple Store السعودية',
                        'pl': 'iOS', 'pr': 'مجاني', 'l': e['id']['label'], 'src': 'Apple RSS SA'})
    return out[:N]

def grow_apps_into(path, new_items):
    if not new_items: return 0
    d = load(path)
    plat = next((p for p in d['platforms'] if p['id'] == 'ios'), None)
    if not plat: return 0
    sub = next((s for s in plat['subs'] if s['id'] == 'apps'), None)
    if sub is None: return 0
    items = sub.setdefault('items', [])
    seen = {it.get('n') for it in items}
    added = 0
    for it in new_items:
        if it['n'] in seen: continue
        items.append(it); seen.add(it['n']); added += 1
    d['generated'] = now()
    save(path, d)
    return added

def main():
    total = {}
    for name, path, key, label, grow in (
        ('أفلام', 'data/movies-top30.json', 'أحدث الأفلام', 'إضافات تلقائية — IMDb عبر Cinemeta', grow_movies),
        ('أنمي-AniList', 'data/anime-top30.json', 'أحدث الأنمي', 'إضافات تلقائية — AniList', grow_anime),
        ('أنمي-MAL', 'data/anime-top30.json', 'أحدث الأنمي', 'إضافات تلقائية — MyAnimeList', grow_anime_mal),
    ):
        try:
            total[name] = grow_genre(ROOT / path, key, grow(), label)
        except Exception as e:
            print(f"!! {name}: {type(e).__name__}: {e}", file=sys.stderr); total[name] = 0
    try:
        total['تطبيقات'] = grow_apps_into(ROOT / 'data/apps-platforms.json', grow_apps())
    except Exception as e:
        print(f"!! تطبيقات: {type(e).__name__}: {e}", file=sys.stderr); total['تطبيقات'] = 0
    print('· نمو الكتالوجات:', ' · '.join(f'{k}: +{v}' for k, v in total.items()),
          f'— {datetime.now(RIYADH).strftime("%Y-%m-%d %H:%M")}')

if __name__ == '__main__':
    main()
