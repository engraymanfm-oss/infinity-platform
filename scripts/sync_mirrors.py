#!/usr/bin/env python3
"""يعيد بناء ملفات data/*.js من data/*.json بعد أي نمو في الكتالوجات.

المشكلة: update_news.py يزامن المرايا في آخر دورته، لكن auto_grow.py (وزيادة
الأنمي/الأفلام) يعمل بعده في الوركفلو، فتتأخر المرآة عن المصدر بعناصر كل دورة.
هذا السكربت يُستدعى بعد كل خطوات النمو فيصير المصدر والمرآة متطابقين دائمًا.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import update_news

n = update_news.sync_inline_data()
print(f"تم تحديث {n} ملف مرآة" if n else "المرايا مطابقة — لا تغيير")
