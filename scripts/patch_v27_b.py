# -*- coding: utf-8 -*-
"""v27 · المرحلة ب — بوابة «الأفلام والأنمي» المستقلة (مكان العطور في السايدبار)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "index.html"
src = PAGE.read_text(encoding="utf-8")
applied = []


def rep(old: str, new: str, label: str, count: int = 1):
    global src
    n = src.count(old)
    if n != count:
        raise SystemExit(f"✗ [{label}] توقّع {count}، وُجد {n}")
    src = src.replace(old, new)
    applied.append(label)


# ── CSS
CSS = """
/* ===== v27 · بوابة الأفلام والأنمي ===== */
.hubTabs{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:14px 0 6px}
.hubTab{display:flex;align-items:center;gap:12px;background:linear-gradient(160deg,rgba(8,59,113,.62),rgba(0,34,75,.85));
  border:1px solid var(--line);border-radius:16px;padding:12px 14px;cursor:pointer;font:inherit;text-align:right;color:var(--stone);transition:.18s}
.hubTab:hover{border-color:rgba(240,225,196,.45);transform:translateY(-2px)}
.hubTab.on{border-color:var(--gold);background:linear-gradient(160deg,rgba(56,117,176,.55),rgba(11,60,122,.9));box-shadow:0 8px 24px rgba(5,5,6,.45)}
.hubTab svg{width:26px;height:26px;flex:0 0 auto;color:var(--gold)}
.hubTab b{display:block;color:#fff;font-size:.92rem;line-height:1.5}
.hubTab small{display:block;color:var(--dim);font-size:.66rem;line-height:1.5}
.hubPanel{display:grid;gap:12px}
.hubStats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.hubStat{background:rgba(5,5,6,.35);border:1px solid var(--line);border-radius:12px;padding:9px 11px;text-align:center}
.hubStat b{display:block;color:var(--gold);font-size:1.02rem;line-height:1.4}
.hubStat small{display:block;color:var(--dim);font-size:.62rem}
.hubCta{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:2px}
.hubCta a{display:inline-flex;align-items:center;gap:7px;border-radius:99px;padding:9px 16px;font-size:.8rem;text-decoration:none;
  background:linear-gradient(135deg,var(--royal),var(--mid));border:1px solid var(--gold);color:#fff}
.hubCta a.ghost{background:rgba(5,5,6,.4);border-color:rgba(127,178,229,.4);color:var(--gold)}
.hubPrev{display:grid;grid-template-columns:repeat(auto-fill,minmax(132px,1fr));gap:10px}
.hubPrev .anCard .t,.hubPrev .mvCard .t{font-size:.78rem}
@media(max-width:560px){.hubTabs{grid-template-columns:1fr}.hubStats{grid-template-columns:repeat(3,1fr)}.hubPrev{grid-template-columns:repeat(2,1fr)}}
"""
rep(".gmTabs button.on{background:var(--gold);color:#050506;border-color:var(--gold);font-weight:700}\n",
    ".gmTabs button.on{background:var(--gold);color:#050506;border-color:var(--gold);font-weight:700}\n" + CSS,
    "CSS البوابة")

# ── الدالة
FUNC = r"""
/* ===== v27 · «الأفلام والأنمي» — قسم مستقل مكان العطور =====
   الدخول للقسم يعرض تبويبين كبيرين (الأفلام | الأنمي)، وكل تبويب يعرض إحصاءاته
   وتصنيفاته ومعاينة، ومنه زر «ادخل قسم …» اللي يفتح القسم كامل ببحثه وبطاقاته.
   #/movies و#/anime يظلان يعملان مباشرة، وكذلك #/news/movies و#/news/anime. */
function hubJson(id){
  const el=document.getElementById(id);
  if(el){ try{ return JSON.parse(el.textContent)||{genres:{}}; }catch(e){} }
  return {genres:{}};
}
function hubTotal(genres){
  return Object.keys(genres||{}).reduce((s,k)=>s+(((genres[k]||{}).items)||[]).length, 0);
}
function viewMoviesAnime(){
  killCharts();
  document.title='الأفلام والأنمي — Infinity';
  document.body.dataset.route='movies-anime';
  markNav('movies-anime');
  vReset();
  const mv=hubJson('mvTop30Data'), an=hubJson('anTop30Data');
  const mvG=mv.genres||{}, anG=an.genres||{};
  const mvKeys=Object.keys(mvG).filter(k=>((mvG[k]||{}).items||[]).length);
  const anKeys=Object.keys(anG).filter(k=>((anG[k]||{}).items||[]).length);
  const mvN=hubTotal(mvG), anN=hubTotal(anG);
  $('#view').innerHTML='<div class="crumb"><a href="#/">الرئيسية</a> / الأفلام والأنمي</div>'
    + '<h1 class="view">'+IC.film+'الأفلام والأنمي</h1>'
    + '<p class="sub">قسم واحد مستقل عن الأخبار: تختار <b>أفلام</b> أو <b>أنمي</b>، وبعدها تدخل القسم كامل ببحثه وتصنيفاته وبطاقاته. '
    + '<b>'+mvN.toLocaleString('en-US')+'</b> فيلمًا في '+mvKeys.length+' تصنيفًا · <b>'+anN.toLocaleString('en-US')+'</b> عملًا في '+anKeys.length+' نوعًا.</p>'
    + '<div class="hubTabs" id="hubTabs">'
    +   '<button type="button" class="hubTab on" data-h="movies">'+IC.film+'<span><b>الأفلام</b><small>'+mvN.toLocaleString('en-US')+' فيلمًا · '+mvKeys.length+' تصنيفًا · IMDb وRotten Tomatoes</small></span></button>'
    +   '<button type="button" class="hubTab" data-h="anime">'+IC.anime+'<span><b>الأنمي</b><small>'+anN.toLocaleString('en-US')+' عملًا · '+anKeys.length+' نوعًا · AniList</small></span></button>'
    + '</div><div id="hubBody"></div>';
  const body=document.getElementById('hubBody');
  let cur='movies';
  const draw=(which)=>{
    cur=which;
    document.querySelectorAll('#hubTabs .hubTab').forEach(b=>b.classList.toggle('on',b.dataset.h===which));
    vReset();
    if(which==='movies'){
      const first=mvKeys[0]||'', top=((mvG[first]||{}).items||[]).slice(0,4);
      body.innerHTML='<section class="bk hubPanel">'
        + '<div class="hubStats">'
        +   '<div class="hubStat"><b>'+mvN.toLocaleString('en-US')+'</b><small>فيلمًا في القسم</small></div>'
        +   '<div class="hubStat"><b>'+mvKeys.length+'</b><small>تصنيفًا</small></div>'
        +   '<div class="hubStat"><b>'+escHtml(mv.updated||'—')+'</b><small>آخر تحديث للكتالوج</small></div>'
        + '</div>'
        + '<div class="hubCta"><a href="#/movies">ادخل قسم الأفلام ←</a><a class="ghost" href="#/boxoffice">شباك التذاكر — في السينما الآن ↗</a></div>'
        + '<div class="bkHead"><h2>التصنيفات — اضغط أي تصنيف يفتحه مباشرة</h2><span class="more">'+mvKeys.length+' تصنيفًا</span></div>'
        + '<div class="anGenreChips" id="hubChips">'+mvKeys.map(k=>'<button type="button" data-g="'+escHtml(k)+'">'+escHtml(k)+' ('+(((mvG[k]||{}).items)||[]).length+')</button>').join('')+'</div>'
        + '<div class="bkHead"><h2>من الأفضل في «'+escHtml(first)+'»</h2><a class="more" href="#/movies">كل الأفلام ←</a></div>'
        + '<div class="news anGrid hubPrev" id="hubPrev">'+top.map((x,i)=>mvCard(x,i,first)).join('')+'</div>'
        + '</section>';
    }else{
      const first=anKeys[0]||'', top=((anG[first]||{}).items||[]).slice(0,4);
      body.innerHTML='<section class="bk hubPanel">'
        + '<div class="hubStats">'
        +   '<div class="hubStat"><b>'+anN.toLocaleString('en-US')+'</b><small>عملًا في القسم</small></div>'
        +   '<div class="hubStat"><b>'+anKeys.length+'</b><small>نوعًا</small></div>'
        +   '<div class="hubStat"><b>'+escHtml(an.updated||'—')+'</b><small>آخر تحديث للكتالوج</small></div>'
        + '</div>'
        + '<div class="hubCta"><a href="#/anime">ادخل قسم الأنمي ←</a><a class="ghost" href="#/boxoffice">شباك التذاكر — أنمي في السينما ↗</a></div>'
        + '<div class="bkHead"><h2>الأنواع — اضغط أي نوع يفتحه مباشرة</h2><span class="more">'+anKeys.length+' نوعًا</span></div>'
        + '<div class="anGenreChips" id="hubChips">'+anKeys.map(k=>'<button type="button" data-g="'+escHtml(k)+'">'+escHtml(k)+' ('+(((anG[k]||{}).items)||[]).length+')</button>').join('')+'</div>'
        + '<div class="bkHead"><h2>من الأفضل في «'+escHtml(first)+'»</h2><a class="more" href="#/anime">كل الأنمي ←</a></div>'
        + '<div class="news anGrid hubPrev" id="hubPrev">'+top.map((x,i)=>anCard(x,i,first)).join('')+'</div>'
        + '</section>';
    }
    const chips=document.getElementById('hubChips');
    if(chips) chips.addEventListener('click', e=>{
      const b=e.target.closest('button[data-g]'); if(!b) return;
      if(cur==='movies'){ window.__wantGenre=b.dataset.g; location.hash='#/movies'; }
      else { window.__wantAniGenre=b.dataset.g; location.hash='#/anime'; }
    });
    try{ bindTrailers(body); }catch(e){}
    try{ paintBooks(); }catch(e){}
    if(window.__v26 && window.__v26.leafScan) setTimeout(()=>{ try{ window.__v26.leafScan(); }catch(e){} }, 40);
  };
  document.getElementById('hubTabs').addEventListener('click', e=>{
    const b=e.target.closest('[data-h]'); if(!b) return;
    draw(b.dataset.h);
  });
  draw('movies');
  setStatus('ok','قسم مستقل · أفلام '+mvN+' · أنمي '+anN);
  window.scrollTo({top:0});
}
"""
rep("/* ===== بوابة الأخبار + لوحة التحليلات ===== */", FUNC + "\n/* ===== بوابة الأخبار + لوحة التحليلات ===== */",
    "دالة بوابة الأفلام والأنمي")

# ── اختيار التصنيف مسبقًا عند الدخول من البوابة
rep("""  let curKey=keys[0];
  const hitSet=(q)=>{""",
    """  let curKey=keys[0];
  /* v27: الوصول من بوابة «الأفلام والأنمي» بتصنيف محدد */
  if(window.__wantGenre){
    const want=String(window.__wantGenre); delete window.__wantGenre;
    if(keys.indexOf(want)>=0) setTimeout(()=>show(want), 0);
  }
  const hitSet=(q)=>{""",
    "اختيار تصنيف الأفلام مسبقًا")

rep("  show(0);\n",
    "  /* v27: الوصول من بوابة «الأفلام والأنمي» بنوع محدد */\n"
    "  let _wantAni = window.__wantAniGenre ? String(window.__wantAniGenre) : '';\n"
    "  delete window.__wantAniGenre;\n"
    "  const _wantedIdx = _wantAni ? ANIME_GENRES.findIndex(g => g[0] === _wantAni) : -1;\n"
    "  show(_wantedIdx >= 0 ? _wantedIdx : 0);\n",
    "اختيار نوع الأنمي مسبقًا")

# ── رابط الأنمي في الرد المحلي
rep("'</ul><a href=\"#/news/anime\">صفحة الأنمي ←</a>'", "'</ul><a href=\"#/anime\">صفحة الأنمي ←</a>'",
    "رابط صفحة الأنمي", count=2)
rep("'</ul><a href=\"#/news/movies\">صفحة الأفلام ←</a>'", "'</ul><a href=\"#/movies\">صفحة الأفلام ←</a>'",
    "رابط صفحة الأفلام", count=src.count("'</ul><a href=\"#/news/movies\">صفحة الأفلام ←</a>'"))

PAGE.write_text(src, encoding="utf-8")
print("✓ v27-b:", len(applied), "تعديلًا")
for a in applied:
    print("  ·", a)
