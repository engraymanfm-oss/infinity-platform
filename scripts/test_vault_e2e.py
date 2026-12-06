#!/usr/bin/env python3
"""اختبار شامل لصفحة اللوحة الحقيقية: الترحيل، الإضافة، الرفع المشفّر، الجلب، والتبديل التلقائي
داخل محادثة مساعد Infinity نفسها — كل الشبكة محاكاة محلية (Supabase وGitHub ومزوّدو الذكاء)."""
import json, os, re, sys, mimetypes
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGIN = "https://engraymanfm-oss.github.io/infinity-platform/"
SB = "https://gyufbddujnllmmahysdz.supabase.co"

failures, page_errors = [], []
def check(name, cond, extra=""):
    print(("PASS  " if cond else "FAIL  ") + name + (("  · " + str(extra)) if (extra and not cond) else ""))
    if not cond:
        failures.append(name)

box = {"payload": None, "pushes": 0}

def serve(route):
    url = route.request.url
    path = url.split("?")[0]
    if path.endswith("blank.html"):
        return route.fulfill(status=200, content_type="text/html", body="<!doctype html><html><body>blank</body></html>")
    rel = path.replace(ORIGIN, "")
    fp = os.path.join(ROOT, rel)
    if not rel or not os.path.isfile(fp):
        return route.fulfill(status=404, body="nf")
    mime = mimetypes.guess_type(fp)[0] or "application/octet-stream"
    if mime.startswith("text/") or mime in ("application/javascript", "application/json"):
        mime += "; charset=utf-8"
    return route.fulfill(status=200, content_type=mime, body=open(fp, "rb").read())

def sb(route):
    req = route.request
    u = req.url
    if req.method in ("POST", "PATCH", "PUT"):
        if "family_workspaces" in u:
            try:
                body = json.loads(req.post_data or "{}")
            except Exception:
                body = {}
            is_settings = ("settings" in u) or str(body.get("workspace_key", "")).startswith("settings")
            if body.get("payload") and is_settings:
                box["payload"] = body["payload"]
                box["pushes"] += 1
        return route.fulfill(status=200, content_type="application/json", body='[{"id":"settings:assistant"}]')
    if "family_workspaces" in u and "settings" in u and box["payload"]:
        return route.fulfill(status=200, content_type="application/json",
                             body=json.dumps([{"payload": box["payload"]}]))
    return route.fulfill(status=200, content_type="application/json", body="[]")

def gh(route):
    return route.fulfill(status=200, content_type="application/json", body="[]")

MOCK = {"AIAzaLEGACY": {"status": 429, "body": {"error": {"message": "quota exceeded"}}},
        "gsk_NEWKEY9988": {"status": 200, "body": {"choices": [{"message": {"content": "تم — رد تجريبي من Groq"}}]}}}

def llm(route):
    req = route.request
    key = ""
    try:
        h = req.headers
        key = str(h.get("authorization", "")).replace("Bearer ", "")
        if not key:
            key = re.search(r"[?&]key=([^&]+)", req.url).group(1)
    except Exception:
        pass
    m = MOCK.get(key, {"status": 200, "body": {"choices": [{"message": {"content": "تم"}}], "candidates": [{"content": {"parts": [{"text": "تم"}]}}]}})
    return route.fulfill(status=m["status"], content_type="application/json",
                         headers={"access-control-allow-origin": "*"},
                         body=json.dumps(m["body"]))

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1280, "height": 1000}, service_workers="block")
    page = ctx.new_page()
    page.on("pageerror", lambda e: page_errors.append(str(e)))
    # اعتراض بـ regex (نمط glob في Playwright ما طابق نطاق Supabase فمرّ الطلب للشبكة)
    page.route(re.compile(re.escape(ORIGIN) + r".*"), serve)
    page.route(re.compile(r"https://gyufbddujnllmmahysdz\.supabase\.co/.*"), sb)
    page.route(re.compile(r"https://api\.github\.com/.*"), gh)
    for host in ("api.groq.com", "generativelanguage.googleapis.com", "openrouter.ai",
                 "api.cerebras.ai", "api.mistral.ai", "models.github.ai"):
        page.route(re.compile(r"https://" + re.escape(host) + r"/.*"), llm)

    # مفتاح قديم فقط: يجب أن يُرحّل تلقائيًا إلى المستودع
    page.goto(ORIGIN + "blank.html")
    page.evaluate("""(v)=>{
      localStorage.clear();
      localStorage.setItem('inf_ai_cfg', JSON.stringify(v));
      localStorage.setItem('dash_sync_pw','testpass123');
    }""", {"pid": "gemini", "base": "https://generativelanguage.googleapis.com/v1beta",
            "model": "gemini-3.8-flash", "key": "AIAzaLEGACY"})

    page.goto(ORIGIN + "dashboard.html", wait_until="domcontentloaded")
    page.wait_for_timeout(2500)

    st = page.evaluate("()=>JSON.parse(localStorage.getItem('inf_api_vault')||'null')")
    check("الترحيل التلقائي عند فتح اللوحة", bool(st) and len(st["keys"]) == 1 and st["keys"][0]["key"] == "AIAzaLEGACY", st)
    check("الواجهة تعرض المفتاح المرحّل", "المفتاح الأساسي" in page.inner_html("#vaultList"))
    check("مفتاح الإعداد القديم ما انمسح", page.evaluate("()=>!!JSON.parse(localStorage.getItem('inf_ai_cfg')).key"))

    # إضافة مفتاح Groq عبر الواجهة الجديدة: لصقه في حقل API والضغط على «إضافة للمستودع»
    page.evaluate("()=>{ document.getElementById('assistModal').classList.add('on'); }")
    page.wait_for_timeout(300)
    page.fill("#dashKey", "gsk_NEWKEY9988")
    page.wait_for_timeout(250)
    check("لصق gsk_ يبدّل مزوّد النموذج إلى Groq", page.input_value("#dashProv") == "groq", page.input_value("#dashProv"))
    page.evaluate("()=>document.getElementById('vaultQuickAdd').click()")
    page.wait_for_timeout(1600)
    st = page.evaluate("()=>JSON.parse(localStorage.getItem('inf_api_vault'))")
    check("أُضيف المفتاح من الواجهة", len(st["keys"]) == 2, [k["name"] for k in st["keys"]])
    groq = [k for k in st["keys"] if k["key"] == "gsk_NEWKEY9988"][0]
    check("اختبار الإضافة التلقائي أعطى جاهز", groq["status"] == "ready", groq["status"])
    check("المفتاح مقنّع في الصفحة", "gsk_NEWKEY9988" not in page.inner_html("#vaultList"))
    check("الحقل انمسح بعد الإضافة", page.input_value("#dashKey") == "")
    vs_txt = page.inner_text("#vaultSum")
    check("الملخص يعرض مفعّل وتلقائي", "مفعّل" in vs_txt and "تلقائي" in vs_txt, vs_txt)
    check("بطاقات المستودع الجديدة ظاهرة", page.evaluate("()=>document.querySelectorAll('#vaultList .kc').length") == 2)
    check("زر إضافة للمستودع و جلب API موجودان", page.evaluate("()=>!!document.getElementById('vaultQuickAdd') && !!document.getElementById('apiConsole')"))

    # الرفع المشفّر
    page.evaluate("()=>{ document.getElementById('assistModal').classList.add('on'); document.getElementById('dashSyncPw').value='testpass123'; }")
    page.evaluate("()=>document.getElementById('vaultPush').click()")
    page.wait_for_function("()=>{const t=document.getElementById('vaultStat').textContent||''; return t.includes('حُفظ المستودع')||t.includes('تعذّر');}", timeout=25000)
    page.wait_for_timeout(300)
    pl = box["payload"]
    check("رُفع payload إلى Supabase", bool(pl) and pl.get("enc") == "1", list(pl.keys()) if pl else None)
    check("التشفير AES-GCM مع KDF", bool(pl) and pl.get("kdf", {}).get("alg") == "PBKDF2-SHA256" and pl.get("iv") and pl.get("ct"))
    raw = json.dumps(pl)
    check("لا يظهر أي مفتاح مكشوف في الحزمة", "gsk_NEWKEY9988" not in raw and "AIAzaLEGACY" not in raw)
    check("حالة الزر تذكر الحفظ", "حُفظ المستودع مشفّرًا" in page.inner_text("#vaultStat"), page.inner_text("#vaultStat"))

    # حذف المحلي ثم الجلب من السحابة
    page.evaluate("()=>{ localStorage.removeItem('inf_api_vault'); }")
    page.goto(ORIGIN + "dashboard.html", wait_until="domcontentloaded")
    page.wait_for_timeout(2000)
    check("بعد الحذف المستودع فاضي (لكن يُرحّل من الإعداد القديم)", page.evaluate("()=>JSON.parse(localStorage.getItem('inf_api_vault')).keys.length") >= 1)
    page.evaluate("()=>{ localStorage.removeItem('inf_api_vault'); localStorage.removeItem('inf_ai_cfg'); }")
    page.evaluate("()=>{ document.getElementById('assistModal').classList.add('on'); document.getElementById('dashSyncPw').value='testpass123'; }")
    page.evaluate("()=>document.getElementById('dashSyncPull').click()")
    page.wait_for_timeout(1200)
    page.wait_for_timeout(1500)  # location.reload بعد 800ms
    st = page.evaluate("()=>JSON.parse(localStorage.getItem('inf_api_vault')||'null')")
    check("الجلب المشفّر رجّع المستودع كما هو", bool(st) and len(st["keys"]) == 2, st and [k["name"] for k in st["keys"]])
    check("أنواع المزوّدين سليمة بعد الفك", bool(st) and sorted(k["pid"] for k in st["keys"]) == ["gemini", "groq"], st and [k["pid"] for k in st["keys"]])

    # التبديل التلقائي داخل المحادثة: Gemini 429 ← Groq يجاوب
    page.evaluate("""()=>{
      const V=JSON.parse(localStorage.getItem('inf_api_vault'));
      const g=V.keys.find(k=>k.pid==='groq'), m=V.keys.find(k=>k.pid==='gemini');
      m.pri=1; g.pri=2; m.status='untested'; m.cool=0; g.status='untested'; g.cool=0;
      V.active=m.id; V.rr=m.id; localStorage.setItem('inf_api_vault', JSON.stringify(V));
    }""")
    page.wait_for_timeout(300)
    page.evaluate("()=>{ document.getElementById('acIn').value='اكتب جملة ترحيب قصيرة لضيف جديد'; document.getElementById('acForm').dispatchEvent(new Event('submit',{cancelable:true,bubbles:true})); }")
    page.wait_for_timeout(6000)
    log = page.inner_text("#acLog")
    check("المساعد رد من المفتاح التالي", "رد تجريبي من Groq" in log, log[-300:])
    check("أبلغ المستخدم بالتبديل التلقائي", "بدّلت تلقائيًا" in log, log[-300:])
    st = page.evaluate("()=>JSON.parse(localStorage.getItem('inf_api_vault'))")
    lost = [k for k in st["keys"] if k["key"] == "AIAzaLEGACY"][0]
    won = [k for k in st["keys"] if k["key"] == "gsk_NEWKEY9988"][0]
    check("مفتاح Gemini صار «وصل للحد»", lost["status"] == "limit", lost["status"])
    check("Groq صار النشط", st["active"] == won["id"])
    leg = page.evaluate("()=>JSON.parse(localStorage.getItem('inf_ai_cfg'))")
    check("الإعداد القديم تزامن مع المفتاح الناجح", leg.get("key") == "gsk_NEWKEY9988" and leg.get("pid") == "groq", leg)
    check("سطر حالة المساعد يعرض المستودع", "مستودع" in page.inner_text("#acMeta"), page.inner_text("#acMeta"))

    # ---------- v54 · «جلب API» يفتح صفحة مفاتيح المزوّد المختار ----------
    page.evaluate("()=>{ window.__opened=[]; window.open=function(u){ window.__opened.push(String(u)); return null; }; }")
    for pid, url in [("groq", "https://console.groq.com/keys"),
                     ("gemini", "https://aistudio.google.com/apikey"),
                     ("openrouter", "https://openrouter.ai/settings/keys"),
                     ("cerebras", "https://cloud.cerebras.ai/")]:
        page.evaluate("()=>{ document.getElementById('assistModal').classList.add('on'); }")
        page.select_option("#dashProv", pid)
        page.evaluate("()=>document.getElementById('apiConsole').click()")
        page.wait_for_timeout(200)
        opened = page.evaluate("()=>window.__opened[window.__opened.length-1]")
        check("جلب API يفتح صفحة " + pid, opened == url, opened)

    # ---------- v54 · استيراد دفعة ----------
    page.evaluate("()=>{ const o=JSON.parse(localStorage.getItem('inf_api_vault')); o.auto=false; localStorage.setItem('inf_api_vault',JSON.stringify(o)); window.__dashVaultUI(); }")
    page.evaluate("()=>{ document.getElementById('assistModal').classList.add('on'); document.getElementById('vaultBulkBtn').click(); }")
    page.wait_for_timeout(250)
    check("زر استيراد دفعة يفتح لوحة اللصق", page.evaluate("()=>!document.getElementById('vaultBulk').hidden"))
    check("حقل اللصق يبدأ فارغًا", page.evaluate("()=>document.getElementById('vaultBulkText').value===''"))
    page.fill("#vaultBulkText", "gsk_test1  AQ.test2,\nsk-or-test3\n gsk_test1 \nzzz-not-a-key")
    page.evaluate("()=>document.getElementById('vaultBulkAdd').click()")
    page.wait_for_timeout(700)
    st = page.evaluate("()=>JSON.parse(localStorage.getItem('inf_api_vault'))")
    names = [k["name"] for k in st["keys"]]
    check("استورد 3 مفاتيح وتخطّى المكرر", len(st["keys"]) == 5, names)
    check("الاستيراد يُشغّل التبديل التلقائي", st["auto"] is True, st["auto"])
    check("أسماء متسلسلة لكل مزوّد", "Groq #2" in names and "Gemini #2" in names and "OpenRouter #1" in names, names)
    summ = page.inner_text("#vaultStat")
    check("ملخص الاستيراد يعدّ المزوّدين", ("تم إضافة 3 مفاتيح" in summ) and ("Groq" in summ) and ("Gemini" in summ) and ("OpenRouter" in summ), summ)
    check("المكرر وغير المعروف مذكوران", "مكرر" in summ and "غير معروف" in summ, summ)
    check("الحقل انمسح واللوحة انطوت", page.evaluate("()=>document.getElementById('vaultBulkText').value==='' && document.getElementById('vaultBulk').hidden"))
    check("لا مفتاح خام في الصفحة", ("gsk_test1" not in page.inner_html("#vaultList")) and ("AQ.test2" not in page.inner_html("#vaultList")))
    check("المفاتيح الجديدة ظاهرة كبطاقات", page.evaluate("()=>document.querySelectorAll('#vaultList .kc').length") == 5)

    # ---------- v54 · اختبر الكل ----------
    page.evaluate("()=>document.getElementById('vaultTestAll').click()")
    page.wait_for_function("()=>/انتهى الاختبار/.test(document.getElementById('vaultStat').textContent||'')", timeout=20000)
    check("اختبر الكل يفحص كل المفاتيح ويكتب الملخص", "انتهى الاختبار" in page.inner_text("#vaultStat"), page.inner_text("#vaultStat"))

    print("\nأخطاء JS في الصفحة:", len(page_errors))
    for e in page_errors[:6]:
        print("  ·", e[:200])
    b.close()

print("─" * 50)
print(("نجح: " if not failures else "فشل: ") + f"{len(failures)} إخفاق · JS errors: {len(page_errors)}")
for f in failures:
    print(" - " + f)
sys.exit(1 if (failures or page_errors) else 0)
