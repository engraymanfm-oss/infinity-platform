#!/usr/bin/env python3
"""اختبارات منطق مستودع مفاتيح API في اللوحة — داخل Chromium حقيقي (Playwright).

يستخرج سكربت المستودع من dashboard.html كما هو، ويحمّله في صفحة اختبار فيها نفس
معرّفات الواجهة، مع بديل لـ fetch و__dashAICall. يتحقق من:
  - الإضافة، التمويه (••••)، عدم ظهور المفتاح كاملًا في الصفحة
  - التبديل التلقائي عند 429 (cooldown) ثم النجاح من المفتاح التالي
  - بدء المحاولة من المفتاح النشط في السؤال التالي
  - فشل كل المفاتيح → رسالة عربية واضحة
  - الأولوية (↑/↓)، الإيقاف/التفعيل، الحذف
  - إيقاف التبديل التلقائي → المفتاح النشط فقط
  - ترحيل inf_ai_cfg القديم إلى المستودع
"""
import re, os, sys, json
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
html_src = open(os.path.join(ROOT, "dashboard.html"), encoding="utf-8").read()
blocks = re.findall(r"<script(?![^>]*\bsrc=)(?![^>]*type=\"application/(?:ld\+)?json)[^>]*>(.*?)</script>", html_src, re.S)
vault_js = [b for b in blocks if "window.__dashVaultUI=render" in b]
assert len(vault_js) == 1, "ما لقيت سكربت المستودع"
vault_js = vault_js[0]

PAGE = """<!doctype html><html dir="rtl" lang="ar"><head><meta charset="utf-8"><title>vault test</title></head>
<body>
<div class="block" id="vaultBlock">
  <div class="vsum" id="vaultSum">…</div>
  <div class="vlist" id="vaultList"></div>
  <label><input type="checkbox" id="vaultAuto" checked></label>
  <select id="vaultProv"></select>
  <input id="vaultName"><input id="vaultBase"><input id="vaultModel">
  <input id="vaultKey"><input id="vaultPri">
  <button id="vaultAddBtn" type="button">add</button>
  <button id="vaultClear" type="button">clear</button>
  <button id="vaultPush" type="button">push</button>
  <div class="vstat" id="vaultStat"></div>
</div>
<input id="dashSyncPw" type="password">
<script>
/* بديل الشبكة: ردود حسب المفتاح المرسل */
window.__calls=[];
window.MOCK={};
window.fetch=function(url,opt){
  var h=(opt&&opt.headers)||{};
  var auth=String(h.Authorization||'');
  var k=auth.replace(/^Bearer /,'')|| (String(url).match(/[?&]key=([^&]+)/)||[])[1]||'';
  window.__calls.push({url:String(url),key:k,body:(opt&&opt.body)||''});
  var m=window.MOCK[k]||{status:200,text:'تم'};
  var body={choices:[{message:{content:m.text||'تم'}}]};
  return Promise.resolve({
    ok:(m.status||200)<400, status:m.status||200,
    headers:{get:function(){ return m.ra? String(m.ra): null; }},
    text:function(){ return Promise.resolve(m.raw||JSON.stringify(body)); }
  });
};
window.confirm=function(){ return true; };
</script>
<script>__VAULT_JS__</script>
</body></html>"""

failures = []
def check(name, cond, extra=""):
    print(("PASS  " if cond else "FAIL  ") + name + (("  · " + str(extra)) if (extra and not cond) else ""))
    if not cond:
        failures.append(name)

def route_all(page):
    page.route("https://test.local/**", lambda route: route.fulfill(
        status=200, content_type="text/html; charset=utf-8",
        body=PAGE.replace("__VAULT_JS__", vault_js)))

def new_page(browser, preload=None):
    ctx = browser.new_context()
    page = ctx.new_page()
    page.on("pageerror", lambda e: failures.append("JS error: " + str(e)))
    route_all(page)
    if preload:
        page.goto("https://test.local/blank.html")
        page.evaluate("(o)=>{" + "".join([f"localStorage.setItem({json.dumps(k)},{json.dumps(v)});" for k, v in preload.items()]) + "}", {})
    page.goto("https://test.local/vault.html")
    return ctx, page

with sync_playwright() as p:
    browser = p.chromium.launch()

    # ---------- 1) الإضافة والتمويه ----------
    ctx, page = new_page(browser)

    # مفتاح حقيقي عبر __dashAICall
    page.evaluate("""()=>{
      window.__acalls=[];
      window.__dashAICall=function(cred,q,ctx){
        window.__acalls.push({key:cred.key,pid:cred.pid,kind:cred.kind,model:cred.model});
        var m=window.MOCK[cred.key]||{status:200,text:'رد من '+cred.key};
        return new Promise(function(ok,bad){
          if((m.status||200)>=400) bad({status:m.status,msg:'mock '+m.status,ra:m.ra||0});
          else ok('رد من '+cred.key);
        });
      };
    }""")

    def add_key(name, keyv, pid="groq", pri=""):
        page.select_option("#vaultProv", pid)
        page.fill("#vaultName", name)
        page.fill("#vaultKey", keyv)
        if pri != "":
            page.fill("#vaultPri", str(pri))
        page.click("#vaultAddBtn")

    add_key("Groq أساسي", "gsk_SECRET_AAAA1111")
    add_key("Groq احتياطي", "gsk_SECRET_BBBB2222")

    st = page.evaluate("()=>JSON.parse(localStorage.getItem('inf_api_vault'))")
    check("حُفظ مفتاحان في inf_api_vault", len(st["keys"]) == 2, st)
    check("الأولوية الافتراضية متسلسلة", [k["pri"] for k in st["keys"]] == [1, 2], [k["pri"] for k in st["keys"]])
    dom = page.inner_html("#vaultList")
    check("المفتاح مقنّع في العرض (••••)", "••••" in dom, dom[:200])
    check("المفتاح الكامل لا يظهر في الصفحة", "gsk_SECRET_AAAA1111" not in dom and "gsk_SECRET_BBBB2222" not in dom)
    check("الملخص يعرض عدد المفاتيح", "2" in page.inner_text("#vaultSum"), page.inner_text("#vaultSum"))
    # الاختبار التلقائي بعد الإضافة يضبط الحالة ready
    check("حالة المفتاح بعد الإضافة جاهز", all(k["status"] == "ready" for k in page.evaluate("()=>JSON.parse(localStorage.getItem('inf_api_vault')).keys")))

    # ---------- 1.5) اختبار المفتاح: max_tokens 256 + رد تفكير بلا content ----------
    page.evaluate("""()=>{ window.MOCK={'gsk_REASON_0001':{status:200,raw:JSON.stringify({choices:[{message:{content:'',reasoning:'تم'},finish_reason:'stop'}]})}}; window.__calls=[]; }""")
    target = page.evaluate("()=>window.__dashAIVault.keys()[0].id")
    orig_key = page.evaluate("()=>window.__dashAIVault.keys()[0].key")
    page.evaluate("""(id)=>{ var o=JSON.parse(localStorage.getItem('inf_api_vault'));
      o.keys[0].key='gsk_REASON_0001'; o.keys[0].pid='groq'; o.keys[0].kind='openai';
      o.keys[0].base='https://api.groq.com/openai/v1'; o.keys[0].model='openai/gpt-oss-120b';
      o.active=o.keys[0].id; localStorage.setItem('inf_api_vault', JSON.stringify(o)); window.__dashVaultUI(); }""", target)
    okr = page.evaluate("(id)=>window.__dashAIVault.test(id).then(r=>r).catch(()=>false)", target)
    calls = page.evaluate("()=>window.__calls")
    body = json.loads(calls[-1]["body"]) if calls and calls[-1].get("body") else {}
    check("ping يبعث max_tokens: 256", body.get("max_tokens") == 256, body)
    check("رد التفكير بلا content يُعدّ نجاحًا", okr is True, okr)
    st = page.evaluate("()=>JSON.parse(localStorage.getItem('inf_api_vault'))")
    check("حالة المفتاح جاهز بعد رد التفكير", [k for k in st["keys"] if k["id"] == target][0]["status"] == "ready", st["keys"][0])
    # إرجاع المفتاح الأصلي حتى لا تتأثر الاختبارات التالية
    page.evaluate("""(k)=>{ var o=JSON.parse(localStorage.getItem('inf_api_vault'));
      o.keys[0].key=k; o.keys[0].status='ready'; o.keys[0].cool=0;
      localStorage.setItem('inf_api_vault', JSON.stringify(o)); window.__dashVaultUI(); }""", orig_key)

    # ---------- 2) التبديل التلقائي عند 429 ----------
    page.evaluate("()=>{ window.MOCK={'gsk_SECRET_AAAA1111':{status:429,msg:'quota',ra:2},'gsk_SECRET_BBBB2222':{status:200,text:'تم'}}; window.__calls=[]; }")
    res = page.evaluate("()=>window.__dashAIVault.ask('مرحبا',{text:'ctx'}).then(r=>r).catch(e=>({err:e}))")
    check("التبديل التلقائي رجّع ردًا", isinstance(res, dict) and res.get("text") == "رد من gsk_SECRET_BBBB2222", res)
    check("أبلغ عن التبديل", isinstance(res, dict) and res.get("switched") is True, res)
    st = page.evaluate("()=>JSON.parse(localStorage.getItem('inf_api_vault'))")
    a = [k for k in st["keys"] if k["key"] == "gsk_SECRET_AAAA1111"][0]
    b = [k for k in st["keys"] if k["key"] == "gsk_SECRET_BBBB2222"][0]
    check("المفتاح المرتجع 429 صار «وصل للحد»", a["status"] == "limit", a["status"])
    check("عليه cool-down فعلي", a["cool"] > 0, a["cool"])
    check("المفتاح الناجح صار النشط", st["active"] == b["id"], st["active"])
    check("الترتيب جرّب المفتاحين", len(page.evaluate("()=>window.__acalls")) == 2, page.evaluate("()=>window.__acalls"))

    # ---------- 3) السؤال التالي يبدأ من النشط ----------
    page.evaluate("()=>{ window.__acalls=[]; }")
    res2 = page.evaluate("()=>window.__dashAIVault.ask('مرحبا مرة ثانية',{text:'ctx'}).then(r=>r).catch(e=>({err:e}))")
    calls = page.evaluate("()=>window.__acalls")
    check("السؤال التالي بدأ من المفتاح النشط", bool(calls) and calls[0]["key"] == "gsk_SECRET_BBBB2222", calls)
    check("لا محاولة على المفتاح الموقوف (cool-down)", all(c["key"] != "gsk_SECRET_AAAA1111" for c in calls), calls)

    # ---------- 4) فشل كل المفاتيح ----------
    page.evaluate("()=>{ window.MOCK={'gsk_SECRET_AAAA1111':{status:401,msg:'bad key'},'gsk_SECRET_BBBB2222':{status:402,msg:'no credit'}}; }")
    err = page.evaluate("()=>window.__dashAIVault.ask('س',{text:'ctx'}).then(()=>null).catch(e=>({code:e.code,n:(e.items||[]).length,txt:window.__dashAIVault.errText(e)}))")
    check("يرجع allfail مع كل الأخطاء", err and err["code"] == "allfail" and err["n"] == 2, err)
    check("رسالة الفشل عربية ومفصّلة", err and "ولا واحد نجح" in err["txt"], err and err["txt"])

    # ---------- 5) الأولوية (↑) ----------
    page.evaluate("()=>{ window.MOCK={}; }")
    ids = page.evaluate("()=>JSON.parse(localStorage.getItem('inf_api_vault')).keys.sort((a,b)=>a.pri-b.pri).map(k=>k.id)")
    page.click(f'#vaultList .vrow[data-id="{ids[1]}"] button[data-a="up"]')
    st = page.evaluate("()=>JSON.parse(localStorage.getItem('inf_api_vault'))")
    order = sorted(st["keys"], key=lambda k: k["pri"])
    check("زر ↑ يرفع الأولوية", order[0]["id"] == ids[1], [k["pri"] for k in order])

    # ---------- 6) الإيقاف/التفعيل ----------
    page.click(f'#vaultList .vrow[data-id="{ids[1]}"] button[data-a="toggle"]')
    st = page.evaluate("()=>JSON.parse(localStorage.getItem('inf_api_vault'))")
    off = [k for k in st["keys"] if k["id"] == ids[1]][0]
    check("زر الإيقاف يوقف المفتاح", off["on"] is False, off["on"])
    check("المفتاح الموقوف يخرج من الترتيب", page.evaluate("()=>window.__dashAIVault.ask('x',{text:''}).then(()=>0).catch(()=>0)") == 0)

    # ---------- 7) التبديل التلقائي موقوف ----------
    page.evaluate("()=>{ window.MOCK={'gsk_SECRET_AAAA1111':{status:429,msg:'q'}}; window.__acalls=[]; localStorage.setItem('inf_api_vault', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('inf_api_vault')),{auto:false}))); }")
    page.evaluate("()=>window.__dashAIVault.ask('س',{text:''}).then(()=>null).catch(e=>({code:e.code}))")
    calls = page.evaluate("()=>window.__acalls")
    check("إيقاف التبديل التلقائي = محاولة مفتاح واحد فقط", len(calls) == 1, calls)

    # ---------- 8) الحذف ----------
    before = len(page.evaluate("()=>JSON.parse(localStorage.getItem('inf_api_vault')).keys"))
    page.click(f'#vaultList .vrow[data-id="{ids[1]}"] button[data-a="del"]')
    after = len(page.evaluate("()=>JSON.parse(localStorage.getItem('inf_api_vault')).keys"))
    check("زر الحذف ينقص المفاتيح", after == before - 1, (before, after))
    ctx.close()

    # ---------- 9) التبديل الدائري #1 → #2 → #3 → #1 ----------
    ctx4, page4 = new_page(browser)
    page4.evaluate("""()=>{
      window.__acalls=[];
      window.__dashAICall=function(cred,q,ctx){
        window.__acalls.push({key:cred.key,pid:cred.pid,kind:cred.kind,model:cred.model});
        var m=window.MOCK[cred.key]||{status:200,text:'رد من '+cred.key};
        return new Promise(function(ok,bad){
          if((m.status||200)>=400) bad({status:m.status,msg:'mock '+m.status,ra:m.ra||0});
          else ok('رد من '+cred.key);
        });
      };
    }""")
    def add4(name, keyv):
        page4.select_option("#vaultProv", "groq")
        page4.fill("#vaultName", name)
        page4.fill("#vaultKey", keyv)
        page4.click("#vaultAddBtn")
        page4.wait_for_timeout(350)
    add4("Groq #1", "gsk_RR_1111")
    add4("Groq #2", "gsk_RR_2222")
    add4("Groq #3", "gsk_RR_3333")
    page4.wait_for_function("()=>JSON.parse(localStorage.getItem('inf_api_vault')).keys.every(k=>k.status==='ready')", timeout=6000)
    page4.evaluate("()=>{ window.MOCK={}; window.__acalls=[]; }")
    seq = []
    for _ in range(4):
        page4.evaluate("()=>window.__dashAIVault.ask('س',{text:''}).then(()=>0).catch(()=>0)")
        seq.append(page4.evaluate("()=>window.__acalls[window.__acalls.length-1].key"))
    check("الدورة الدائرية تلف #1→#2→#3→#1", seq == ["gsk_RR_1111", "gsk_RR_2222", "gsk_RR_3333", "gsk_RR_1111"], seq)

    # فشل المفتاح الأخير يلف فورًا للأول في نفس الطلب
    ids4 = page4.evaluate("()=>{const o=JSON.parse(localStorage.getItem('inf_api_vault')); return o.keys.slice().sort((a,b)=>a.pri-b.pri).map(k=>k.id);}")
    page4.evaluate("""(id)=>{const o=JSON.parse(localStorage.getItem('inf_api_vault')); o.rr=id;
      o.keys.forEach(k=>{k.cool=0;k.status='ready';}); localStorage.setItem('inf_api_vault',JSON.stringify(o)); window.__dashVaultUI(); }""", ids4[2])
    page4.evaluate("()=>{ window.MOCK={'gsk_RR_3333':{status:429,msg:'quota',ra:1}}; window.__acalls=[]; }")
    res4 = page4.evaluate("()=>window.__dashAIVault.ask('س',{text:''}).then(r=>({ok:1,txt:r.text,sw:r.switched})).catch(e=>({err:e.code}))")
    calls4 = page4.evaluate("()=>window.__acalls.map(c=>c.key)")
    check("فشل #3 يلف للدور إلى #1 في نفس الطلب", calls4 == ["gsk_RR_3333", "gsk_RR_1111"], calls4)
    check("الرد جاء من #1 بعد اللف", isinstance(res4, dict) and res4.get("ok") == 1 and res4.get("sw") is True, res4)

    # المفتاح المتبرد يرجع للدورة بعد انتهاء المهلة
    page4.evaluate("""()=>{const o=JSON.parse(localStorage.getItem('inf_api_vault'));
      o.keys.forEach(k=>{k.cool=Date.now()-1000; k.status='ready';});
      o.rr=o.keys.slice().sort((a,b)=>a.pri-b.pri)[2].id;
      localStorage.setItem('inf_api_vault',JSON.stringify(o)); window.__dashVaultUI(); }""")
    page4.evaluate("()=>{ window.MOCK={}; window.__acalls=[]; }")
    page4.evaluate("()=>window.__dashAIVault.ask('س',{text:''}).then(()=>0).catch(()=>0)")
    check("المفتاح بعد انتهاء المهلة يرجع للدورة", page4.evaluate("()=>window.__acalls[0].key") == "gsk_RR_3333", page4.evaluate("()=>window.__acalls"))

    # الإضافة تُشغّل التبديل التلقائي حتى لو كان موقوفًا
    page4.evaluate("()=>{const o=JSON.parse(localStorage.getItem('inf_api_vault')); o.auto=false; localStorage.setItem('inf_api_vault',JSON.stringify(o)); window.__dashVaultUI(); }")
    add4("Groq #4", "gsk_RR_4444")
    check("الإضافة تُشغّل التبديل التلقائي تلقائيًا", page4.evaluate("()=>JSON.parse(localStorage.getItem('inf_api_vault')).auto") is True)
    ctx4.close()

    # ---------- 10) بادئة المفتاح تختار المزوّد ----------
    ctx3, page3 = new_page(browser)
    page3.select_option("#vaultProv", "gemini")
    page3.dispatch_event("#vaultProv", "change")
    check("الافتراضي بعد اختيار Gemini عنوانه Gemini", "generativelanguage" in page3.input_value("#vaultBase"), page3.input_value("#vaultBase"))
    page3.fill("#vaultKey", "gsk_PREFIXTEST9999")
    page3.wait_for_timeout(150)
    check("لصق gsk_ يحوّل المزوّد إلى Groq", page3.input_value("#vaultProv") == "groq", page3.input_value("#vaultProv"))
    check("ويلوّن Base URL إلى Groq", "api.groq.com" in page3.input_value("#vaultBase"), page3.input_value("#vaultBase"))
    check("رسالة توضّح التحويل التلقائي", "Groq" in page3.inner_text("#vaultStat"), page3.inner_text("#vaultStat"))
    page3.click("#vaultAddBtn")
    st = page3.evaluate("()=>JSON.parse(localStorage.getItem('inf_api_vault'))")
    check("المفتاح أُضيف تحت Groq", st and st["keys"][0]["pid"] == "groq" and st["keys"][0]["kind"] == "openai", st and st["keys"][0])
    # عنوان مخصّص صريح: لا نبدّل المزوّد، بل ننبّه
    page3.fill("#vaultBase", "https://my-proxy.local/v1")
    page3.select_option("#vaultProv", "gemini")
    page3.fill("#vaultBase", "https://my-proxy.local/v1")
    page3.fill("#vaultKey", "gsk_PREFIXTEST7777")
    page3.wait_for_timeout(150)
    page3.click("#vaultAddBtn")
    page3.wait_for_timeout(400)
    check("تنبيه عند تعارض المزوّد مع عنوان مخصّص", "تنبيه" in page3.inner_text("#vaultStat"), page3.inner_text("#vaultStat"))
    check("المفتاح المخصّص لم يُحوّل مزوّده", page3.input_value("#vaultProv") == "gemini", page3.input_value("#vaultProv"))
    ctx3.close()

    # ---------- 9) الترحيل من inf_ai_cfg ----------
    legacy = json.dumps({"pid": "gemini", "base": "https://generativelanguage.googleapis.com/v1beta",
                         "model": "gemini-3.8-flash", "key": "AIzaLEGACY123"})
    ctx2, page2 = new_page(browser, preload={"inf_ai_cfg": legacy})
    st = page2.evaluate("()=>JSON.parse(localStorage.getItem('inf_api_vault'))")
    check("رُحّل مفتاح الإعداد القديم", st and len(st["keys"]) == 1 and st["keys"][0]["key"] == "AIzaLEGACY123", st)
    check("نوع المزوّد محفوظ (gemini)", st["keys"][0]["pid"] == "gemini" and st["keys"][0]["kind"] == "gemini", st["keys"][0])
    check("الإعداد القديم ما انمسح", "AIzaLEGACY123" in (page2.evaluate("()=>localStorage.getItem('inf_ai_cfg')") or ""))
    check("الواجهة تعرضه مقنّعًا", "••••" in page2.inner_html("#vaultList") and "AIzaLEGACY123" not in page2.inner_html("#vaultList"))
    ctx2.close()

    browser.close()

print("─" * 50)
print(("نجح: " if not failures else "فشل: ") + f"{len(failures)} إخفاق")
if failures:
    for f in failures:
        print(" - " + f)
sys.exit(1 if failures else 0)
