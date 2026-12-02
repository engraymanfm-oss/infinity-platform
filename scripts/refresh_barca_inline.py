#!/usr/bin/env python3
"""يشغل جزء برشلونة فقط من update_news — للدورة الدقيقة."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import update_news as U
html = (U.ROOT / 'index.html').read_text(encoding='utf-8')
html, n = U.refresh_barca_fixtures(html)
(U.ROOT / 'index.html').write_text(html, encoding='utf-8')
print(f"barca inline: {n} fixtures")
