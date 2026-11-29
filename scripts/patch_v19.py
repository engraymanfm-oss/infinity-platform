#!/usr/bin/env python3
"""v19 patch — يطبّق تعديلات الإصدار 19 على index.html بشكل قابل للتكرار.

كل مرحلة دالة مستقلة؛ تشغيل السكربت أكثر من مرة آمن (كل استبدال يتخطى نفسه إن كان مطبقًا).
"""
from __future__ import annotations

import base64
import json
import re
import sys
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
            raise SystemExit("!! not found: " + old[:120].replace("\n", "\\n"))
        return s
    return s.replace(old, new, count)


# ------------------------------------------------------------------ stage 1
def inline_data(s: str) -> str:
    if 'id="mvTop30Data"' in s:
        return s
    mv = (ROOT / "data" / "movies-top30.json").read_text(encoding="utf-8")
    an = (ROOT / "data" / "anime-top30.json").read_text(encoding="utf-8")
    cat = (ROOT / "data" / "anime-catalog.json").read_text(encoding="utf-8")
    for payload in (mv, an, cat):
        assert "</script" not in payload.lower()
    block = (
        '<script type="application/json" id="mvTop30Data">' + mv + "</script>\n"
        '<script type="application/json" id="anTop30Data">' + an + "</script>\n"
        '<script type="application/json" id="anCatalogData">' + cat + "</script>\n"
    )
    i = s.find("<script>", 800000)
    if i < 0:
        raise SystemExit("!! main script not found")
    return s[:i] + block + s[i:]


def patch_loaders(s: str) -> str:
    old_mv = """async function mvLoad(){
  if(MV_CACHE) return MV_CACHE;
  try{
    const r=await fetch('data/movies-top30.json',{cache:'no-cache'});
    MV_CACHE=await r.json();
  }catch(e){ MV_CACHE={genres:{}}; }
  return MV_CACHE;
}"""
    new_mv = """async function mvLoad(){
  if(MV_CACHE) return MV_CACHE;
  /* v19: النسخة المدمجة أولًا — تعمل من content:// وfile:// وبلا إنترنت */
  const el=document.getElementById('mvTop30Data');
  if(el){ try{ MV_CACHE=JSON.parse(el.textContent); }catch(e){} }
  if(!MV_CACHE || !MV_CACHE.genres || !Object.keys(MV_CACHE.genres).length){
    try{
      const r=await fetch('data/movies-top30.json',{cache:'no-cache'});
      MV_CACHE=await r.json();
    }catch(e){ MV_CACHE=MV_CACHE||{genres:{}}; }
  }
  return MV_CACHE;
}
function anCatalogData(){
  const el=document.getElementById('anCatalogData');
  if(el){ try{ return JSON.parse(el.textContent); }catch(e){} }
  return {recent:[],upcoming:[]};
}"""
    s = sub(s, old_mv, new_mv, required=False)

    old_an = """async function anCacheLoad(){
  if(AN_CACHE) return AN_CACHE;
  try{
    const r = await fetch('data/anime-top30.json', {cache:'no-cache'});
    AN_CACHE = await r.json();
  }catch(e){ AN_CACHE = {genres:{}}; }
  return AN_CACHE;
}"""
    new_an = """async function anCacheLoad(){
  if(AN_CACHE) return AN_CACHE;
  const el = document.getElementById('anTop30Data');
  if(el){ try{ AN_CACHE = JSON.parse(el.textContent); }catch(e){} }
  if(!AN_CACHE || !AN_CACHE.genres || !Object.keys(AN_CACHE.genres).length){
    try{
      const r = await fetch('data/anime-top30.json', {cache:'no-cache'});
      AN_CACHE = await r.json();
    }catch(e){ AN_CACHE = AN_CACHE || {genres:{}}; }
  }
  return AN_CACHE;
}"""
    s = sub(s, old_an, new_an, required=False)
    return s


def absolute_assets(s: str) -> str:
    s = s.replace('"i":"assets/switch2/', '"i":"' + BASE + 'assets/switch2/')
    s = s.replace("'assets/perfumes/'", "'" + BASE + "assets/perfumes/'")
    s = s.replace('"xbox": "assets/switch2/', '"xbox": "' + BASE + 'assets/switch2/')
    s = s.replace('"nintendo": "assets/switch2/', '"nintendo": "' + BASE + 'assets/switch2/')
    return s


def dna_inline(s: str) -> str:
    if "data:image/jpeg;base64" in s and "'assets/infinity-dna.jpg'" not in s:
        return s
    b64 = base64.b64encode((ROOT / "assets" / "infinity-dna.jpg").read_bytes()).decode()
    uri = "data:image/jpeg;base64," + b64
    if "'assets/infinity-dna.jpg'" in s:
        s = s.replace("'assets/infinity-dna.jpg'", "'" + uri + "'")
    return s


CSS_V19 = """
/* ===== v19 · أزرار التبديل ومكوّنات جديدة ===== */
.segBar{display:flex;gap:6px;align-items:center;flex-wrap:wrap;background:rgba(5,5,6,.94);border:1px solid var(--line2);border-radius:99px;padding:5px;margin:10px 0 12px;position:sticky;top:56px;z-index:40;box-shadow:0 10px 26px rgba(5,5,6,.55)}
.segBar button{flex:1 1 0;min-width:120px;border:0;background:transparent;color:var(--mut);border-radius:99px;padding:9px 10px;font:inherit;font-size:.82rem;font-weight:600;cursor:pointer;transition:background .18s,color .18s}
.segBar button.on{background:var(--gold);color:#050506}
.segMeta{flex:0 0 auto;padding:0 8px;font-size:.68rem;color:var(--dim)}
@media(min-width:821px){.segBar{top:64px}}
.v19note{font-size:.72rem;color:var(--dim);margin:6px 2px 14px}
.mvCatCount{display:inline-flex;align-items:center;gap:6px;font-size:.72rem;color:var(--dim)}
.catHead h2{display:flex;gap:8px;align-items:baseline;flex-wrap:wrap}
/* خريطة توزيع المتسابقين — HTML بدل مكتبة الرسوم */
.pieHtml{display:flex;flex-direction:column;gap:8px;padding:6px 2px}
.pieRow{display:flex;align-items:center;gap:8px;font-size:.76rem}
.pieRow .pn{min-width:104px;color:var(--mut)}
.pieRow .pb{flex:1;height:10px;border-radius:99px;background:#00224B;overflow:hidden}
.pieRow .pb i{display:block;height:100%;border-radius:99px}
.pieRow .pv{min-width:44px;text-align:left;color:var(--gold);font-weight:700}
/* رادار SVG */
.radarWrap{display:flex;flex-direction:column;align-items:center;gap:6px}
.radarWrap svg{width:100%;max-width:460px;height:auto;display:block}
.radarLegend{display:flex;flex-wrap:wrap;gap:6px 12px;justify-content:center;font-size:.7rem;color:var(--mut)}
.radarLegend i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-inline-end:4px}
/* مصفوفة الحرب: جدول HTML */
.heatWrapX{overflow:auto;max-height:74vh;border:1px solid var(--line);border-radius:12px}
.heatTbl{border-collapse:separate;border-spacing:2px;font-size:.66rem}
.heatTbl th{position:sticky;top:0;background:#050506;color:var(--mut);font-weight:600;padding:6px 5px;white-space:nowrap;z-index:2}
.heatTbl th.rowh{position:sticky;inset-inline-start:0;background:#050506;text-align:right;white-space:nowrap;z-index:3;color:var(--txt)}
.heatTbl td{width:34px;height:26px;text-align:center;color:#050506;font-weight:700;border-radius:5px;cursor:pointer}
/* بطاقات الألعاب */
.gmTabs{display:flex;gap:6px;overflow-x:auto;padding-bottom:6px;margin:10px 0}
.gmTabs button{flex:0 0 auto;border:1px solid var(--line2);background:rgba(0,34,75,.55);color:var(--mut);border-radius:99px;padding:8px 14px;font:inherit;font-size:.8rem;cursor:pointer}
.gmTabs button.on{background:var(--gold);color:#050506;border-color:var(--gold);font-weight:700}
.gmGrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(158px,1fr));gap:12px;margin-top:8px}
.gmCard{border:1px solid var(--line);border-radius:14px;overflow:hidden;background:rgba(0,34,75,.55);display:flex;flex-direction:column;cursor:pointer}
.gmCard .gmPic{aspect-ratio:3/4;background:#00224B;display:flex;align-items:center;justify-content:center;overflow:hidden}
.gmCard .gmPic img{width:100%;height:100%;object-fit:cover}
.gmCard.appIcon .gmPic{aspect-ratio:1/1;padding:18px}
.gmCard.appIcon .gmPic img{border-radius:20px;object-fit:contain}
.gmCard .gmBody{padding:8px 10px 10px;display:flex;flex-direction:column;gap:4px}
.gmCard .gmBody b{font-size:.82rem;line-height:1.35}
.gmCard .gmBody small{font-size:.66rem;color:var(--dim)}
.gmCard .gmPrice{display:flex;justify-content:space-between;align-items:baseline;gap:6px;font-size:.74rem;color:var(--gold);font-weight:700}
.gmCard .gmPrice span{color:var(--mut);font-weight:600;font-size:.66rem}
.gmCard .gmBuy{display:flex;flex-wrap:wrap;gap:5px;margin-top:4px}
.gmCard .gmBuy a{font-size:.66rem;padding:4px 9px;border:1px solid var(--line2);border-radius:99px;color:var(--gold);text-decoration:none;background:rgba(11,60,122,.55)}
/* جدول المباريات الموحّد */
.fxUni{background:linear-gradient(170deg,rgba(11,60,122,.55),rgba(0,34,75,.82));border:1px solid var(--line);border-radius:16px;padding:12px}
.fxUni .fxLg{display:flex;align-items:center;gap:8px;margin:10px 0 6px;padding-bottom:5px;border-bottom:1px solid var(--line)}
.fxUni .fxLg:first-child{margin-top:0}
.fxUni .fxLg b{font-size:.82rem;color:var(--gold)}
.fxUni .fxLg small{font-size:.66rem;color:var(--dim)}
.fxUni .fxRowU{display:grid;grid-template-columns:74px 1fr auto 1fr;gap:8px;align-items:center;padding:6px 2px;border-bottom:1px dashed rgba(127,178,229,.14)}
.fxUni .fxRowU:last-child{border-bottom:0}
.fxUni .fxRowU .d{font-size:.68rem;color:var(--dim);line-height:1.25}
.fxUni .fxRowU .tm{display:flex;align-items:center;gap:6px;font-size:.78rem;min-width:0}
.fxUni .fxRowU .tm.right{justify-content:flex-end;text-align:left}
.fxUni .fxRowU .tm span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.fxUni .fxRowU .x{color:var(--gold);font-size:.8rem}
@media(max-width:560px){.fxUni .fxRowU{grid-template-columns:62px 1fr auto 1fr;gap:5px}.fxUni .fxRowU .tm{font-size:.72rem}.fxUni .fxRowU .crest{width:20px !important;height:20px !important}}
"""


def add_css(s: str) -> str:
    if "v19 · أزرار التبديل" in s:
        return s
    i = s.rfind("</style>")
    if i < 0:
        raise SystemExit("!! no </style>")
    return s[:i] + CSS_V19 + s[i:]


def patch_youtube(s: str) -> str:
    old = """    box.innerHTML=id?`<iframe class="trailer" loading="lazy" src="https://www.youtube.com/embed/${id}" allowfullscreen></iframe>`:`<a class="top-link" href="https://www.youtube.com/results?search_query=${encodeURIComponent(b.dataset.q+' official trailer')}" target="_blank" rel="noopener">↗ شاهده على يوتيوب</a>`;"""
    new = """    box.innerHTML = id ? ytEmbedHTML(id, b.dataset.q) : '<a class="top-link" href="' + ytSearch(b.dataset.q + ' official trailer') + '" target="_blank" rel="noopener">▶ مشاهدة التريلر على يوتيوب</a>';"""
    s = sub(s, old, new, required=False)
    helper = """/* v19: تريلر يوتيوب بلا «Error 153» — رابط دائم يعمل من أي مكان، وتشغيل داخل الصفحة على الويب فقط */
function ytEmbedHTML(id, q){
  const watch = 'https://www.youtube.com/watch?v=' + encodeURIComponent(id);
  const https = /^https:$/.test(location.protocol);
  const thumb = '<img class="ytThumb" loading="lazy" alt="" src="https://i.ytimg.com/vi/' + encodeURIComponent(id) + '/hqdefault.jpg" onerror="this.style.display=&#39;none&#39;">';
  const link = '<a class="ytWatch" href="' + watch + '" target="_blank" rel="noopener noreferrer">▶ مشاهدة التريلر على يوتيوب</a>';
  if(!https) return '<div class="ytWrap">' + thumb + link + '</div>';
  return '<div class="ytWrap">' + thumb + link
    + '<details class="ytIn"><summary>تشغيل داخل الصفحة</summary>'
    + '<iframe class="trailer" loading="lazy" src="https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id)
    + '?rel=0&modestbranding=1" allow="accelerometer; encrypted-media; picture-in-picture" allowfullscreen referrerpolicy="origin"></iframe></details></div>';
}
function bindTrailers(scope){"""
    s = sub(s, "function bindTrailers(scope){", helper, required=False)
    return s


def patch_movies(s: str) -> str:
    old_start = s.find("function viewMovies(sec, force){")
    old_end = s.find("\n/* ===== v18 · صفحة شباك التذاكر المستقلة", old_start)
    if old_start < 0 or old_end < 0:
        raise SystemExit("!! viewMovies block not found")
    new_view = """function viewMovies(sec, force){
  vReset();
  setStatus('ok','أفضل 30 لكل تصنيف + كتالوج آخر شهرين والقادم');
  $('#view').innerHTML='<div class="crumb"><a href="#/">الرئيسية</a> / الأفلام</div>'
    + '<h1 class="view">'+IC.film+'الأفلام</h1>'
    + '<p class="sub">أفضل 30 لكل تصنيف فوق، وتحته الأفلام التي صدرت في آخر شهرين أو ستنزل — بوسترات حقيقية وتقييم IMDb وRotten Tomatoes.</p>'
    + '<div class="anGenreBar"><div class="anGenreHead"><b>البحث والتصنيفات</b><span id="mvGenreCount">20 نوعًا</span></div>'
    + '<input class="anGenreSearch" id="mvGenreSearch" type="search" placeholder="دوّر نوعًا… سوبر هيرو · أكشن · دراما · رعب" autocomplete="off">'
    + '<div class="anGenreChips" id="mvG"></div></div>'
    + '<div class="segBar" id="mvSeg" role="tablist"><button type="button" class="on" data-s="recent" role="tab" aria-selected="true">صدر من شهرين</button>'
    + '<button type="button" data-s="soon" role="tab" aria-selected="false">راح ينزل قريبًا</button><span class="segMeta" id="mvSegMeta"></span></div>'
    + '<div id="mvCatPanel"><div class="panel">يجهز كتالوج الأفلام…</div></div>'
    + '<div id="mlist"><div class="panel">يجهز أفضل 30 فيلمًا لكل نوع…</div></div>'
    + '<div class="panel"><small>تقييم IMDb ونسبة Rotten Tomatoes حقيقية من IMDb Datasets وRotten Tomatoes، والبوستر من مقالة الفيلم في ويكيبيديا، والترتيب بترجيح تقييم IMDb بعدد الأصوات.</small></div>';
  mvMount();
  mvCatMount('recent');
  const seg=document.getElementById('mvSeg');
  if(seg) seg.addEventListener('click',e=>{ const b=e.target.closest('button[data-s]'); if(!b) return;
    seg.querySelectorAll('button').forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-selected',x===b?'true':'false');});
    mvCatMount(b.dataset.s); });
}
/* v19: كتالوج الأفلام — «صدر من شهرين» أو «راح ينزل» — بلا تراكم فوق بعضه */
function mvCatMount(mode){
  const box=document.getElementById('mvCatPanel'); if(!box) return;
  const cat=(typeof MOVIE_CATALOG!=='undefined'&&MOVIE_CATALOG)?MOVIE_CATALOG:{recent:[],upcoming:[]};
  const now=new Date(); now.setHours(0,0,0,0);
  const cut=new Date(now.getTime()-60*864e5);
  let list=(mode==='soon') ? (cat.upcoming||[]).filter(x=>{ const t=new Date(x.d); return !isNaN(t)&&t>now; })
                           : (cat.recent||[]).filter(x=>{ const t=new Date(x.d); return !isNaN(t)&&t>=cut&&t<=now; });
  list=list.filter(x=>x&&x.i).sort((a,b)=> mode==='soon' ? (new Date(a.d)-new Date(b.d)) : (new Date(b.d)-new Date(a.d)));
  const meta=document.getElementById('mvSegMeta'); if(meta) meta.textContent=list.length+' فيلمًا';
  if(!list.length){ box.innerHTML='<div class="panel">ما فيه أفلام في هذه القائمة الآن — بدّل الزر الثاني.</div>'; return; }
  box.innerHTML='<div class="catHead"><h2>'+(mode==='soon'?'راح ينزل قريبًا':'صدر في آخر شهرين')+'<span class="catCount">'+list.length+' فيلمًا · بوسترات ويكيبيديا</span></h2></div>'
    + '<div class="catGrid">'+list.slice(0,72).map(catCardHTML).join('')+'</div>';
  paintBooks();
}
"""
    s = s[:old_start] + new_view + s[old_end:]
    s = sub(
        s,
        "  bar.addEventListener('click',e=>{ const b=e.target.closest('button'); if(b) show(b.dataset.g); });",
        "  bar.addEventListener('click',e=>{ const b=e.target.closest('button'); if(!b) return; show(b.dataset.g);\n    setTimeout(()=>{ const h=document.querySelector('#mlist .anHead'); if(h) h.scrollIntoView({block:'start',behavior:'smooth'}); },80); });",
        required=False,
    )
    return s


def patch_anime(s: str) -> str:
    s = sub(
        s,
        "function anPaint(g, items, src, box){\n  if(!box) return;\n  vReset();",
        "function anPaint(g, items, src, box){\n  if(!box) return;",
        required=False,
    )
    old_start = s.find("async function viewAnime(sec, force){")
    old_end = s.find("\nfunction viewSelfdev(sec, force){", old_start)
    if old_start < 0 or old_end < 0:
        raise SystemExit("!! viewAnime block not found")
    new_view = """async function viewAnime(sec, force){
  vReset();
  setStatus('load', 'يجهز أفضل 30 من AniList…');
  $('#view').innerHTML='<div class="crumb"><a href="#/">الرئيسية</a> / الأنمي</div>'
    + '<h1 class="view">'+IC.anime+'الأنمي</h1>'
    + '<p class="sub">أفضل 30 لكل نوع فوق، وتحته ما صدر في آخر شهرين وما سينزل — بغلاف حقيقي وتقييم AniList.</p>'
    + '<div class="anGenreBar">'
      + '<div class="anGenreHead"><b>البحث والتصنيفات</b><span id="anGenreCount">' + ANIME_GENRES.length + ' نوعًا</span></div>'
      + '<input class="anGenreSearch" id="anGenreSearch" type="search" placeholder="دوّر نوعًا… أكشن · إيسيكاي · رومانسي" autocomplete="off">'
      + '<div class="anGenreChips" id="ag">'
      + ANIME_GENRES.map((g,i)=>'<button data-g="' + i + '" class="' + (i===0?'on':'') + '">' + escHtml(g[0]) + '</button>').join('')
      + '</div></div>'
    + '<div class="segBar" id="anSeg" role="tablist"><button type="button" class="on" data-s="recent" role="tab" aria-selected="true">صدر من شهرين</button>'
    + '<button type="button" data-s="soon" role="tab" aria-selected="false">راح ينزل قريبًا</button><span class="segMeta" id="anSegMeta"></span></div>'
    + '<div id="anCatPanel"><div class="panel">يجهز كتالوج الأنمي…</div></div>'
    + '<div id="alist"><div class="panel">يجهز…</div></div>'
    + '<div class="panel"><small>أفضل 30 لكل نوع بترتيب التقييم من AniList GraphQL، ومع كل عمل غلافه وعدد حلقاته ورابط صفحته · نسخة محفوظة تُستخدم تلقائيًا إن تعذّر الاتصال · كل الأنواع دون تصنيفات البالغين.</small></div>';
  anCatMount('recent');
  const seg=document.getElementById('anSeg');
  if(seg) seg.addEventListener('click',e=>{ const b=e.target.closest('button[data-s]'); if(!b) return;
    seg.querySelectorAll('button').forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-selected',x===b?'true':'false');});
    anCatMount(b.dataset.s); });

  const show = async i => {
    try{ await anShow(i); }
    catch(err){ const el = document.querySelector('#alist'); if(el) el.innerHTML = '<div class="panel">تعذّر عرض النوع: ' + escHtml(String((err && err.message) || err)) + '</div>'; }
  };
  const anShow = async i => {
    const g = ANIME_GENRES[i];
    document.querySelectorAll('#ag button').forEach(b => b.classList.toggle('on', +b.dataset.g === i));
    $('#alist').innerHTML = '<div class="panel">يفتح «' + escHtml(g[0]) + '»…</div>';
    let items = [], src = 'نسخة محفوظة';
    const c = await anCacheLoad();
    const rec = (c.genres || {})[g[0]];
    if(rec && rec.items && rec.items.length) items = rec.items;
    if(items.length) anPaint(g, items, src, $('#alist'));
    else $('#alist').innerHTML = '<div class="panel">يجلب أفضل 30 — ' + escHtml(g[0]) + '…</div>';
    try{
      const live = await anFetchTop(g);
      if(live.length){ items = live; src = 'AniList'; }
    }catch(e){}
    if(!items.length){
      $('#alist').innerHTML = '<div class="panel">ما وصلت قائمة «' + escHtml(g[0]) + '» الآن — جرّب التحديث بعد قليل.</div>';
      setStatus('bad', 'تعذر الوصول'); return;
    }
    anPaint(g, items, src, $('#alist'));
    paintBooks();
    setStatus('ok', 'حية — ' + g[0] + ' · أفضل 30 · ' + src);
    return;
  };

  $('#ag').addEventListener('click', e => {
    const b = e.target.closest('button'); if(!b) return;
    show(+b.dataset.g);
    setTimeout(()=>{ const h=document.querySelector('#alist .anHead'); if(h) h.scrollIntoView({block:'start',behavior:'smooth'}); }, 90);
  });
  const srch = document.getElementById('anGenreSearch');
  if(srch){
    srch.addEventListener('input', () => {
      const q = AR_NORM(srch.value).trim();
      let n = 0;
      document.querySelectorAll('#ag button').forEach(b => {
        const ok = !q || AR_NORM(b.textContent).includes(q) || String(b.textContent).includes(srch.value.trim());
        b.style.display = ok ? '' : 'none';
        if(ok) n++;
      });
      const c = document.getElementById('anGenreCount');
      if(c) c.textContent = q ? (n + ' من ' + ANIME_GENRES.length) : (ANIME_GENRES.length + ' نوعًا');
    });
  }
  show(0);
}
/* v19: كتالوج الأنمي — مدمج في الصفحة، يعمل بلا إنترنت، وكل بطاقة تفتح تفاصيلها */
function anCatMount(mode){
  const box=document.getElementById('anCatPanel'); if(!box) return;
  const cat=anCatalogData();
  const now=new Date(); now.setHours(0,0,0,0);
  const cut=new Date(now.getTime()-60*864e5);
  let list=(mode==='soon') ? (cat.upcoming||[])
    : (cat.recent||[]).filter(x=>{ const d=x.d||{}; if(!d.year) return true; const t=new Date(d.year,(d.month||1)-1,d.day||1); return t>=cut && t<=now; });
  list=list.filter(x=>x&&(x.c||x.t));
  const meta=document.getElementById('anSegMeta'); if(meta) meta.textContent=list.length+' عملًا';
  if(!list.length){ box.innerHTML='<div class="panel">ما فيه أعمال في هذه القائمة الآن — بدّل الزر الثاني.</div>'; return; }
  box.innerHTML='<div class="catHead"><h2>'+(mode==='soon'?'راح ينزل قريبًا':'صدر في آخر شهرين')+'<span class="catCount">'+list.length+' عملًا · AniList</span></h2></div>'
    + '<div class="catGrid">'+list.map(anCatCardHTML).join('')+'</div>';
  paintBooks();
}
function anCatCardHTML(x){
  const tt=x.t||{};
  const m={title:tt, coverImage:{large:x.c||''}, genres:x.g||[], startDate:x.d||{}, siteUrl:x.u||'', averageScore:x.s, episodes:x.e};
  const nm=arTitle(m)||tt.romaji||'';
  const cov=x.c||fbImg(tt.romaji||'','ア');
  const fb=fbImg(tt.romaji||'','ア');
  const sd=x.d||{};
  const date=sd.year?((sd.day?sd.day+' ':(sd.month?(AR_MONTH_NAMES[(sd.month||1)-1]||'')+' ':''))+(sd.year)):'يُعلن قريبًا';
  const gen=(x.g||[]).slice(0,2).join(' · ');
  const k=vReg({t:nm, d:'أنمي · '+(gen||'')+(sd.year?' · '+sd.year:''), s:'AniList · كتالوج الأنمي', l:x.u||'', img:cov, p:Date.now(), sec:'anime'},
    {anime:{t:tt.romaji||'', e:tt.english||'', y:sd.year||null, ep:x.e||0, sc:x.s||0, f:gen, rank:0, u:x.u||'', i:cov}});
  return '<article class="catCard" data-k="'+k+'" style="cursor:pointer">'
    + '<div class="catImgWrap"><img class="catImg" loading="lazy" decoding="async" alt="" src="'+escHtml(cov)+'" data-fb="'+fb+'">'
    + '<span class="catTag">'+escHtml((x.g&&x.g[0])||'أنمي')+'</span></div>'
    + '<div class="catBody"><b>'+escHtml(nm)+'</b>'
    + '<span class="catMeta">'+escHtml(date)+(x.s?' · ★ '+x.s:'')+(x.e?' · '+x.e+' حلقة':'')+'</span></div>'
    + '<span class="catGo">التفاصيل ◀</span>'
    + '</article>';
}
"""
    s = s[:old_start] + new_view + s[old_end:]
    return s



def patch_boxoffice(s: str) -> str:
    # 1) بطاقة شباك التذاكر في الرئيسية تفتح صفحة شباك التذاكر
    s = s.replace('data-href="#/news/movies" role="link" tabindex="0" aria-label="شباك التذاكر — التفاصيل الكاملة"',
                  'data-href="#/boxoffice" role="link" tabindex="0" aria-label="شباك التذاكر — التفاصيل الكاملة"')
    s = s.replace('<a class="kgo" href="#/news/movies">التفاصيل الكاملة ←</a>',
                  '<a class="kgo" href="#/boxoffice">التفاصيل الكاملة ←</a>')
    # 2) صفحة شباك التذاكر: الأفلام والأنمي داخل التبديل
    old_start = s.find("function viewBoxOffice(){")
    old_end = s.find("\n/* ===== الأفلام v16", old_start)
    if old_start < 0 or old_end < 0:
        raise SystemExit("!! viewBoxOffice block not found")
    new_view = """function viewBoxOffice(){
  vReset();
  killCharts(); document.title='شباك التذاكر — Infinity';
  document.body.dataset.route='boxoffice'; markNav('boxoffice');
  document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('on', b.dataset.r==='boxoffice'));
  $('#view').innerHTML = '<div class="crumb"><a href="#/">الرئيسية</a> / شباك التذاكر</div>'
    + '<h1 class="view">' + IC.film + 'شباك التذاكر</h1>'
    + '<p class="sub">إيرادات العالم هذا الأسبوع · ثم الأفلام والأنمي: ما يُعرض الآن (صدر في آخر شهرين) وما سينزل. <span class="status ok"><span class="dot"></span>محدَّث ' + escHtml(BOX_OFFICE.updated) + '</span></p>'
    + '<section class="boSec">' + boBars()
    + '<div class="boSwitch" id="boSwitch" role="tablist">'
    + '<button type="button" class="on" data-bo="now" role="tab" aria-selected="true">في السينما الآن</button>'
    + '<button type="button" data-bo="soon" role="tab" aria-selected="false">قريبًا</button>'
    + '<span class="segMeta" id="boMeta"></span></div>'
    + '<div id="boBody"></div>'
    + '<div class="boNote">الأرقام من إعلانات الاستوديوهات لعطلة 20–22 نوفمبر 2026 عبر Screen Daily وThe Numbers وBox Office Mojo · حصص العرض من CinemaKSA · مواعيد السعودية من VOX وmuvi. ما لم تُنشره المصادر لا يُعرض هنا.</div></section>';
  const sw=document.getElementById('boSwitch');
  if(sw) sw.addEventListener('click',e=>{ const b=e.target.closest('button[data-bo]'); if(!b) return;
    sw.querySelectorAll('button').forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-selected',x===b?'true':'false');});
    boShow(b.dataset.bo); });
  boShow('now');
}
/* v19: «في السينما الآن» = صدر خلال شهرين · «قريبًا» = القادم — أفلام وأنمي في قائمتين */
function boShow(which){
  const body=document.getElementById('boBody'); if(!body) return;
  const now=new Date(); now.setHours(0,0,0,0);
  const cut=new Date(now.getTime()-60*864e5);
  const cat=(typeof MOVIE_CATALOG!=='undefined'&&MOVIE_CATALOG)?MOVIE_CATALOG:{recent:[],upcoming:[]};
  const an=anCatalogData();
  let mvs, ans, title, anTitle;
  if(which==='soon'){
    mvs=(cat.upcoming||[]).filter(x=>x&&x.i&&new Date(x.d)>now).sort((a,b)=>new Date(a.d)-new Date(b.d));
    ans=(an.upcoming||[]).filter(x=>x&&(x.c||x.t));
    title='راح ينزل قريبًا · أفلام'; anTitle='أنمي راح ينزل قريبًا';
  }else{
    mvs=(cat.recent||[]).filter(x=>{ const t=new Date(x.d); return x&&x.i&&!isNaN(t)&&t>=cut&&t<=now; }).sort((a,b)=>new Date(b.d)-new Date(a.d));
    ans=(an.recent||[]).filter(x=>x&&(x.c||x.t));
    title='في السينما الآن · صدر في آخر شهرين'; anTitle='أنمي يُعرض الآن · صدر في آخر شهرين';
  }
  const meta=document.getElementById('boMeta'); if(meta) meta.textContent=(mvs.length+ans.length)+' عنوانًا';
  let html='';
  if(mvs.length) html+='<div class="catHead"><h2>'+title+'<span class="catCount">'+mvs.length+' فيلمًا</span></h2></div><div class="catGrid">'+mvs.slice(0,72).map(catCardHTML).join('')+'</div>';
  else html+='<div class="panel">ما فيه أفلام في هذه القائمة الآن.</div>';
  if(ans.length) html+='<div class="catHead" style="margin-top:16px"><h2>'+anTitle+'<span class="catCount">'+ans.length+' عملًا</span></h2></div><div class="catGrid">'+ans.map(anCatCardHTML).join('')+'</div>';
  body.innerHTML=html;
  try{ paintBooks(); }catch(e){}
}
"""
    s = s[:old_start] + new_view + s[old_end:]
    return s


def patch_ai(s: str) -> str:
    # 1) حذف لوحة «مصادر الأخبار التي تغذي المنصة» من صفحة حرب الذكاء
    s = s.replace("    ${sourcesPanel('news','مصادر الأخبار التي تغذي المنصة')}\n", "")
    # 2) حذف لوحة الصدارة + تحويل التوزيع والرادار ومصفوفة الحرب إلى HTML/SVG
    old = """    <div class="aiTwo">
      <section class="bk"><div class="bkHead"><h2>${IC.target}الرؤية الشاملة <small style="color:var(--dim);font-size:.68rem;font-family:'IBM Plex Sans Arabic',sans-serif">(Radar)</small></h2></div>
        <div class="cbox" id="cRadar" style="height:350px"></div></section>"""
    new = """    <div class="aiTwo">
      <section class="bk"><div class="bkHead"><h2>${IC.target}الرؤية الشاملة <small style="color:var(--dim);font-size:.68rem;font-family:'IBM Plex Sans Arabic',sans-serif">(Radar)</small></h2></div>
        <div class="cbox" id="cRadar" style="height:auto;min-height:0"></div></section>"""
    s = sub(s, old, new, required=False)

    old2 = """    <div class="aiCharts">
      <section class="bk"><div class="bkHead"><h2>لوحة الصدارة — أفضل 10</h2></div><div class="cbox" id="cBar"></div></section>
      <section class="bk"><div class="bkHead"><h2>توزيع المتسابقين حسب النوع</h2></div><div class="cbox" id="cPie"></div></section>
    </div>"""
    new2 = """    <section class="bk"><div class="bkHead"><h2>${IC.apps}توزيع المتسابقين حسب النوع</h2><span class="more">اضغط أي نوع يفتح أول منصة فيه</span></div><div id="cPie"></div></section>"""
    s = sub(s, old2, new2, required=False)

    s = sub(s,
            '<div class="cbox" id="cHeat" style="height:560px"></div>',
            '<div id="cHeat"></div>',
            required=False)

    # 3) استبدال كود الرسوم بمكوّنات HTML/SVG
    start = s.find("  const taskShort=SHOWDOWN.map(t=>t.label);")
    end_marker = "  if(cH&&cH.on) cH.on('click',p=>{ const nm=hn[p.value[1]]; if(nm) aiCompanySheet(nm); });"
    end = s.find(end_marker, start)
    if start < 0 or end < 0:
        raise SystemExit("!! ai charts block not found")
    end += len(end_marker)
    new_js = """  const taskShort=SHOWDOWN.map(t=>t.label);
  const catCnt={}; rows.forEach(r=>{ catCnt[r.cat]=(catCnt[r.cat]||0)+1; });
  const pieBox=document.getElementById('cPie');
  if(pieBox){
    pieBox.innerHTML='<div class="pieHtml">'+Object.entries(catCnt).sort((a,b)=>b[1]-a[1]).map(([k,v],i)=>{
      const pc=Math.round(v/rows.length*100);
      return '<button type="button" class="pieRow" data-cat="'+escHtml(k)+'" style="width:100%;background:none;border:0;padding:0;cursor:pointer"><span class="pn">'+escHtml(k)+'</span><span class="pb"><i style="width:'+Math.max(3,pc)+'%;background:'+PAL[i%PAL.length]+'"></i></span><span class="pv">'+v+' · '+pc+'%</span></button>';
    }).join('')+'</div><p class="v19note">'+rows.length+' شركة ومنصة موزعة على '+Object.keys(catCnt).length+' أنواع.</p>';
    pieBox.addEventListener('click', e=>{ const b=e.target.closest('[data-cat]'); if(!b) return; const r=rows.find(x=>x.cat===b.dataset.cat); if(r) aiCompanySheet(r.n); });
  }
  const radarBox=document.getElementById('cRadar');
  if(radarBox) radarBox.innerHTML=aiRadarHTML(rows);
  const heatBox=document.getElementById('cHeat');
  if(heatBox){
    heatBox.innerHTML=aiHeatHTML(rows, taskMaps, taskShort);
    heatBox.addEventListener('click', e=>{ const c=e.target.closest('td[data-co]'); if(c) aiCompanySheet(c.dataset.co); });
  }"""
    s = s[:start] + new_js + s[end:]

    # 4) دوال الرسم الجديدة + البحث الحي في Gemini + ربط الإيجاز
    helpers = """
/* ===== v19 · رسم بلا مكتبات: رادار SVG ومصفوفة حرب HTML ===== */
function aiRadarHTML(rows){
  const axes=(typeof AI_AX5!=='undefined'?AI_AX5:[]).slice(0,8);
  const n=axes.length||1;
  const cx=185, cy=172, R=118, W=370, H=350;
  const ang=i=>(-Math.PI/2)+(i*2*Math.PI/n);
  const pt=(i,v)=>[cx+(R*v/100)*Math.cos(ang(i)), cy+(R*v/100)*Math.sin(ang(i))];
  const ring=v=>Array.from({length:n},(_,i)=>pt(i,v).map(x=>x.toFixed(1)).join(',')).join(' ');
  let g='';
  [25,50,75,100].forEach(v=>{ g+='<polygon points="'+ring(v)+'" fill="none" stroke="rgba(56,117,176,.45)" stroke-width="1"/>'; });
  for(let i=0;i<n;i++){ const p=pt(i,100); g+='<line x1="'+cx+'" y1="'+cy+'" x2="'+p[0].toFixed(1)+'" y2="'+p[1].toFixed(1)+'" stroke="rgba(56,117,176,.35)" stroke-width="1"/>'; }
  axes.forEach((a,i)=>{
    const p=pt(i,126);
    const anchor=Math.abs(p[0]-cx)<8?'middle':(p[0]>cx?'start':'end');
    g+='<text x="'+p[0].toFixed(1)+'" y="'+(p[1]+3).toFixed(1)+'" fill="#DED6C2" font-size="9" font-family="inherit" text-anchor="'+anchor+'">'+escHtml(String(a.label||'').slice(0,16))+'</text>';
  });
  const top=rows.slice(0,5);
  const legend=[];
  top.forEach((r,ix)=>{
    const col=PAL[ix%PAL.length];
    const pts=axes.map((a,i)=>pt(i,Math.max(4,Math.round(ax5(r.n,a)))).map(x=>x.toFixed(1)).join(',')).join(' ');
    g+='<polygon points="'+pts+'" fill="'+col+'" fill-opacity=".10" stroke="'+col+'" stroke-width="1.8"/>';
    legend.push('<span><i style="background:'+col+'"></i>'+escHtml(r.n)+'</span>');
  });
  return '<div class="radarWrap"><svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="الرؤية الشاملة: أقوى خمس منصات على محاور القدرات"><title>الرؤية الشاملة</title>'+g+'</svg><div class="radarLegend">'+legend.join('')+'</div></div>';
}
function aiHeatHTML(rows, taskMaps, taskShort){
  const hn=rows.map(r=>r.n);
  const col=v=>v>=85?'#F0E1C4':v>=70?'#7FB2E5':v>=55?'#3875B0':v>=40?'#0B3C7A':'#00224B';
  const fg=v=>v>=70?'#050506':'#FFFFFF';
  let h='<div class="heatWrapX"><table class="heatTbl"><thead><tr><th class="rowh">المنصة</th>';
  taskShort.forEach(t=>h+='<th title="'+escHtml(t)+'">'+escHtml(String(t).split(' ').slice(0,2).join(' '))+'</th>');
  h+='</tr></thead><tbody>';
  hn.forEach(n=>{
    h+='<tr><th class="rowh">'+escHtml(n)+'</th>';
    SHOWDOWN.forEach((t,ti)=>{
      const v=taskMaps[ti].get(n);
      h+= (v==null) ? '<td style="background:rgba(0,34,75,.35);color:#DED6C2">·</td>'
                    : '<td data-co="'+escHtml(n)+'" title="'+escHtml(n)+' — '+escHtml(t.label)+': '+v+'" style="background:'+col(v)+';color:'+fg(v)+'">'+v+'</td>';
    });
    h+='</tr>';
  });
  return h+'</tbody></table></div><p class="v19note">اضغط أي خلية تفتح بطاقة الشركة · كلما كان اللون أفتح كانت الدرجة أعلى (0–100).</p>';
}
"""
    s = sub(s, "const PKEYS=[['sh'", helpers + "\nconst PKEYS=[['sh'", required=False)

    # Gemini: بحث جوجل الحي
    old_body = """        const body={contents,systemInstruction:{parts:[{text:sys}]},
          generationConfig:{temperature:.45,maxOutputTokens:1100}};"""
    new_body = """        const body={contents,systemInstruction:{parts:[{text:sys}]},
          generationConfig:{temperature:.45,maxOutputTokens:1100}};
        /* v19: البحث الحي في كل الإنترنت عبر Google Search Grounding */
        if(USE_GROUNDING) body.tools=[{googleSearch:{}}];"""
    s = sub(s, old_body, new_body, required=False)
    s = sub(s, "  const sys=CHAT_SYS+'\\n\\n[سياق المنصة الحيّة — اعتمد عليه أولًا]\\n'+platformContext();",
            "  const sys=CHAT_SYS+'\\n\\n[سياق المنصة الحيّة — اعتمد عليه أولًا]\\n'+platformContext();\n  let USE_GROUNDING=true;",
            required=False)
    old_err = """          lastErr=err;
          if(r.status===429 && attempt===0){ await new Promise(z=>setTimeout(z,1400)); continue; }
          break;"""
    new_err = """          lastErr=err;
          if(body.tools && /tool|google_search|grounding|unsupported|invalid/i.test(msg)){ USE_GROUNDING=false; continue; }
          if(r.status===429 && attempt===0){ await new Promise(z=>setTimeout(z,1400)); continue; }
          break;"""
    s = sub(s, old_err, new_err, required=False)

    # الإيجاز 30 ثانية داخل المساعد
    old_brief = "  if(/لخص|ملخص|خلاص|أهم أخبار|اهم اخبار|إيجاز|ايجاز/.test(n)) return dailyBriefHTML();"
    new_brief = """  if(/إيجاز|ايجاز|30 ثانية|30ث|بريف|brief/.test(n)){
    return dailyBriefHTML()+'<div class="briefAct"><button type="button" class="btn briefGo" onclick="openBrief()">▶ شغّل إيجاز 30 ثانية</button></div>';
  }
  if(/لخص|ملخص|خلاص|أهم أخبار|اهم اخبار/.test(n)) return dailyBriefHTML();"""
    s = sub(s, old_brief, new_brief, required=False)

    # زر سريع في رأس المساعد
    s = sub(s,
            '<div class="palActs" id="palActs"><button class="palGear" id="palGear"',
            '<div class="palActs" id="palActs"><button class="palGear" id="palBrief" type="button" title="إيجاز 30 ثانية" aria-label="إيجاز 30 ثانية">⚡</button><button class="palGear" id="palGear"',
            required=False)
    s = sub(s,
            "  document.getElementById('palGear').addEventListener('click',()=>aiSetToggle());",
            "  document.getElementById('palGear').addEventListener('click',()=>aiSetToggle());\n  const pb=document.getElementById('palBrief'); if(pb) pb.addEventListener('click',()=>{ palClose(); try{ openBrief(); }catch(e){} });",
            required=False)
    # شريحة الإيجاز في أول اقتراحات المساعد
    _chips = "<button data-chatq=" + chr(34) + "${escHtml(q)}" + chr(34) + ">${escHtml(q)}</button>"
    s = sub(s,
            "    chips.innerHTML=list.map(q=>`" + _chips + "`).join('');",
            "    list=['إيجاز 30 ثانية'].concat(list.filter(q=>q.indexOf('إيجاز')<0)).slice(0,4);\n    chips.innerHTML=list.map(q=>`" + _chips + "`).join('');",
            required=False)
    return s


def patch_nav(s: str) -> str:
    # أيقونة مركّبة: تطبيقات + ألعاب
    s = sub(s,
            "  apps:'<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\"><rect x=\"7\" y=\"2\" width=\"10\" height=\"20\" rx=\"3\"/><path d=\"M11 18.5h2\"/></svg>',",
            "  apps:'<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.9\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><rect x=\"4\" y=\"2.5\" width=\"16\" height=\"19\" rx=\"4\"/><path d=\"M7.4 12.4h3M8.9 10.9v3\"/><path d=\"M14.6 11.4h.01M16.4 12.9h.01\"/><path d=\"M7.5 7h9\"/></svg>',",
            required=False)
    # القائمة الجانبية
    s = sub(s, "  ['apps',IC.apps,'التطبيقات'],", "  ['apps',IC.apps,'التطبيقات والألعاب'],", required=False)
    s = sub(s, "  ['devices',IC.phone,'مقارنة الأجهزة'],", "  ['devices',IC.phone,'مقارنة الجوالات'],", required=False)
    # الشريط السفلي: إضافة مقارنة الجوالات
    old = "    const items=[['',IC.spark,'الرئيسية'],['news',IC.news,'الأخبار'],['apps',IC.apps,'التطبيقات'],['ai',IC.swords,'حرب الذكاء'],['saved','<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\"><path d=\"m12 3 2.7 5.5 6.1.9-4.4 4.3 1 6-5.4-2.9L6.6 19.7l1-6L3.2 9.4l6.1-.9L12 3Z\"/></svg>','المفضلة']];"
    new = "    const items=[['',IC.spark,'الرئيسية'],['news',IC.news,'الأخبار'],['apps',IC.apps,'التطبيقات والألعاب'],['devices',IC.phone,'مقارنة الجوالات'],['ai',IC.swords,'حرب الذكاء'],['saved','<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\"><path d=\"m12 3 2.7 5.5 6.1.9-4.4 4.3 1 6-5.4-2.9L6.6 19.7l1-6L3.2 9.4l6.1-.9L12 3Z\"/></svg>','المفضلة']];"
    s = sub(s, old, new, required=False)
    # درج الجوال
    s = s.replace("<span>مقارنة الأجهزة والجوالات</span>", "<span>مقارنة الجوالات</span>")
    return s


def patch_fixtures(s: str) -> str:
    start = s.find("  /* جدول المباريات القادمة — السعودي والإنجليزي والإسباني والمنتخبات */")
    end = s.find("  /* دليل التطبيقات */", start)
    if start < 0 or end < 0:
        raise SystemExit("!! fixtures block not found")
    new = """  /* جدول المباريات القادمة — بطاقة واحدة موحّدة بالشعارات، ولا يظهر إلا ما له مباراة */
  const fxBox = document.getElementById('v9fx');
  if(fxBox){
    const F = (typeof FIXTURES18 !== 'undefined') ? FIXTURES18 : null;
    if(F){
      const nowTs = Date.now();
      const lgs = (F.leagues || []).map(lg => Object.assign({}, lg, {
        fx: (lg.fx || []).filter(f => { const t = new Date(f[0]).getTime(); return !isNaN(t) && t > nowTs - 90 * 60e3; })
      })).filter(lg => lg.fx.length);
      if(lgs.length){
        fxBox.innerHTML = '<div class="bkHead"><h2>' + IC.ball + 'جدول المباريات القادمة</h2><a class="more" href="#/news/football">كل الكورة ←</a></div>'
          + '<div class="fxUni">' + lgs.map(lg => {
              const rows = lg.fx.slice(0, 6).map(f => {
                const ts = new Date(f[0]);
                const dd = new Intl.DateTimeFormat('ar-u-nu-latn', {day:'numeric', month:'short', timeZone:'Asia/Riyadh'}).format(ts);
                const hh = new Intl.DateTimeFormat('ar-u-nu-latn', {hour:'2-digit', minute:'2-digit', hour12:false, timeZone:'Asia/Riyadh'}).format(ts);
                return '<div class="fxRowU"><span class="d">' + dd + '<br>' + hh + '</span>'
                  + '<span class="tm">' + crestImg(f[1], 22) + '<span>' + escHtml(fxName(f[1])) + '</span></span>'
                  + '<span class="x">×</span>'
                  + '<span class="tm right"><span>' + escHtml(fxName(f[2])) + '</span>' + crestImg(f[2], 22) + '</span></div>';
              }).join('');
              return '<div class="fxLg"><b>' + escHtml(lg.n) + '</b><small>' + escHtml(lg.round || '') + ' · ' + lg.fx.length + ' مباراة</small></div>' + rows;
            }).join('') + '</div>'
          + '<div class="fxNote">المصدر: ' + escHtml(F.src) + ' · ' + escHtml(F.updated) + ' · بتوقيت الرياض · ما له مباراة قادمة لا يُعرض.</div>';
      } else {
        fxBox.innerHTML = '<div class="bkHead"><h2>' + IC.ball + 'جدول المباريات القادمة</h2></div>'
          + '<div class="panel">ما فيه مباريات قادمة معلنة الآن في الدوريات المسجّلة.</div>';
      }
    }
  }

"""
    s = s[:start] + new + s[end:]
    return s


def patch_apps_games(s: str) -> str:
    # 1) الألعاب تخرج من الأخبار
    s = sub(s, "  {id:'games',   label:'الألعاب',           ic:IC.game,  desc:'IGN وGameSpot وأخبار ألعاب عربية — بلا خلط'},\n", "", required=False)
    s = sub(s, "const NEWS_RENDER={football:viewFootball, barca:viewBarca, movies:viewMovies, anime:viewAnime, selfdev:viewSelfdev, games:viewGames};",
            "const NEWS_RENDER={football:viewFootball, barca:viewBarca, movies:viewMovies, anime:viewAnime, selfdev:viewSelfdev};", required=False)
    s = s.replace('href="#/news/games"', 'href="#/apps"')
    s = s.replace("l:'#/news/games'", "l:'#/apps'")
    # 2) بيانات الألعاب المدمجة
    ps5 = (ROOT / "data" / "ps5-games.json").read_text(encoding="utf-8")
    andr = (ROOT / "data" / "android-games.json").read_text(encoding="utf-8")
    if "const PS5_GAMES=" not in s:
        s = sub(s, "const SWITCH2=[", "const PS5_GAMES=" + ps5 + ";\nconst ANDROID_GAMES=" + andr + ";\nconst SWITCH2=[", required=False)
    # 3) صفحة التطبيقات والألعاب بتبويبات
    start = s.find("async function viewApps(sec,force){")
    end = s.find("\n/* ===== بوابة الأخبار", start)
    if start < 0 or end < 0:
        raise SystemExit("!! viewApps block not found")
    new_apps = """async function viewApps(sec,force){
  killCharts(); document.title='التطبيقات والألعاب — Infinity';
  document.body.dataset.route='apps';
  document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('on', b.dataset.r==='apps'));
  const total=APPS_DB.lists.reduce((s,l)=>s+l.items.length,0);
  setStatus('ok',`${total} برنامجًا · ${SWITCH2.length} لعبة Switch 2 · ${PS5_GAMES.length} لعبة PS5 · ${ANDROID_GAMES.length} لعبة أندرويد`);
  const gmTotal=[['sw2',SWITCH2.length],['ps5',PS5_GAMES.length],['android',ANDROID_GAMES.length]];
  $('#view').innerHTML=`<div class="crumb"><a href="#/">الرئيسية</a> / التطبيقات والألعاب</div>
  <h1 class="view">${IC.apps}التطبيقات والألعاب</h1>
  <p class="sub">كل البرامج بصورها وروابطها، ومعها ألعاب Nintendo Switch 2 وPlayStation 5 وAndroid — بغلاف حقيقي وسعر ورابط شراء <span class="status load" id="st"><span class="dot"></span>يجهز…</span></p>
  <div class="gmTabs" id="gmTabs">
    <button type="button" data-t="apps" class="on">البرامج والتطبيقات (${total})</button>
    <button type="button" data-t="sw2">ألعاب Nintendo Switch 2 (${SWITCH2.length})</button>
    <button type="button" data-t="ps5">أفضل ألعاب PS5 (${PS5_GAMES.length})</button>
    <button type="button" data-t="android">أفضل ألعاب Android (${ANDROID_GAMES.length})</button>
  </div>
  <div id="ax"></div>
  <div class="panel" id="appsNote"><small>${APPS_DB.note}</small></div>`;
  const ax=document.getElementById('ax');
  const note=document.getElementById('appsNote');
  const drawApps=()=>{
    if(note) note.style.display='';
    ax.innerHTML=`<div class="leagues" id="at">${APPS_DB.lists.map((l,i)=>`<button data-t="${i}" class="${i===0?'on':''}">${l.label} (${l.items.length})</button>`).join('')}</div>
    <div class="filterBar"><input id="af" type="search" placeholder="دوّر برنامج… اسم أو تصنيف أو منصة" autocomplete="off"><span id="afCount"></span></div>
    <div id="agridWrap"></div>`;
    const drawList=i=>{
      const l=APPS_DB.lists[i];
      const all=ARCH.merge('apps-'+l.id, l.items);
      setStatus('ok',`${l.label} — ${l.items.length} برنامجًا · تراكمي ${all.length}`);
      vReset();
      document.getElementById('agridWrap').innerHTML=`<h2 style="color:var(--gold);margin:12px 0 6px">${l.label}</h2><div class="cumNote" style="margin-bottom:8px">تراكمي · <b>${all.length}</b> برنامجًا محفوظًا في هذا القسم</div><div class="grid" id="agrid">${all.map(a=>{
        const k=vReg({t:a.n,d:a.why,s:a.src,l:a.l,img:'',p:0,sec:'apps'},{app:a});
        return `<article class="n-item v8card" data-k="${k}" style="cursor:pointer">
          <div class="thumbWrap appThumb">${appIconTag(a)}<span class="mood tech">${escHtml(a.pl)}</span><button class="bookBtn" data-save="${escHtml(a.n)}" data-sub="${escHtml(a.cat+' · '+a.pr)}" data-url="${escHtml(a.l)}">☆</button></div>
          <div class="t">${escHtml(a.n)}</div>
          <div class="d">${escHtml(a.cat)} · ${escHtml(a.pr)}</div>
          <div class="d">${escHtml(a.why)}</div>
          <div class="v8acts"><button class="sbtn" data-k="${k}">التفاصيل ◀</button><a class="visit" href="${escHtml(a.l)}" target="_blank" rel="noopener noreferrer">زيارة الموقع ↗</a></div>
          <div class="meta"><b>${escHtml(a.src||'')}</b><span>أضيف ${escHtml(a.added||'')}</span></div>
        </article>`;
      }).join('')}</div>`;
      paintBooks();
      const af=document.getElementById('af');
      if(af){
        af.oninput=()=>{
          const q=AR_NORM(af.value); let n=0;
          document.querySelectorAll('#agrid .v8card').forEach(c=>{ const ok=!q||AR_NORM(c.textContent).includes(q); c.style.display=ok?'':'none'; if(ok)n++; });
          const cEl=document.getElementById('afCount'); if(cEl) cEl.textContent=n+' من '+all.length;
        };
        const cEl=document.getElementById('afCount'); if(cEl) cEl.textContent=all.length+' برنامجًا';
      }
    };
    document.getElementById('at').addEventListener('click',e=>{ const b=e.target.closest('button'); if(!b) return;
      document.querySelectorAll('#at button').forEach(x=>x.classList.remove('on')); b.classList.add('on'); drawList(+b.dataset.t); });
    drawList(0);
  };
  const drawSw2=()=>{
    if(note) note.style.display='none';
    vReset();
    ax.innerHTML='<div class="bkHead" style="margin-top:10px"><h2>'+IC.game+'ألعاب Nintendo Switch 2</h2><span class="more">أسعار المتجر الأمريكي الرسمي · الريال تقديري ×3.75</span></div>'
      + '<div class="sw2Grid">'+SWITCH2.map(g=>{
          const k=vReg({t:g.n,d:g.pub+' · '+g.date,s:'Nintendo eShop',l:sw2Links(g)[0][1],img:g.i,p:Date.now(),sec:'apps'},{game:g});
          return '<article class="sw2Card" data-k="'+k+'" style="cursor:pointer">'
          + '<img loading="lazy" alt="'+escHtml(g.n)+'" src="'+escHtml(g.i)+'" data-fb="'+fbImg(g.n,'🎮')+'">'
          + '<div class="sw2Body"><b>'+escHtml(g.n)+'</b><small>'+escHtml(g.pub)+' · '+escHtml(g.date)+'</small>'
          + '<div class="sw2Price"><span>'+(g.usd?'$'+g.usd:'السعر حسب المتجر')+'</span>'+(g.sar?'<b>~'+g.sar+' ر.س</b>':'')+'</div>'
          + '<div class="sw2Buy">'+sw2Links(g).map(([n,u])=>'<a href="'+escHtml(u)+'" target="_blank" rel="noopener noreferrer">'+escHtml(n)+' ↗</a>').join('')+'</div>'
          + '</div></article>';
        }).join('')+'</div>'
      + '<div class="pickNote">الاسم والسعر والغلاف من متجر Nintendo الرسمي · روابط الشراء تفتح بحث اللعبة نفسها في eShop وأمازون السعودية وجرير · السعر بالريال تقديري بلا رسوم شحن أو ضرائب.</div>';
    paintBooks();
  };
  const drawPs5=()=>{
    if(note) note.style.display='none';
    vReset();
    ax.innerHTML='<div class="bkHead" style="margin-top:10px"><h2>'+IC.game+'أفضل ألعاب PlayStation 5</h2><span class="more">الغلاف والمطوّر وسنة الإصدار · اضغط البطاقة للتفاصيل</span></div>'
      + '<div class="gmGrid">'+PS5_GAMES.map(g=>{
          const k=vReg({t:g.n,d:g.dev+' · '+g.y,s:'PlayStation 5',l:'https://store.playstation.com/search/'+encodeURIComponent(g.q||g.n),img:g.i,p:Date.now(),sec:'apps'},{game:g});
          return '<article class="gmCard" data-k="'+k+'">'
          + '<div class="gmPic"><img loading="lazy" alt="'+escHtml(g.n)+'" src="'+escHtml(g.i)+'" data-fb="'+fbImg(g.n,'🎮')+'"></div>'
          + '<div class="gmBody"><b>'+escHtml(g.n)+'</b><small>'+escHtml(g.dev)+' · '+g.y+'</small>'
          + '<span class="gmPrice">'+(g.usd?'$'+g.usd:'')+'<span>سعر الإطلاق</span></span>'
          + '<div class="gmBuy"><a href="https://store.playstation.com/search/'+encodeURIComponent(g.q||g.n)+'" target="_blank" rel="noopener noreferrer">متجر PS ↗</a>'
          + '<a href="'+escHtml(g.note?'https://www.metacritic.com/search/'+encodeURIComponent(g.n):'https://www.metacritic.com')+'" target="_blank" rel="noopener noreferrer">Metacritic ↗</a></div>'
          + '</div></article>';
        }).join('')+'</div>'
      + '<div class="pickNote">الأغلفة من صفحات الألعاب في ويكيبيديا · الأسعار هي أسعار الإطلاق الرسمية بالدولار · الروابط تفتح متجر PlayStation وMetacritic.</div>';
    paintBooks();
  };
  const drawAnd=()=>{
    if(note) note.style.display='none';
    vReset();
    ax.innerHTML='<div class="bkHead" style="margin-top:10px"><h2>'+IC.game+'أفضل ألعاب Android</h2><span class="more">منها ألعاب Netflix Games · الأيقونة والسعر من Google Play</span></div>'
      + '<div class="gmGrid">'+ANDROID_GAMES.map(g=>{
          const k=vReg({t:g.n,d:g.dev+' · '+g.price,s:'Google Play',l:g.l,img:g.i,p:Date.now(),sec:'apps'},{game:g});
          return '<article class="gmCard appIcon" data-k="'+k+'">'
          + '<div class="gmPic"><img loading="lazy" alt="'+escHtml(g.n)+'" src="'+escHtml(g.i)+'" data-fb="'+fbImg(g.n,'🎮')+'"></div>'
          + '<div class="gmBody"><b>'+escHtml(g.n)+'</b><small>'+escHtml(g.dev)+'</small>'
          + '<span class="gmPrice">'+escHtml(g.price)+'</span>'
          + '<div class="gmBuy"><a href="'+escHtml(g.l)+'" target="_blank" rel="noopener noreferrer">Google Play ↗</a></div>'
          + '</div></article>';
        }).join('')+'</div>'
      + '<div class="pickNote">ألعاب Netflix تُلعب ضمن اشتراك Netflix على أندرويد · بقية الألعاب من Google Play بحسب ما يعرضه المتجر على جهازك.</div>';
    paintBooks();
  };
  const draw=t=>{
    document.querySelectorAll('#gmTabs button').forEach(b=>b.classList.toggle('on',b.dataset.t===t));
    if(t==='sw2') drawSw2(); else if(t==='ps5') drawPs5(); else if(t==='android') drawAnd(); else drawApps();
  };
  document.getElementById('gmTabs').addEventListener('click',e=>{ const b=e.target.closest('button'); if(b) draw(b.dataset.t); });
  draw('apps');
}
"""
    s = s[:start] + new_apps + s[end:]
    return s


def patch_badge(s: str) -> str:
    s = s.replace("b.textContent='v18 · 28 نوفمبر'", "b.textContent='v19 · 29 نوفمبر'")
    return s


if __name__ == "__main__":
    html = read()
    steps = sys.argv[1:] or ["1"]
    if "1" in steps:
        html = inline_data(html)
        html = patch_loaders(html)
        html = absolute_assets(html)
        html = dna_inline(html)
        html = add_css(html)
    if "5" in steps:
        html = patch_nav(html)
        html = patch_fixtures(html)
        html = patch_apps_games(html)
        html = patch_badge(html)
    if "4" in steps:
        html = patch_ai(html)
    if "3" in steps:
        html = patch_boxoffice(html)
    if "2" in steps:
        html = patch_youtube(html)
        html = patch_movies(html)
        html = patch_anime(html)
    write(html)
    print("ok", len(html))
