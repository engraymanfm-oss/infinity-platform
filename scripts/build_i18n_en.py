#!/usr/bin/env python3
"""Build i18n/en_map.json — Arabic UI fragments from index.html translated to English.

Uses Google Translate's public endpoint (same one the page uses at runtime) once,
offline, so the site needs no network round-trip to render English chrome.
"""
import re, json, os, sys, time, urllib.parse, urllib.request, random

AR = re.compile(r'[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]')
MAXLEN = int(os.environ.get('MAXLEN', '120'))
OUT = os.environ.get('OUT', 'i18n/en_map.json')
SRC = os.environ.get('SRC', 'index.html')
EXTRA = os.environ.get('EXTRA', '')


def fragments(src):
    s = open(src, encoding='utf-8').read()
    s = re.sub(r'<style\b[^>]*>.*?</style>', ' ', s, flags=re.S | re.I)
    parts = re.split(r'[<>{}"\'`\n=;]', s)
    out = set()
    for p in parts:
        p = p.strip()
        if len(p) < 2 or not AR.search(p):
            continue
        p = re.sub(r'^[\s\-–—:,.،·•|/\\()\[\]]+', '', p)
        p = re.sub(r'[\s\-–—:,.،·•|/\\()\[\]]+$', '', p)
        p = re.sub(r'\s+', ' ', p).strip()
        if len(p) >= 2 and AR.search(p):
            out.add(p)
    return out


def gt(batch):
    q = '\n'.join(batch)
    url = ('https://translate.googleapis.com/translate_a/single?client=gtx&sl=ar&tl=en&dt=t&q='
           + urllib.parse.quote(q))
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    for attempt in range(5):
        try:
            raw = urllib.request.urlopen(req, timeout=30).read().decode('utf-8')
            d = json.loads(raw)
            segs = d[0] or []
            text = ''.join(s[0] for s in segs if s and s[0])
            text = text.rstrip('\n')
            lines = text.split('\n')
            if len(lines) == len(batch):
                return [re.sub(r'\s+', ' ', x).strip() for x in lines]
            return None
        except Exception as e:
            time.sleep(1.5 * (attempt + 1) + random.random())
    return None


def main():
    import threading
    todo = sorted(f for f in fragments(SRC) if len(f) <= MAXLEN)
    have = {}
    if os.path.exists(OUT):
        have = json.load(open(OUT, encoding='utf-8'))
        print('loaded existing', len(have), file=sys.stderr)
    todo = [t for t in todo if t not in have]
    print('to translate', len(todo), file=sys.stderr)
    B = 25
    batches = [todo[i:i + B] for i in range(0, len(todo), B)]
    lock = threading.Lock()
    done = [0]

    def work(batch):
        res = gt(batch)
        with lock:
            if res is not None:
                for k, one in enumerate(batch):
                    have[one] = res[k]
            else:
                for one in batch:
                    r1 = gt([one])
                    if r1:
                        have[one] = r1[0]
            done[0] += len(batch)
            if done[0] % 500 < B:
                json.dump(have, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
                print('saved', done[0], file=sys.stderr)

    N = int(os.environ.get('THREADS', '6'))
    idx = [0]

    def runner():
        while True:
            with lock:
                if idx[0] >= len(batches):
                    return
                b = batches[idx[0]]
                idx[0] += 1
            work(b)
            time.sleep(0.05)

    ts = [threading.Thread(target=runner) for _ in range(N)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    json.dump(have, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('done', len(have), file=sys.stderr)


if __name__ == '__main__':
    main()
