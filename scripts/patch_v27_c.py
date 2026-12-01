# -*- coding: utf-8 -*-
"""v27 · المرحلة ج — شعارات حقيقية + نتائج سابقة + لوحة يلا كورة في قسم الكورة."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "index.html"
src = PAGE.read_text(encoding="utf-8")
applied = []


def rep(old: str, new: str, label: str, count: int = 1):
    global src
    n = src.count(old)
    if n != count:
        raise SystemExit("✗ [%s] توقّع %d، وُجد %d" % (label, count, n))
    src = src.replace(old, new)
    applied.append(label)


# ── 1 · الشعارات: من بيانات ESPN المدمجة، ثم خريطة الأندية العربية، ثم يلا كورة
rep("""function crestFor(name){
  const n=String(name||'').trim();
  if(typeof CLUBS!=='undefined'){
    if(CLUBS[n]) return CLUBS[n];
    const k=Object.keys(CLUBS).find(x=>n.includes(x)||x.includes(n));
    if(k) return CLUBS[k];
  }
  return '';
}""",
"""function crestFor(name){
  const raw=String(name||'').trim();
  if(!raw) return '';
  /* v27: شعارات حقيقية من ESPN أولًا (كل الأندية في جدول المباريات) */
  try{
    if(typeof FIXTURES18!=='undefined' && FIXTURES18 && FIXTURES18.logos){
      const L=FIXTURES18.logos;
      if(L[raw]) return L[raw];
      const norm=s=>String(s||'').toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'')
        .replace(/[^a-z0-9\\u0600-\\u06ff ]/g,' ').replace(/\\s+/g,' ').trim();
      const key=norm(raw);
      const hit=Object.keys(L).find(x=>norm(x)===key) || Object.keys(L).find(x=>norm(x).indexOf(key)>=0||key.indexOf(norm(x))>=0);
      if(hit) return L[hit];
    }
  }catch(e){}
  /* ثم شعارات يلا كورة بالاسم العربي */
  try{
    if(typeof YALLA!=='undefined' && YALLA && YALLA.leagues){
      for(const lg of YALLA.leagues){
        for(const m of (lg.matches||[])){
          if(m.h===raw && m.hi) return m.hi;
          if(m.a===raw && m.ai) return m.ai;
        }
      }
    }
  }catch(e){}
  if(typeof CLUBS!=='undefined'){
    if(CLUBS[raw]) return CLUBS[raw];
    const k=Object.keys(CLUBS).find(x=>raw.includes(x)||x.includes(raw));
    if(k) return CLUBS[k];
  }
  return '';
}""", "شعارات حقيقية لكل نادٍ")

# ── 2 · CSS للوحات المباريات
CSS = """
/* ===== v27 · لوحات المباريات: نتائج سابقة + يلا كورة ===== */
.fxBoard{background:linear-gradient(170deg,rgba(8,59,113,.5),rgba(0,34,75,.82));border:1px solid var(--line);border-radius:16px;padding:11px 12px;margin:0 0 12px}
.fxBoard h3{margin:2px 0 8px;color:var(--gold);font-size:.92rem;display:flex;align-items:center;gap:7px}
.fxBoard h3 small{color:var(--dim);font-size:.62rem;font-weight:400}
.fxRes .d b{color:var(--sky)}
.fxRes .x{font-weight:700;color:var(--gold)}
.resRow{border-bottom:1px dashed rgba(127,178,229,.14)}
.ylTabs{display:flex;gap:6px;flex-wrap:wrap;margin:2px 0 8px}
.ylTabs button{border:1px solid var(--line2);background:rgba(0,34,75,.5);color:var(--dim);border-radius:99px;padding:5px 11px;font:inherit;font-size:.68rem;cursor:pointer}
.ylTabs button.on{background:var(--gold);color:#050506;border-color:var(--gold);font-weight:700}
.ylRow{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:6px;padding:7px 2px;border-bottom:1px dashed rgba(127,178,229,.14);text-decoration:none;color:var(--stone)}
.ylRow:last-child{border-bottom:0}
.ylRow .h{display:flex;align-items:center;gap:6px;justify-content:flex-start;font-size:.74rem;min-width:0}
.ylRow .h.a{justify-content:flex-end;text-align:left}
.ylRow .h img{width:20px;height:20px;object-fit:contain;flex:0 0 auto}
.ylRow .h span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ylRow .mid{display:flex;flex-direction:column;align-items:center;gap:1px;min-width:64px}
.ylRow .mid b{font-size:.82rem;color:#fff;letter-spacing:.5px}
.ylRow .mid small{font-size:.58rem;color:var(--dim)}
.ylSt{font-size:.56rem;border-radius:99px;padding:1px 7px;border:1px solid var(--line2);color:var(--sky)}
.ylSt.live{color:#ffd9d9;border-color:rgba(232,120,120,.6);background:rgba(150,40,40,.35)}
.ylSt.finished{color:var(--dim)}
.ylSt.soon{color:var(--gold)}
.ylLive{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:6px 0 2px;font-size:.7rem;color:var(--stone)}
.ylLive b{color:#ffb3b3}
@media(max-width:560px){.ylRow .h{font-size:.68rem}.ylRow .h img{width:17px;height:17px}}
"""
rep(".gmTabs button.on{background:var(--gold);color:#050506;border-color:var(--gold);font-weight:700}\n",
    ".gmTabs button.on{background:var(--gold);color:#050506;border-color:var(--gold);font-weight:700}\n" + CSS,
    "CSS لوحات المباريات")

# ── 3 · دوال اللوحات
FUNCS = r"""
/* ===== v27 · لوحات المباريات: القادمة · النتائج السابقة · يلا كورة =====
   الرئيسية تعرض القادمة والمباشرة، وقسم الكورة يزيد عليها النتائج السابقة
   ومركز مباريات يلا كورة بالعربي من نفس بيانات التحديث. */
function fxDayLabel(iso){
  const a=new Date(iso); if(isNaN(a)) return '';
  const b=new Date(); b.setHours(0,0,0,0); a.setHours(0,0,0,0);
  const n=Math.round((a-b)/864e5);
  return n===0?'اليوم':(n===1?'غدًا':(n===2?'بعد غد':(n===-1?'أمس':'')));
}
function fxRowV27(f, mode){
  const ts=new Date(f[0]);
  const dd=new Intl.DateTimeFormat('ar-u-nu-latn',{day:'numeric',month:'short',timeZone:'Asia/Riyadh'}).format(ts);
  const hh=new Intl.DateTimeFormat('ar-u-nu-latn',{hour:'2-digit',minute:'2-digit',hour12:false,timeZone:'Asia/Riyadh'}).format(ts);
  const rel=fxDayLabel(f[0]);
  const live=typeof f[3]==='number' && typeof f[4]==='number' && !mode;
  const score=(typeof f[3]==='number' && typeof f[4]==='number') ? (f[3]+' - '+f[4]) : (mode?'—':'×');
  return '<div class="fxRowU'+(mode?' resRow':'')+'"><span class="d">'+(rel?'<b>'+rel+'</b><br>':'')+dd+'<br>'+hh+(live?'<br><b class="lv">'+escHtml(f[5]||'مباشر')+'</b>':'')+'</span>'
    + '<span class="tm">'+crestImg(f[1],22)+'<span>'+escHtml(fxName(f[1]))+'</span></span>'
    + '<span class="x'+(live?' live':'')+'">'+score+'</span>'
    + '<span class="tm right"><span>'+escHtml(fxName(f[2]))+'</span>'+crestImg(f[2],22)+'</span></div>';
}
function yallaHTML(){
  const Y=(typeof YALLA!=='undefined')?YALLA:null;
  if(!Y || !Y.leagues || !Y.leagues.length) return '';
  const order={live:0,soon:1,finished:2};
  const LGs=Y.leagues.slice().sort((a,b)=>{
    const la=(a.matches||[]).some(m=>m.st==='live')?0:1, lb=(b.matches||[]).some(m=>m.st==='live')?0:1;
    return la-lb;
  });
  const row=m=>{
    const st=m.st==='live'?'مباشر':(m.st==='finished'?'انتهت':'لم تبدأ');
    return '<a class="ylRow" href="'+escHtml(m.u||Y.src)+'" target="_blank" rel="noopener noreferrer">'
      + '<span class="h"><img loading="lazy" alt="" src="'+escHtml(m.hi||'')+'" onerror="this.remove()"><span>'+escHtml(m.h)+'</span></span>'
      + '<span class="mid"><span class="ylSt '+m.st+'">'+st+'</span><b>'+(m.s||m.t)+'</b>'+(m.s?'<small>'+escHtml(m.t)+'</small>':'')+'</span>'
      + '<span class="h a"><span>'+escHtml(m.a)+'</span><img loading="lazy" alt="" src="'+escHtml(m.ai||'')+'" onerror="this.remove()"></span></a>';
  };
  const tabs=LGs.map((l,i)=>'<button type="button" data-yl="'+i+'" class="'+(i===0?'on':'')+'">'+escHtml(l.n)+' ('+l.matches.length+')</button>').join('');
  const box=LGs.map((l,i)=>'<div class="ylPane" data-p="'+i+'"'+(i?' style="display:none"':'')+'>'+l.matches.map(row).join('')+'</div>').join('');
  return '<section class="fxBoard" id="ylBoard"><h3>'+IC.ball+'يلا كورة — مباريات اليوم <small>'+escHtml(Y.updated||'')+' · المصدر الرسمي</small></h3>'
    + '<div class="ylTabs" id="ylTabs">'+tabs+'</div>'+box+'</section>';
}
function yallaLiveStrip(){
  const Y=(typeof YALLA!=='undefined')?YALLA:null;
  if(!Y) return '';
  const live=[];
  (Y.leagues||[]).forEach(l=>(l.matches||[]).forEach(m=>{ if(m.st==='live') live.push(m); }));
  if(!live.length) return '';
  return '<div class="ylLive"><b>● مباشر الآن من يلا كورة:</b>' + live.slice(0,4).map(m=>escHtml(m.h+' '+ (m.s||'') +' '+m.a)).join(' · ') + '</div>';
}
function fxBoardsHTML(){
  const F=(typeof FIXTURES18!=='undefined')?FIXTURES18:null;
  if(!F) return '';
  const up=(F.leagues||[]).filter(l=>(l.fx||[]).length);
  const res=(F.results||[]).filter(l=>(l.fx||[]).length);
  let html='';
  if(up.length){
    html+='<section class="fxBoard"><h3>'+IC.ball+'القادمة والمباشرة <small>'+escHtml(F.src)+' · '+escHtml(F.updated)+'</small></h3>'
      + up.map(l=>'<div class="fxLg"><b>'+escHtml(l.n)+'</b><small>'+escHtml(l.round||'')+' · '+l.fx.length+' مباراة</small></div>'
          + l.fx.slice(0,8).map(f=>fxRowV27(f,false)).join('')).join('') + '</section>';
  }
  if(res.length){
    html+='<section class="fxBoard fxRes"><h3>'+IC.target+'نتائج المباريات السابقة <small>آخر 7 أيام · ESPN</small></h3>'
      + res.map(l=>'<div class="fxLg"><b>'+escHtml(l.n)+'</b><small>'+escHtml(l.round||'')+' · '+l.fx.length+' نتيجة</small></div>'
          + l.fx.slice(0,8).map(f=>fxRowV27(f,true)).join('')).join('') + '</section>';
  }
  html+='<div id="ylHost">'+yallaHTML()+'</div>';
  return html;
}
function fxBoardsMount(){
  const box=document.getElementById('fxV27'); if(!box) return;
  box.innerHTML=fxBoardsHTML();
  const tabs=document.getElementById('ylTabs');
  if(tabs) tabs.addEventListener('click',e=>{
    const b=e.target.closest('button[data-yl]'); if(!b) return;
    tabs.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));
    box.querySelectorAll('.ylPane').forEach(p=>{ p.style.display = (p.dataset.p===b.dataset.yl)?'':'none'; });
  });
}
"""
rep("/* ===== بوابة الأخبار + لوحة التحليلات ===== */", FUNCS + "\n/* ===== بوابة الأخبار + لوحة التحليلات ===== */",
    "دوال لوحات المباريات")

# ── 4 · قسم الكورة: اللوحات فوق التبويبات
rep("""  $('#body').innerHTML=`<div class="leagues">${buttons}</div><div id="lg"></div>`;""",
    """  $('#body').innerHTML=`<div id="fxV27"></div><div class="leagues">${buttons}</div><div id="lg"></div>`;
  try{ fxBoardsMount(); }catch(e){ console.warn('fxBoards', e); }""",
    "لوحات المباريات في قسم الكورة")

# ── 5 · الرئيسية: شريط المباريات المباشرة من يلا كورة
rep("""          + '<div class="fxNote">المصدر: ' + escHtml(F.src) + ' · ' + escHtml(F.updated) + ' · بتوقيت الرياض · ما له مباراة قادمة لا يُعرض.</div>';""",
    """          + yallaLiveStrip()
          + '<div class="fxNote">المصدر: ' + escHtml(F.src) + ' · ' + escHtml(F.updated) + ' · بتوقيت الرياض · ما له مباراة قادمة لا يُعرض.</div>';""",
    "شريط المباشر من يلا كورة في الرئيسية")

# ── 6 · تصنيف الكورة يعرض النتائج أيضًا (وصف القسم)
rep("desc:'6 دوريات — ترتيب ونتائج من TheSportsDB'",
    "desc:'القادمة والمباشرة + نتائج المباريات السابقة من ESPN ويلا كورة'",
    "وصف قسم كرة القدم")

PAGE.write_text(src, encoding="utf-8")
print("✓ v27-c:", len(applied), "تعديلًا")
for a in applied:
    print("  ·", a)
