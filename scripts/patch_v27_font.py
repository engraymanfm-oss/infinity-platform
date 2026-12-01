# -*- coding: utf-8 -*-
"""v27 · خط الهوية الرسمي STC Forward — مضمّن woff2 (يعمل على الموقع وفي الملف المستقل)."""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "index.html"
FONTS = ROOT / "fonts"
WEIGHTS = [(100, "Thin"), (300, "Light"), (400, "Regular"), (500, "Medium"), (700, "Bold"), (800, "ExtraBold")]

faces = []
for w, name in WEIGHTS:
    p = FONTS / ("STCForward-%s.woff2" % name)
    if not p.exists():
        raise SystemExit("✗ خط مفقود: %s" % p)
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    faces.append(
        "@font-face{font-family:'STC Forward';font-style:normal;font-weight:%d;font-display:swap;"
        "src:url(data:font/woff2;base64,%s) format('woff2'),url('fonts/STCForward-%s.woff2') format('woff2')}"
        % (w, b64, name))

block = ("/* ===== v27 · STC Forward — خط الهوية الرسمي (woff2 مضمّن يعمل بلا إنترنت) ===== */\n"
         + "\n".join(faces) + "\n")

src = PAGE.read_text(encoding="utf-8")
anchor = "<style>\n"
i = src.index(anchor) + len(anchor)
src = src[:i] + block + src[i:]

# الخط الرئيسي في كل المنصة
src = src.replace("'IBM Plex Sans Arabic',sans-serif", "'STC Forward','Cairo','IBM Plex Sans Arabic',sans-serif")
src = src.replace("font-family:'IBM Plex Sans Arabic';", "font-family:'STC Forward','Cairo','IBM Plex Sans Arabic';")
src = src.replace("'Amiri',serif", "'STC Forward','Amiri',serif")
src = src.replace("font-family:'Amiri';", "font-family:'STC Forward','Amiri';")
src = src.replace("font-family: 'Amiri';", "font-family: 'STC Forward','Amiri';")
src = src.replace("font-family:'IBM Plex Sans Arabic',sans-serif", "font-family:'STC Forward','Cairo','IBM Plex Sans Arabic',sans-serif")
src = src.replace("font-family:'Amiri',serif", "font-family:'STC Forward','Amiri',serif")
# body
src = src.replace("font-family:'STC Forward','Cairo','IBM Plex Sans Arabic',sans-serif;min-height:100vh}",
                  "font-family:'STC Forward','Cairo','IBM Plex Sans Arabic',sans-serif;min-height:100vh;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}")
PAGE.write_text(src, encoding="utf-8")
print("✓ STC Forward: 6 أوزان · حجم الملف %.2fMB" % (len(src) / 1e6))
