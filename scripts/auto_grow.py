#!/usr/bin/env python3
"""Infinity — auto catalog grower (v2).

كل دورة تحديث (كل 4 ساعات مع وركفلو الأخبار) يضيف 15 عنصرًا جديدًا لكل كتالوج
من مصادره الحقيقية بلا مفاتيح API، دون تكرار العناصر الموجودة:

  - الأفلام  : IMDb عبر Cinemeta        -> data/movies-top30.json  (تصنيف «أحدث الأفلام»)
  - الأنمي   : MyAnimeList (Jikan) ثم AniList بصفحات متتالية عند نقص الحصة
                                        -> data/anime-top30.json   (تصنيف «أحدث الأنمي»)
  - التطبيقات: Apple RSS السعودية       -> data/apps-platforms.json (قسم iOS/تطبيقات)

TMDB (شباك التذاكر + فين أشاهد فيلمًا) يُنفذ من tmdb_cinema.py إذا توفر المفتاح.
الخروج: 0 حتى لو فشل مصدر واحد (يتجاوز بتحذير).
"""
from __future__ import annotations
import json, os, re, sys, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RIYADH = timezone(timedelta(hours=3))
N = 15
N_GAMES = 5              # عدد ألعاب أندرويد الجديدة في الدورة الواحدة
GAMES_REG = ROOT / 'scripts' / 'games-added.json'   # ألعاب أضافها السكربت (سجل مستقل عن الكتالوج)
ANILIST_MAX_PAGE = 40   # أقصى صفحة نتقدّم إليها (40×50 = 2000 عمل) قبل العودة إلى الأولى
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) InfinityPlatform/1.0'}

# v40 · التحديث اليدوي لكل قسم: --section / UPDATE_SECTION يحدد ما يُنمّى في التشغيل
SECTIONS = ("all", "movies", "anime", "apps", "games")


def chosen_section() -> str:
    val = (os.environ.get("UPDATE_SECTION") or "").strip().lower()
    argv = sys.argv[1:]
    for i, a in enumerate(argv):
        if a == "--section" and i + 1 < len(argv):
            val = argv[i + 1].strip().lower()
        elif a.startswith("--section="):
            val = a.split("=", 1)[1].strip().lower()
    return val if val in SECTIONS else "all"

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

def anilist_page(page: int, per: int = 50) -> list[dict]:
    """صفحة واحدة من AniList مرتّبة بالشعبية — بصيغتها المخزّنة في الكتالوج."""
    q = json.dumps({'query': 'query{Page(page:%d,perPage:%d){media(sort:POPULARITY_DESC,type:ANIME,isAdult:false){id title{romaji english} genres isAdult averageScore episodes seasonYear format coverImage{large} siteUrl}}}' % (page, per)}).encode()
    d = json.loads(fetch('https://graphql.anilist.co', data=q, hdrs={'Content-Type': 'application/json'}))
    media = d['data']['Page']['media']
    # لا عمل للبالغين ولا هنتاي — الأعمال الجادة (R 17+/R+) تمر عادي
    media = [m for m in media if not m.get('isAdult') and 'Hentai' not in (m.get('genres') or [])]
    return [{'t': m['title'].get('romaji',''), 'e': m['title'].get('english') or m['title'].get('romaji',''),
             'sc': m.get('averageScore'), 'ep': m.get('episodes'), 'y': m.get('seasonYear'),
             'f': m.get('format',''), 'u': m.get('siteUrl') or f"https://anilist.co/anime/{m['id']}",
             'i': m['coverImage']['large'], 'src': 'AniList'} for m in media]


def grow_anime(known=(), want: int = N, start_page: int = 1) -> tuple[list[dict], int]:
    """يجمع حتى «want» عنصرًا جديدًا غير موجود في الكتالوج، بصفحات AniList المتتالية.

    الصفحة الأولى وحدها تعيد الأشهر نفسها كل دورة فتصل الإضافة إلى +0؛ المرور على
    الصفحات التالية (page=1,2,3…) يجد أعمالًا أعمق لم تُضف بعد، ولا يكرّر ما في «known».
    يرجع العناصر وصفحة البداية للدورة القادمة (تعود إلى 1 بعد آخر صفحة مسموحة).
    """
    out: list[dict] = []
    seen = set(known)
    page = max(1, min(start_page, ANILIST_MAX_PAGE))
    while page <= ANILIST_MAX_PAGE and len(out) < want:
        try:
            batch = anilist_page(page)
        except Exception as e:
            print(f"   !! anilist page {page}: {e}", file=sys.stderr)
            if page == start_page: return [], page
            break
        if not batch: break
        for it in batch:
            if not it.get('u') or it['u'] in seen: continue
            seen.add(it['u']); out.append(it)
            if len(out) >= want: break
        page += 1
    return out[:want], (page if page <= ANILIST_MAX_PAGE else 1)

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
    # تطبيقات iOS من خلاصات Apple السعودية
    for rss in ('topfreeapplications', 'topgrossingapplications'):
        try:
            entries = json.loads(fetch(f'https://itunes.apple.com/sa/rss/{rss}/limit=25/json'))['feed']['entry']
        except Exception as e:
            print(f"   !! apple/{rss}: {e}", file=sys.stderr); continue
        for e in entries:
            out.append({'n': e['im:name']['label'], 'cat': 'Apple Store السعودية',
                        'pl': 'iOS', 'pr': 'مجاني', 'l': e['id']['label'], 'src': 'Apple RSS SA'})
    return out[:N]


def grow_ios_games():
    """ألعاب iOS المجانية الأعلى في متجر Apple السعودية (تصنيف الألعاب 6014) — بلا مفاتيح."""
    try:
        entries = json.loads(fetch('https://itunes.apple.com/sa/rss/topfreeapplications/limit=25/genre=6014/json'))['feed']['entry']
    except Exception as e:
        print(f"   !! apple/games: {e}", file=sys.stderr); return []
    return [{'n': e['im:name']['label'], 'cat': 'ألعاب Apple Store السعودية',
             'pl': 'iOS', 'pr': 'مجاني', 'l': e['id']['label'], 'src': 'Apple RSS SA · Games'} for e in entries][:N]


def _installs_ar(txt: str) -> str:
    """'+100,000,000' → '100 مليون+' بصيغة عربية مقروءة."""
    digits = re.sub(r'[^0-9]', '', txt or '')
    if not digits: return ''
    n = int(digits)
    for cap, word in ((1000000000, 'مليار'), (1000000, 'مليون'), (1000, 'ألف')):
        if n >= cap:
            return f"{round(n / cap)} {word}+"
    return f"{n:}+"


def _norm_name(s: str) -> str:
    """اسم للمقارنة: بلا علامات ولا تشكيل ولا مسافات، وبحروف صغيرة."""
    t = re.sub(r"[\u064B-\u0652]", "", s or "").lower()
    return re.sub(r"[^0-9a-z\u0600-\u06FF]+", "", t)


CLONE_RE = re.compile(r"\b(lite|clone|mod|mods|cheat|cheats|guide|guides|tips|hack|wallpaper|walkthrough)\b", re.I)


def _existing_games():
    """كل حزم وأسماء الألعاب الموجودة في الكتالوج أو في الصفحة — لتفادي التكرار والنسخ المقلّدة."""
    pkgs, names = set(), set()
    idx = ROOT / 'index.html'
    for src in (ROOT / 'data' / 'android-games.json', GAMES_REG):
        try:
            for it in json.loads(src.read_text(encoding='utf-8')):
                if it.get('pkg'): pkgs.add(it['pkg'])
                if it.get('n'): names.add(_norm_name(it['n']))
        except Exception:
            pass
    try:
        html = idx.read_text(encoding='utf-8')
        pkgs.update(re.findall(r'"pkg"\s*:\s*"([^"]+)"', html))
        names.update(_norm_name(n) for n in re.findall(r'"n"\s*:\s*"([^"]+)"', html))
    except Exception:
        pass
    return pkgs, names


def grow_games():
    """ألعاب أندرويد جديدة من متجر Google Play السعودي — بيانات حقيقية (المطوّر · التقييم · التنزيلات).

    التوزيع: لعبة واحدة من كل نوع (ألغاز · سباق · مغامرات · استراتيجية · أكشن · رياضة) بدورة
    تبدأ من نقطة مختلفة كل مرة، مع استبعاد النسخ المقلّدة (Lite/Mod/Guide…) والأسماء المكرّرة.
    يستخدم google_play_scraper إن كان مثبتًا في الوركفلو؛ بلا الحزمة يتخطى بهدوء.
    """
    try:
        from google_play_scraper import search
    except Exception:
        print("   !! google-play-scraper غير مثبت — لا إضافة ألعاب أندرويد هذه الدورة", file=sys.stderr)
        return []
    pkgs, names = _existing_games()
    queries = ('لعبة ألغاز', 'لعبة سباق', 'لعبة مغامرات', 'لعبة استراتيجية', 'لعبة أكشن', 'لعبة رياضة')
    offset = len(pkgs) % len(queries)
    ordered = queries[offset:] + queries[:offset]
    out = []
    for q in ordered:
        if len(out) >= N_GAMES: break
        try:
            hits = search(q, n_hits=30, lang='ar', country='sa')
        except Exception as e:
            print(f"   !! play/{q}: {type(e).__name__}: {e}", file=sys.stderr); continue
        for h in hits:
            pkg = h.get('appId'); title = (h.get('title') or '').strip(); score = h.get('score')
            inst = _installs_ar(h.get('installs') or '')
            if not pkg or pkg in pkgs or not title or not score or score < 4.3:
                continue
            if CLONE_RE.search(title):          # نسخة مقلّدة أو دليل أو خدعة
                continue
            if _norm_name(title) in names:       # اللعبة نفسها موجودة باسم آخر
                continue
            if not inst or not re.match(r'^(\d+ ?(ألف|مليون|مليار)\+)$', inst):
                continue
            if 'ألف' in inst:                    # دون مليون تنزيل: ليست جديرة بقائمة المنصة
                continue
            dev = h.get('developer') or ''
            genre = h.get('genre') or ''
            price = 'مجاني · مشتريات داخلية' if h.get('free') else 'مدفوع · شراء مرة واحدة'
            out.append({
                'n': title, 'pkg': pkg, 'i': h.get('icon') or '', 'dev': dev,
                'price': price,
                'note': f"{genre} · {score:.1f}★ · {inst} تنزيل",
                'l': f"https://play.google.com/store/apps/details?id={pkg}",
                'ad': now(), 'src': 'Google Play SA',
                'b3': [f"{dev} · {genre} على Google Play، تقييمها {score:.1f} من 5.",
                       f"{inst} تنزيل · {price} · متجر السعودية."]
            })
            pkgs.add(pkg)
            names.add(_norm_name(title))
            break                                # لعبة واحدة لكل نوع في الدورة
    return out


def save_games(new_items):
    """يضيف الألعاب الجديدة إلى سجلها وإلى data/android-games.json وإلى كتلة ANDROID_GAMES في الصفحة."""
    if not new_items: return 0
    reg = []
    if GAMES_REG.exists():
        try: reg = json.loads(GAMES_REG.read_text(encoding='utf-8'))
        except Exception: reg = []
    have = {it.get('pkg') for it in reg}
    fresh = [it for it in new_items if it.get('pkg') not in have]
    if not fresh: return 0
    reg = fresh + reg
    reg = reg[:150]          # سقف يمنع تضخّم الكتلة في الصفحة
    GAMES_REG.write_text(json.dumps(reg, ensure_ascii=False, indent=0), encoding='utf-8')
    # الكتالوج المنفصل
    cat_path = ROOT / 'data' / 'android-games.json'
    try:
        cat = json.loads(cat_path.read_text(encoding='utf-8'))
        if isinstance(cat, list):
            cat = fresh + cat
            cat_path.write_text(json.dumps(cat, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    except Exception as e:
        print(f"   !! android-games.json: {type(e).__name__}: {e}", file=sys.stderr)
    # الصفحة: كتلة موسومة بعد push الموجود فلا تتراكم النسخ
    idx = ROOT / 'index.html'
    html = idx.read_text(encoding='utf-8')
    html = re.sub(r'\n?/\* GAMES-ADDED.*?/\* /GAMES-ADDED \*/\n?', '\n', html, flags=re.S)
    anchor = re.search(r'^.*ANDROID_GAMES\.push\.apply\(ANDROID_GAMES,.*$', html, re.M)
    if not anchor:
        print("   !! كتلة ANDROID_GAMES غير موجودة — لم تُحقن الألعاب في الصفحة", file=sys.stderr)
        return len(fresh)
    block = ('\n/* GAMES-ADDED · يكتبها scripts/auto_grow.py تلقائيًا — لا تُحرَّر يدويًا */\n'
             'ANDROID_GAMES.push.apply(ANDROID_GAMES,' + json.dumps(reg, ensure_ascii=False, separators=(',', ':')) + ');\n'
             '/* /GAMES-ADDED */')
    pos = anchor.end()
    html = html[:pos] + block + html[pos:]
    idx.write_text(html, encoding='utf-8')
    return len(fresh)

def grow_apps_into(path, new_items, sub: str = 'apps'):
    if not new_items: return 0
    d = load(path)
    plat = next((p for p in d['platforms'] if p['id'] == 'ios'), None)
    if not plat: return 0
    bucket = next((s for s in plat['subs'] if s['id'] == sub), None)
    if bucket is None: return 0
    items = bucket.setdefault('items', [])
    seen = {it.get('n') for it in items}
    added = 0
    for it in new_items:
        if it['n'] in seen: continue
        items.append(it); seen.add(it['n']); added += 1
    d['generated'] = now()
    save(path, d)
    return added

def grow_anime_cycle(path, key: str, label: str) -> int:
    """حصة الأنمي: Jikan أولًا، وإن نقصت (تعطّل أو تكرار) يكملها AniList بصفحات متتالية."""
    d = load(path)
    bucket = d.setdefault('genres', {}).setdefault(
        key, {'ar': label, 'en': key, 'kind': 'auto', 'items': [], 'src': label})
    if 'items' not in bucket: bucket['items'] = []
    known = {(it.get('u') or it.get('id')) for it in bucket['items']}
    items: list[dict] = []
    mal = [it for it in grow_anime_mal() if it.get('u')]
    if mal:
        items.extend(mal)
        print(f"   · أنمي Jikan: {len(mal)} عنصرًا", file=sys.stderr)
    got = len({it['u'] for it in items if it['u'] not in known})
    start = bucket.get('al_page') or 1
    if not isinstance(start, int) or not (1 <= start <= ANILIST_MAX_PAGE): start = 1
    nxt = start
    if got < N:
        extra, nxt = grow_anime(known | {it['u'] for it in items}, want=N - got, start_page=start)
        items.extend(extra)
        print(f"   · أنمي AniList: {len(extra)} جديدًا من الصفحة {start} (نقص Jikan {N - got})",
              file=sys.stderr)
    added = grow_genre(path, key, items, label)
    if added:
        # نتابع من حيث وقفنا في الدورة المقبلة بدل إعادة مسح الصفحات المضافة
        d2 = load(path)
        b2 = (d2.get('genres') or {}).get(key) or {}
        b2['al_page'] = nxt
        d2['genres'][key] = b2
        save(path, d2)
    return added


SECTION = chosen_section()


def main():
    total = {}
    want = lambda s: SECTION in ("all", s)          # noqa: E731
    if want("movies"):
        for name, path, key, label, grow in (
            ('أفلام', 'data/movies-top30.json', 'أحدث الأفلام', 'إضافات تلقائية — IMDb عبر Cinemeta', grow_movies),
        ):
            try:
                total[name] = grow_genre(ROOT / path, key, grow(), label)
            except Exception as e:
                print(f"!! {name}: {type(e).__name__}: {e}", file=sys.stderr); total[name] = 0
    if want("anime"):
        try:
            total['أنمي'] = grow_anime_cycle(ROOT / 'data/anime-top30.json', 'أحدث الأنمي',
                                           'إضافات تلقائية — AniList وMyAnimeList')
        except Exception as e:
            print(f"!! أنمي: {type(e).__name__}: {e}", file=sys.stderr); total['أنمي'] = 0
    if want("apps"):
        try:
            total['تطبيقات'] = grow_apps_into(ROOT / 'data/apps-platforms.json', grow_apps())
        except Exception as e:
            print(f"!! تطبيقات: {type(e).__name__}: {e}", file=sys.stderr); total['تطبيقات'] = 0
        try:
            total['ألعاب iOS'] = grow_apps_into(ROOT / 'data/apps-platforms.json', grow_ios_games(), sub='games')
        except Exception as e:
            print(f"!! ألعاب iOS: {type(e).__name__}: {e}", file=sys.stderr); total['ألعاب iOS'] = 0
    if want("games"):
        try:
            total['ألعاب أندرويد'] = save_games(grow_games())
        except Exception as e:
            print(f"!! ألعاب أندرويد: {type(e).__name__}: {e}", file=sys.stderr); total['ألعاب أندرويد'] = 0
    print(f'· [{SECTION}] نمو الكتالوجات:', ' · '.join(f'{k}: +{v}' for k, v in total.items()),
          f'— {datetime.now(RIYADH).strftime("%Y-%m-%d %H:%M")}')

if __name__ == '__main__':
    main()
