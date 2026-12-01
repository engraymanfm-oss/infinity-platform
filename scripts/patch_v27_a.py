# -*- coding: utf-8 -*-
"""v27 · المرحلة أ — الهيكلة: حذف العطور والمختار الذكي والبار السفلي،
وقسم «الأفلام والأنمي» المستقل مكان العطور في القائمة الجانبية.

كل استبدال مؤكَّد بالعدد: إن اختلف النص الأصلي يتوقف السكربت ولا يكتب شيئًا.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "index.html"

src = PAGE.read_text(encoding="utf-8")
orig_len = len(src)
applied = []


def rep(old: str, new: str, count: int = 1, label: str = ""):
    global src
    n = src.count(old)
    if n != count:
        raise SystemExit(f"✗ [{label}] توقّع {count} مطابقة، وُجد {n}\n{old[:220]}")
    src = src.replace(old, new)
    applied.append(label or old[:50])


def cut(start: str, end: str, replacement: str = "", label: str = ""):
    """يحذف من بداية start حتى نهاية end (end يبقى) ويضع replacement قبله."""
    global src
    i = src.find(start)
    if i < 0:
        raise SystemExit(f"✗ [{label}] لم أجد البداية: {start[:120]}")
    j = src.find(end, i + len(start))
    if j < 0:
        raise SystemExit(f"✗ [{label}] لم أجد النهاية: {end[:120]}")
    src = src[:i] + replacement + src[j:]
    applied.append(label)


# ───────────────────────── 1 · القائمة الجانبية
rep("  ['news/movies',IC.film,'الأفلام'],\n", "", label="nav: حذف الأفلام من الأخبار")
rep("  ['news/anime',IC.anime,'الأنمي'],\n", "", label="nav: حذف الأنمي من الأخبار")
rep("  ['perfumes',IC.bottle,'العطور'],\n",
    "  ['movies-anime',IC.film,'الأفلام والأنمي'],\n",
    label="nav: الأفلام والأنمي مكان العطور")

# ───────────────────────── 2 · البار السفلي بالكامل
rep('<nav class="mnav" id="mnav"></nav>\n', "", label="حذف عنصر البار السفلي")
cut("  const mb=document.getElementById('mnav');\n  if(mb){",
    "  if(!document.getElementById('tbMenu').dataset.wired){",
    "", label="حذف بناء البار السفلي")
rep("  .mnav{height:calc(56px + env(safe-area-inset-bottom))}\n"
    "  body{padding-bottom:calc(72px + env(safe-area-inset-bottom))}\n",
    "", label="حذف فراغ البار السفلي في الجوال")
rep("  body{padding-bottom:64px}\n  #orbBtn{bottom:70px !important}\n",
    "  #orbBtn{bottom:24px !important}\n", label="ضبط موضع زر المساعد بعد حذف البار")
rep("  /* على الجوال: العطور في شريط التنقل، والمساعد يبقى على زر ∞ العائم */\n",
    "  /* على الجوال: زر ∞ العائم هو مدخل المساعد — لا بار سفلي */\n",
    label="تعليق الجوال")

# ───────────────────────── 3 · درج الجوال
rep("      + '<button type=\"button\" data-go=\"#/news/movies\">'+IC.film+'<span>الأفلام</span></button>'\n"
    "      + '<button type=\"button\" data-go=\"#/boxoffice\">'+IC.film+'<span>شباك التذاكر</span></button>'\n"
    "      + '<button type=\"button\" data-go=\"#/news/anime\">'+IC.anime+'<span>الأنمي</span></button>'\n",
    "      + '<button type=\"button\" data-go=\"#/movies-anime\">'+IC.film+'<span>الأفلام والأنمي</span></button>'\n"
    "      + '<button type=\"button\" data-go=\"#/boxoffice\">'+IC.film+'<span>شباك التذاكر</span></button>'\n",
    label="درج الجوال: الأفلام والأنمي")
rep("      + '<button type=\"button\" data-go=\"#/perfumes\">'+IC.bottle+'<span>العطور وInfinity DNA</span></button>'\n",
    "", label="درج الجوال: حذف العطور")
rep("<span>إعدادات مساعد ∞ (Gemini)</span>", "<span>إعدادات مساعد ∞ (API)</span>",
    label="اسم زر إعدادات المساعد")

# ───────────────────────── 4 · التوجيه
rep("  if(p[0]==='perfumes') return viewPerfumes();\n",
    "  if(p[0]==='movies-anime') return viewMoviesAnime();\n",
    label="route: الأفلام والأنمي مكان العطور")
rep("  if(p[0]==='movies') return renderNews('movies');\n",
    "  if(p[0]==='movies') return renderNews('movies');\n  if(p[0]==='anime') return renderNews('anime');\n",
    label="route: #/anime متوافق")

# ───────────────────────── 5 · حذف كتلة العطور كاملة (بيانات + واجهة + دوال)
cut("/* ==================================================================\n   العطور v16",
    "/* ---------- محفوظاتي ---------- */",
    "/* ---------- محفوظاتي ---------- */",
    label="حذف كتلة العطور (بيانات وواجهة ودوال)")

# ───────────────────────── 6 · فهرس المساعد والرد المحلي
rep("  push('العطور','Infinity DNA · top 3 · مجموعته · Fragrantica Top 10','تنقّل',()=>location.hash='#/perfumes');\n", "",
    label="حذف العطور من فهرس المساعد")
rep("  if(typeof PERF!=='undefined') PERF.forEach(p=>push(p.en+' · '+p.brandAr,'عطر · '+p.brandAr+' · '+p.family,'العطور',()=>location.hash='#/perfumes',{why:(p.top.concat(p.heart,p.base).join(' · ')),src:'Fragrantica',url:p.url}));\n",
    "", label="حذف عطور الفهرس التفصيلية")
rep("push('شباك التذاكر','البوكس أوفيس: في السينما الآن وقريبًا','الأخبار',()=>location.hash='#/news/movies');",
    "push('شباك التذاكر','البوكس أوفيس: في السينما الآن وقريبًا','الأخبار',()=>location.hash='#/boxoffice');\n"
    "  push('الأفلام والأنمي','قسم مستقل: أفلام أو أنمي ثم القسم كامل','تنقّل',()=>location.hash='#/movies-anime');",
    label="فهرس المساعد: بوابة الأفلام والأنمي")
rep("  (typeof NSECTIONS!=='undefined'?NSECTIONS:[]).filter(s=>s.id!=='apps').forEach(s=>\n    push(s.label,s.desc,'الأقسام',()=>location.hash='#/news/'+s.id));",
    "  (typeof NSECTIONS!=='undefined'?NSECTIONS:[]).filter(s=>s.id!=='apps' && !s.own).forEach(s=>\n    push(s.label,s.desc,'الأقسام',()=>location.hash='#/news/'+s.id));",
    label="فهرس المساعد: بلا أفلام وأنمي في الأخبار")

# الرد المحلي: كتلة «من مجموعة العطور»
i = src.find("    return '<b>من مجموعة العطور</b>")
if i < 0:
    raise SystemExit("✗ لم أجد كتلة العطور في الرد المحلي")
# نحوّل الشرط المتعلق بها إلى تعطيل بدل الحذف الكامل
j = src.rfind("\n  if(", 0, i)
if j < 0:
    raise SystemExit("✗ لم أجد شرط كتلة العطور")
k = src.find("\n  if(", i)
if k < 0:
    k = src.find("\n  return", i)
src = src[:j] + src[k:]
applied.append("حذف كتلة العطور من الرد المحلي")

rep(',"perfumes":[["Parfumo"', ',__DROP__', label="وسم مصادر العطور")
m = re.search(re.escape('__DROP__') + r'.*?\]\](?=\})', src, re.S)
if not m:
    raise SystemExit("✗ لم أستطع قص مصادر العطور")
src = src[:m.start()] + src[m.end():]
applied.append("قص مصادر العطور من SOURCES18")

# ───────────────────────── 7 · المختار الذكي من الرئيسية
rep('    <section class="bk" id="v9smart"></section>\n', "", label="حذف قسم المختار الذكي من الرئيسية")
cut("  /* المختار الذكي */\n  const smart = document.getElementById('v9smart');",
    "\n  favBoard(); favPaint(); paintBooks(); favCountUpd();",
    "\n  favBoard(); favPaint(); paintBooks(); favCountUpd();",
    label="حذف رسم المختار الذكي")

# ───────────────────────── 8 · الأفلام والأنمي بعيدًا عن الأخبار
rep("{id:'movies',  label:'الأفلام',           ic:IC.film,  desc:'أفضل 100 لكل تصنيف — سوبر هيرو وأكشن ودراما وغيرها — مع شباك التذاكر'},",
    "{id:'movies',  own:1, label:'الأفلام',           ic:IC.film,  desc:'أفضل 100 لكل تصنيف — سوبر هيرو وأكشن ودراما وغيرها — مع شباك التذاكر'},",
    label="وسم الأفلام كقسم مستقل")
rep("{id:'anime',   label:'الأنمي',            ic:IC.anime, desc:'77 نوعًا · أفضل 100 لكل نوع · أغلفة وروابط من AniList'},",
    "{id:'anime',   own:1, label:'الأنمي',            ic:IC.anime, desc:'77 نوعًا · أفضل 100 لكل نوع · أغلفة وروابط من AniList'},",
    label="وسم الأنمي كقسم مستقل")
rep("NSECTIONS.filter(function(s){return s.id!=='apps';})",
    "NSECTIONS.filter(function(s){return s.id!=='apps' && !s.own;})",
    label="بوابة الأخبار: بلا أفلام وأنمي")
rep("NSECTIONS.filter(s => s.id !== 'apps').map(s => '<a class=\"chip\"",
    "NSECTIONS.filter(s => s.id !== 'apps' && !s.own).map(s => '<a class=\"chip\"",
    label="شرائح مصغّرة: بلا أفلام وأنمي")
rep("const secs = (typeof NSECTIONS !== 'undefined' ? NSECTIONS : []).filter(s => s.id !== 'apps');",
    "const secs = (typeof NSECTIONS !== 'undefined' ? NSECTIONS : []).filter(s => s.id !== 'apps' && !s.own);",
    label="شريط الأقسام: بلا أفلام وأنمي")
rep("const secName=id=>{ const s=NSECTIONS.find(x=>x.id===id); return s?s.label:id; };",
    "const secName=id=>{ const s=NSECTIONS.find(x=>x.id===id); return s?s.label:id; };",
    label="noop secName")

# ───────────────────────── 9 · الشارة
rep("b.textContent='v26 · 1 ديسمبر 2026 · 4 م';", "b.textContent='v27 · 1 ديسمبر 2026';",
    label="شارة الإصدار")

PAGE.write_text(src, encoding="utf-8")
print(f"✓ v27-a: {len(applied)} تعديلًا · {orig_len/1e6:.2f}MB → {len(src)/1e6:.2f}MB")
for a in applied:
    print("  ·", a)
