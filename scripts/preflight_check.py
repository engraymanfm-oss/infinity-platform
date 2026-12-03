#!/usr/bin/env python3
"""فحص ما قبل النشر لمنصة Infinity — يفشل بـ exit 1 عند أي خطأ حقيقي.

الفحوص:
 1) كل سكربت مضمّن في index.html يُحوَّل إلى ملف ويُفحص بـ node --check.
 2) معرفات مكرّرة *داخل نفس العرض* (block) — التكرار عبر عروض مختلفة آمن لأن #view يُستبدل.
 3) أي رابط http:// في الوسائط/الأكواد (يُحجب في صفحة https) — كتل بيانات الأخبار مستثناة.
 4) أي ملف محلي مذكور في src/href وغير موجود.
 5) ميزانية حجم index.html.
 6) انحراف مرايا البيانات .js عن مصادرها .json.

لا يحتاج أي تبعية خارجية غير node (متاح على runners جيت هب؛ وإن غاب يُتخطّى الفحص 1 بتحذير).
"""
import re, os, sys, json, subprocess, tempfile, collections, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "index.html")
MAX_MB = 12.0
WARN_MB = 11.0
errors, warns = [], []

def fail(m): errors.append(m)
def warn(m): warns.append(m)

raw = open(INDEX, encoding="utf-8").read()
# ننزع التعليقات (HTML/CSS/JS) كي لا تُحسب ذكرٌ للمعرفات داخل تعليق كأنها عنصر حقيقي
html = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
html = re.sub(r"/\*.*?\*/", "", html, flags=re.S)

# ---------- 1) صياغة السكربتات المضمّنة ----------
blocks = re.findall(r"<script(?![^>]*\bsrc=)(?![^>]*type=\"application/(?:ld\+)?json)[^>]*>(.*?)</script>", html, re.S)
if shutil.which("node"):
    tmpdir = tempfile.mkdtemp()
    for i, body in enumerate(blocks):
        if not body.strip():
            continue
        p = os.path.join(tmpdir, f"chunk{i}.js")
        open(p, "w", encoding="utf-8").write(body)
        r = subprocess.run(["node", "--check", p], capture_output=True, text=True)
        if r.returncode != 0:
            first = next((l for l in r.stderr.splitlines() if "Error" in l or ".js:" in l), "")
            fail(f"سكربت مضمّن #{i}: خطأ صياغة — {first.strip()[:160]}")
else:
    warn("node غير متاح محليًا — تخطّي فحص صياغة السكربتات المضمّنة (يُجرى على CI)")

# ---------- 2) معرفات مكرّرة داخل نفس الكتلة ----------
starts = [m.start() for m in re.finditer(r"innerHTML\s*=|$\('#view'\)\.innerHTML", html)]
# تجميع المعرفات حسب أقرب نقطة بداية عرض (innerHTML) قبلها
buckets = collections.defaultdict(list)
for m in re.finditer(r'id="([^"]+)"', html):
    pos = m.start()
    owner = None
    for s in starts:
        if s <= pos:
            owner = s
        else:
            break
    buckets[owner].append(m.group(1))
for owner, ids in buckets.items():
    dup = [k for k, v in collections.Counter(ids).items() if v > 1]
    if dup:
        line = html.count("\n", 0, owner) + 1 if owner else 0
        fail(f"معرفات مكرّرة داخل نفس العرض (سطر ~{line}): {', '.join(dup[:6])}")

# ---------- 3) روابط http:// في الوسائط والأكواد ----------
# كتل بيانات الأخبار (CURATED / SNAPSHOT / أي ثابت بيانات مدمج) تُستثنى:
# روابط خلاصات RSS قد تصل http:// ولا تُطلب من الصفحة نفسها.
DATA_LINE = re.compile(r"^\s*(?:const|let|var)\s+[A-Za-z_$][\w$]*\s*=\s*[\{\[]")
def code_only(text):
    kept = []
    for line in text.split("\n"):
        if len(line) > 400 and DATA_LINE.match(line):
            continue
        kept.append(line)
    out = "\n".join(kept)
    # كتل JSON المضمّنة (بيانات كتالوج/أخبار) ليست كودًا
    return re.sub(r'<script[^>]*type="application/(?:ld\+)?json"[^>]*>.*?</script>', "", out, flags=re.S)

code = code_only(html)
attr_vals = re.findall(r'''(?:src|href)\s*=\s*["']([^"']*)["']''', code)
rest = re.sub(r'''(?:src|href)\s*=\s*["'][^"']*["']''', "", code)
http_urls = [u.strip() for u in attr_vals if u.strip().lower().startswith("http://")]
http_urls += re.findall(r"http://[^\"'\s)>]+", rest)
bad = sorted({u for u in http_urls
              # مساحات أسماء ومعرّفات بيانات (SVG / Wikidata) — ليست طلبات شبكة
              if "w3.org" not in u and "wikidata.org" not in u})
for u in bad:
    fail("رابط http:// داخل صفحة https (سيُحجب): " + u[:110])

# ---------- 4) ملفات محلية مفقودة ----------
refs = set(re.findall(r'(?:src|href)="([^"#:{}]+?)"', html))
missing = []
for r in refs:
    r = r.strip()
    if not r or r.startswith(("http", "//", "data:", "mailto:", "tel:", "javascript:")):
        continue
    # مراجع مبنية وقت التشغيل (قوالب JS) ليست ملفات ثابتة
    if not re.fullmatch(r"[A-Za-z0-9_./%-]+\.[A-Za-z0-9]{2,5}", r):
        continue
    path = r.split("?")[0].lstrip("./")
    if path and not os.path.exists(os.path.join(ROOT, path)):
        missing.append(path)
for p in sorted(missing):
    fail(f"ملف محلي مفقود: {p}")

# ---------- 5) الميزانية ----------
mb = os.path.getsize(INDEX) / 1048576
if mb > MAX_MB:
    fail(f"index.html تجاوز الميزانية: {mb:.2f} MB (الحد {MAX_MB} MB)")
elif mb > WARN_MB:
    warn(f"index.html قريب من الحد: {mb:.2f} MB (الحد {MAX_MB} MB)")

# ---------- 6) انحراف مرايا البيانات .js عن مصادرها .json ----------
PAIRS = [("movies-top30", "mvTop30Data"), ("anime-top30", "anTop30Data"),
         ("apps-platforms", "appsPlatformsData"), ("anime-catalog", "anCatalogData")]
for stem, key in PAIRS:
    jp = os.path.join(ROOT, "data", stem + ".json")
    sp = os.path.join(ROOT, "data", stem + ".js")
    if not (os.path.exists(jp) and os.path.exists(sp)):
        continue
    try:
        src = json.load(open(jp, encoding="utf-8"))
        txt = open(sp, encoding="utf-8").read()
        m = re.search(re.escape(json.dumps(key)) + r"\]\s*=\s*(\{.*\})\s*;?\s*$", txt, re.S)
        mirror = json.loads(m.group(1)) if m else None
        if mirror is not None and mirror != src:
            warn(f"مرآة متقادمة: data/{stem}.js لا يطابق data/{stem}.json")
    except Exception as e:
        warn(f"تعذّر فحص مرآة {stem}: {type(e).__name__}")

# ---------- الملخص (بعد كل الفحوص) ----------
print("─" * 56)
print(f"preflight · index.html = {mb:.2f} MB · سكربتات مضمّنة = {len(blocks)}")
for e in errors:
    print("ERROR  " + e)
for w in warns:
    print("WARN   " + w)
print("─" * 56)
print(("فشل：" if errors else "نجح：") + f"{len(errors)} خطأ · {len(warns)} تحذير")
sys.exit(1 if errors else 0)
