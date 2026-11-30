# -*- coding: utf-8 -*-
"""Infinity — ملخصات القصة الحقيقية لبطاقات الأفلام والأنمي (v26).

يصنع `data/synopses.json`:
    {"mv": {"tt0468569": "ملخص قصة عربي…"}, "an": {"154587": "…"}}

المصادر (بلا اختراع أي معلومة):
  • الأنمي: وصف AniList الرسمي (description) لكل عمل في قوائم التصنيفات والكتالوج.
  • الأفلام: قسم «Plot» في صفحة الفيلم على ويكيبيديا الإنجليزية.

ثم تُترجَم الملخصات إلى العربية عبر `translate_ar` (كاش محلي، بلا مفتاح).

التشغيل:
    python3 scripts/enrich_synopses.py              # الجديد فقط + تعريب
    python3 scripts/enrich_synopses.py --anime
    python3 scripts/enrich_synopses.py --movies
    python3 scripts/enrich_synopses.py --arabize    # تعريب ما بقي بلا ترجمة
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(DATA, "synopses.json")
UA = ("InfinityPlatform/1.0 (synopsis enrichment; "
      "https://engraymanf-oss.github.io/infinity-platform/) python-urllib")
API = "https://en.wikipedia.org/w/api.php?"
PLOT_LINES = {"plot", "synopsis", "story", "plot summary", "premise", "summary", "storyline"}

sys.path.insert(0, HERE)
try:
    import translate_ar as T
except Exception:                                            # noqa: BLE001
    T = None


def load(p, default=None):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save(p, obj):
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, p)


def clean(txt, limit=230):
    t = str(txt or "")
    t = re.sub(r"<br\s*/?>", " ", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"&quot;", '"', t)
    t = re.sub(r"&amp;", "&", t)
    t = re.sub(r"&nbsp;", " ", t)
    t = re.sub(r"\[[^\]]{0,40}\]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) <= limit:
        return t
    cut = t[:limit]
    parts = re.split(r"(?<=[.!؟…])\s", cut)
    cut = parts[0] if len(parts) > 1 and len(parts[0]) > 60 else cut.rsplit(" ", 1)[0]
    return cut.rstrip(" ،؛,") + "…"


# ---------------------------------------------------------------- الأنمي
ANI_QUERY = """
query($ids:[Int]){
  Page(page:1, perPage:50){
    media(id_in:$ids, type:ANIME){ id description(asHtml:false) }
  }
}
"""


def post_json(url, payload, tries=4):
    data = json.dumps(payload).encode()
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers={
                "Content-Type": "application/json", "Accept": "application/json", "User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503):
                time.sleep(3 * (i + 1) + 5)
                continue
            raise
        except Exception:
            time.sleep(2 * (i + 1))
    return {}


def anime_ids():
    ids = set()
    top = load(os.path.join(DATA, "anime-top30.json"), {}) or {}
    for g in (top.get("genres") or {}).values():
        for it in g.get("items") or []:
            m = re.search(r"/anime/(\d+)", str(it.get("u") or ""))
            if m:
                ids.add(int(m.group(1)))
    cat = load(os.path.join(DATA, "anime-catalog.json"), {}) or {}
    for key in ("recent", "upcoming"):
        for it in cat.get(key) or []:
            m = re.search(r"/anime/(\d+)", str(it.get("u") or ""))
            if m:
                ids.add(int(m.group(1)))
    return sorted(ids)


def do_anime(syn):
    ids = anime_ids()
    have = syn.get("an") or {}
    todo = [i for i in ids if str(i) not in have]
    print("أنمي:", len(ids), "معرّفًا · جديد", len(todo), flush=True)
    got = 0
    for start in range(0, len(todo), 50):
        chunk = todo[start:start + 50]
        res = post_json("https://graphql.anilist.co", {"query": ANI_QUERY, "variables": {"ids": chunk}})
        for m in ((res.get("data") or {}).get("Page") or {}).get("media") or []:
            desc = m.get("description")
            if desc:
                c = clean(desc, 260)
                if len(c) >= 40:
                    have[str(m["id"])] = c
                    got += 1
        if start % 500 == 0:
            print("  ·", start + len(chunk), "/", len(todo), "→", got, flush=True)
            syn["an"] = have
            save(OUT, syn)
        time.sleep(0.9)
    syn["an"] = have
    save(OUT, syn)
    print("تم الأنمي:", got, "ملخصًا جديدًا · الإجمالي", len(have), flush=True)


# ---------------------------------------------------------------- الأفلام
def get_json(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(2.5 * (i + 1) + 2)
                continue
            return {}
        except Exception:
            time.sleep(1.5 * (i + 1))
    return {}


def q(**params):
    params.setdefault("format", "json")
    params.setdefault("formatversion", "2")
    params.setdefault("redirects", "1")
    return API + urllib.parse.urlencode(params)


def clean_plot(wt, limit=250):
    t = str(wt or "")
    t = re.sub(r"<ref[^>]*/>", " ", t)
    t = re.sub(r"<ref[^>]*>.*?</ref>", " ", t, flags=re.S)
    t = re.sub(r"<!--.*?-->", " ", t, flags=re.S)
    t = re.sub(r"\{\{[^{}]*\}\}", " ", t)
    t = re.sub(r"\{\{[^{}]*\}\}", " ", t)
    t = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", t)
    t = re.sub(r"\[\[([^\]]+)\]\]", r"\1", t)
    t = re.sub(r"'''''|'''|''", "", t)
    t = re.sub(r"^\s*\*+\s*", "", t, flags=re.M)
    t = re.sub(r"^=+.*?=+\s*$", " ", t, flags=re.M)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    if not t:
        return ""
    sents, out = re.split(r"(?<=[.!?])\s+(?=[A-Z«\"(\u0600-\u06FF])", t), []
    for s in sents:
        out.append(s)
        if sum(len(x) for x in out) >= limit:
            break
    txt = " ".join(out).strip()
    if len(txt) > limit:
        txt = txt[:limit].rsplit(" ", 1)[0]
    txt = txt.rstrip(" ،؛,")
    if not txt.endswith((".", "!", "?", "…")):
        txt += "…"
    return txt


def plot_of(page):
    d = get_json(q(action="parse", page=page, prop="sections"))
    secs = (d.get("parse") or {}).get("sections") or []
    pick = None
    for s in secs:
        if str(s.get("line") or "").strip().lower() in PLOT_LINES:
            pick = s
            break
    if not pick:
        for s in secs:
            line = str(s.get("line") or "").strip().lower()
            if "plot" in line or "synopsis" in line:
                pick = s
                break
    if not pick:
        return ""
    d = get_json(q(action="parse", page=page, prop="wikitext", section=str(pick.get("index"))))
    return clean_plot((d.get("parse") or {}).get("wikitext") or "")


def search_page(title, year=None):
    term = title + (" film " + str(year) if year else " film")
    d = get_json(q(action="query", list="search", srsearch=term, srlimit="1"))
    hits = ((d.get("query") or {}).get("search") or [])
    return hits[0]["title"] if hits else ""


def movie_plot(pair):
    tid, title, year = pair
    cands = [title, (title + " (" + str(year) + " film)") if year else "", title + " (film)"]
    for cand in [c for c in cands if c]:
        try:
            s = plot_of(cand)
            if s and len(s) >= 60:
                return tid, s
        except Exception:
            pass
    alt = search_page(title, year)
    if alt:
        try:
            s = plot_of(alt)
            if s and len(s) >= 60:
                return tid, s
        except Exception:
            pass
    return tid, ""


def do_movies(syn):
    top = load(os.path.join(DATA, "movies-top30.json"), {}) or {}
    films = {}
    for g in (top.get("genres") or {}).values():
        for it in g.get("items") or []:
            if it.get("id") and it.get("t"):
                films[it["id"]] = (it["t"], it.get("y"))
    have = {k: v for k, v in (syn.get("mv") or {}).items() if v and len(v) >= 60}
    todo = [(tid, t, y) for tid, (t, y) in films.items() if tid not in have]
    print("أفلام:", len(films), "· عندنا", len(have), "· جديد", len(todo), flush=True)
    got = 0
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(movie_plot, p) for p in todo]
        for i, f in enumerate(as_completed(futs)):
            try:
                tid, s = f.result()
            except Exception:
                continue
            if s:
                have[tid] = s
                got += 1
            if i and i % 150 == 0:
                print("  ·", i, "/", len(todo), "→", got, flush=True)
                syn["mv"] = have
                save(OUT, syn)
    syn["mv"] = have
    save(OUT, syn)
    print("تم الأفلام:", got, "جديدًا · الإجمالي", len(have), flush=True)


# ---------------------------------------------------------------- التعريب
def arabize_block(syn, key, limit=175):
    """يترجم الملخصات غير العربية داخل syn[key] إلى العربية."""
    if T is None:
        print("تحذير: translate_ar غير متاح — بقيت الملخصات بلغتها.")
        return 0
    block = syn.get(key) or {}
    need = [v for v in block.values() if v and not T.is_arabic(v)]
    uniq = list(dict.fromkeys(need))
    if not uniq:
        return 0
    cache = T.load_cache()
    n = 0
    for i in range(0, len(uniq), 20):
        chunk = uniq[i:i + 20]
        out = T.translate_batch(chunk)
        for src, tr in zip(chunk, out):
            tr = (tr or "").strip()
            if tr and tr != src and T.is_arabic(tr):
                cache[src] = tr
        time.sleep(T.PAUSE)
    T.save_cache(cache)
    for k, v in list(block.items()):
        if v in cache:
            block[k] = cache[v]
            n += 1
    syn[key] = block
    save(OUT, syn)
    print("تعريب", key, "·", n, "من", len(uniq), flush=True)
    return n


def main():
    syn = load(OUT, {}) or {}
    syn.setdefault("mv", {})
    syn.setdefault("an", {})
    only = [a for a in sys.argv[1:] if a.startswith("--")]
    if not only or "--arabize" in only:
        arabize_block(syn, "mv")
        arabize_block(syn, "an")
    if not only or "--anime" in only:
        do_anime(syn)
        arabize_block(syn, "an")
    if not only or "--movies" in only:
        do_movies(syn)
        arabize_block(syn, "mv")


if __name__ == "__main__":
    main()
