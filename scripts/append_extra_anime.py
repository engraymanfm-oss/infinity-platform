# -*- coding: utf-8 -*-
"""إضافة 10 أنميات جديدة لكل تصنيف في كل تحديث (سياسة المستخدم #5562).

لكل نوع: تُطلب صفحات AniList التالية بعد أفضل 100 الموجودة، وتُصفّى أعمال
`isAdult` نهائيًا (لا +18 ولا هنتاي)، ويُضاف أول 10 أعمال ليست في القائمة.
الأعمال الجادة للكبار (R 17+ وR+ بلا هنتاي) تمر عادي ضمن أنواعها.

التشغيل:
    python3 scripts/append_extra_anime.py             # كل الأنواع
    python3 scripts/append_extra_anime.py 0 20        # شريحة
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_anime_genres as A  # noqa: E402

OUT = A.OUT
ADD = 10


def filter_str(kind, value):
    if kind == "s":
        return "averageScore_greater:60"
    if kind == "g":
        return 'genre:"%s"' % value
    return 'tag:"%s"' % value


def extra_for(g, have_titles, have_ids, pages=(3, 4)):
    ar, kind, value, _mal = g
    f = filter_str(kind, value)
    out = []
    for page in pages:
        q = ("{Page(page:%d,perPage:50){media(type:ANIME,isAdult:false,sort:SCORE_DESC,%s){%s}}}"
             % (page, f, A.FIELDS))
        d = A.anilist(q)
        if not d:
            break
        media = (d.get("Page") or {}).get("media") or []
        for m in media:
            if m.get("isAdult") or "Hentai" in (m.get("genres") or []):
                continue
            t = m.get("title") or {}
            romaji = t.get("romaji") or t.get("english") or ""
            if not romaji:
                continue
            if romaji in have_titles or m.get("siteUrl") in have_ids:
                continue
            have_titles.add(romaji)
            have_ids.add(m.get("siteUrl"))
            out.append({
                "t": romaji,
                "e": t.get("english") or "",
                "sc": m.get("averageScore") or 0,
                "ep": m.get("episodes") or 0,
                "y": ((m.get("startDate") or {}).get("year") or 0),
                "f": m.get("format") or "",
                "u": m.get("siteUrl") or "",
                "i": ((m.get("coverImage") or {}).get("extraLarge")
                      or (m.get("coverImage") or {}).get("large") or ""),
                "n": 1,
            })
            if len(out) >= ADD:
                return out
        if len(media) < 50:
            break
        time.sleep(1.5)
    return out


def main():
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    end = int(sys.argv[2]) if len(sys.argv) > 2 else len(A.GENRES)
    data = json.load(open(OUT, encoding="utf-8"))
    genres = data.setdefault("genres", {})
    added = 0
    for g in A.GENRES[start:end]:
        ar = g[0]
        rec = genres.get(ar) or {}
        items = rec.get("items") or []
        have_titles = {x.get("t") for x in items}
        have_ids = {x.get("u") for x in items}
        extra = extra_for(g, have_titles, have_ids)
        if not extra:
            print("!", ar, "لا جديد", flush=True)
            continue
        rec["items"] = items + extra
        rec["src"] = rec.get("src") or "anilist"
        genres[ar] = rec
        added += len(extra)
        print("✓", ar, "+%d → %d" % (len(extra), len(rec["items"])), flush=True)
        data["genres"] = genres
        json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False,
                  separators=(",", ":"))
        time.sleep(1.2)
    data["updated"] = time.strftime("%Y-%m-%d")
    data["genres"] = genres
    json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False,
              separators=(",", ":"))
    print("أُضيف", added, "عملًا ·", OUT)
    # v26: ملخص القصة لكل عمل جديد (AniList) وتعريبه — أول نقطة في البطاقة
    try:
        import enrich_synopses as ES
        _syn = ES.load(ES.OUT, {}) or {}
        _syn.setdefault("an", {}); _syn.setdefault("mv", {})
        ES.do_anime(_syn)
        ES.arabize_block(_syn, "an")
    except Exception as _e:                              # noqa: BLE001
        print("تحذير: تعذّر جلب ملخصات الأنمي:", _e)


    # v27: بيانات الزبدة (الاستوديو/المصدر/الوسوم) للأنمي الجديد
    try:
        import re as _re
        import b3_meta
        cache = {"movies": {}, "anime": {}}
        if b3_meta.CACHE.exists():
            cache = json.loads(b3_meta.CACHE.read_text(encoding="utf-8"))
        html = b3_meta.PAGE.read_text(encoding="utf-8")
        ids = [a for a in b3_meta.anime_ids(html) if str(a) not in cache.get("anime", {})]
        if ids:
            cache.setdefault("anime", {}).update(b3_meta.anilist(ids))
            b3_meta.CACHE.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
            print("بيانات الزبدة للأنمي الجديد:", len(ids), file=sys.stderr)
    except Exception as _e:                                    # noqa: BLE001
        print("تحذير: بيانات الزبدة للأنمي تعذّرت:", _e, file=sys.stderr)


if __name__ == "__main__":
    main()
