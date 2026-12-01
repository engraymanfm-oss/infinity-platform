# -*- coding: utf-8 -*-
"""إضافة 10 أفلام جديدة لكل تصنيف في كل تحديث (سياسة المستخدم #5562).

يقرأ أفضل 100 الموجودة في `data/movies-top30.json`، ويختار من مجموعة IMDb
أقوى 10 عناوين ليست في القائمة (بالترتيب المرجّح نفسه المستخدم في البناء)،
ثم يكمل الاسم العربي والبوستر من كاش Wikidata/ويكيبيديا، ويضيفها في نهاية
قائمة التصنيف بلا حذف أي عنوان قديم.

التشغيل:
    python3 scripts/append_extra_movies.py            # كل التصنيفات
    python3 scripts/append_extra_movies.py --only=0,3 # تصنيفات محددة
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_movies_top30 as B  # noqa: E402

ADD_PER_GENRE = 10


def main():
    picks = None
    for a in sys.argv[1:]:
        if a.startswith("--only="):
            picks = {int(x) for x in a.split("=", 1)[1].split(",") if x.strip().isdigit()}

    data = B.load_json(B.OUT, {}) or {}
    genres = data.get("genres") or {}
    movies = B.load_imdb()
    shorts = B.SHORTS

    # مجموعات المرشحين لكل تصنيف (نفس منطق البناء تمامًا)
    pools = {}
    for idx, (ar, en, gs, minv, m, kind) in enumerate(B.GENRES):
        if picks is not None and idx not in picks:
            continue
        src_pool = shorts if kind == "short" else movies
        pool = []
        for tt, x in src_pool.items():
            if x["v"] < minv:
                continue
            if kind == "hero":
                continue  # يُعالج أدناه بمجموعة Wikidata
            if kind == "both":
                if not set(gs).issubset(set(x["g"])):
                    continue
            elif kind == "asia":
                continue
            elif not (set(gs) & set(x["g"])):
                continue
            wr = (x["v"] / (x["v"] + m)) * x["r"] + (m / (x["v"] + m)) * B.BAYES_C
            pool.append((wr, x["v"], tt))
        pool.sort(reverse=True)
        pools[ar] = pool

    need_hero = any(g[5] == "hero" and (picks is None or i in picks)
                    for i, g in enumerate(B.GENRES))
    need_asia = any(g[5] == "asia" and (picks is None or i in picks)
                    for i, g in enumerate(B.GENRES))
    heroes = B.hero_ids() if need_hero else set()
    asia = B.asian_ids(movies) if need_asia else set()
    for i, (ar, en, gs, minv, m, kind) in enumerate(B.GENRES):
        if ar not in pools:
            continue
        if kind == "hero":
            pool = []
            for tt, x in movies.items():
                if x["v"] < minv or tt not in heroes:
                    continue
                wr = (x["v"] / (x["v"] + m)) * x["r"] + (m / (x["v"] + m)) * B.BAYES_C
                pool.append((wr, x["v"], tt))
            pool.sort(reverse=True)
            pools[ar] = pool
        elif kind == "asia":
            pool = []
            for tt, x in movies.items():
                if x["v"] < minv or tt not in asia:
                    continue
                wr = (x["v"] / (x["v"] + m)) * x["r"] + (m / (x["v"] + m)) * B.BAYES_C
                pool.append((wr, x["v"], tt))
            pool.sort(reverse=True)
            pools[ar] = pool

    chosen = {}
    for ar, pool in pools.items():
        rec = genres.get(ar) or {}
        have = {x.get("t") for x in rec.get("items") or []}
        add = []
        for wr, v, tt in pool:
            x = shorts.get(tt) or movies[tt]
            if x["t"] in have:
                continue
            add.append(tt)
            if len(add) >= ADD_PER_GENRE:
                break
        chosen[ar] = add
        print("·", ar, "جديد:", len(add), flush=True)

    ids = {tt for v in chosen.values() for tt in v}
    if not ids:
        print("لا جديد")
        return
    meta = B.wikidata_meta(ids, B.load_json(B.META_CACHE, {}))
    arts = []
    for tt in ids:
        rec = meta.get(tt) or {}
        for key in ("enw", "arw"):
            if rec.get(key) and rec[key] not in arts:
                arts.append(rec[key])
    meta = B.wiki_posters(arts, meta)

    def poster_of(tt):
        rec = meta.get(tt) or {}
        for key in ("enw", "arw"):
            art = rec.get(key)
            if art:
                u = (meta.get("w:" + art) or {}).get("u", "")
                if u:
                    return u
        if rec.get("img"):
            import urllib.parse as up
            name = rec["img"][0]
            return ("https://commons.wikimedia.org/wiki/Special:FilePath/"
                    + up.quote(name.replace(" ", "_")) + "?width=400")
        return ""

    # اسم عربي مؤقت بالترجمة لما لا يوجد له اسم عربي في Wikidata
    import translate_ar
    cache = translate_ar.load_cache()
    missing = [x["t"] for tt in ids for x in [shorts.get(tt) or movies[tt]]
               if not (B.AR_TITLE.get(x["t"]) or (meta.get(tt) or {}).get("a"))]
    translate_ar.translate_texts(missing, cache)
    translate_ar.save_cache(cache)

    added = 0
    for ar, tts in chosen.items():
        rec = genres.get(ar)
        if not rec or not tts:
            continue
        items = rec.get("items") or []
        for tt in tts:
            x = shorts.get(tt) or movies[tt]
            ar_name = B.AR_TITLE.get(x["t"]) or (meta.get(tt) or {}).get("a") or cache.get(x["t"], "")
            items.append({
                "t": x["t"], "a": ar_name, "y": x["y"],
                "r": round(x["r"], 1), "v": x["v"],
                "rt": None, "rtu": "",
                "u": "https://www.imdb.com/title/%s/" % tt,
                "id": tt, "i": poster_of(tt),
                "n": 1,       # علم «أضيف في تحديث تراكمي»
            })
            added += 1
        rec["items"] = items
        rec["arch"] = max(rec.get("arch") or 0, len(items))
        rec["withPoster"] = sum(1 for x in items if x.get("i"))
        rec["withRT"] = sum(1 for x in items if x.get("rt") is not None)
        genres[ar] = rec
        print("✓", ar, "→", len(items), "فيلمًا", flush=True)

    data["genres"] = genres
    data["updated"] = time.strftime("%Y-%m-%d")
    B.save_json(B.OUT, data)
    print("أُضيف", added, "فيلمًا ·", B.OUT)
    # v26: ملخص القصة لكل فيلم جديد (قسم Plot في ويكيبيديا) وتعريبه
    try:
        import enrich_synopses as ES
        _syn = ES.load(ES.OUT, {}) or {}
        _syn.setdefault("an", {}); _syn.setdefault("mv", {})
        ES.do_movies(_syn)
        ES.arabize_block(_syn, "mv")
    except Exception as _e:                              # noqa: BLE001
        print("تحذير: تعذّر جلب ملخصات الأفلام:", _e)


    # v27: بيانات الزبدة (المخرج/الإنتاج/المدة) للأفلام الجديدة — تُدمج في خرائط الصفحة عند المزامنة
    try:
        import b3_meta
        cache = {"movies": {}, "anime": {}}
        if b3_meta.CACHE.exists():
            cache = json.loads(b3_meta.CACHE.read_text(encoding="utf-8"))
        new_ids = sorted({tt for tts in chosen.values() for tt in tts} - set(cache.get("movies", {})))
        if new_ids:
            cache.setdefault("movies", {}).update(b3_meta.wikidata(new_ids))
            b3_meta.CACHE.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
            print("بيانات الزبدة للأفلام الجديدة:", len(new_ids), file=sys.stderr)
    except Exception as _e:                                    # noqa: BLE001
        print("تحذير: بيانات الزبدة للأفلام تعذّرت:", _e, file=sys.stderr)


if __name__ == "__main__":
    main()
