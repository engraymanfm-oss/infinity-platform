#!/usr/bin/env python3
"""فحص ما قبل النشر لمنصة Infinity — يفشل بـ exit 1 عند أي خطأ حقيقي.

الفحوص:
 1) كل سكربت مضمّن في index.html وdashboard.html يُحوَّل إلى ملف ويُفحص بـ node --check.
 2) معرفات مكرّرة *داخل نفس العرض* (block) في index.html — خطأ يوقف النشر.
    وفي dashboard.html تُبلَّغ تحذيرًا (الصفحة تبني عروضها من سلاسل نصية فالتجميع تقريبي).
 3) أي رابط http:// في الوسائط/الأكواد (يُحجب في صفحة https) — كتل بيانات الأخبار مستثناة.
 4) أي ملف محلي مذكور في src/href وغير موجود — في الصفحتين.
 5) ميزانية حجم الصفحتين.
 6) ممنوع عودة مرايا البيانات .js المحذوفة (يُسمح بـ syn-data.js وi18n/*.js).
 7) مصادر data/*.json الأربعة موجودة.

لا يحتاج أي تبعية خارجية غير node (متاح على runners جيت هب؛ وإن غاب يُتخطّى الفحص 1 بتحذير).
"""
import re, os, sys, json, subprocess, tempfile, collections, shutil, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "index.html")
DASH = os.path.join(ROOT, "dashboard.html")
MAX_MB = 12.0
WARN_MB = 11.0
DASH_MAX_MB = 3.0
DASH_WARN_MB = 2.0
errors, warns = [], []

def fail(m): errors.append(m)
def warn(m): warns.append(m)

def load(path):
    raw = open(path, encoding="utf-8").read()
    # ننزع التعليقات (HTML/CSS/JS) كي لا تُحسب ذكرٌ للمعرفات داخل تعليق كأنها عنصر حقيقي
    h = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    return re.sub(r"/\*.*?\*/", "", h, flags=re.S)

html = load(INDEX)

# ---------- 1) صياغة السكربتات المضمّنة ----------
SCRIPT_RE = r"<script(?![^>]*\bsrc=)(?![^>]*type=\"application/(?:ld\+)?json)[^>]*>(.*?)</script>"

def check_scripts(page_html, label):
    blocks = re.findall(SCRIPT_RE, page_html, re.S)
    if shutil.which("node"):
        tmpdir = tempfile.mkdtemp()
        for i, body in enumerate(blocks):
            if not body.strip():
                continue
            p = os.path.join(tmpdir, f"{label}-chunk{i}.js")
            open(p, "w", encoding="utf-8").write(body)
            r = subprocess.run(["node", "--check", p], capture_output=True, text=True)
            if r.returncode != 0:
                first = next((l for l in r.stderr.splitlines() if "Error" in l or ".js:" in l), "")
                fail(f"{label} سكربت مضمّن #{i}: خطأ صياغة — {first.strip()[:160]}")
    else:
        warn("node غير متاح محليًا — تخطّي فحص صياغة السكربتات المضمّنة (يُجرى على CI)")
    return blocks

blocks = check_scripts(html, "index.html")

# ---------- 2) معرفات مكرّرة داخل نفس الكتلة ----------
def dup_ids(page_html, label, hard):
    starts = [m.start() for m in re.finditer(r"innerHTML\s*=|$\('#view'\)\.innerHTML", page_html)]
    # تجميع المعرفات حسب أقرب نقطة بداية عرض (innerHTML) قبلها
    buckets = collections.defaultdict(list)
    for m in re.finditer(r'id="([^"]+)"', page_html):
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
            line = page_html.count("\n", 0, owner) + 1 if owner else 0
            msg = f"معرفات مكرّرة داخل نفس العرض ({label} سطر ~{line}): {', '.join(dup[:6])}"
            (fail if hard else warn)(msg)

dup_ids(html, "index.html", True)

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

def check_http(page_html, label):
    code = code_only(page_html)
    attr_vals = re.findall(r'''(?:src|href)\s*=\s*["']([^"']*)["']''', code)
    rest = re.sub(r'''(?:src|href)\s*=\s*["'][^"']*["']''', "", code)
    http_urls = [u.strip() for u in attr_vals if u.strip().lower().startswith("http://")]
    http_urls += re.findall(r"http://[^\"'\s)>]+", rest)
    bad = sorted({u for u in http_urls
                  # مساحات أسماء ومعرّفات بيانات (SVG / Wikidata) — ليست طلبات شبكة
                  if "w3.org" not in u and "wikidata.org" not in u})
    for u in bad:
        fail(f"رابط http:// داخل صفحة https في {label} (سيُحجب): " + u[:110])

check_http(html, "index.html")

# ---------- 4) ملفات محلية مفقودة ----------
def check_refs(page_html, label):
    refs = set(re.findall(r'(?:src|href)="([^"#:{}]+?)"', page_html))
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
        fail(f"ملف محلي مفقود في {label}: {p}")

check_refs(html, "index.html")

# ---------- 5) الميزانية ----------
def check_size(path, label, max_mb, warn_mb):
    mb = os.path.getsize(path) / 1048576
    if mb > max_mb:
        fail(f"{label} تجاوز الميزانية: {mb:.2f} MB (الحد {max_mb} MB)")
    elif mb > warn_mb:
        warn(f"{label} قريب من الحد: {mb:.2f} MB (الحد {max_mb} MB)")
    return mb

mb = check_size(INDEX, "index.html", MAX_MB, WARN_MB)

# ---------- 6) ممنوع عودة مرايا البيانات .js المحذوفة ----------
# v39: الصفحة تقرأ data/*.json مباشرة؛ أي مرآة .js تُعاد لأحد هذه الملفات الأربعة
# تعني مسارًا ثانيًا للبيانات وانحرافًا محتملًا، فتُرفض. المسموح: syn-data.js وi18n/*.js.
BANNED_MIRRORS = ["movies-top30.js", "anime-top30.js", "apps-platforms.js", "anime-catalog.js"]
for name in BANNED_MIRRORS:
    if os.path.exists(os.path.join(ROOT, "data", name)):
        fail(f"مرآة بيانات ممنوعة عادت: data/{name} (المصدر هو data/{name[:-3]}.json)")
for js in sorted(glob.glob(os.path.join(ROOT, "data", "*.js"))):
    base = os.path.basename(js)
    if base == "syn-data.js" or base in BANNED_MIRRORS:
        continue                                  # syn-data مسموح، والممنوعة أُبلغ عنها أعلاه
    warn(f"ملف .js غير متوقع داخل data/: {base}")

# ---------- 7) الكتالوجات تقرأ JSON لا مرايا .js ----------
for name in BANNED_MIRRORS:
    if not os.path.exists(os.path.join(ROOT, "data", name[:-3] + ".json")):
        fail(f"مصدر بيانات مفقود: data/{name[:-3]}.json")

# ---------- 8) لوحة القيادة dashboard.html ----------
# أُضيفت بعد ما كبرت الصفحة إلى ~449 ك.ب وخرجت عن أي فحص آلي:
# الملف يُدفع مباشرة على main أحيانًا، والعطب فيه لا يراه إلا من فتح الصفحة.
dash_mb = None
if os.path.exists(DASH):
    dash = load(DASH)
    dash_blocks = check_scripts(dash, "dashboard.html")
    dup_ids(dash, "dashboard.html", False)
    check_http(dash, "dashboard.html")
    check_refs(dash, "dashboard.html")
    dash_mb = check_size(DASH, "dashboard.html", DASH_MAX_MB, DASH_WARN_MB)
else:
    warn("dashboard.html غير موجود — تخطّي فحص اللوحة")

# ---------- الملخص (بعد كل الفحوص) ----------
print("─" * 56)
print(f"preflight · index.html = {mb:.2f} MB · سكربتات مضمّنة = {len(blocks)}")
if dash_mb is not None:
    print(f"preflight · dashboard.html = {dash_mb:.2f} MB · سكربتات مضمّنة = {len(dash_blocks)}")
for e in errors:
    print("ERROR  " + e)
for w in warns:
    print("WARN   " + w)
print("─" * 56)
print(("فشل：" if errors else "نجح：") + f"{len(errors)} خطأ · {len(warns)} تحذير")
sys.exit(1 if errors else 0)
