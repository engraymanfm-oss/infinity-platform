#!/usr/bin/env python3
"""v20 patch — ترقية المنصة: السينما السعودية، الأنمي في شباك العالم، صور الجوالات،
كل ألعاب Switch 2 بتصنيفاتها، ومراجعة حرب الذكاء الاصطناعي.

كل مرحلة دالة مستقلة؛ تشغيل السكربت أكثر من مرة آمن (كل استبدال يتخطى نفسه إن كان مطبقًا).
"""
from __future__ import annotations

import base64
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
BASE = "https://engraymanfm-oss.github.io/infinity-platform/"


def read() -> str:
    return INDEX.read_text(encoding="utf-8")


def write(s: str) -> None:
    INDEX.write_text(s, encoding="utf-8")


def sub(s: str, old: str, new: str, *, count: int = 1, required: bool = True) -> str:
    if old not in s:
        if required:
            raise SystemExit("!! not found: " + old[:160].replace("\n", "\\n"))
        return s
    return s.replace(old, new, count)


def replace_const(s: str, name: str, payload: object | str) -> str:
    """يستبدل `const NAME=...;` (سطر واحد ينتهي بـ `;`)."""
    i = s.find("const " + name + "=")
    if i < 0:
        raise SystemExit("!! const not found: " + name)
    j = s.find("\nconst ", i + 1)
    k = s.find(";\n", i)
    end = k + 1 if (k > 0 and (j < 0 or k < j)) else i
    if end == i:
        raise SystemExit("!! const end not found: " + name)
    body = payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return s[:i] + "const " + name + "=" + body + ";" + s[end:]


# ------------------------------------------------------------------ stage 1
def dev_photos(s: str) -> str:
    """صور الجوالات الحقيقية مدمجة كـ data URI — تعمل على GitHub Pages ومن ملف محلي."""
    i = s.find("const DEV_IMG={")
    j = s.find("};", i)
    old = json.loads(s[i + len("const DEV_IMG=") : j + 1])
    if any(str(v).startswith("data:") for v in old.values()):
        return s
    files = sorted((ROOT / "scripts" / "phone-photos").glob("*.jpg"))
    if not files:
        raise SystemExit("!! phone photos missing")
    out = {}
    for name, url in old.items():
        slug = url.rsplit("/", 1)[-1].replace("-mini@2x.jpeg", "")
        f = ROOT / "scripts" / "phone-photos" / (slug + ".jpg")
        if not f.exists():
            continue
        out[name] = "data:image/jpeg;base64," + base64.b64encode(f.read_bytes()).decode()
    s = replace_const(s, "DEV_IMG", out)
    # دالة تعرض الصورة الحقيقية مع رسم الهاتف كبديل إن فشلت
    helper = (
        "function phoneImgHTML(p, cls, size){\n"
        "  const art = phoneArt(p, cls || 'phArtVs', size || 44);\n"
        "  const u = (typeof DEV_IMG !== 'undefined' && p && DEV_IMG[p.n]) ? DEV_IMG[p.n] : '';\n"
        "  if(!u) return '<span class=\"vsImg\">' + art + '</span>';\n"
        "  return '<span class=\"vsImg vsPho\"><img alt=\"' + escHtml(p.n) + '\" loading=\"lazy\" src=\"' + u + '\" onerror=\"this.remove()\">' + art + '</span>';\n"
        "}\n"
    )
    if "function phoneImgHTML" not in s:
        s = sub(s, "/* ---------- ", helper + "/* ---------- ", required=False) if False else s
        anchor = s.find("function phoneArt(")
        # نضعها بعد نهاية phoneArt
        end = s.find("\n}\n", anchor) + 3
        s = s[:end] + helper + s[end:]
    s = sub(s, "lImg = A ? `<span class=\"vsImg\">${phoneArt(A,'phArtVs',44)}</span>` : '';",
            "lImg = A ? phoneImgHTML(A,'phArtVs',44) : '';")
    s = sub(s, "rImg = B ? `<span class=\"vsImg\">${phoneArt(B,'phArtVs',44)}</span>` : '';",
            "rImg = B ? phoneImgHTML(B,'phArtVs',44) : '';")
    css = ".vsPho{position:relative;overflow:visible}.vsPho img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;z-index:2;border-radius:6px}"
    if ".vsPho{" not in s:
        s = sub(s, "</style>", css + "\n</style>", count=1)
    return s


# ------------------------------------------------------------------ stage 2
SA_CHAINS = {
    "vox": {"n": "VOX Cinemas", "en": "VOX", "site": "https://ksa.voxcinemas.com/movies/whatson",
            "note": "الأكبر عددًا في المملكة · MAF · IMAX وMAX وGOLD", "branches": "الرياض · جدة · المدينة المنورة · مكة · الدمام والخبر · أبها وغيرها"},
    "muvi": {"n": "muvi Cinemas", "en": "muvi", "site": "https://www.muvicinemas.com/en",
             "note": "أول سلسلة سعودية · 4DX وSCREEN X", "branches": "الرياض · جدة · الدمام · الخبر · مكة · المدينة المنورة"},
    "scene": {"n": "Scene Cinemas (AMC سابقًا)", "en": "Scene", "site": "https://www.scenecinemas.sa/movies?val=nowplaying",
              "note": "شركة السينما السعودية · كان اسمها AMC حتى يوليو 2026 · Dolby وIMAX وDiamond", "branches": "الرياض · جدة · الخبر · تبوك · أبها"},
    "empire": {"n": "Empire Cinemas", "en": "Empire", "site": "https://ksa.empirecinemas.com/en",
               "note": "مجموعة الراشد · SPHERA و4DX", "branches": "المدينة المنورة · جدة · الخبر · أبها · جازان"},
}
SA_OTHER = [
    ["Reel Cinemas", "https://reelcinemas.com/en-sa"],
    ["Cinepolis", "https://ksa.cinepolisgulf.com"],
]

# الأفلام المتحقَّق عرضها في السلاسل السعودية الآن (29 نوفمبر 2026)
SA_SHOW = {
    "the hunger games sunrise on the reaping": {
        "vox": "https://ksa.voxcinemas.com/movies/the-hunger-games-sunrise-on-the-reaping",
        "muvi": "https://www.muvicinemas.com/en/movies/the-hunger-games-sunrise-on-the-reaping",
        "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
        "empire": "https://ksa.empirecinemas.com/en/movie-details/2043/1"},
    "hexed": {"vox": "https://ksa.voxcinemas.com/movies/hexed",
              "muvi": "https://www.muvicinemas.com/en/movies/hexed",
              "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
              "empire": "https://ksa.empirecinemas.com/en/movie-details/2217/1"},
    "focker in law": {"vox": "https://ksa.voxcinemas.com/movies/focker-in-law",
                      "muvi": "https://www.muvicinemas.com/en/movies/focker-in-law",
                      "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
                      "empire": "https://ksa.empirecinemas.com/en/movie-details/1896/1"},
    "hadoota": {"vox": "https://ksa.voxcinemas.com/movies/hadoota-arabic",
                "muvi": "https://www.muvicinemas.com/en/movies/hadoota-egyptian-",
                "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
                "empire": "https://ksa.empirecinemas.com/en/movie-details/2172/1"},
    "paper tiger": {"vox": "https://ksa.voxcinemas.com/movies/paper-tiger",
                    "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
                    "empire": "https://ksa.empirecinemas.com/en/movie-details/2138/1"},
    "i play rocky": {"vox": "https://ksa.voxcinemas.com/movies/i-play-rocky",
                     "empire": "https://ksa.empirecinemas.com/en/movie-details/2113/1"},
    "you can see everything": {"vox": "https://ksa.voxcinemas.com/movies/you-can-see-everything",
                               "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
                               "empire": "https://ksa.empirecinemas.com/en/movie-details/2216/1"},
    "the cat in the hat": {"vox": "https://ksa.voxcinemas.com/movies/the-cat-in-the-hat",
                           "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
                           "empire": "https://ksa.empirecinemas.com/en/movie-details/1874/1"},
    "scorpion": {"vox": "https://ksa.voxcinemas.com/movies/scorpion",
                 "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
                 "empire": "https://ksa.empirecinemas.com/en/movie-details/2178/1"},
    "grin": {"vox": "https://ksa.voxcinemas.com/movies/grin",
             "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
             "empire": "https://ksa.empirecinemas.com/en/movie-details/2232/1"},
    "fjord": {"vox": "https://ksa.voxcinemas.com/movies/fjord",
              "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
              "empire": "https://ksa.empirecinemas.com/en/movie-details/2210/1"},
    "al oyoon al sahera": {"vox": "https://ksa.voxcinemas.com/movies/al-oyoon-al-sahera-arabic",
                           "muvi": "https://www.muvicinemas.com/en/movies/the-watchful-eyes-arabic-",
                           "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
                           "empire": "https://ksa.empirecinemas.com/en/movie-details/2228/1"},
    "traveller s hell": {"vox": "https://ksa.voxcinemas.com/movies/travellers-hell-arabic",
                         "muvi": "https://www.muvicinemas.com/en/movies/traveller-s-hell-arabic-",
                         "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
                         "empire": "https://ksa.empirecinemas.com/en/movie-details/2163/1"},
    "travellers hell": {"vox": "https://ksa.voxcinemas.com/movies/travellers-hell-arabic",
                        "muvi": "https://www.muvicinemas.com/en/movies/traveller-s-hell-arabic-",
                        "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
                        "empire": "https://ksa.empirecinemas.com/en/movie-details/2163/1"},
    "lela bazit khalis": {"vox": "https://ksa.voxcinemas.com/movies/lela-bazit-khalis-arabic",
                          "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
                          "empire": "https://ksa.empirecinemas.com/en/movie-details/2229/1"},
    "crypto": {"vox": "https://ksa.voxcinemas.com/movies/crypto-arabic",
               "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
               "empire": "https://ksa.empirecinemas.com/en/movie-details/2135/1"},
    "om chapter 1 udhiram the blood": {"vox": "https://ksa.voxcinemas.com/movies/om-chapter-1-udhiram-the-blood-tamil",
                                       "empire": "https://ksa.empirecinemas.com/en/movie-details/2191/1"},
    "yeh prem mol liya": {"vox": "https://ksa.voxcinemas.com/movies/yeh-prem-mol-liya-hindi",
                          "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
                          "empire": "https://ksa.empirecinemas.com/en/movie-details/2218/1"},
    "dune part three": {"vox": "https://ksa.voxcinemas.com/movies/dune-part-three",
                        "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
                        "empire": "https://ksa.empirecinemas.com/en/movie-details/2080/1"},
    "avengers doomsday": {"vox": "https://ksa.voxcinemas.com/movies/avengers-doomsday",
                          "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
                          "empire": "https://ksa.empirecinemas.com/en/movie-details/2121/1"},
    "violent night 2": {"scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
                        "empire": "https://ksa.empirecinemas.com/en/movie-details/2075/1"},
    "clayface": {"vox": "https://ksa.voxcinemas.com/movies/clayface"},
    "how to rob a bank": {"vox": "https://ksa.voxcinemas.com/movies/how-to-rob-a-bank"},
    "sense and sensibility": {"vox": "https://ksa.voxcinemas.com/movies/sense-and-sensibility"},
    "ghost soldier": {"vox": "https://ksa.voxcinemas.com/movies/ghost-soldier",
                      "empire": "https://ksa.empirecinemas.com/en/movie-details/2187/1"},
    "dune part two re release": {"vox": "https://ksa.voxcinemas.com/movies/dune-part-two-re-release",
                                 "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
                                 "empire": "https://ksa.empirecinemas.com/en/movie-details/2236/1"},
    "dune part one re release": {"vox": "https://ksa.voxcinemas.com/movies/dune-part-one-re-release",
                                 "scene": "https://www.scenecinemas.sa/movies?val=nowplaying",
                                 "empire": "https://ksa.empirecinemas.com/en/movie-details/2237/1"},
    "ebenezer": {"scene": "https://www.scenecinemas.sa/movies?val=nowplaying"},
    "ramayana rise of a legend": {"vox": "https://ksa.voxcinemas.com/movies/whatson"},
    "godzilla minus zero": {"vox": "https://ksa.voxcinemas.com/movies/whatson"},
    "mazer": {},
}

SA_NOW_TITLES = {
    "vox": ["Avengers: Doomsday", "Dune: Part Three", "Hadoota", "Hexed", "Focker In-Law",
            "The Hunger Games: Sunrise on the Reaping", "Paper Tiger", "Traveller’s Hell",
            "Al Oyoon Al Sahera", "Clayface", "I Play Rocky", "You Can See Everything"],
    "muvi": ["Hadoota (Egyptian)", "Focker-In-Law", "Al Oyoon Al Sahera", "Traveller’s Hell",
             "Hexed", "The Hunger Games: Sunrise on the Reaping"],
    "scene": ["Avengers: Doomsday", "Dune: Part Three", "Hadoota", "Hexed", "Focker-In-Law",
              "The Hunger Games: Sunrise on the Reaping", "Traveller’s Hell", "Paper Tiger",
              "Lela Bazit Khalis", "Scorpion", "Crypto", "Grin"],
    "empire": ["Avengers: Doomsday", "Dune: Part Three", "Violent Night 2", "Al Oyoon Al Sahera",
               "Maserati: The Brothers", "Hexed", "Focker In Law", "Paper Tiger",
               "The Hunger Games: Sunrise on the Reaping", "Scorpion", "Hadooota" ],
}


def sa_cinema(s: str) -> str:
    if "function saCinemaHTML" in s:
        return s
    # 1) بيانات السلاسل والأفلام
    data_js = (
        "const SA_CHAINS=" + json.dumps(SA_CHAINS, ensure_ascii=False, separators=(",", ":")) + ";\n"
        "const SA_OTHER=" + json.dumps(SA_OTHER, ensure_ascii=False, separators=(",", ":")) + ";\n"
        "const SA_SHOW=" + json.dumps(SA_SHOW, ensure_ascii=False, separators=(",", ":")) + ";\n"
        "const SA_NOW_TITLES=" + json.dumps(SA_NOW_TITLES, ensure_ascii=False, separators=(",", ":")) + ";\n"
        "const SA_META={updated:'29 نوفمبر 2026',note:'قوائم العرض مأخوذة من صفحات «يُعرض الآن» الرسمية لـ VOX وmuvi وScene وEmpire يوم 29 نوفمبر 2026. AMC Cinemas أُغلقت وأصبحت Scene Cinemas في يوليو 2026، فلم تُذكر كسلسلة منفصلة.'};\n"
    )
    anchor = "const BOX_OFFICE={"
    s = sub(s, anchor, data_js + anchor, count=1)

    js = r"""
/* ---------- v20: السينما السعودية ---------- */
function saKey(x){
  return AR_NORM(String(x || '')).replace(/[^0-9a-z\u0600-\u06FF]+/g, ' ').replace(/\s+/g, ' ').trim();
}
function saChainsFor(name){
  const k = saKey(name);
  const out = {};
  Object.keys(SA_SHOW).forEach(alias => {
    const a = ' ' + alias + ' ';
    if ((' ' + k + ' ').indexOf(a) >= 0) {
      Object.keys(SA_SHOW[alias]).forEach(c => { if(!out[c]) out[c] = SA_SHOW[alias][c]; });
    }
  });
  return out;
}
function saCinemaHTML(name){
  const has = saChainsFor(name);
  const ids = Object.keys(has);
  let h = '<div class="saBox"><h3>في سينمات السعودية الآن</h3>';
  if(ids.length){
    h += '<div class="saChains">' + ids.map(id => {
      const c = SA_CHAINS[id]; if(!c) return '';
      return '<a class="saChain" href="' + escHtml(has[id]) + '" target="_blank" rel="noopener noreferrer"><b>' + escHtml(c.n) + '</b><small>احجز / اعرف المواعيد ←</small></a>';
    }).join('') + '</div><p class="saNote">المصدر: صفحات «يُعرض الآن» الرسمية للسلاسل (29 نوفمبر 2026).</p>';
  } else {
    h += '<p class="saNone">ما ظهر في قوائم دور العرض السعودية المجمّعة الآن (VOX · muvi · Scene · Empire). تصفّح ما يُعرض فعلًا:</p>';
  }
  h += '<div class="saAll">' + Object.keys(SA_CHAINS).map(id => {
        const c = SA_CHAINS[id];
        return '<a href="' + escHtml(c.site) + '" target="_blank" rel="noopener noreferrer">' + escHtml(c.en) + ' ↗</a>';
      }).join('') + SA_OTHER.map(o => '<a href="' + escHtml(o[1]) + '" target="_blank" rel="noopener noreferrer">' + escHtml(o[0]) + ' ↗</a>').join('') + '</div>';
  return h + '</div>';
}
function saSectionHTML(){
  const counts = {};
  Object.keys(SA_NOW_TITLES).forEach(id => counts[id] = SA_NOW_TITLES[id].length);
  const cards = Object.keys(SA_CHAINS).map(id => {
    const c = SA_CHAINS[id];
    return '<article class="saCard"><div class="saTop"><b>' + escHtml(c.n) + '</b><span>' + (counts[id] || 0) + ' عنوانًا</span></div>'
      + '<p>' + escHtml(c.note) + '</p><small>' + escHtml(c.branches) + '</small>'
      + '<div class="saFilms">' + (SA_NOW_TITLES[id] || []).slice(0, 6).map(t => '<em>' + escHtml(t) + '</em>').join('') + '</div>'
      + '<a class="saGo" href="' + escHtml(c.site) + '" target="_blank" rel="noopener noreferrer">تصفّح واحجز ←</a></article>';
  }).join('');
  return '<section class="saSec"><div class="bkHead"><h2>' + IC.pieIc + 'السينما السعودية الآن</h2>'
    + '<span class="more">محدَّث ' + escHtml(SA_META.updated) + '</span></div>'
    + '<div class="saGrid">' + cards + '</div>'
    + '<div class="saOthers"><b>سلاسل أخرى:</b> ' + SA_OTHER.map(o => '<a href="' + escHtml(o[1]) + '" target="_blank" rel="noopener noreferrer">' + escHtml(o[0]) + ' ↗</a>').join(' · ') + '</div>'
    + '<p class="saNote">' + escHtml(SA_META.note) + '</p></section>';
}
"""

    # نضع الدوال قبل richDetailHTML
    s = sub(s, "function richDetailHTML(it){", js + "\nfunction richDetailHTML(it){", count=1)

    # 2) إدخال قسم السينما داخل بطاقة الفيلم
    s = sub(
        s,
        "      + (mv.u ? '<p><a class=\"visit\" href=\"' + escHtml(mv.u) + '\" target=\"_blank\" rel=\"noopener noreferrer\">صفحة الفيلم على IMDb ↗</a></p>' : '');",
        "      + saCinemaHTML(name)\n"
        "      + (mv.u ? '<p><a class=\"visit\" href=\"' + escHtml(mv.u) + '\" target=\"_blank\" rel=\"noopener noreferrer\">صفحة الفيلم على IMDb ↗</a></p>' : '');",
    )

    # 3) قسم السلاسل في صفحة شباك التذاكر (بعد شريط الأرقام)
    s = sub(
        s,
        "    + '<section class=\"boSec\">' + boBars()\n",
        "    + '<section class=\"boSec\">' + saSectionHTML() + boBars()\n",
    )

    css = """
.saBox{margin:14px 0 4px;border:1px solid rgba(56,117,176,.35);border-radius:12px;padding:10px 12px;background:rgba(0,34,75,.35)}
.saBox h3{margin:0 0 8px;font-size:.95rem;color:var(--gold)}
.saChains{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px}
.saChain{display:flex;flex-direction:column;gap:3px;padding:9px 10px;border-radius:10px;background:rgba(11,60,122,.55);border:1px solid rgba(127,178,229,.35);color:#fff;text-decoration:none}
.saChain b{font-size:.88rem;color:var(--gold)}
.saChain small{font-size:.7rem;color:#DED6C2}
.saChain:hover{border-color:var(--gold)}
.saNone{margin:0 0 8px;font-size:.82rem;color:#DED6C2}
.saAll{display:flex;flex-wrap:wrap;gap:6px}
.saAll a{font-size:.74rem;padding:5px 9px;border-radius:999px;border:1px solid rgba(56,117,176,.45);color:#DED6C2;text-decoration:none}
.saNote{margin:8px 0 0;font-size:.68rem;color:var(--dim)}
.saSec .saGrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;margin:8px 0 10px}
.saCard{border:1px solid rgba(56,117,176,.35);border-radius:12px;padding:10px 12px;background:rgba(0,34,75,.4);display:flex;flex-direction:column;gap:6px}
.saTop{display:flex;justify-content:space-between;align-items:baseline;gap:6px}
.saTop b{color:var(--gold);font-size:.9rem}
.saTop span{font-size:.7rem;color:#7FB2E5}
.saCard p{margin:0;font-size:.76rem;color:#DED6C2}
.saCard small{font-size:.68rem;color:var(--dim)}
.saFilms{display:flex;flex-wrap:wrap;gap:4px;margin-top:2px}
.saFilms em{font-style:normal;font-size:.66rem;padding:3px 7px;border-radius:999px;background:rgba(11,60,122,.75);border:1px solid rgba(127,178,229,.25);color:#DED6C2}
.saGo{margin-top:auto;font-size:.78rem;color:var(--gold);text-decoration:none}
.saOthers{margin:2px 0 6px;font-size:.76rem;color:#DED6C2}
.saOthers a{color:#7FB2E5;text-decoration:none}
"""
    s = sub(s, "</style>", css + "</style>", count=1)
    return s


# ------------------------------------------------------------------ stage 3
SW2_ANIME_TOP = [
    {"t": "Demon Slayer: Kimetsu no Yaiba – Infinity Castle", "gross": 793.6, "y": 2025,
     "note": "الأعلى في تاريخ الأفلام اليابانية · أُعيد إصداره IMAX في فبراير 2026 وScreenX في مارس 2026"},
    {"t": "Chiikawa the Movie: The Secret of the Mermaid Island", "gross": 159.0, "y": 2026, "week": True,
     "note": "أكبر أنمي 2026 · يُعرض هذا الأسبوع عالميًا"},
    {"t": "Chainsaw Man – The Movie: Reze Arc", "gross": 191.4, "y": 2025,
     "note": "تجاوز 190 مليون دولار · توزيع Sony"},
    {"t": "Detective Conan: One-Eyed Flashback", "gross": 162.0, "y": 2025, "note": "أعلى أفلام كونان عالميًا"},
    {"t": "Detective Conan: Fallen Angel of the Highway", "gross": 97.6, "y": 2026, "note": "إصدار 2026"},
    {"t": "Demon Slayer: Mugen Train", "gross": 525.7, "y": 2020, "note": "صاحب الرقم القياسي السابق · إعادة إصدار 2025"},
]


def anime_box(s: str) -> str:
    if "BOX_ANIME" in s:
        return s
    s = sub(s, "const BOX_OFFICE={", "const BOX_ANIME=" + json.dumps(SW2_ANIME_TOP, ensure_ascii=False, separators=(",", ":")) + ";\nconst BOX_OFFICE={", count=1)
    # أشرطة مدمجة: أفلام العطلة + الأنمي بإجماليه مع شارة تمييز
    old = """function boBars(){
  const mx=BOX_OFFICE.worldTop[0][1];
  return `<div class="boPanel"><h3>شباك العالم · ${BOX_OFFICE.weekend} <small style="color:var(--mut);font-weight:400;font-family:'IBM Plex Sans Arabic',sans-serif;font-size:.72rem">المقياس خطي · الأول يعادل نحو 4 أضعاف مجموع من بعده</small></h3><div class="boBars">${BOX_OFFICE.worldTop.map(r=>`<div class="boBar"><span class="nm">${r[0]}</span><span class="tr"><span style="width:${Math.max(4,Math.round(r[1]/mx*100))}%"></span></span><span class="vl">${boM(r[1])}</span></div>`).join('')}</div></div>`;
}"""
    new = """function boBars(){
  const mx=BOX_OFFICE.worldTop[0][1];
  const nmax=Math.max.apply(null,BOX_ANIME.map(a=>a.gross));
  const films=`<div class="boBars">${BOX_OFFICE.worldTop.map(r=>`<div class="boBar"><span class="nm">${escHtml(r[0])}</span><span class="tr"><span style="width:${Math.max(4,Math.round(r[1]/mx*100))}%"></span></span><span class="vl">${boM(r[1])}</span></div>`).join('')}</div>`;
  const anime=`<div class="boBars">${BOX_ANIME.map(a=>`<div class="boBar"><span class="nm"><span class="anBadge">أنمي</span>${escHtml(a.t)}</span><span class="tr"><span class="anTr" style="width:${Math.max(6,Math.round(a.gross/nmax*100))}%"></span></span><span class="vl">${boM(a.gross)}</span></div>`).join('')}</div>`;
  return `<div class="boPanel"><h3>شباك العالم · ${escHtml(BOX_OFFICE.weekend)} <small style="color:var(--mut);font-weight:400;font-family:'IBM Plex Sans Arabic',sans-serif;font-size:.72rem">الأفلام: افتتاح/عطلة بالأرقام المعلنة · الأنمي: الإجمالي العالمي</small></h3>${films}</div>`
    + `<div class="boPanel"><h3>أبرز شباك العالم · الأنمي مع الأفلام <span class="anBadge">أنمي</span> <small style="color:var(--mut);font-weight:400;font-family:'IBM Plex Sans Arabic',sans-serif;font-size:.72rem">الإجمالي العالمي بالمليون دولار · ${escHtml(BOX_OFFICE.updated)}</small></h3>${anime}`
    + `<div class="anNotes">${BOX_ANIME.map(a=>`<div><b>${escHtml(a.t)}</b><span>${escHtml(a.note)}${a.week?' <em class="anWeek">يُعرض هذا الأسبوع</em>':''}</span></div>`).join('')}</div></div>`;
}"""
    s = sub(s, old, new)
    css = """
.anBadge{display:inline-block;margin-inline-end:6px;padding:1px 7px;border-radius:999px;background:rgba(240,225,196,.16);border:1px solid rgba(240,225,196,.55);color:#F0E1C4;font-family:'IBM Plex Sans Arabic',sans-serif;font-size:.62rem;font-weight:700;vertical-align:middle}
.boBar .anTr{background:linear-gradient(90deg,#F0E1C4,#7FB2E5)}
.anNotes{margin-top:8px;display:grid;gap:6px}
.anNotes div{font-size:.72rem;color:#DED6C2;display:flex;gap:6px;flex-wrap:wrap}
.anNotes b{color:#F0E1C4;font-weight:700}
.anWeek{font-style:normal;color:#7FB2E5}
"""
    s = sub(s, "</style>", css + "</style>", count=1)
    return s


SW2_GENRE_ORDER = ["أكشن", "لاعبان وأكثر", "مغامرات", "RPG", "كوميديا", "سباقات", "رياضة", "قتال",
                   "استراتيجية", "إطلاق نار", "محاكاة", "ألعاب ذهنية", "حفلات وعائلة", "عائلة", "رعب"]


def switch2_all(s: str) -> str:
    """كل ألعاب Switch 2 من متجر Nintendo الرسمي + فلترة بالتصنيف."""
    data = json.loads((ROOT / "data" / "switch2-full.json").read_text(encoding="utf-8"))
    s = replace_const(s, "SWITCH2", data)
    if "function sw2FilterBar" in s:
        return s

    js = r"""
/* ---------- v20: كل ألعاب Switch 2 مع تصنيفاتها وأدوات الفلترة ---------- */
const SW2_GENRES=__GENRES__;
function sw2Sorted(){
  const out=SWITCH2.filter(g=>g.st!=='soon').sort((a,b)=>(b.d||'').localeCompare(a.d||''));
  const soon=SWITCH2.filter(g=>g.st==='soon').sort((a,b)=>(a.d||'').localeCompare(b.d||''));
  return out.concat(soon);
}
function sw2FilterBar(id){
  const base=SW2_GENRES.map(g=>({k:g,n:g,c:SWITCH2.filter(x=>(x.g||[]).indexOf(g)>=0).length}));
  return '<div class="sw2Tools" data-sw2="'+id+'">'
    + '<div class="sw2Search"><input type="search" data-sw2q placeholder="دوّر لعبة… اسم أو ناشر" autocomplete="off"><span data-sw2count></span></div>'
    + '<div class="sw2Chips" data-sw2chips><button type="button" data-g="*" class="on">الكل ('+SWITCH2.length+')</button>'
    + base.map(b=>'<button type="button" data-g="'+escHtml(b.k)+'">'+escHtml(b.n)+' ('+b.c+')</button>').join('')
    + '</div></div>';
}
function sw2CardHTML(g,idx){
  const k=vReg({t:g.n,d:g.pub+' · '+g.date,s:'Nintendo eShop',l:sw2Links(g)[0][1],img:g.i,p:Date.now(),sec:'apps'},{game:g});
  const tags=(g.g||[]).slice(0,3).map(t=>'<em>'+escHtml(t)+'</em>').join('');
  return '<article class="sw2Card" data-k="'+k+'" data-i="'+idx+'" style="cursor:pointer">'
    + '<div class="sw2Pic"><img loading="lazy" alt="'+escHtml(g.n)+'" src="'+escHtml(g.i)+'" data-fb="'+fbImg(g.n,'🎮')+'">'
    + (g.st==='soon'?'<span class="sw2Soon">قريبًا</span>':'') + '</div>'
    + '<div class="sw2Body"><b>'+escHtml(g.n)+'</b><small>'+escHtml(g.pub)+' · '+escHtml(g.date)+'</small>'
    + '<div class="sw2Tags">'+tags+'</div>'
    + '<div class="sw2Price"><span>'+(g.usd?'$'+g.usd.toFixed(2):'السعر حسب المتجر')+'</span>'+(g.sar?'<b>~'+g.sar+' ر.س</b>':'')+'</div>'
    + '<div class="sw2Buy">'+sw2Links(g).map(([n,u])=>'<a href="'+escHtml(u)+'" target="_blank" rel="noopener noreferrer">'+escHtml(n)+' ↗</a>').join('')+'</div>'
    + '</div></article>';
}
function sw2Mount(scope){
  if(!scope) return;
  const tools=scope.querySelector('[data-sw2]'); if(!tools) return;
  const grid=scope.querySelector('.sw2Grid'); if(!grid) return;
  const count=scope.querySelector('[data-sw2count]');
  const q=tools.querySelector('[data-sw2q]');
  const chips=tools.querySelector('[data-sw2chips]');
  let genre='*';
  const paint=()=>{
    const term=AR_NORM(String(q&&q.value||''));
    const list=sw2Sorted().filter(g=>{
      if(genre!=='*' && (g.g||[]).indexOf(genre)<0) return false;
      if(term && AR_NORM(g.n+' '+g.pub+' '+(g.g||[]).join(' ')).indexOf(term)<0) return false;
      return true;
    });
    grid.innerHTML=list.map(sw2CardHTML).join('') || '<div class="panel">ما فيه لعبة بهذا التصنيف — جرّب «الكل».</div>';
    if(count) count.textContent=list.length+' لعبة من '+SWITCH2.length;
    try{ paintBooks(); }catch(e){}
  };
  if(q) q.addEventListener('input',paint);
  if(chips) chips.addEventListener('click',e=>{
    const b=e.target.closest('button[data-g]'); if(!b) return;
    genre=b.dataset.g;
    chips.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));
    paint();
  });
  paint();
}
function sw2SectionHTML(){
  return '<div class="bkHead" style="margin-top:10px"><h2>'+IC.game+'ألعاب Nintendo Switch 2</h2><span class="more">'+SWITCH2.length+' لعبة من متجر Nintendo · أسعار رسمية بالدولار · الريال تقديري ×3.75</span></div>'
    + sw2FilterBar('apps') + '<div class="sw2Grid" data-sw2grid></div>'
    + '<div class="pickNote">الأسماء والتواريخ والأغلفة والأسعار من متجر Nintendo الرسمي (الولايات المتحدة) يوم 29 نوفمبر 2026 · روابط الشراء تفتح اللعبة نفسها في eShop وأمازون السعودية وجرير · السعر بالريال تقديري بلا رسوم شحن أو ضرائب.</div>';
}
"""

    js = js.replace("__GENRES__", json.dumps(SW2_GENRE_ORDER, ensure_ascii=False))
    s = sub(s, "async function viewApps(sec,force){", js + "\nasync function viewApps(sec,force){", required=False)

    # استبدال جسم drawSw2
    i = s.find("const drawSw2=()=>{")
    j = s.find("const drawPs5=()=>{", i)
    if i < 0 or j < 0:
        raise SystemExit("!! drawSw2 block not found")
    s = s[:i] + (
        "const drawSw2=()=>{\n"
        "    if(note) note.style.display='none';\n"
        "    vReset();\n"
        "    ax.innerHTML=sw2SectionHTML();\n"
        "    sw2Mount(ax);\n"
        "  };\n  "
    ) + s[j:]

    # قسم الألعاب داخل صفحات الأخبار
    old_vg = """    wrap.innerHTML = '<div class="bkHead" style="margin-top:16px"><h2>' + IC.game + 'ألعاب Nintendo Switch 2</h2><span class="more">أسعار المتجر الأمريكي الرسمي · الريال تقديري ×3.75</span></div>'"""
    if old_vg in s:
        k = s.find(old_vg)
        end = s.find("box.appendChild(wrap);", k)
        s = s[:k] + "    wrap.innerHTML = sw2SectionHTML();\n    " + s[end:]
        s = sub(s, "box.appendChild(wrap);\n    try { paintBooks(); } catch(e){}",
                "box.appendChild(wrap);\n    sw2Mount(wrap);")

    css = """
.sw2Tools{margin:8px 0 10px;display:grid;gap:8px}
.sw2Search{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.sw2Search input{flex:1 1 180px;padding:9px 12px;border-radius:10px;border:1px solid rgba(56,117,176,.45);background:rgba(5,5,6,.55);color:#fff;font-family:inherit;font-size:.85rem}
.sw2Search span{font-size:.74rem;color:#DED6C2;white-space:nowrap}
.sw2Chips{display:flex;flex-wrap:wrap;gap:6px}
.sw2Chips button{font-family:inherit;font-size:.74rem;padding:6px 11px;border-radius:999px;border:1px solid rgba(56,117,176,.45);background:rgba(11,60,122,.4);color:#DED6C2;cursor:pointer}
.sw2Chips button.on{background:var(--gold);color:#050506;border-color:var(--gold);font-weight:700}
.sw2Pic{position:relative;overflow:hidden;border-radius:10px 10px 0 0;background:#050506;aspect-ratio:16/9}
.sw2Pic img{width:100%;height:100%;object-fit:cover;display:block}
.sw2Soon{position:absolute;top:6px;inset-inline-start:6px;font-size:.62rem;padding:2px 8px;border-radius:999px;background:rgba(240,225,196,.92);color:#050506;font-weight:700}
.sw2Tags{display:flex;flex-wrap:wrap;gap:4px;margin:2px 0 4px}
.sw2Tags em{font-style:normal;font-size:.62rem;padding:2px 7px;border-radius:999px;background:rgba(11,60,122,.65);border:1px solid rgba(127,178,229,.3);color:#DED6C2}
"""
    s = sub(s, "</style>", css + "</style>", count=1)
    return s


FIXTURES = {
    "updated": "29 نوفمبر 2026",
    "src": "TheSportsDB — مواعيد بتوقيت الرياض (UTC+3)",
    "leagues": [
        {"id": "laliga", "n": "الدوري الإسباني", "round": "الجولة 14 · اليوم وغدًا", "fx": [
            ["2026-11-29T16:00", "Valencia", "Osasuna"],
            ["2026-11-29T18:15", "Deportivo de A Coruña", "Barcelona"],
            ["2026-11-29T20:30", "Celta Vigo", "Villarreal"],
            ["2026-11-30T23:00", "Espanyol", "Getafe"]], "res": []},
        {"id": "epl", "n": "الدوري الإنجليزي", "round": "الجولة 12 · اليوم وبعد غد", "fx": [
            ["2026-11-29T15:00", "Everton", "Liverpool"],
            ["2026-11-29T17:05", "Fulham", "Bournemouth"],
            ["2026-11-29T19:30", "Arsenal", "Manchester City"],
            ["2026-12-01T23:00", "Coventry City", "Ipswich Town"]], "res": []},
        {"id": "saudi", "n": "الدوري السعودي (روشن)", "round": "الجولة 14 تبدأ 3 ديسمبر", "fx": [
            ["2026-12-03T20:30", "Al-Hilal", "Al-Diriyah"],
            ["2026-12-03T17:45", "Al-Taawoun", "Abha"],
            ["2026-12-03T17:40", "Al-Shabab", "Al-Ettifaq"],
            ["2026-12-04T15:55", "Al-Khaleej", "Al-Ittihad"],
            ["2026-12-04T18:15", "Al-Ahli", "Al-Faisaly"],
            ["2026-12-04T20:30", "Al-Nassr", "Al-Qadsiah"]], "res": []},
        {"id": "nt", "n": "المنتخبات", "round": "بين البطولات", "fx": [], "res": [],
         "note": "ما فيه مباراة رسمية مجدولة للمنتخب السعودي في تقويم TheSportsDB الآن — كأس العالم 2026 انتهت، وتصفيات القادمة لم تعلن مواعيدها بعد."},
    ],
    "note": "ما فيه مباراة في دوري روشن اليوم أو غدًا أو بعد غد — الجولة 14 تبدأ 3 ديسمبر، والمعروض أول مبارياتها.",
}

def fixtures(s: str) -> str:
    """جدول مباريات اليوم وغد وبعد غد بتوقيت الرياض."""
    s = replace_const(s, "FIXTURES18", FIXTURES)
    i = s.find("const BARCA_DATA=")
    j = s.find(";", i + len("const BARCA_DATA="))
    data = json.loads(s[i + len("const BARCA_DATA=") : j])
    data["fixtures"] = [
        {"d": "الأحد 29 نوفمبر", "c": "لا ليغا", "m": "ديبورتيفو لاكورونيا × برشلونة", "t": "16:15 · ريازور", "cls": ""},
        {"d": "الأربعاء 2 ديسمبر", "c": "لا ليغا", "m": "برشلونة × أتلتيكو مدريد", "t": "21:30 · كامب نو", "cls": "clasico"},
    ]
    s = s[:i] + "const BARCA_DATA=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + s[j:]
    # وسم اليوم / غدًا / بعد غد في صفوف الجدول
    if "__fxRel" not in s:
        old = "const dd = new Intl.DateTimeFormat('ar-u-nu-latn', {day:'numeric', month:'short', timeZone:'Asia/Riyadh'}).format(ts);"
        new = ("const dd = new Intl.DateTimeFormat('ar-u-nu-latn', {day:'numeric', month:'short', timeZone:'Asia/Riyadh'}).format(ts);\n"
               "                const __fxRel = (() => { const a = new Date(ts); a.setHours(0,0,0,0); const b = new Date(); b.setHours(0,0,0,0); const n = Math.round((a - b) / 864e5); return n === 0 ? 'اليوم' : n === 1 ? 'غدًا' : n === 2 ? 'بعد غد' : ''; })();")
        s = sub(s, old, new)
        s = sub(s, "return '<div class=\"fxRowU\"><span class=\"d\">' + dd + '<br>' + hh + '</span>'",
                "return '<div class=\"fxRowU\"><span class=\"d\">' + (__fxRel ? '<b>' + __fxRel + '</b><br>' : '') + dd + '<br>' + hh + '</span>'")
        s = sub(s, ".fxNote{", ".fxRowU .d b{color:var(--gold);font-weight:700;font-size:.68rem}\n.fxNote{", required=False)
    return s


def ai_refresh(s: str) -> str:
    """مراجعة حرب الذكاء الاصطناعي: موديلات نوفمبر 2026 الجديدة."""
    if "GLM-5.4" in s:
        return s
    i = s.find("const AI_COMPANIES={")
    j = s.find("};\n", i)
    d = json.loads(s[i + len("const AI_COMPANIES=") : j + 1])
    glm = d.get("GLM")
    if glm:
        glm["subs"] = [
            {"n": "GLM-5.4", "d": "أول نموذج رائد على معمارية Loop Transformer (750B) — سياق مليون رمز و128 ألف مخرج"},
            {"n": "GLM-5.3", "d": "الجيل السابق من عائلة GLM"},
            {"n": "GLM-4.7-Air", "d": "النسخة الخفيفة السريعة"},
            {"n": "GLM Coding Plan", "d": "خطة البرمجة الوكيلية"},
            {"n": "Open Weights", "d": "أوزان مفتوحة للتحميل"},
        ]
    devin = d.get("ديفن")
    if devin:
        devin["subs"] = [{"n": "SWE-2.1", "d": "ترقية نوفمبر 2026 على Kimi K3 بالتعلم المعزز — قفزة في البرمجة طويلة المدى والأمن السيبراني"}] + [x for x in devin["subs"] if x["n"] != "SWE-2.1"]
    cop = d.get("كوبايلوت")
    if cop:
        names = [x["n"] for x in cop["subs"]]
        if "نماذج مايكروسوفت المتخصصة" not in names:
            cop["subs"].append({"n": "نماذج مايكروسوفت المتخصصة", "d": "سبعة نماذج أطلقتها Microsoft AI للبرمجة وتحرير الصور والمهام المتخصصة"})
    if "تينسنت (Hunyuan)" not in d:
        d["تينسنت (Hunyuan)"] = {
            "parent": "Tencent · Hunyuan", "domain": "hunyuan.tencent.com", "kind": "نماذج مفتوحة ومتعددة الوسائط", "tier": 2,
            "site": "https://hunyuan.tencent.com", "tools": 6,
            "about": "نماذج تينسنت المفتوحة: Hy4 أول نموذج لها بفهم بصري واستخدام كمبيوتر، وHy-MT3 للترجمة بـ102 لغة.",
            "subs": [{"n": "Hy4", "d": "770B إجمالي و49B نشط — صورة واستخدام كمبيوتر وسياق طويل"},
                     {"n": "Hy-MT3", "d": "ترجمة مفتوحة بـ102 لغة وأحجام 1.8B و7B و30B-A3B"},
                     {"n": "HunyuanImage", "d": "توليد وتحرير الصور"},
                     {"n": "Yuanbao", "d": "تطبيق المساعد للمستهلك"}],
            "strengths": ["أوزان مفتوحة", "دعم عربي ضمن 102 لغة في Hy-MT3", "فهم صور واستخدام كمبيوتر"]}
    if "Flower Labs" not in d:
        d["Flower Labs"] = {
            "parent": "Flower Labs · Endeavor", "domain": "flower.ai", "kind": "نماذج frontiers قابلة للاستضافة الذاتية", "tier": 2,
            "site": "https://flower.ai", "tools": 3,
            "about": "نماذج حدودية تُنشر وتُدار ذاتيًا داخل المؤسسة مع آثار تفكير قابلة للتدقيق.",
            "subs": [{"n": "Endeavor 1.1", "d": "استدلال أقوى ومدخلات صور واستدلال داخل الاتحاد الأوروبي"},
                     {"n": "Endeavor 1.0", "d": "الإصدار الأول"},
                     {"n": "Lizzy", "d": "نموذج سابق من نفس المختبر"}],
            "strengths": ["نشر ذاتي وخصوصية", "آثار تفكير قابلة للفحص", "استدلال قوي في GPQA وHumanEval"]}
    s = s[:i] + "const AI_COMPANIES=" + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";" + s[j + 1:]
    return s


def main() -> None:
    s = read()
    s = dev_photos(s)
    s = sa_cinema(s)
    s = anime_box(s)
    s = switch2_all(s)
    s = fixtures(s)
    s = ai_refresh(s)
    s = sub(s, "'v19 · 29 نوفمبر'", "'v20 · 29 نوفمبر'", required=False)
    write(s)
    print("patch_v20 ok", len(s))


if __name__ == "__main__":
    main()
