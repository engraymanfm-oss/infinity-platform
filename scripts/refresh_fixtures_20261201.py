# -*- coding: utf-8 -*-
"""تحديث جدول المباريات في FIXTURES18 من ESPN (1–3 ديسمبر 2026 بتوقيت الرياض)."""
import json
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
RIY = timezone(timedelta(hours=3))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36",
      "Accept": "application/json", "Referer": "https://www.espn.com/"}

LEAGUES = [("laliga", "الدوري الإسباني", "esp.1", "الجولة 14 · 1–3 ديسمبر"),
           ("epl", "الدوري الإنجليزي", "eng.1", "الجولة 12 · 1–3 ديسمبر"),
           ("saudi", "الدوري السعودي (روشن)", "ksa.1", "الجولة 14 · 3–4 ديسمبر"),
           ("nt", "المنتخبات", None, "بين البطولات")]


def fetch(code, day):
    u = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{code}/scoreboard?dates={day}"
    try:
        return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=25)).get("events", [])
    except Exception as exc:  # noqa: BLE001
        print("  !! ESPN", code, day, exc)
        return []


def main():
    html = INDEX.read_text(encoding="utf-8")
    i = html.index("const FIXTURES18=")
    st = html.index("=", i) + 1
    depth = 0
    for k in range(st, len(html)):
        c = html[k]
        if c in "[{(":
            depth += 1
        elif c in "]})":
            depth -= 1
        if depth == 0 and k > st:
            end = k + 1
            break
    data = json.loads(html[st:end])

    days = ["20261130", "20261201", "20261202", "20261203", "20261204"]
    for lid, name, code, rnd in LEAGUES:
        if not code:
            continue
        fx, res = [], []
        for d in days:
            for e in fetch(code, d):
                comp = e["competitions"][0]
                state = comp["status"]["type"]["state"]
                dt = datetime.fromisoformat(e["date"].replace("Z", "+00:00")).astimezone(RIY)
                home = next((t for t in comp["competitors"] if t["homeAway"] == "home"), None)
                away = next((t for t in comp["competitors"] if t["homeAway"] == "away"), None)
                if not home or not away:
                    continue
                hs, as_ = home.get("score"), away.get("score")
                key = dt.strftime("%Y-%m-%dT%H:%M")
                if state == "post":
                    res.append([key, home["team"]["displayName"], int(float(hs or 0)), int(float(as_ or 0)), away["team"]["displayName"]])
                elif state == "pre":
                    fx.append([key, home["team"]["displayName"], away["team"]["displayName"]])
        fx.sort()
        res.sort(reverse=True)
        for L in data["leagues"]:
            if L["id"] == lid:
                L["fx"] = fx
                L["res"] = res
                L["round"] = rnd
        print(f"{name}: {len(fx)} قادمة · {len(res)} نتيجة")

    now = datetime.now(RIY)
    data["updated"] = f"{now.day} ديسمبر 2026 · نتائج ومواعيد ESPN حتى {now:%H:%M}"
    html = html[:st] + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + html[end:]
    INDEX.write_text(html, encoding="utf-8")
    print(data["updated"])


if __name__ == "__main__":
    main()
