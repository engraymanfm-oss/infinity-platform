# -*- coding: utf-8 -*-
"""v27 · المرحلة هـ — حركات UI Moments: Pull to Refresh · Snap Grid (FLIP) ·
Strength Meter · Copy Button · Ripple Pad.  (المصدر: github.com/guanmo-ai/ui-moments)"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "index.html"
src = PAGE.read_text(encoding="utf-8")
applied = []


def rep(old: str, new: str, label: str, count: int = 1):
    global src
    n = src.count(old)
    if n != count:
        raise SystemExit("✗ [%s] توقّع %d، وُجد %d\n%s" % (label, count, n, old[:180]))
    src = src.replace(old, new)
    applied.append(label)


CSS = """
/* ===== v27 · حركات UI Moments ===== */
/* مؤشر السحب للتحديث */
#v27pull{position:fixed;top:56px;left:50%;translate:-50% 0;width:44px;height:44px;border-radius:50%;z-index:96;
  display:grid;place-items:center;pointer-events:none;background:rgba(5,5,6,.82);border:1px solid rgba(240,225,196,.45);
  box-shadow:0 8px 22px rgba(5,5,6,.5);opacity:0;transition:opacity .15s;transform:translateY(-64px)}
#v27pull.on{opacity:1}
#v27pull svg{width:20px;height:20px;transform:rotate(calc(var(--p,0) * 280deg))}
#v27pull svg circle{fill:none;stroke:#F0E1C4;stroke-width:2.6;stroke-linecap:round;stroke-dasharray:44;
  stroke-dashoffset:calc(44 - var(--p,0) * 33)}
#v27pull[data-loading] svg{animation:v27spin .75s linear infinite}
@keyframes v27spin{to{transform:rotate(1turn)}}
#v27pull b{position:absolute;top:48px;white-space:nowrap;font-size:.62rem;color:#F0E1C4;font-weight:700}
/* مؤشر قوة الفريق */
.strWrap{margin:6px 0 2px}
.strHead{display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:.62rem;color:var(--dim)}
.strHead b{color:var(--gold);font-size:.68rem}
.strMeter{display:grid;grid-template-columns:repeat(4,1fr);gap:4px;margin-top:4px}
.strMeter i{height:5px;border-radius:3px;background:rgba(127,178,229,.2);overflow:hidden;display:block}
.strMeter i::after{content:'';display:block;height:100%;width:100%;background:linear-gradient(90deg,#3875B0,#F0E1C4);
  transform:scaleX(0);transform-origin:right;transition:transform .5s cubic-bezier(.22,1,.36,1) calc(var(--n)*90ms)}
.strMeter i[data-on]::after{transform:scaleX(1)}
/* زر النسخ */
.copyBtn{position:relative;display:inline-flex;align-items:center;gap:6px}
.copyBtn .cpI{position:relative;width:14px;height:14px;display:grid;place-items:center}
.copyBtn .cpI svg{width:14px;height:14px;fill:none;stroke:currentColor;stroke-width:1.6;grid-area:1/1;transition:transform .3s cubic-bezier(.34,1.56,.64,1),opacity .18s}
.copyBtn .cpI .ck{stroke-width:2.2;stroke-dasharray:18;stroke-dashoffset:18;transition:stroke-dashoffset .32s ease .08s}
.copyBtn[data-done]{color:#BFE3B4;border-color:rgba(150,210,140,.55)}
.copyBtn[data-done] .cpI .cl{transform:scale(.4);opacity:0}
.copyBtn[data-done] .cpI .ck{stroke-dashoffset:0}
.copyBtn .cpTx{display:inline-grid}
.copyBtn .cpTx span{grid-area:1/1;transition:opacity .2s,transform .25s}
.copyBtn .cpTx span+span{opacity:0;transform:translateY(6px)}
.copyBtn[data-done] .cpTx span{opacity:0;transform:translateY(-6px)}
.copyBtn[data-done] .cpTx span+span{opacity:1;transform:none}
/* تموّج اللمس */
.v27ripple{position:fixed;width:12px;height:12px;margin:-6px;border-radius:50%;border:1.6px solid rgba(240,225,196,.75);
  pointer-events:none;z-index:2}
@media (prefers-reduced-motion: reduce){#v27pull svg{animation:none!important}.v27ripple{display:none}}
"""
rep(".palIco img{width:100%;height:100%;object-fit:cover;display:block}",
    ".palIco img{width:100%;height:100%;object-fit:cover;display:block}\n" + CSS,
    "CSS حركات UI Moments")

# ── زر النسخ داخل ورقة التفاصيل
rep("""    +   '<button class="sbtn" id="sheetAsk">اسأل ∞ عن هذا</button>'
    + '</div>';""",
"""    +   '<button class="sbtn" id="sheetAsk">اسأل ∞ عن هذا</button>'
    +   '<button class="sbtn copyBtn" type="button" data-copy="' + escHtml((it.t || it.n || '') + '\\n' + pts.map((p, i) => (i + 1) + '. ' + p).join('\\n') + (u ? '\\n' + u : '')) + '">'
    +     '<span class="cpI"><svg class="cl" viewBox="0 0 20 20"><rect x="6.5" y="6.5" width="10" height="10" rx="2.5"/><path d="M13.5 6.5V5a1.5 1.5 0 0 0-1.5-1.5H5A1.5 1.5 0 0 0 3.5 5v7A1.5 1.5 0 0 0 5 13.5h1.5"/></svg><svg class="ck" viewBox="0 0 20 20"><path d="M4.5 10.5l3.5 3.5 7.5-8"/></svg></span>'
    +     '<span class="cpTx"><span>نسخ الملخص</span><span aria-hidden="true">تم النسخ</span></span>'
    +   '</button>'
    + '</div>';""",
    "زر نسخ الملخص في الورقة")

# ── مؤشر القوة في بطاقة برسا بالرئيسية
rep("""function cornHTML""", """function cornHTML""", "noop", count=1) if False else None

rep("""         <a class="kgo" href="#/news/barca">عرض البطاقة ←</a>""",
    """         ${nm ? barcaStrengthHTML() : ''}
         <a class="kgo" href="#/news/barca">عرض البطاقة ←</a>""",
    "مؤشر القوة في بطاقة البارسا")

rep("""function v9Home(){""",
"""/* v27 · مؤشر قوة البارسا — من نقاط الترتيب في بيانات النادي، بلا اختراع رقم */
function barcaStrengthHTML(){
  try{
    const D = (typeof BARCA_DATA !== 'undefined' && BARCA_DATA) ? BARCA_DATA : {};
    const s = String(D.season || '');
    const m = /(\\d+)\\s*نقطة\\s*من\\s*(\\d+)\\s*جولة/.exec(s);
    if(!m) return '';
    const pts = +m[1], gms = +m[2];
    if(!gms) return '';
    const pct = Math.max(4, Math.min(100, Math.round(pts / (gms * 3) * 100)));
    const seg = Math.max(1, Math.min(4, Math.ceil(pct / 25)));
    return '<div class="strWrap"><div class="strHead"><b>قوة البارسا</b><span>' + pct + '% · ' + pts + ' نقطة من ' + gms + ' جولة</span></div>'
      + '<div class="strMeter" data-seg="' + seg + '" aria-label="قوة الفريق ' + pct + ' بالمئة">'
      + [0, 1, 2, 3].map(i => '<i style="--n:' + i + '"></i>').join('') + '</div></div>';
  }catch(e){ return ''; }
}
function v9Home(){""",
    "دالة مؤشر القوة")

MOMENTS = r"""
/* ============================================================
   v27 · UI Moments — حركات مستوحاة من github.com/guanmo-ai/ui-moments
   Pull to Refresh · Snap Grid (FLIP) · Strength Meter · Copy · Ripple
   كلها بلا مكتبات، وبقيم حركة واحدة، وتُحترم معها prefers-reduced-motion.
   ============================================================ */
(function(){
  const motionOK = () => !(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const rubber = (v, limit) => v * 0.42 / (1 + Math.abs(v * 0.42) / (limit || 90));

  /* ---------- 1 · Pull to Refresh في قسم الأخبار ---------- */
  const newsRoute = () => {
    const h = location.hash || '#/';
    return h === '#/news' || h.indexOf('#/news/') === 0;
  };
  let ind = null, startY = 0, pulling = false, pull = 0, busy = false;
  function pullEl(){
    if(ind) return ind;
    ind = document.createElement('div');
    ind.id = 'v27pull';
    ind.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="7"/></svg><b></b>';
    document.body.appendChild(ind);
    return ind;
  }
  function setPull(y){
    const el = pullEl();
    pull = y;
    el.classList.toggle('on', y > 2 || busy);
    el.style.transform = 'translateY(' + Math.round(-64 + Math.min(70, y * 0.9)) + 'px)';
    el.style.setProperty('--p', clamp(y / 70, 0, 1).toFixed(3));
    const b = el.querySelector('b');
    if(b && !busy) b.textContent = y > 64 ? 'أفلت للتحديث' : (y > 8 ? 'اسحب للتحديث' : '');
  }
  function endPull(){
    if(!pulling) return;
    pulling = false;
    if(pull > 64) doRefresh();
    else { setPull(0); setTimeout(() => { if(ind && !busy) ind.classList.remove('on'); }, 180); }
  }
  function doRefresh(){
    const el = pullEl();
    busy = true;
    el.dataset.loading = ''; el.style.transform = 'translateY(6px)';
    const b = el.querySelector('b'); if(b) b.textContent = 'يحدّث…';
    try{ if(typeof route === 'function') route(true); }catch(e){}
    setTimeout(() => {
      busy = false; delete el.dataset.loading;
      if(b) b.textContent = 'تم التحديث';
      el.style.transform = 'translateY(-64px)';
      setTimeout(() => { el.classList.remove('on'); if(b) b.textContent = ''; }, 520);
    }, 950);
  }
  addEventListener('touchstart', e => {
    if(busy || !newsRoute() || e.touches.length !== 1) return;
    const top = (document.scrollingElement || document.documentElement).scrollTop || window.scrollY || 0;
    if(top > 4) return;
    startY = e.touches[0].clientY; pulling = true; setPull(0);
  }, {passive: true});
  addEventListener('touchmove', e => {
    if(!pulling || busy) return;
    const dy = e.touches[0].clientY - startY;
    if(dy <= 0){ setPull(0); return; }
    if(e.cancelable) e.preventDefault();
    setPull(rubber(dy, 120));
  }, {passive: false});
  addEventListener('touchend', endPull, {passive: true});
  addEventListener('touchcancel', endPull, {passive: true});

  /* ---------- 2 · Snap Grid: إعادة ترتيب ناعمة عند الفلترة (FLIP) ---------- */
  const GRID_SEL = '.anGrid,.gmGrid,.news,.grid,.h4grid,.catGrid,.sw2Grid,.bo2grid,.hubPrev';
  const cache = new WeakMap();
  function snap(box){
    if(!box || !box.children) return;
    const m = new Map();
    for(const c of box.children){ if(c.nodeType === 1) m.set(c, c.getBoundingClientRect()); }
    cache.set(box, m);
  }
  function flip(box){
    if(!motionOK() || !box) return;
    const prev = cache.get(box);
    const kids = [...box.children].filter(c => c.nodeType === 1);
    if(!prev || !prev.size){ snap(box); return; }
    if(kids.length > 220){ snap(box); return; }             /* حماية الأداء: الشبكات الضخمة بلا حركة */
    kids.forEach(c => {
      const p = prev.get(c);
      if(!p){
        try{ c.animate([{opacity:0, transform:'scale(.965)'},{opacity:1, transform:'none'}], {duration:280, easing:'cubic-bezier(.2,.9,.3,1)'}); }catch(e){}
        return;
      }
      const r = c.getBoundingClientRect();
      const dx = p.left - r.left, dy = p.top - r.top;
      if(Math.abs(dx) < 1 && Math.abs(dy) < 1) return;
      try{ c.animate([{transform:'translate(' + dx + 'px,' + dy + 'px)'},{transform:'none'}], {duration:430, easing:'cubic-bezier(.22,1,.36,1)'}); }catch(e){}
    });
    snap(box);
  }
  let pend = false;
  const mo = new MutationObserver(recs => {
    if(pend) return;
    const boxes = new Set();
    for(const r of recs){
      const t = r.target && r.target.closest ? r.target.closest(GRID_SEL) : null;
      if(t) boxes.add(t);
      r.addedNodes && r.addedNodes.forEach(n => { if(n.nodeType === 1 && n.parentElement && n.parentElement.closest) { const p = n.parentElement.closest(GRID_SEL); if(p) boxes.add(p); } });
    }
    if(!boxes.size) return;
    pend = true;
    requestAnimationFrame(() => { pend = false; boxes.forEach(flip); });
  });
  function watchGrids(){
    const v = document.getElementById('view'); if(!v) return;
    try{ mo.disconnect(); }catch(e){}
    mo.observe(v, {childList: true, subtree: true});
    v.querySelectorAll(GRID_SEL).forEach(snap);
  }

  /* ---------- 3 · Strength Meter يتحرك مع نقاط الترتيب ---------- */
  function meters(){
    document.querySelectorAll('.strMeter[data-seg]').forEach(m => {
      if(m.dataset.done) return;
      m.dataset.done = '1';
      const seg = +m.dataset.seg || 0;
      [...m.children].forEach((i, ix) => {
        if(ix < seg) setTimeout(() => i.setAttribute('data-on',''), motionOK() ? 90 * ix + 60 : 0);
      });
    });
  }

  /* ---------- 4 · Copy Button + Copied morph ---------- */
  async function copyText(t){
    try{ await navigator.clipboard.writeText(t); return true; }catch(e){}
    try{
      const ta = document.createElement('textarea');
      ta.value = t; ta.setAttribute('readonly',''); ta.style.cssText = 'position:fixed;top:-1000px;opacity:0';
      document.body.appendChild(ta); ta.select();
      const ok = document.execCommand('copy'); ta.remove(); return ok;
    }catch(e){ return false; }
  }
  document.addEventListener('click', e => {
    const b = e.target.closest('.copyBtn[data-copy]');
    if(!b) return;
    e.preventDefault(); e.stopPropagation();
    copyText(b.dataset.copy || '').then(ok => {
      if(!ok) return;
      b.dataset.done = '';
      clearTimeout(b._v27t);
      b._v27t = setTimeout(() => { delete b.dataset.done; }, 1650);
    });
  }, true);

  /* ---------- 5 · Ripple Pad على خلفية الرئيسية ---------- */
  document.addEventListener('pointerdown', e => {
    if(!motionOK()) return;
    const t = e.target;
    if(!t || !t.closest) return;
    if(location.hash && location.hash !== '#/' && location.hash !== '') return;
    if(!t.closest('.bento')) return;
    if(t.closest('.copyBtn,[data-save],button,a,input')) return;
    for(let ring = 0; ring < 2; ring++){
      const w = document.createElement('b');
      w.className = 'v27ripple';
      const size = 90 + ring * 70;
      w.style.cssText = 'left:' + e.clientX + 'px;top:' + e.clientY + 'px;width:' + size + 'px;height:' + size + 'px;margin:' + (-size/2) + 'px 0 0 ' + (-size/2) + 'px;opacity:.55';
      document.body.appendChild(w);
      const a = w.animate([{transform:'scale(.15)', opacity:.55},{transform:'scale(1)', opacity:0}],
                          {duration:720 + ring * 220, easing:'cubic-bezier(.2,.6,.35,1)', fill:'backwards'});
      a.onfinish = () => w.remove();
    }
  }, {passive: true});

  /* ---------- الربط مع التنقّل ---------- */
  addEventListener('hashchange', () => { setTimeout(() => { watchGrids(); meters(); }, 120); setTimeout(meters, 700); });
  addEventListener('load', () => { watchGrids(); meters(); });
  setTimeout(() => { watchGrids(); meters(); }, 300);
  setTimeout(meters, 1500);

  window.__v27 = {pull: setPull, refresh: doRefresh, flip: flip, meters: meters};
})();

"""
rep("addEventListener('hashchange', ()=>route());", MOMENTS + "addEventListener('hashchange', ()=>route());",
    "سكربت حركات UI Moments")

PAGE.write_text(src, encoding="utf-8")
print("✓ v27-e:", len(applied), "تعديلًا")
for a in applied:
    print("  ·", a)
