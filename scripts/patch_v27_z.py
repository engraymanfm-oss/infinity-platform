# -*- coding: utf-8 -*-
"""v27 · المرحلة ز — شاشة انترو #splash: رسم ∞ بـstroke-dash، هالة، كلمات متدرجة، خروج سلس."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "index.html"
src = PAGE.read_text(encoding="utf-8")

start = src.index("  function splash(){")
end = src.index("  /* موجة الإيجاز — نسبة ما انقضى من الثلاثين ثانية */")
NEW = r"""  /* ===== v27 · شاشة الانترو (#splash) =====
     رسم ∞ بـstroke-dash متدرج + هالة ضوئية + كشف الاسم والعبارة، ثم خروج
     بـfade + scale خلال ~2.4 ثانية. أي نقرة أو مفتاح يتخطاها فورًا، ولا تمنع
     التصفح (لا تقفل التمرير ولا تلتقط الأحداث بعد اختفائها). */
  function splash(){
    if(document.getElementById('splash')) return;
    const RM = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    const d = document.createElement('div');
    d.id = 'splash';
    d.setAttribute('role', 'presentation');
    d.setAttribute('aria-label', 'The ∞ Engineer — Infinity Platform');
    d.innerHTML =
      '<div class="spGlow" aria-hidden="true"></div>'
      + '<div class="spGlow g2" aria-hidden="true"></div>'
      + '<div class="spParts" aria-hidden="true">'
      +   '<i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i>'
      + '</div>'
      + '<div class="spIn">'
      +   '<svg class="spInf" viewBox="0 0 200 120" aria-hidden="true">'
      +     '<defs><linearGradient id="spGrad" x1="0" y1="0" x2="1" y2="1">'
      +       '<stop offset="0" stop-color="#7FB2E5"/><stop offset=".5" stop-color="#F0E1C4"/><stop offset="1" stop-color="#3875B0"/>'
      +     '</linearGradient></defs>'
      +     '<path class="spHalo" pathLength="1" d="M100 60 C100 18 160 18 160 60 C160 102 100 102 100 60 C100 18 40 18 40 60 C40 102 100 102 100 60 Z"/>'
      +     '<path class="spLine" pathLength="1" d="M100 60 C100 18 160 18 160 60 C160 102 100 102 100 60 C100 18 40 18 40 60 C40 102 100 102 100 60 Z"/>'
      +   '</svg>'
      +   '<div class="spName">The <b>∞</b> Engineer</div>'
      +   '<div class="spBrand">INFINITY PLATFORM</div>'
      +   '<div class="spTag">بوابتك الذكية للأخبار والتقنية والترفيه</div>'
      + '</div>'
      + '<button class="spSkip" type="button" aria-label="تخطي المقدمة">تخطي ↤</button>';
    document.body.appendChild(d);
    requestAnimationFrame(() => d.classList.add('on'));

    let closed = false;
    const kill = () => {
      if(closed) return;
      closed = true;
      d.classList.add('gone');
      setTimeout(() => { try{ d.remove(); }catch(e){} }, 620);
    };
    /* التخطي: نقرة في أي مكان أو Esc/Enter/Space */
    d.addEventListener('click', kill, { once: true });
    addEventListener('keydown', function onKey(e){
      if(e.key === 'Escape' || e.key === 'Enter' || e.key === ' '){ kill(); removeEventListener('keydown', onKey); }
    });
    addEventListener('load', () => setTimeout(kill, RM ? 700 : 2350), { once: true });
    if(document.readyState === 'complete') setTimeout(kill, RM ? 700 : 2350);
    else setTimeout(kill, RM ? 900 : 3200);   /* سقف أمان لو تأخر load */
  }

"""
src = src[:start] + NEW + src[end:]

CSS = r"""
/* ===== v27 · شاشة الانترو ===== */
#splash{position:fixed;inset:0;z-index:9998;display:grid;place-items:center;overflow:hidden;
  background:
    radial-gradient(120% 80% at 50% -10%,rgba(56,117,176,.42),transparent 62%),
    radial-gradient(90% 70% at 82% 108%,rgba(240,225,196,.12),transparent 66%),
    linear-gradient(165deg,#00224B 0%,#050506 52%,#083B71 100%);
  opacity:0;transition:opacity .5s ease, transform .55s cubic-bezier(.4,0,.2,1)}
#splash.on{opacity:1}
#splash.gone{opacity:0;transform:scale(1.045);pointer-events:none}
#splash .spGlow{position:absolute;width:min(70vw,560px);height:min(70vw,560px);border-radius:50%;
  background:radial-gradient(circle,rgba(56,117,176,.5),transparent 68%);filter:blur(48px);
  animation:spBreath 2.6s ease-in-out infinite alternate}
#splash .spGlow.g2{width:min(46vw,340px);height:min(46vw,340px);background:radial-gradient(circle,rgba(240,225,196,.28),transparent 70%);
  animation-duration:3.4s;animation-delay:.3s}
@keyframes spBreath{from{transform:scale(.86);opacity:.55}to{transform:scale(1.12);opacity:.95}}
#splash .spParts{position:absolute;inset:0;pointer-events:none}
#splash .spParts i{position:absolute;width:3px;height:3px;border-radius:50%;background:#F0E1C4;opacity:.5;
  animation:spFloat 3.6s ease-in-out infinite}
#splash .spParts i:nth-child(1){left:18%;top:28%;animation-delay:0s}
#splash .spParts i:nth-child(2){left:74%;top:22%;animation-delay:.4s;background:#7FB2E5}
#splash .spParts i:nth-child(3){left:62%;top:70%;animation-delay:.8s}
#splash .spParts i:nth-child(4){left:30%;top:76%;animation-delay:1.2s;background:#7FB2E5}
#splash .spParts i:nth-child(5){left:84%;top:52%;animation-delay:.6s}
#splash .spParts i:nth-child(6){left:12%;top:58%;animation-delay:1.5s}
#splash .spParts i:nth-child(7){left:48%;top:14%;animation-delay:.9s;background:#7FB2E5}
#splash .spParts i:nth-child(8){left:40%;top:88%;animation-delay:1.8s}
@keyframes spFloat{0%,100%{transform:translateY(0);opacity:.25}50%{transform:translateY(-14px);opacity:.85}}
#splash .spIn{position:relative;display:flex;flex-direction:column;align-items:center;gap:10px;text-align:center;padding:0 18px}
#splash .spInf{width:min(52vw,260px);height:auto;filter:drop-shadow(0 0 22px rgba(240,225,196,.28))}
#splash .spInf path{fill:none;stroke-linecap:round;stroke-linejoin:round}
#splash .spHalo{stroke:rgba(127,178,229,.35);stroke-width:14;stroke-dasharray:1;stroke-dashoffset:1;
  animation:spDraw 1.15s cubic-bezier(.65,0,.35,1) forwards}
#splash .spLine{stroke:url(#spGrad);stroke-width:5.5;stroke-dasharray:1;stroke-dashoffset:1;
  animation:spDraw 1.15s cubic-bezier(.65,0,.35,1) forwards, spPulse 2.2s ease-in-out 1.15s infinite}
@keyframes spDraw{to{stroke-dashoffset:0}}
@keyframes spPulse{0%,100%{opacity:.92}50%{opacity:1;filter:drop-shadow(0 0 10px rgba(240,225,196,.75))}}
#splash .spName{color:#fff;font-family:'Amiri',serif;font-size:clamp(1.5rem,5.4vw,2.2rem);letter-spacing:.5px;
  opacity:0;transform:translateY(14px);animation:spWord .7s cubic-bezier(.22,1,.36,1) .45s forwards}
#splash .spName b{color:var(--gold,#F0E1C4);font-weight:400;text-shadow:0 0 18px rgba(240,225,196,.55)}
#splash .spBrand{color:var(--gold,#F0E1C4);font-size:clamp(.62rem,2.4vw,.8rem);letter-spacing:.42em;
  opacity:0;transform:translateY(10px);animation:spWord .7s cubic-bezier(.22,1,.36,1) .85s forwards}
#splash .spTag{color:#DED6C2;font-size:clamp(.68rem,2.6vw,.86rem);line-height:1.9;max-width:30ch;
  opacity:0;transform:translateY(8px);animation:spWord .8s cubic-bezier(.22,1,.36,1) 1.2s forwards}
#splash .spTag::after{content:'';display:block;height:1px;margin:9px auto 0;width:0;
  background:linear-gradient(90deg,transparent,#F0E1C4,transparent);animation:spLine 1s ease .1s forwards}
@keyframes spWord{to{opacity:1;transform:none}}
@keyframes spLine{to{width:min(64vw,240px)}}
#splash .spSkip{position:absolute;bottom:max(18px,env(safe-area-inset-bottom));inset-inline-start:18px;
  background:rgba(5,5,6,.45);border:1px solid rgba(127,178,229,.45);color:#F0E1C4;border-radius:99px;
  padding:6px 14px;font-family:inherit;font-size:.68rem;cursor:pointer;opacity:0;animation:spWord .5s ease 1.6s forwards}
#splash .spSkip:hover{border-color:#F0E1C4}
@media (prefers-reduced-motion: reduce){
  #splash .spGlow,#splash .spParts i,#splash .spInf path,#splash .spName,#splash .spBrand,#splash .spTag,#splash .spSkip{animation-duration:.01s!important;animation-delay:0s!important}
  #splash .spName,#splash .spBrand,#splash .spTag,#splash .spSkip{opacity:1;transform:none}
}
"""
anchor = ".palIco img{width:100%;height:100%;object-fit:cover;display:block}"
if anchor not in src:
    raise SystemExit("✗ مرساة CSS غير موجودة")
src = src.replace(anchor, anchor + "\n" + CSS, 1)
PAGE.write_text(src, encoding="utf-8")
print("✓ v27-z: شاشة الانترو #splash")
