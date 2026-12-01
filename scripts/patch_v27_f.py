# -*- coding: utf-8 -*-
"""v27 · المرحلة و — «الزبدة في 3 نقاط»: النقطتان 2 و3 قيمة مضافة في الأفلام والأنمي."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "index.html"
src = PAGE.read_text(encoding="utf-8")
applied = []


def rep(old: str, new: str, label: str, count: int = 1):
    global src
    n = src.count(old)
    if n != count:
        raise SystemExit("✗ [%s] توقّع %d، وُجد %d\n%s" % (label, count, n, old[:200]))
    src = src.replace(old, new)
    applied.append(label)


def cut(start: str, end: str, replacement: str, label: str):
    global src
    i = src.find(start)
    if i < 0:
        raise SystemExit("✗ [%s] بداية غير موجودة" % label)
    j = src.find(end, i + len(start))
    if j < 0:
        raise SystemExit("✗ [%s] نهاية غير موجودة" % label)
    src = src[:i] + replacement + src[j:]
    applied.append(label)


MOVIE = r"""  /* فيلم: القصة ← المخرج والشركة ← المدة والبلد. لا نكرر التقييم والسنة والتصنيف
     لأنها مكتوبة أصلًا أسفل البطاقة. المصدر: Wikidata بمعرّف IMDb. */
  if(it.mv){
    const mv = it.mv, S = SYNMAP();
    const ttm = /(tt\d{6,})/.exec(String(mv.id || mv.u || ''));
    const syn = mv.syn || (ttm ? S.mv[ttm[1]] : '');
    const meta = (ttm && typeof MV_META !== 'undefined' && MV_META[ttm[1]]) ? MV_META[ttm[1]] : null;
    out.length = 0; keys.length = 0;
    const clauses = String(syn || '').split(/(?<=[.!؟])\s+|[،؛]\s+/).map(s => s.trim()).filter(s => s.length > 24);
    add(syn || '', 230);
    if(meta){
      const dir = meta[0] || '', prod = meta[1] || '', dur = meta[2], ctry = meta[3] || '';
      const pro = [dir ? 'إخراج ' + dir : '', prod ? 'إنتاج ' + prod : ''].filter(Boolean).join(' · ');
      if(pro) add(pro, 200);
      const spec = [dur ? 'مدة ' + dur + ' دقيقة' : '', ctry || ''].filter(Boolean).join(' · ');
      if(spec) add(spec, 150);
    }
    clauses.forEach(c => { if(out.length < 3) add(c, 200); });
    if(out.length < 3) ensure(feats.filter(s => !isMeta(s)));
    if(out.length < 3) add('التريلر وصفحة IMDb وRotten Tomatoes داخل الورقة.', 120);
    return out.slice(0, 3);
  }

  /* أنمي: الحكاية ← الاستوديو والمصدر ← الطابع (وسوم AniList). لا نكرر الحلقات
     ولا السنة ولا التقييم — كلها ظاهرة في بطاقة الأنمي أسفل الورقة. */
  if(it.an){
    const an = it.an, S = SYNMAP();
    const aid = /anime\/(\d+)/.exec(String(an.u || an.id || ''));
    const syn = an.syn || (aid ? S.an[aid[1]] : '');
    const meta = (aid && typeof AN_META !== 'undefined' && AN_META[aid[1]]) ? AN_META[aid[1]] : null;
    out.length = 0; keys.length = 0;
    const clauses = String(syn || '').split(/(?<=[.!؟])\s+|[،؛]\s+/).map(s => s.trim()).filter(s => s.length > 24);
    add(syn || '', 230);
    if(meta){
      const studio = meta[0] || '', source = meta[1] || '', tags = meta[2] || '';
      const pro = [studio ? 'إنتاج استوديو ' + studio : '', source ? 'مأخوذ عن ' + source : ''].filter(Boolean).join(' · ');
      if(pro) add(pro, 200);
      if(tags) add('طابعه: ' + tags, 150);
      else if(meta[3]) add('شعبية AniList: ' + Number(meta[3]).toLocaleString('en-US') + ' متابع' + (meta[4] ? ' · ' + Number(meta[4]).toLocaleString('en-US') + ' في المفضلة' : ''), 150);
    }
    clauses.forEach(c => { if(out.length < 3) add(c, 200); });
    if(out.length < 3) ensure(feats.filter(s => !s.match(/AniList|\/100|حلقة|الترتيب/)));
    if(out.length < 3) add('الغلاف والرابط من AniList، ومنصات المشاهدة تفتح على بحث العمل نفسه.', 130);
    return out.slice(0, 3);
  }
"""

cut("  /* فيلم: قصة الفيلم ← التقييم ← البطاقة */", "  /* تطبيق: فكرته ← التصنيف والسعر ← ميزاته */",
    MOVIE + "\n", "نقطتا الأفلام والأنمي قيمة مضافة")

PAGE.write_text(src, encoding="utf-8")
print("✓ v27-f:", len(applied), "تعديلًا")
for a in applied:
    print("  ·", a)
