#!/usr/bin/env python3
"""فحص صياغة كل سكربت مضمّن في dashboard.html بلا node (quickjs).

يُستعمل محليًا حين لا يتوفر node؛ CI يفحص بـ node --check.
"""
import re, sys, os
import quickjs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "dashboard.html")
html = open(SRC, encoding="utf-8").read()
blocks = re.findall(r"<script(?![^>]*\bsrc=)(?![^>]*type=\"application/(?:ld\+)?json)[^>]*>(.*?)</script>", html, re.S)

ctx = quickjs.Context()
ctx.eval("globalThis.__errs=[];")
bad = 0
for i, b in enumerate(blocks):
    if not b.strip():
        continue
    ctx.set("__src", b)
    ok = ctx.eval("(function(){ try{ new Function(__src); return 'ok'; }catch(e){ return String(e && e.message || e); } })()")
    if ok != "ok":
        bad += 1
        print(f"ERROR  سكربت #{i}: {ok}")
print(f"فحص الصياغة: {len(blocks)} سكربت · {bad} خطأ")
sys.exit(1 if bad else 0)
