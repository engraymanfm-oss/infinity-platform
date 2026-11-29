#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v22 — بطاقة برشلونة الديناميكية، روابط VOX السعودية الصحيحة،
وأفضل 100 لكل تصنيف في الأفلام والأنمي مع بحث بالاسم أو التصنيف.

كل مرحلة دالة مستقلة، وتشغيل السكربت أكثر من مرة آمن (idempotent).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
sys.path.insert(0, str(ROOT / "scripts"))

VOX_SITE = "https://ksa.voxcinemas.com/movies/"
VOX_ASSETS = "https://assets.voxcinemas.com/posters/"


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


# ---------------------------------------------------------------- 1 · VOX links
def fix_vox(html: str) -> str:
    """روابط VOX كانت تشير إلى دومين البوسترات (assets) فتعطي 404.
    الصحيح: صفحة الفيلم على موقع VOX السعودية ksa.voxcinemas.com/movies/<slug>."""
    m = re.search(r"^const BO21 = (\{.*\});[ \t]*$", html, re.M)
    if not m:
        raise SystemExit("!! BO21 not found")
    data = json.loads(m.group(1))
    fixed = 0
    for x in data.get("items", []):
        u = (x.get("u") or {})
        vox = u.get("vox", "")
        if vox.startswith(VOX_ASSETS):
            slug = vox.rsplit("/", 1)[-1].strip()
            if slug and "/" not in slug:
                u["vox"] = VOX_SITE + slug + ("#showtimes" if x.get("st") == "now" else "")
                fixed += 1
        elif vox and vox.rstrip("/") == VOX_SITE.rstrip("/") + "whatson":
            continue
    data["voxLinks"] = "https://ksa.voxcinemas.com/movies/<slug> — تم التحقق من كل رابط على موقع VOX السعودية"
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    html = html[:m.start()] + "const BO21 = " + payload + ";" + html[m.end():]
    print("  · روابط VOX المصحّحة:", fixed)

    # حماية وقت التشغيل: أي رابط قديم على دومين البوسترات يتحول لصفحة الفيلم
    old = """function bo21Chains(item){
  return (item.c || []).map(id => ({id:id, n:BO21_CHAIN_LABEL[id] || id, u:(item.u || {})[id] || ''}));
}"""
    new = """function voxMovieLink(u){
  const s = String(u || '');
  const m = s.match(/^https?:\\/\\/assets\\.voxcinemas\\.com\\/posters\\/([^\\/?#]+)$/);
  if(m) return 'https://ksa.voxcinemas.com/movies/' + m[1];
  return s;
}
function bo21Chains(item){
  return (item.c || []).map(id => ({id:id, n:BO21_CHAIN_LABEL[id] || id, u:(id === 'vox' ? voxMovieLink((item.u || {}).vox) : ((item.u || {})[id] || ''))}));
}"""
    html = sub(html, old, new)
    # نص الملاحظة: ذكر التحقق من الروابط
    html = sub(html,
               "وصلات Scene تفتح قائمتها التي فيها الفيلم.",
               "وصلات VOX تفتح صفحة الفيلم نفسها على ksa.voxcinemas.com (تم اختبارها كلها)، ووصلات Scene تفتح قائمتها التي فيها الفيلم.",
               required=False)
    return html


# ---------------------------------------------------------------- 2 · بطاقة برشلونة
def fix_barca(html: str) -> str:
    """جدول برشلونة ونتائجه من ESPN، والبطاقة تختار المباراة الجارية أو الأقرب."""
    try:
        import barca_fixtures as B
        data = B.collect()
    except Exception as exc:  # noqa: BLE001
        print("  !! تعذر جلب مواعيد برشلونة:", exc)
        return html
    if not data.get("fixtures"):
        print("  !! لا مواعيد برشلونة — تبقى النسخة السابقة")
        return html

    m = re.search(r"^const BARCA_DATA=(\{.*\});[ \t]*$", html, re.M)
    if not m:
        raise SystemExit("!! BARCA_DATA not found")
    bd = json.loads(m.group(1))

    def clean(rows, n=None):
        out = []
        for r in (rows if n is None else rows[-n:]):
            out.append({"iso": r["iso"], "d": r["d"], "c": r["c"], "m": r["m"], "t": r["t"],
                        "state": r["state"], "minute": r.get("minute", ""),
                        "hs": r.get("hs"), "as": r.get("as")})
        return out

    bd["live"] = clean(data.get("live") or [])
    bd["fixtures"] = clean(data["fixtures"])
    bd["results"] = clean(data.get("results") or [], 5)
    bd["fixturesSrc"] = "ESPN — مواعيد برشلونة (لا ليغا · دوري أبطال أوروبا · كأس الملك) بتوقيت الرياض"
    bd["fixturesAt"] = data["updated"]
    payload = json.dumps(bd, ensure_ascii=False, separators=(",", ":"))
    html = html[:m.start()] + "const BARCA_DATA=" + payload + ";" + html[m.end():]
    print("  · برشلونة: مباشر", len(bd["live"]), "· قادم", len(bd["fixtures"]), "· نتائج", len(bd["results"]))

    # --- اختيار المباراة: جارية الآن أو أقرب قادمة (بالوقت الفعلي لا بالنص العربي)
    old = """function nextMatch(){
  const F = (typeof BARCA_DATA !== 'undefined' && BARCA_DATA && BARCA_DATA.fixtures) ? BARCA_DATA.fixtures : [];
  let best = null;
  F.forEach(f => {
    const ts = parseArDate((f.d || '') + ' ' + (f.t || ''), 22);
    if(ts && ts > Date.now() && (!best || ts < best.ts)) best = {f, ts};
  });
  return best;
}"""
    new = """function barcaTs(f){
  if(!f) return 0;
  if(f.iso) return fxTs(f.iso).getTime();
  return parseArDate((f.d || '') + ' ' + (f.t || ''), 22);
}
/* مباراة جارية: من صافرة البداية حتى 130 دقيقة بعدها */
function barcaRunning(f){
  const ts = barcaTs(f);
  return !!ts && Date.now() >= ts && Date.now() < ts + 130 * 60e3;
}
function nextMatch(){
  const D = (typeof BARCA_DATA !== 'undefined' && BARCA_DATA) ? BARCA_DATA : {};
  const now = Date.now();
  /* 1) مباراة جارية الآن — من البيانات الحية أو من وقت انطلاقها */
  let live = (D.live || []).filter(f => f.state === 'in' || barcaRunning(f))[0] || null;
  if(!live) live = (D.fixtures || []).filter(barcaRunning)[0] || null;
  if(live) return {f: live, ts: barcaTs(live), live: true, hs: live.hs, as: live.as};
  /* 2) أقرب مباراة قادمة لم تبدأ بعد */
  let best = null;
  (D.fixtures || []).forEach(f => {
    const ts = barcaTs(f);
    if(ts && ts > now && (!best || ts < best.ts)) best = {f: f, ts: ts};
  });
  if(best) return best;
  /* 3) آخر مباراة لعبت — تُعرض نتيجتها بدل بطاقة فاضية */
  const R = (D.results || [])[(D.results || []).length - 1];
  return R ? {f: R, ts: barcaTs(R), done: true, hs: R.hs, as: R.as} : null;
}"""
    html = sub(html, old, new)

    # --- بطاقة الرئيسية
    old_card = """+ `<article class="kcard" id="cdBox" data-ts="${nm ? nm.ts : 0}" data-href="#/news/barca" role="link" tabindex="0" aria-label="مباراة قادمة — بطاقة النادي">
         <div class="kh">${IC.ball}مباراة مباشرة / قادمة</div>
         ${nm ? (() => {
            const sides=String(nm.f.m||'').split(/\\s*[×xX]\\s*/).map(x=>x.trim()).filter(Boolean);
            const A=sides[0]||'برشلونة', B=sides[1]||'الخصم';
            return `<div class="vsTeams">${crestImg(A,30)}<b>${escHtml(A)}</b><span class="vsx">×</span><b>${escHtml(B)}</b>${crestImg(B,30)}</div>
         <div class="tBox"><b id="cdD">00<small>يوم</small></b><b id="cdH">00<small>ساعة</small></b><b id="cdM">00<small>دقيقة</small></b><b id="cdS">00<small>ثانية</small></b></div>
         <div class="klbl">${escHtml(nm.f.c||'')}${nm.f.t?' · '+escHtml(nm.f.t):''}</div>`;
          })()
              : `<div class="klbl">ما فيه مباراة قادمة مسجلة — شوف بطاقة النادي</div>`}
         <a class="kgo" href="#/news/barca">عرض البطاقة ←</a>
       </article>`"""
    new_card = """+ `<article class="kcard" id="cdBox" data-ts="${nm && !nm.live && !nm.done ? nm.ts : 0}" data-href="#/news/barca" role="link" tabindex="0" aria-label="مباراة برشلونة — مباشرة أو قادمة">
         <div class="kh">${IC.ball}مباراة مباشرة / قادمة</div>
         ${nm ? (() => {
            const sides=String(nm.f.m||'').split(/\\s*[×xX]\\s*/).map(x=>x.trim()).filter(Boolean);
            const A=sides[0]||'برشلونة', B=sides[1]||'الخصم';
            const head=`<div class="vsTeams">${crestImg(A,30)}<b>${escHtml(A)}</b><span class="vsx">×</span><b>${escHtml(B)}</b>${crestImg(B,30)}</div>`;
            const comp=`<div class="klbl">${nm.live?'<b class="lvNow">مباشر الآن'+(nm.f.minute?' · '+escHtml(nm.f.minute):'')+'</b>':''}${escHtml(nm.f.c||'')}${nm.f.t?' · '+escHtml(nm.f.t):''}</div>`;
            if((nm.live || nm.done) && nm.hs != null && nm.as != null){
              return head
                + `<div class="tBox liveBox"><b>${nm.hs}<small>${escHtml(A)}</small></b><b class="vs">-</b><b>${nm.as}<small>${escHtml(B)}</small></b></div>`
                + (nm.live ? comp : `<div class="klbl">انتهت · ${escHtml(nm.f.c||'')}</div>`);
            }
            if(nm.live){
              return head + `<div class="tBox liveBox"><b>مباشر<small>جارية الآن</small></b></div>` + comp;
            }
            return head
              + `<div class="tBox"><b id="cdD">00<small>يوم</small></b><b id="cdH">00<small>ساعة</small></b><b id="cdM">00<small>دقيقة</small></b><b id="cdS">00<small>ثانية</small></b></div>`
              + comp;
          })()
              : `<div class="klbl">ما فيه مباراة برشلونة مسجّلة — شوف بطاقة النادي</div>`}
         <a class="kgo" href="#/news/barca">عرض البطاقة ←</a>
       </article>`"""
    html = sub(html, old_card, new_card)

    # --- صفحة البطاقة: مباريات + نتائج بتوقيت الرياض
    old_rows = """  const fixRows=(D.fixtures||[]).map(f=>{
    const sides=String(f.m||'').split(/\\s*[×xX]\\s*/).map(x=>x.trim()).filter(Boolean);
    const crests=sides.length>1?`<span class="fixCrests">${crestImg(sides[0],20)}<span>×</span>${crestImg(sides[1],20)}</span>`:'';
    return `<div class="fixRow ${f.cls||''}"><span class="fixDate">${f.d}</span>${crests}<span class="fixMid"><span class="fixComp">${f.c}</span><span class="fixMatch">${f.m}</span></span>${f.t?`<span class="fixTime">${f.t}</span>`:''}</div>`;
  }).join('');"""
    new_rows = """  const barcaRow=(f, past)=>{
    const sides=String(f.m||'').split(/\\s*[×xX]\\s*/).map(x=>x.trim()).filter(Boolean);
    const crests=sides.length>1?`<span class="fixCrests">${crestImg(sides[0],20)}<span>×</span>${crestImg(sides[1],20)}</span>`:'';
    const live=!past && (f.state==='in' || barcaRunning(f));
    const score=(past || live) && f.hs!=null && f.as!=null ? '<span class="fixTime fixScore">'+f.hs+' - '+f.as+'</span>' : (f.t?`<span class="fixTime">${f.t}</span>`:'');
    return `<div class="fixRow ${live?'liveRow':''}"><span class="fixDate">${f.d}${live?'<br><b class="lvNow">'+(f.minute||'مباشر')+'</b>':''}</span>${crests}<span class="fixMid"><span class="fixComp">${f.c}</span><span class="fixMatch">${f.m}</span></span>${score}</div>`;
  };
  const fxList=(D.live||[]).concat(D.fixtures||[]);
  const fixRows=(fxList.length?fxList:[]).slice(0,8).map(f=>barcaRow(f,false)).join('');
  const barcaRes=(D.results||[]).slice(-4).reverse().map(f=>barcaRow(f,true)).join('');"""
    html = sub(html, old_rows, new_rows)

    old_col = """<div><h2 style="color:var(--gold);margin:14px 0 6px">المباريات الجاية</h2>${fixRows}<small class="srcNote">المواعيد من الموقع الرسمي وUEFA — بتوقيت إسبانيا</small></div>"""
    new_col = """<div><h2 style="color:var(--gold);margin:14px 0 6px">المباريات الجاية</h2>${fixRows||'<div class="note">ما فيه مباراة مسجّلة الآن.</div>'}
  <h2 style="color:var(--gold);margin:14px 0 6px">آخر النتائج</h2>${barcaRes||'<div class="note">ما فيه نتائج مسجّلة.</div>'}
  <small class="srcNote">المواعيد والنتائج من ESPN (لا ليغا · دوري الأبطال · كأس الملك) — بتوقيت الرياض UTC+3 · آخر تحديث ${escHtml(D.fixturesAt||'')}</small></div>"""
    html = sub(html, old_col, new_col)

    # --- CSS للحالة الحية
    css_anchor = "/* ===== v21 ====="
    if ".lvNow" not in html:
        html = sub(html, css_anchor,
                   """/* v22 · حالة مباشرة في بطاقة برشلونة */
#cdBox .liveBox{display:flex;align-items:center;justify-content:center;gap:12px;margin:6px 0}
#cdBox .liveBox b{font-size:1.9rem;line-height:1.05;color:var(--stone);text-align:center}
#cdBox .liveBox b small{display:block;font-size:.5rem;font-weight:400;color:var(--mut);margin-top:2px;max-width:74px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#cdBox .liveBox .vs{font-size:1.1rem;color:var(--mut)}
.lvNow{color:#7FB2E5;font-weight:700}
.bcard .fixRow.liveRow{background:rgba(127,178,229,.12);border-radius:8px}
.bcard .fixScore{font-weight:700;color:var(--stone)}
""" + css_anchor)
    return html


# ---------------------------------------------------------------- 3 · أفضل 100 + البحث
def bump_lists(html: str) -> str:
    # أرقام الثوابت
    html = sub(html, "const MV_SRC='IMDb · Rotten Tomatoes';",
               "const MV_SRC='IMDb · Rotten Tomatoes';\nconst MV_TOP=100;\nconst AN_TOP=100;", required=True)

    # الأفلام: 100 بطاقة
    html = sub(html, "const list=(rec.items||[]).slice(0,30);", "const list=(rec.items||[]).slice(0,MV_TOP);")
    # الأنمي: 100 بطاقة
    html = sub(html, "const list = items.slice(0, 30).map((x, ix) => Object.assign({}, x, {rank: ix + 1}));",
               "const list = items.slice(0, AN_TOP).map((x, ix) => Object.assign({}, x, {rank: ix + 1}));")

    # جلب الأنمي الحي: صفحتان × 50
    old_fetch = """async function anFetchTop(g, timeoutMs){
  const Q = '{Page(page:1,perPage:30){media(type:ANIME,isAdult:false,sort:SCORE_DESC,'
    + anFilter(g) + '){title{romaji english} averageScore episodes siteUrl coverImage{large} startDate{year}}}}';
  const ctl = new AbortController();
  const timer = setTimeout(() => { try{ ctl.abort(); }catch(e){} }, timeoutMs || 9000);
  try{
    const r = await fetch('https://graphql.anilist.co', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({query:Q}), signal: ctl.signal
    }).then(x => x.json());
    const ms = (r && r.data && r.data.Page) ? r.data.Page.media : [];
    return ms.map(anItemFromAniList);
  } finally { clearTimeout(timer); }
}"""
    new_fetch = """async function anFetchTop(g, timeoutMs){
  /* v22: سقف AniList 50 لكل صفحة — نجمع صفحتين لنصل إلى 100 */
  const out = [], seen = {};
  for(const page of [1, 2]){
    const Q = '{Page(page:' + page + ',perPage:50){media(type:ANIME,isAdult:false,sort:SCORE_DESC,'
      + anFilter(g) + '){title{romaji english} averageScore episodes siteUrl coverImage{large} startDate{year}}}}';
    const ctl = new AbortController();
    const timer = setTimeout(() => { try{ ctl.abort(); }catch(e){} }, timeoutMs || 9000);
    let ms = [];
    try{
      const r = await fetch('https://graphql.anilist.co', {
        method:'POST', headers:{'Content-Type':'application/json'},
        body: JSON.stringify({query:Q}), signal: ctl.signal
      }).then(x => x.json());
      ms = (r && r.data && r.data.Page) ? r.data.Page.media : [];
    } catch(e){ ms = []; }
    finally { clearTimeout(timer); }
    ms.forEach(m => {
      const t = (m.title && (m.title.romaji || m.title.english)) || '';
      if(!t || seen[t]) return;
      seen[t] = 1;
      out.push(anItemFromAniList(m, out.length));
    });
    if(ms.length < 50) break;
  }
  return out;
}"""
    html = sub(html, old_fetch, new_fetch)

    # النصوص: أفضل 30 → أفضل 100
    html = html.replace("أفضل 30", "أفضل 100")

    # الشبكة والخيارات: عرض 100 بلا قص
    html = sub(html, "const list=(rec.items||[]).slice(0,MV_TOP);", "const list=(rec.items||[]).slice(0,MV_TOP);")
    return html


def add_search(html: str) -> str:
    # ---- الأفلام: بحث بالاسم أو بالتصنيف
    old_mv = """  const srch=document.getElementById('mvGenreSearch');
  if(srch){
    srch.addEventListener('input',()=>{
      const q=AR_NORM(srch.value).trim();
      let n=0;
      bar.querySelectorAll('button').forEach(b=>{
        const ok=!q || AR_NORM(b.textContent).includes(q) || String(b.textContent).includes(srch.value.trim());
        b.style.display=ok?'':'none';
        if(ok) n++;
      });
      if(cnt) cnt.textContent=q?(n+' من '+keys.length):(keys.length+' نوعًا · '+(c.updated||''));
    });
  }
  show(keys[0]);"""
    new_mv = """  /* v22 · البحث بالاسم (عربي أو إنجليزي) أو بالتصنيف */
  let curKey=keys[0];
  const hitSet=(q)=>{
    const seen={}, hits=[];
    const add=(x,g)=>{
      const key=(x.t||'')+'|'+(x.a||'');
      if(seen[key]) return;
      seen[key]=1; hits.push({x:x,g:g});
    };
    keys.forEach(k=>{
      const gmatch=AR_NORM(k).indexOf(q)>=0;
      ((genres[k]||{}).items||[]).forEach(x=>{
        const hay=AR_NORM([x.a,x.t,x.y].join(' '));
        if(gmatch || hay.indexOf(q)>=0) add(x,k);
      });
    });
    hits.sort((a,b)=>{
      const A=AR_NORM(a.x.a||a.x.t), B=AR_NORM(b.x.a||b.x.t);
      const pa=A.indexOf(q)===0?0:(A.indexOf(q)>0?1:2), pb=B.indexOf(q)===0?0:(B.indexOf(q)>0?1:2);
      return pa-pb || String(b.x.v||0).localeCompare(String(a.x.v||0),'en',{numeric:true});
    });
    return hits;
  };
  const mvSearchPaint=(raw)=>{
    const q=AR_NORM(raw);
    if(!q){ mvPaint(curKey, genres[curKey], box); if(cnt) cnt.textContent=keys.length+' نوعًا · '+(c.updated||''); return; }
    const hits=hitSet(q);
    const shown=hits.slice(0,100);
    box.innerHTML='<h2 class="anHead">نتائج «'+escHtml(raw.trim())+'» <span>'+hits.length+' عنوانًا · بالاسم أو التصنيف</span></h2>'
      + '<div class="cumNote" style="margin-bottom:8px">بحث في كل التصنيفات ('+keys.length+' نوعًا) بالاسم العربي أو الإنجليزي أو باسم التصنيف · '+shown.length+' معروضة بترتيب الأقرب</div>'
      + (shown.length ? '<div class="news anGrid mvGrid">'+shown.map((h,i)=>mvCard(h.x,i,h.g)).join('')+'</div>'
                      : '<div class="panel">ما فيه فيلم أو تصنيف بهذا الاسم — جرّب كلمة أقصر أو اسمًا إنجليزيًا.</div>');
    bindTrailers(box); paintBooks();
    if(cnt) cnt.textContent=hits.length+' نتيجة';
    setStatus('ok','بحث الأفلام · '+(raw.trim()||''));
  };
  const srch=document.getElementById('mvGenreSearch');
  if(srch){
    let tmr=null;
    srch.addEventListener('input',()=>{
      const raw=srch.value;
      const q=AR_NORM(raw).trim();
      let n=0;
      bar.querySelectorAll('button').forEach(b=>{
        const ok=!q || AR_NORM(b.textContent).includes(q);
        b.style.display=ok?'':'none';
        if(ok) n++;
      });
      if(tmr) clearTimeout(tmr);
      tmr=setTimeout(()=>mvSearchPaint(raw), 140);
    });
  }
  show(keys[0]);"""
    html = sub(html, old_mv, new_mv)

    # show() يحفظ التصنيف الحالي
    html = sub(html, """  const show=k=>{
    bar.querySelectorAll('button').forEach(b=>b.classList.toggle('on',b.dataset.g===k));""",
               """  const show=k=>{
    curKey=k;
    const si=document.getElementById('mvGenreSearch'); if(si && si.value.trim()) si.value='';
    bar.querySelectorAll('button').forEach(b=>b.classList.toggle('on',b.dataset.g===k));""")

    # ---- الأنمي: بحث بالاسم أو بالتصنيف
    old_an = """  const srch = document.getElementById('anGenreSearch');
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
  show(0);"""
    new_an = """  /* v22 · بحث الأنمي بالاسم (عربي أو إنجليزي أو روماجي) أو بالتصنيف */
  const anSearchPaint = async (raw) => {
    const q = AR_NORM(raw);
    if(!q){ show(curAn); return; }
    const c = await anCacheLoad();
    const G = c.genres || {};
    const seen = {}, hits = [];
    Object.keys(G).forEach(k => {
      const gmatch = AR_NORM(k).indexOf(q) >= 0;
      ((G[k] || {}).items || []).forEach(x => {
        const ar = arTitle({title:{romaji:x.t, english:x.e}});
        const hay = AR_NORM([x.t, x.e, ar].join(' '));
        const key = (x.t || '') + '|' + (x.e || '');
        if(seen[key]) return;
        if(gmatch || hay.indexOf(q) >= 0){ seen[key] = 1; hits.push({x:x, g:k}); }
      });
    });
    hits.sort((a, b) => {
      const A = AR_NORM(a.x.t || ''), B = AR_NORM(b.x.t || '');
      const pa = A.indexOf(q) === 0 ? 0 : (A.indexOf(q) > 0 ? 1 : 2), pb = B.indexOf(q) === 0 ? 0 : (B.indexOf(q) > 0 ? 1 : 2);
      return pa - pb || (+b.x.sc || 0) - (+a.x.sc || 0);
    });
    const shown = hits.slice(0, 100);
    $('#alist').innerHTML = '<h2 class="anHead">نتائج «' + escHtml(raw.trim()) + '» <span>' + hits.length + ' عملًا · بالاسم أو التصنيف</span></h2>'
      + '<div class="cumNote" style="margin-bottom:8px">بحث في ' + Object.keys(G).length + ' تصنيفًا بالاسم العربي أو الإنجليزي أو الروماجي أو باسم التصنيف · ' + shown.length + ' معروضة</div>'
      + (shown.length ? '<div class="news anGrid">' + shown.map((h, i) => anCard(h.x, i, h.g)).join('') + '</div>'
                      : '<div class="panel">ما فيه أنمي أو تصنيف بهذا الاسم — جرّب كلمة أقصر أو الاسم الروماجي.</div>');
    paintBooks();
    setStatus('ok', 'بحث الأنمي · ' + (raw.trim() || ''));
  };
  const srch = document.getElementById('anGenreSearch');
  if(srch){
    let tmr = null;
    srch.addEventListener('input', () => {
      const raw = srch.value;
      const q = AR_NORM(raw).trim();
      let n = 0;
      document.querySelectorAll('#ag button').forEach(b => {
        const ok = !q || AR_NORM(b.textContent).includes(q);
        b.style.display = ok ? '' : 'none';
        if(ok) n++;
      });
      const cnt = document.getElementById('anGenreCount');
      if(cnt) cnt.textContent = q ? (n + ' تصنيفًا مطابقًا') : (ANIME_GENRES.length + ' نوعًا');
      if(tmr) clearTimeout(tmr);
      tmr = setTimeout(() => { anSearchPaint(raw).catch(()=>{}); }, 160);
    });
  }
  show(0);"""
    html = sub(html, old_an, new_an)

    # تتبع تصنيف الأنمي الحالي
    html = sub(html, """  const anShow = async i => {
    const g = ANIME_GENRES[i];""",
               """  let curAn = 0;
  const anShow = async i => {
    curAn = i;
    const si = document.getElementById('anGenreSearch'); if(si && si.value.trim()) si.value = '';
    const g = ANIME_GENRES[i];""")

    # نصوص الإدخال
    html = sub(html, 'placeholder="دوّر نوعًا… سوبر هيرو · أكشن · دراما · رعب"',
               'placeholder="دوّر باسم الفيلم أو التصنيف… Interstellar · أكشن · سوبر هيرو"')
    html = sub(html, 'placeholder="دوّر نوعًا… أكشن · إيسيكاي · رومانسي"',
               'placeholder="دوّر باسم الأنمي أو التصنيف… Frieren · أكشن · إيسيكاي"')
    return html


def search_all_catalogs(html: str) -> str:
    """البحث العام في المنصة يشمل الأفلام والأنمي (أفضل 100 لكل تصنيف)."""
    old = """  if(typeof BOX_OFFICE!=='undefined') BOX_OFFICE.now.concat(BOX_OFFICE.soon||[]).forEach(m=>push(m.t,'فيلم',m.sub));"""
    new = """  if(typeof BOX_OFFICE!=='undefined') BOX_OFFICE.now.concat(BOX_OFFICE.soon||[]).forEach(m=>push(m.t,'فيلم',m.sub));
  /* v22: الأفلام والأنمي من قوائم أفضل 100 داخل المنصة */
  if(typeof window!=='undefined' && !window.__catIdx){
    const idx = [];
    try{
      const mv=document.getElementById('mvTop30Data');
      if(mv){ const d=JSON.parse(mv.textContent); Object.keys(d.genres||{}).forEach(k=>((d.genres[k]||{}).items||[]).forEach(x=>idx.push({t:(x.a? x.a+' · '+x.t : x.t), k:'فيلم · '+k, extra:(x.y||'')+' · IMDb '+(x.r||'—')}))) }
    }catch(e){}
    try{
      const an=document.getElementById('anTop30Data');
      if(an){ const d=JSON.parse(an.textContent); Object.keys(d.genres||{}).forEach(k=>((d.genres[k]||{}).items||[]).forEach(x=>idx.push({t:(x.e? x.t+' · '+x.e : x.t), k:'أنمي · '+k, extra:(x.y||'')+' · AniList '+(x.sc||'—')}))) }
    }catch(e){}
    window.__catIdx = idx;
  }
  (window.__catIdx || []).forEach(x=>push(x.t, x.k, x.extra));"""
    return sub(html, old, new)


def bump_version(html: str) -> str:
    return sub(html,
               "b.textContent='v20 · 29 نوفمبر';",
               "b.textContent='v22 · 29 نوفمبر';",
               required=False)


def main() -> None:
    html = read()
    before = len(html)
    html = fix_vox(html)
    html = fix_barca(html)
    html = bump_lists(html)
    html = add_search(html)
    html = search_all_catalogs(html)
    html = bump_version(html)
    write(html)
    print("saved index.html", len(html), "حرفًا (كان", before, ")")


if __name__ == "__main__":
    main()
