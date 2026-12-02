# -*- coding: utf-8 -*-
"""زيادة تشغيل 4 مساءً 2 ديسمبر 2026: +5 عناصر جديدة على الأقل في كل منصة من منصات #/apps الست.

كل عنصر متحقَّق من متجره الرسمي في هذا التشغيل (2 ديسمبر 2026):
  · Android  : صفحات Google Play (الأيقونة والمطوّر وتاريخ التحديث والسعر) — 7 عناصر
  · iOS      : iTunes Search API (الأيقونة والسعر والتقييم وتاريخ آخر إصدار) — 6 عناصر
  · Windows  : GitHub Releases (الإصدار وتاريخ النشر) — 6 عناصر
  · Switch 2 : متجر Nintendo الأمريكي (السعر والصورة وتاريخ الإصدار) — 5 عناصر
  · PS5      : متجر PlayStation الأمريكي (السعر والغلاف والمطوّر وتقييم اللاعبين) — 6 عناصر
  · Xbox     : متجر Xbox (السعر والغلاف) + Xbox Wire (تاريخ الإصدار) — 5 عناصر
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
DATA = ROOT / "data"
ADDED = "2026-12-02"
SAR = 3.75

# ─────────────────────────── Android ───────────────────────────
ANDROID = [
    dict(sub="apps", n="Grammarly", cat="تصحيح كتابة إنجليزي بالذكاء الاصطناعي",
         pl="أندرويد · iOS", pr="مجاني · اشتراك من 29.99$",
         why="يصحّح الإنجليزي في أي تطبيق ويراجع النبرة قبل الإرسال، وآخر تحديث على Google Play 30 نوفمبر 2026.",
         l="https://play.google.com/store/apps/details?id=com.grammarly.android.keyboard",
         src="Google Play · Superhuman Platform Inc. · تحديث 30 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/HEXOyemb8fZ1MKGaqKLtrVEsX3fx2We5HeLyY1X2WG37LEiI6EgXNaik6lJ8qi1AoIuXB4QBUtPE5SvQ4u_q=s0-br30",
         b3=["فكرته: لوحة مفاتيح تقرأ ما تكتبه بالإنجليزي في أي تطبيق وتصحّح القواعد والصياغة والنبرة قبل ما ترسل.",
             "التحميل مجاني، والاشتراك داخل التطبيق من 29.99$ إلى 139.99$، وآخر تحديث على Google Play 30 نوفمبر 2026.",
             "يشرح سبب كل تصحيح، ويعيد صياغة الجمل الطويلة، ويشتغل داخل البريد والمستندات وتطبيقات المحادثة."]),
    dict(sub="apps", n="Todoist", cat="مهام وقوائم ومشاريع",
         pl="أندرويد · iOS · ويب", pr="مجاني · مشتريات داخلية من 0.99$",
         why="يجمع مهامك ومشاريعك بمواعيد وتكرار وفلتر واحد، وآخر تحديث 22 نوفمبر 2026.",
         l="https://play.google.com/store/apps/details?id=com.todoist",
         src="Google Play · Todoist Inc. · تحديث 22 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/03uYCmB2qWmmr-rIL8X_gj20wdIxLPW3bmqf1ZSNlwf_ZjuQYGnNnOB-8ig2CBzwqyf5meCgOgUEzxvC1QY6rg=s0-br30",
         b3=["فكرته: تكتب المهمة بلغة عادية مثل «كل أحد الساعة 9 راجع تقرير الموقع» فيقرأها ويضعها في موعدها.",
             "التحميل مجاني، والمشتريات داخل التطبيق من 0.99$ إلى 149.99$، وآخر تحديث على Google Play 22 نوفمبر 2026.",
             "يعرض اليوم والأسبوع، ويشارك المشاريع مع فريق، ويربط بالتقويم، وله نسخة ويب وسطح مكتب."]),
    dict(sub="apps", n="Duolingo: Learn Languages", cat="تعلّم لغات بدروس قصيرة",
         pl="أندرويد · iOS", pr="مجاني · إعلانات · اشتراك Super",
         why="دروس 5 دقائق على شكل لعبة، مع سلسلة أيام تشجّعك على الاستمرار، وآخر تحديث 30 نوفمبر 2026.",
         l="https://play.google.com/store/apps/details?id=com.duolingo",
         src="Google Play · Duolingo · تحديث 30 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/pqFmHbv3xch90DSVOb5yPXiTSzhRUNeKwayFQog3ljIBfvDGyUBAJv7wX1ympc5mE__G6Mult5pd4siYXsp4Bg=s0-br30",
         b3=["فكرته: درس قصير كل يوم في صورة لعبة، فتتعلّم المفردات والقواعد وتخسر إن انقطعت عن السلسلة.",
             "مجاني مع إعلانات، والاشتراك Super يزيلها ويفتح قلوبًا غير محدودة، وآخر تحديث 30 نوفمبر 2026.",
             "أكثر من 40 لغة، والمسار يتكيّف مع أخطائك، وفيه تمارين محادثة وتحديات أسبوعية مع الأصدقاء."]),
    dict(sub="games", n="Monument Valley 3", cat="ألغاز بصرية ومستحيل هندسي",
         pl="أندرويد · iOS", pr="3.99$ · مشتريات داخلية",
         why="تعبر عوالم مستحيلة الهندسة بمجسمات إيشر، بهدوء وبلا مؤقّت، وآخر تحديث 7 أغسطس 2026.",
         l="https://play.google.com/store/apps/details?id=com.ustwogames.mv3",
         src="Google Play · ustwo games · تحديث 7 أغسطس 2026",
         ic="https://play-lh.googleusercontent.com/ih7qCEzxxwhxcC6nV8EmOvu42Gio_ALroBfcMrWXuuK-Mm6tKxSN7SkZGX5xlicm7SZEDI2TFd3r_Ap4TFtO2Q=s0-br30",
         b3=["فكرتها: تدوّر المباني وتوصل المسارات فيعبر البطل طريقًا مستحيلًا هندسيًا، بلا مؤقّت ولا ضغط.",
             "بـ3.99$ على Google Play مع مشتريات داخلية اختيارية، وآخر تحديث 7 أغسطس 2026 من ustwo games.",
             "مراحل تُلعب بلمسة واحدة، وموسيقى هادئة، واستخدام كامل للخداع البصري، وفصل قصة جديد للسلسلة."]),
    dict(sub="games", n="Among Us", cat="استنتاج جماعي أونلاين",
         pl="أندرويد · iOS · كونسول", pr="مجاني · إعلانات · مشتريات داخلية",
         why="طاقم في مركبة وبينهم دخيل، والأصوات تجمع الأدلة وتصوّت على المشتبه، وآخر تحديث 27 أكتوبر 2026.",
         l="https://play.google.com/store/apps/details?id=com.innersloth.spacemafia",
         src="Google Play · Innersloth LLC · تحديث 27 أكتوبر 2026",
         ic="https://play-lh.googleusercontent.com/pfGArJJx-vtMRVu2-ziedzAhTLsHgks6N3mNyyOC0oxRdsXINGwdd9h4ZutdTG7MfgiqlDXBXnk-kNo-Fns70Q=s0-br30",
         b3=["فكرتها: أصلح مهام المركبة مع الطاقم، والدخيل بينكم يقتل ويختبئ، والتصويت هو الحكم.",
             "مجاني مع إعلانات على Google Play، ومشتريات داخلية للزي والتجميل، وآخر تحديث 27 أكتوبر 2026.",
             "لعب من 4 إلى 15 لاعبًا أونلاين أو محليًا بشبكة واحدة، وأدوار إضافية، ودردشة نصية وصوتية."]),
    dict(sub="oss", n="Open Camera", cat="كاميرا مفتوحة المصدر بتحكم كامل",
         pl="أندرويد", pr="مجاني · مفتوح المصدر",
         why="تعرّض وسرعة غالق وISO يدويًا وتصوير RAW بلا حساب ولا تتبع، وآخر تحديث 30 نوفمبر 2026.",
         l="https://play.google.com/store/apps/details?id=net.sourceforge.opencamera",
         src="Google Play · Mark Harman · تحديث 30 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/zqQ1nklMeFz_KBXppGITIrNXs4oIVRcznYEMyZEvGbYtqVvT2V7IVQgzdduXCVEI6NeqkMshT_ZAvgMu4bOxcg=s0-br30",
         b3=["فكرته: كاميرا تفتح لك كل إعداد يدوي: التعرّض وسرعة الغالق والتركيز، مع تصوير بصيغة RAW.",
             "مجاني ومفتوح المصدر على Google Play، وآخر تحديث 30 نوفمبر 2026 للمطوّر Mark Harman.",
             "بانوراما ومؤقّت وشبكة تسديد وثبات إلكتروني، وتسمية آلية للملفات، ودعم كاميرا خارجية عبر USB."]),
    dict(sub="oss", n="Fossify Gallery", cat="معرض صور خاص بلا إنترنت",
         pl="أندرويد", pr="مجاني · مفتوح المصدر",
         why="معرض خفيف يخفي المجلدات الحساسة برمز ويعمل بلا صلاحية إنترنت، وآخر تحديث 21 نوفمبر 2026.",
         l="https://play.google.com/store/apps/details?id=org.fossify.gallery",
         src="Google Play · Fossify · تحديث 21 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/A2uIgrvDOu5TgsCnEw_WYb2N2yTzGQon3_V5jO6PI1EBcwJlILSx_F6_9PZ3yzLppMLSa8p6TU6jeK3sd9gz=s0-br30",
         b3=["فكرته: معرض صور بديل يحل مكان معرض جوجل، يفتح الصور بسرعة ومعه قفل للمجلدات الخاصة.",
             "مجاني ومفتوح المصدر من Fossify، وآخر تحديث على Google Play 21 نوفمبر 2026.",
             "قص وتدوير وضغط، وتعديل البيانات الوصفية للصورة، وعرض الفيديو، وبلا طلب صلاحية إنترنت إطلاقًا."]),
]

# ─────────────────────────── iOS ───────────────────────────
IOS = [
    dict(sub="apps", n="Grammarly: AI Keyboard & Voice", cat="تصحيح كتابة ومفتاح صوتي",
         pl="iOS · أندرويد", pr="مجاني · اشتراك Pro",
         why="لوحة مفاتيح تصحّح الإنجليزي وتكتب بالصوت داخل أي تطبيق، بتقييم 4.6 من 230 ألف، وآخر إصدار 26 نوفمبر 2026.",
         l="https://apps.apple.com/us/app/grammarly-ai-keyboard-voice/id1158877342",
         src="App Store · Superhuman Platform Inc · إصدار 16.5.1 في 26 نوفمبر 2026",
         ic="https://is1-ssl.mzstatic.com/image/thumb/Purple211/v4/e7/a7/8b/e7a78bf4-5334-6ae9-efad-5447200fc8a9/AppIcon-0-0-1x_U007epad-0-1-85-220.png/512x512bb.jpg",
         b3=["فكرته: تصحّح القواعد والصياغة والنبرة في أي تطبيق على الآيفون بلا نسخ ولصق، وتكتب بالصوت بدل الكتابة.",
             "مجاني مع اشتراك Pro، وتقييمه 4.66 من 230,084 تقييمًا، وآخر إصدار 16.5.1 في 26 نوفمبر 2026.",
             "يشرح سبب التصحيح، ويقترح صياغة بديلة للجملة، ويعمل داخل البريد والملاحظات وتطبيقات المحادثة."]),
    dict(sub="apps", n="Todoist: To Do List & Calendar", cat="مهام وتقويم",
         pl="iOS · أندرويد · سطح مكتب", pr="مجاني · اشتراك Pro",
         why="تنظيم مهام بمشاريع وتواريخ وفلتر واحد، بتقييم 4.8 من 131 ألف، وآخر إصدار 30 نوفمبر 2026.",
         l="https://apps.apple.com/us/app/todoist-to-do-list-calendar/id572688855",
         src="App Store · Todoist Inc. · إصدار 26.11.26 في 30 نوفمبر 2026",
         ic="https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/67/1c/97/671c9743-3866-ea63-32d8-1572fcb17756/AppIcon-0-0-1x_U007epad-0-1-85-220.png/512x512bb.jpg",
         b3=["فكرته: تكتب المهمة بلغة طبيعية فيفهم التاريخ والتكرار، ويجمع العمل والحياة في مشاريع منفصلة.",
             "مجاني مع اشتراك Pro، وتقييمه 4.80 من 131,248 تقييمًا، وآخر إصدار 26.11.26 في 30 نوفمبر 2026.",
             "يعرض اليوم والأسبوع، وويدجت وشاشة قفل، وتذكيرات بالموقع، ومزامنة مع التقويم."]),
    dict(sub="apps", n="Duolingo: Learn Languages", cat="تعلّم لغات وروبوت محادثة",
         pl="iOS · أندرويد", pr="مجاني · إعلانات · اشتراك Super",
         why="دروس قصيرة ومسارات لأكثر من 40 لغة، بتقييم 4.7 من 5.6 مليون، وآخر إصدار 30 نوفمبر 2026.",
         l="https://apps.apple.com/us/app/duolingo-learn-languages/id570060128",
         src="App Store · Duolingo · إصدار 7.150.0 في 30 نوفمبر 2026",
         ic="https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/07/df/1b/07df1b16-6416-41a3-cf76-595bc7766c8f/AppIcon-0-0-1x_U007epad-0-1-85-220.png/512x512bb.jpg",
         b3=["فكرته: درس صغير كل يوم على شكل لعبة، مع سلسلة أيام وإحصاءات تُظهر تقدمك في كل لغة.",
             "مجاني مع إعلانات واشتراك Super، وتقييمه 4.72 من 5,654,897 تقييمًا، وآخر إصدار 7.150.0 في 30 نوفمبر 2026.",
             "أكثر من 40 لغة، وتمارين قراءة واستماع ومحادثة، وتحديات أسبوعية في لوحة المتصدرين."]),
    dict(sub="games", n="Among Us!", cat="استنتاج جماعي في الفضاء",
         pl="iOS · أندرويد · كونسول", pr="مجاني · مشتريات داخلية",
         why="من 4 إلى 15 لاعبًا بينهم دخيل، بتقييم 4.06 من 848 ألف، وآخر إصدار 3 نوفمبر 2026.",
         l="https://apps.apple.com/us/app/among-us/id1351168404",
         src="App Store · InnerSloth LLC · إصدار 2026.19.0.1 في 3 نوفمبر 2026",
         ic="https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/7c/63/39/7c6339b6-8c2f-02a6-6c8f-b8e6d6a71660/AppIcon-0-0-1x_U007emarketing-0-8-0-85-220.png/512x512bb.jpg",
         b3=["فكرتها: أصلح مهام المركبة، والدخيل بينكم يمشي ويقتل، والاجتماع والتصويت هو الطريقة الوحيدة للإطاحة به.",
             "مجاني على App Store مع مشتريات داخلية، وتقييمه 4.06 من 848,083 تقييمًا، وآخر إصدار 2026.19.0.1 في 3 نوفمبر 2026.",
             "لعب أونلاين أو محلي، وأدوار إضافية مثل المهندس والشبح، ودردشة نصية وصوتية داخل اللعبة."]),
    dict(sub="games", n="Cats by Post", cat="ألغاز منطقية هادئة بالقطط",
         pl="iOS · iPadOS", pr="4.99$ · بلا إعلانات",
         why="لعبة ألغاز عن قطط في صناديق بريد: دوّر القرص ووصّل كل قطة إلى سلّتها، صدرت 25 نوفمبر 2026.",
         l="https://apps.apple.com/us/app/cats-by-post/id6834231907",
         src="App Store · Gaspery Limited · إصدار 1.0 في 25 نوفمبر 2026",
         ic="https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/4c/e9/fa/4ce9faca-6fdd-43fd-3f4b-98e4fffb68f8/AppIcon-0-0-1x_U007epad-0-1-0-85-220.png/512x512bb.jpg",
         b3=["فكرتها: ألغاز منطقية بالقطط داخل صناديق: تضع الأقراص الدوّارة وتضبط المسار حتى تصل كل قطة إلى سلّتها.",
             "بـ4.99$ على App Store بلا إعلانات، وإصدارها الأول 1.0 في 25 نوفمبر 2026 من Gaspery Limited.",
             "مستويات تتصاعد من مكتب الفرز إلى القطار البريدي والخزنة الكبرى، وإيقاع بطيء مناسب للاسترخاء."]),
    dict(sub="oss", n="bitchat mesh", cat="محادثة بلا إنترنت عبر البلوتوث",
         pl="iOS · أندرويد", pr="مجاني · مفتوح المصدر",
         why="محادثة بين من حولك بشبكة بلوتوث بلا رقم ولا بريد ولا إنترنت، صدر تحديث 1 ديسمبر 2026.",
         l="https://apps.apple.com/us/app/bitchat-mesh/id6748219622",
         src="App Store · permissionless tech, llc · إصدار 2.1.1 في 1 ديسمبر 2026",
         ic="https://is1-ssl.mzstatic.com/image/thumb/Purple211/v4/68/a8/99/68a8997f-d0c6-64b3-93db-4a0fe1be44bb/AppIcon-0-0-1x_U007ephone-0-1-85-220.png/512x512bb.jpg",
         b3=["فكرته: محادثة تعمل بلا إنترنت عن طريق شبكة بلوتوث بين الأجهزة القريبة، بلا رقم جوال ولا بريد.",
             "مجاني ومفتوح المصدر، وتقييمه 4.66 من 530 تقييمًا، وآخر إصدار 2.1.1 في 1 ديسمبر 2026.",
             "الرسائل الخاصة مشفّرة، والرسائل تُمرَّر عبر الأجهزة لتوصل أبعد، وفيه قنوات للمجموعات القريبة."]),
]

# ─────────────────────────── Windows ───────────────────────────
WINDOWS = [
    dict(sub="apps", n="Signal Desktop", cat="رسائل ومكالمات مشفّرة",
         pl="ويندوز · ماك · لينكس", pr="مجاني · مفتوح المصدر",
         why="نسخة سطح المكتب من سيجنال: مشفّرة تمامًا بلا إعلانات، وإصدار v8.36.0 في 19 نوفمبر 2026.",
         l="https://github.com/signalapp/Signal-Desktop/releases",
         src="GitHub · signalapp · إصدار v8.36.0 في 19 نوفمبر 2026",
         ic="https://avatars.githubusercontent.com/u/702459?v=4",
         b3=["فكرته: رسائل ومكالمات مشفّرة من طرف إلى طرف على سطح المكتب، تُربط بجوالك برمز QR بدل رقم جديد.",
             "إصدار v8.36.0 المنشور 19 نوفمبر 2026 على GitHub، نحو 16.7 ألف نجمة، ورخصة مفتوحة المصدر.",
             "بلا إعلانات ولا تتبع، ومكالمات فيديو جماعية، ورسائل تختفي تلقائيًا، ومزامنة مع الجوال."]),
    dict(sub="apps", n="VeraCrypt", cat="تشفير أقراص وملفات",
         pl="ويندوز · ماك · لينكس", pr="مجاني · مفتوح المصدر",
         why="أوعية مشفّرة وتشفير كامل للقرص، بديل TrueCrypt، وإصدار 1.26.31 في 2 نوفمبر 2026.",
         l="https://github.com/veracrypt/VeraCrypt/releases",
         src="GitHub · veracrypt · إصدار VeraCrypt_1.26.31 في 2 نوفمبر 2026",
         ic="https://avatars.githubusercontent.com/u/7925881?v=4",
         b3=["فكرته: تنشئ وعاءً مشفّرًا يظهر كقرص عادي، وتفتحه بكلمة سر أو ملف مفتاح، وبلا تشفير يظهر محتواه.",
             "إصدار 1.26.31 المنشور 2 نوفمبر 2026 على GitHub، نحو 12.3 ألف نجمة، مجاني ومفتوح المصدر.",
             "تشفير نظام التشغيل كاملًا، وأوعية مخفية، وتشفير أقراص خارجية، ويعمل على ويندوز وماك ولينكس."]),
    dict(sub="apps", n="OBS Studio", cat="بث وتسجيل الشاشة",
         pl="ويندوز · ماك · لينكس", pr="مجاني · مفتوح المصدر",
         why="بث مباشر وتسجيل بجودة عالية بمشاهد ومصادر، وإصدار 33.0.3 في 22 نوفمبر 2026.",
         l="https://github.com/obsproject/obs-studio/releases",
         src="GitHub · obsproject · إصدار 33.0.3 في 22 نوفمبر 2026",
         ic="https://avatars.githubusercontent.com/u/7725691?v=4",
         b3=["فكرته: تجهّز مشاهد من الشاشة والكاميرا والصوت، وتبثّها أو تسجّلها بترتيب تحرّكه بنفسك.",
             "إصدار 33.0.3 المنشور 22 نوفمبر 2026 على GitHub، نحو 80.4 ألف نجمة، مجاني ومفتوح المصدر.",
             "بث لتويتش ويوتيوب، وتسجيل بجودة عالية، وفلاتر إزالة ضوضاء الصوت، وإضافات ومؤثرات."]),
    dict(sub="apps", n="FreeCAD", cat="تصميم ثلاثي الأبعاد بارامتري",
         pl="ويندوز · ماك · لينكس", pr="مجاني · مفتوح المصدر",
         why="تصميم بالمقاسات بدل السحب، مع وحدات للعمارة والإنشاءات، وإصدار 1.1.4 في 28 سبتمبر 2026.",
         l="https://github.com/FreeCAD/FreeCAD/releases",
         src="GitHub · FreeCAD · إصدار 1.1.4 في 28 سبتمبر 2026",
         ic="https://avatars.githubusercontent.com/u/2306237?v=4",
         b3=["فكرته: ترسم المجسم وتضبط مقاساته بأرقام في القائمة، فتتحدّث كل القطاعات والمساقط تلقائيًا.",
             "إصدار 1.1.4 المنشور 28 سبتمبر 2026 على GitHub، نحو 36 ألف نجمة، مجاني ومفتوح المصدر.",
             "وحدات للعمارة والإنشاءات والتصميم الميكانيكي، وتصدير STEP وIFC، ويعمل على ويندوز وماك ولينكس."]),
    dict(sub="apps", n="draw.io Desktop", cat="مخططات وخرائط ذهنية بلا سحابة",
         pl="ويندوز · ماك · لينكس", pr="مجاني · مفتوح المصدر",
         why="مخططات احترافية تُحفظ على جهازك بلا حساب، وإصدار v32.7.4 في 17 نوفمبر 2026.",
         l="https://github.com/jgraph/drawio-desktop/releases",
         src="GitHub · jgraph · إصدار v32.7.4 في 17 نوفمبر 2026",
         ic="https://avatars.githubusercontent.com/u/1769238?v=4",
         b3=["فكرته: ترسم مخططات المشاريع والشبكات والمخططات الذهنية على سطح المكتب وتحفظها ملفًا عندك لا في السحابة.",
             "إصدار v32.7.4 المنشور 17 نوفمبر 2026 على GitHub، نحو 64.2 ألف نجمة، مجاني ومفتوح المصدر.",
             "قوالب UML وشبكات وسحابة، وتصدير PDF وSVG وPNG، وربط اختياري بـDrive وOneDrive."]),
    dict(sub="apps", n="shadPS4", cat="محاكي PlayStation 4 للكمبيوتر",
         pl="ويندوز · ماك · لينكس", pr="مجاني · مفتوح المصدر",
         why="محاكي PS4 مفتوح المصدر يتطور بسرعة، وإصدار v0.21.0 في 30 أكتوبر 2026.",
         l="https://github.com/shadps4-emu/shadPS4/releases",
         src="GitHub · shadps4-emu · إصدار v0.21.0 في 30 أكتوبر 2026",
         ic="https://avatars.githubusercontent.com/u/152868421?v=4",
         b3=["فكرته: يشغّل ألعاب PS4 على الكمبيوتر، ويحتاج ملفات النظام ونسخة لعبة تملكها أنت.",
             "إصدار v0.21.0 المنشور 30 أكتوبر 2026 على GitHub، نحو 34.4 ألف نجمة، مجاني ومفتوح المصدر.",
             "يعمل على ويندوز ولينكس وماك، والتوافق يتوسّع مع كل إصدار، ويطلب معالج رسوميات حديث."]),
]

# ─────────────────────────── Switch 2 ───────────────────────────
SWITCH2 = [
    dict(n="Moonlight Peaks – Nintendo Switch 2 Edition", pub="Marvelous (XSEED) · Little Chicken",
         date="7 يوليو 2026", d="2026-07-07", usd=39.99, g=["محاكاة حياة", "زراعة", "هادئ"],
         i="https://assets.nintendo.com/image/upload/q_auto/f_auto/store/software/switch2/70010000126913/2d0a6339cf019f1180a359f2df07b2bc333dc15c22533e08a4e240fe4ae26445",
         q="Moonlight Peaks Nintendo Switch 2",
         b3=["فكرتها: محاكاة حياة خارقة للطبيعة في بلدة صغيرة، تزرع وتصطاد وتصنع صداقات مع سكانها.",
             "39.99 دولارًا لنسخة Switch 2 على متجر Nintendo (نحو 150 ر.س)، صدرت 7 يوليو 2026 من Marvelous (XSEED).",
             "نسخة Switch 2 مخصّصة برسومات أدق وسلاسة أعلى، والنسخة العادية على Switch بـ34.99 دولارًا، والترقية بـ5 دولارات."]),
    dict(n="Culdcept BEGINS – Nintendo Switch 2 Edition", pub="neos",
         date="16 يوليو 2026", d="2026-07-16", usd=54.99, g=["أوراق", "لعبة لوح", "استراتيجية"],
         i="https://assets.nintendo.com/image/upload/q_auto/f_auto/store/software/switch2/70010000117473/9028b67e1dc635e39feb1ee6c28fcc18a33428d880f81628bffc531dc9ecbe66",
         q="Culdcept BEGINS Nintendo Switch 2",
         b3=["فكرتها: مزيج لعبة لوح وأوراق: تتحرك على الخريطة وتستدعي مخلوقات من أوراقك لتسيطر على الأراضي وتجمع الرسوم.",
             "54.99 دولارًا لنسخة Switch 2 (نحو 206 ر.س)، صدرت 16 يوليو 2026 من neos.",
             "نسخة Switch العادية بـ44.99 دولارًا، وحزمة الترقية للنسخة الجديدة بـ10 دولارات لمن عنده القديمة."]),
    dict(n="Hollow Knight – Nintendo Switch 2 Edition", pub="Team Cherry",
         date="5 فبراير 2026", d="2026-02-05", usd=15.0, g=["منصات", "استكشاف", "قتال"],
         i="https://assets.nintendo.com/image/upload/q_auto/f_auto/store/software/switch2/70010000117998/39a6c2de074a49a3328f0c4912c5a5b3d6ac071518334c8f26d5bf3c1f119513",
         q="Hollow Knight Nintendo Switch 2",
         b3=["فكرتها: تنزل في مملكة حشرات منهارة وتستكشف أنفاقها وتقاتل زعماءها وتفتح خرائط مترابطة بلا توجيه.",
             "15 دولارًا لنسخة Switch 2 (نحو 56 ر.س)، صدرت 5 فبراير 2026 من Team Cherry.",
             "حزمة الترقية من نسخة Switch مجانية (0 دولار)، ونسخة Switch 2 تعمل بدقة وإطارات أعلى."]),
    dict(n="Dispatch – Nintendo Switch 2 Edition", pub="AdHoc Studio",
         date="28 يناير 2026", d="2026-01-28", usd=29.99, g=["قصة تفاعلية", "أبطال خارقون", "اختيارات"],
         i="https://assets.nintendo.com/image/upload/q_auto/f_auto/store/software/switch2/70010000110051/fa273ddab46dfa870047000f4bc920d3d77e0f242064037971ac717416048a2d",
         q="Dispatch Nintendo Switch 2",
         b3=["فكرتها: تدير فريق أبطال خارقين من غرفة عمليات، توزّع المهام على من يناسبها وتتعامل مع نتائج اختياراتك.",
             "29.99 دولارًا لنسخة Switch 2 (نحو 112 ر.س)، صدرت 28 يناير 2026 من AdHoc Studio.",
             "حزمة الترقية من نسخة Switch مجانية، والنسخة العادية على Switch بالحجم نفسه من القصة."]),
    dict(n="Hades II – Nintendo Switch 2 Edition", pub="Supergiant Games",
         date="25 سبتمبر 2025", d="2025-09-25", usd=29.99, g=["أكشن", "روجلايك", "أساطير"],
         i="https://assets.nintendo.com/image/upload/q_auto/f_auto/store/software/switch2/70010000105526/4ea19bfcd0c389ee5d02bb0c9bbb562802c40b73eba39e1582ac057ea7f73ad4",
         q="Hades II Nintendo Switch 2",
         b3=["فكرتها: تنزل في العالم السفلي في محاولة جديدة كل مرة، وتقاتل بسلاح ساحرة وتجمع ترقيات تبقى بعد الموت.",
             "29.99 دولارًا لنسخة Switch 2 (نحو 112 ر.س)، صدرت 25 سبتمبر 2025 من Supergiant Games.",
             "حزمة الترقية من نسخة Switch مجانية، وفيه أسلحة متعددة وعلاقات مع الشخصيات تتغيّر كل محاولة."]),
]

# ─────────────────────────── PS5 ───────────────────────────
PS5 = [
    dict(n="Grand Theft Auto VI", dev="Rockstar Games", y=2026, usd=79.99, date="19 نوفمبر 2026",
         i="https://image.api.playstation.com/vulcan/ap/rnd/202606/1819/f73cd287d6bbf6a95aa5a93f5a294a2614288a00af4dcdba.png",
         note="عالم مفتوح · قصة · فايس سيتي", q="Grand Theft Auto VI PS5",
         b3=["قصتها: جيسون ولوسيا في ولاية ليونيدا ومدينة فايس سيتي، سرقة تنقلب عليهم فيدخلون مؤامرة إجرامية تمتد على الولاية.",
             "على PS5 بـ79.99 دولارًا للنسخة العادية و99.99 دولارًا لنسخة Ultimate، صدرت 19 نوفمبر 2026 من Rockstar Games.",
             "تجربة لاعب واحد، وتقييم اللاعبين 4.76 من 474,451 تقييمًا على المتجر، ونسخة PS5 Pro Enhanced."]),
    dict(n="NBA 2K27 Vice City Edition", dev="2K", y=2026, usd=79.99, date="27 نوفمبر 2026",
         i="https://image.api.playstation.com/vulcan/ap/rnd/202611/0919/8a74b63abd198a9ca07d360a6e7fb9c579c87985fb6b2e95.png",
         note="كرة سلة · نسخة خاصة · أونلاين", q="NBA 2K27 PS5",
         b3=["فكرتها: نسخة Vice City Edition من NBA 2K27، دمج بين اللعبة وأجواء فايس سيتي مع محتوى موسمي.",
             "79.99 دولارًا على PS5 (نحو 300 ر.س)، صدرت 27 نوفمبر 2026 من 2K، والنسخة متاحة حتى 15 يناير.",
             "تشمل Season 3 Pro Pass وقميص Vice City و30 تعزيز مهارة و15 تعزيز Gatorade لكل منها 5 مباريات."]),
    dict(n="Disney Dreamlight Valley — The Keepsake Sea Edition", dev="Gameloft", y=2026, usd=59.99,
         date="18 نوفمبر 2026",
         i="https://image.api.playstation.com/vulcan/ap/rnd/202611/0516/685fa5a0e7b8f83c69bb30d540cd9516d57632c39ef5339d.png",
         note="حياة ومغامرة · ديزني وبيكسار", q="Disney Dreamlight Valley PS5",
         b3=["فكرتها: تعيش في وادي ديزني: تزرع وتصطاد وتطبخ وتعيد بناء الوادي مع شخصيات ديزني وبيكسار.",
             "نسخة The Keepsake Sea Edition بـ59.99 دولارًا (نحو 225 ر.س)، صدرت 18 نوفمبر 2026 من Gameloft.",
             "نسخة مجمّعة تضم اللعبة الأساسية مع محتوى الحزمة، واللعب الفردي لا يحتاج اشتراكًا."]),
    dict(n="GrimKeep", dev="Resolution Games", y=2026, usd=14.99, date="30 نوفمبر 2026",
         i="https://image.api.playstation.com/vulcan/ap/rnd/202609/1714/43aa6173c40291baab966b2a0402ac3c687b145bd63d177b.png",
         note="روجلايت نرد · بناء مجموعات · مظلم", q="GrimKeep PS5",
         b3=["فكرتها: روجلايت مظلم تُبني فيه مجموعتك من النرد، وكل رمي يحدد ما تفعله في المعركة.",
             "14.99 دولارًا على PS5 (نحو 56 ر.س)، صدرت 30 نوفمبر 2026 من Resolution Games.",
             "تقييم اللاعبين على المتجر 4.65، والمحتوى يتغيّر مع كل محاولة لأن النرد والمجموعة يتغيّران."]),
    dict(n="Reshine", dev="Quite OK Games", y=2026, usd=11.99, date="26 نوفمبر 2026",
         i="https://image.api.playstation.com/vulcan/ap/rnd/202608/2517/289925e784e7b1c78ce2c128700e92d073821e9258248fc8.png",
         note="استرخاء · ترميم · بلا إدارة", q="Reshine PS5",
         b3=["فكرتها: تُرجع الأشياء القديمة إلى شكلها: تمسح الغبار والصدأ طبقة طبقة بأدوات مختلفة وتشاهدها تنضف.",
             "11.99 دولارًا على PS5 (نحو 45 ر.س)، صدرت 26 نوفمبر 2026 من Quite OK Games.",
             "بلا إدارة ولا مؤقت ولا ضغط، وتقييمه على المتجر 4.9، وفيه تحكّم هادئ وأدوات تتغير حسب القطعة."]),
    dict(n="Storage Hunter Simulator", dev="astragon Entertainment · Raccoons Studio", y=2026, usd=24.99,
         date="24 نوفمبر 2026",
         i="https://image.api.playstation.com/vulcan/ap/rnd/202607/2313/93858e606b83a84265db09fc40c541e0387b2ceb70098933.png",
         note="مزادات · محاكاة · تعاوني", q="Storage Hunter Simulator PS5",
         b3=["فكرتها: تزايد على مخازن مهجورة وتفتحها وتقيّم ما فيها ثم تبيعه في متجرك وتوسّع شبكة محالك.",
             "24.99 دولارًا على PS5 (نحو 94 ر.س)، صدرت 24 نوفمبر 2026 من astragon Entertainment.",
             "لعب فردي أو تعاوني حتى 4 لاعبين، و5 أحياء في عالم مفتوح، وآلاف العناصر لكل وحدة تُفتح."]),
]

# ─────────────────────────── Xbox ───────────────────────────
XBOX = [
    dict(n="Thief: The Dark Project Remastered", dev="Nightdive Studios · Atari", y=2026, usd=29.99,
         date="3 ديسمبر 2026",
         i="https://store-images.s-microsoft.com/image/apps.57898.14098910975075762.e31873c4-7726-4a38-a17f-0803893f99f9.ec09c62d-0adc-4a28-823b-96672f286e66",
         q="Thief The Dark Project Remastered Xbox", note="تسلل · إعادة إصدار · Smart Delivery",
         b3=["فكرته: إعادة إصدار للعبة التسلل الأولى من 1998: تسرق وتختبئ في الظل، وتعتمد على الضوء والصوت بدل المواجهة.",
             "29.99 دولارًا على Xbox Series X|S (نحو 112 ر.س)، تصدر 3 ديسمبر 2026 من Nightdive Studios وAtari.",
             "Smart Delivery وXbox Play Anywhere، ورسوم محدّثة مع الحفاظ على تصميم المراحل الأصلي."]),
    dict(n="Storage Hunter Simulator", dev="astragon Entertainment · Raccoons Studio", y=2026, usd=24.99,
         date="24 نوفمبر 2026",
         i="https://store-images.s-microsoft.com/image/apps.30128.13637736224047095.07a6a560-f479-4c81-bdf8-5a334c1f3ff9.f91ad824-76ef-43a1-ab61-9205b9824037",
         q="Storage Hunter Simulator Xbox", note="مزادات · محاكاة · تعاوني",
         b3=["فكرتها: مزادات مخازن مهجورة: تزايد على الوحدة وتفتحها وتقيّم ما فيها ثم تبيعه في باون شوب تملكه.",
             "24.99 دولارًا على Xbox Series X|S والكمبيوتر (نحو 94 ر.س)، صدرت 24 نوفمبر 2026 من astragon Entertainment.",
             "لعب فردي أو تعاوني حتى 4 لاعبين، و5 أحياء في عالم مفتوح، و7 مركبات بصندوق وسعة وشحن."]),
    dict(n="Cloudberry Kingdom", dev="RedoApps Ltd", y=2026, usd=14.99, date="1 ديسمبر 2026",
         i="https://store-images.s-microsoft.com/image/apps.40801.14360157125817847.cfbfcd16-241f-49fc-b0e6-73c55085b607.934d64d3-01ed-4c64-af39-473fc06f9ee1",
         q="Cloudberry Kingdom Xbox", note="منصات · صعوبة متصاعدة · عائلي",
         b3=["فكرتها: منصات ترجع بأسلوبها القديم: تقفز وتطير بالحقيبة النفاثة وتتدحرج بعجلة عبر مراحل تتغير صعوبتها.",
             "14.99 دولارًا على Xbox Series X|S (نحو 56 ر.س)، صدرت 1 ديسمبر 2026 من RedoApps Ltd.",
             "قصة بوب ضد الملك كوبلر، ومراحل تُولَّد بصعوبة متزايدة، وتحكم بسيط بثلاثة أزرار."]),
    dict(n="The Eternal Castle [REMASTERED]", dev="TFL Studios · PolyCrunch Games", y=2026, usd=14.99,
         date="1 ديسمبر 2026",
         i="https://store-images.s-microsoft.com/image/apps.44557.13511087011311866.c6559e0c-19c8-43f0-bb44-a8fd6866c2b0.0777d7f3-239f-4cab-9ae8-07c92fe887a6",
         q="The Eternal Castle Remastered Xbox", note="منصات سينمائية · أسلوب قديم · Smart Delivery",
         b3=["فكرته: إعادة بناء لأحجية منصات من 1987: شكل الألعاب القديمة بلمسة سينمائية، لكن بتحكم حديث.",
             "14.99 دولارًا على Xbox Series X|S (نحو 56 ر.س)، صدرت 1 ديسمبر 2026 من PolyCrunch Games.",
             "Smart Delivery وXbox Play Anywhere، ومشاهد بألوان محدودة وإضاءة حديثة، وإيقاع موسيقي مركّب."]),
    dict(n="Technocide", dev="Dextrous Games Oy", y=2026, usd=11.99, date="1 ديسمبر 2026",
         i="https://store-images.s-microsoft.com/image/apps.25896.13744136570095838.6da7d660-3f6f-4cf9-b0ca-afe1c23ab93c.83e11a5f-6433-478f-acf8-bb75db5a959d",
         q="Technocide Xbox", note="أكشن · أسراب درونات · Smart Delivery",
         b3=["فكرته: ذكاء اصطناعي بحثي خرج عن السيطرة وبنى مصنعًا في الفضاء، فتقاتل أسراب دروناته قبل أن توصل إمداداته.",
             "11.99 دولارًا على Xbox Series X|S (نحو 45 ر.س)، صدرت 1 ديسمبر 2026 من Dextrous Games Oy.",
             "Smart Delivery، وحملة بأسلحة تفتحها تدريجيًا، ومستويات تزيد فيها كثافة الأسراب."]),
]


def main():
    cat_path = DATA / "apps-platforms.json"
    cat = json.loads(cat_path.read_text(encoding="utf-8"))
    platforms = {p["id"]: p for p in cat["platforms"]}

    def add(platform, sub_id, items):
        for s in platforms[platform]["subs"]:
            if s["id"] == sub_id:
                cur = s.setdefault("items", [])
                names = {(x.get("n") or "").strip().lower() for x in cur}
                for it in items:
                    if (it["n"] or "").strip().lower() in names:
                        print("  موجود:", it["n"])
                        continue
                    rec = dict(it)
                    rec.pop("sub", None)
                    rec.setdefault("added", ADDED)
                    cur.append(rec)
                    names.add(it["n"].strip().lower())
                print(platform, sub_id, "->", len(cur))
                return
        raise KeyError(sub_id)

    for sub in ("apps", "games", "oss"):
        add("android", sub, [x for x in ANDROID if x["sub"] == sub])
    for sub in ("apps", "games", "oss"):
        add("ios", sub, [x for x in IOS if x["sub"] == sub])
    add("windows", "apps", WINDOWS)

    xbox = []
    for it in XBOX:
        rec = dict(it)
        rec["ad"] = ADDED
        xbox.append(rec)
    add("xbox", "games", xbox)
    cat["generated"] = ADDED
    cat_path.write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- Switch 2 / PS5 في index.html
    html = INDEX.read_text(encoding="utf-8")

    def append_arr(html, var, items):
        i = html.index("const " + var + "=")
        st = html.index("=", i) + 1
        depth = 0
        end = None
        for k in range(st, len(html)):
            c = html[k]
            if c in "[{(":
                depth += 1
            elif c in "]})":
                depth -= 1
            if depth == 0 and k > st:
                end = k + 1
                break
        cur = json.loads(html[st:end])
        names = {(x.get("n") or "").strip().lower() for x in cur}
        new = [it for it in items if it["n"].strip().lower() not in names]
        cur.extend(new)
        html = html[:st] + json.dumps(cur, ensure_ascii=False, separators=(",", ":")) + html[end:]
        return html, len(cur), len(new)

    sw_items = []
    for sp in SWITCH2:
        rec = dict(sp)
        rec["sar"] = round((sp["usd"] or 0) * SAR)
        sw_items.append(rec)
    ps_items = []
    for p in PS5:
        rec = dict(p)
        rec["sar"] = round(p["usd"] * SAR)
        ps_items.append(rec)

    html, n_sw, added_sw = append_arr(html, "SWITCH2", sw_items)
    html, n_ps, added_ps = append_arr(html, "PS5_GAMES", ps_items)
    INDEX.write_text(html, encoding="utf-8")
    print("Switch2:", n_sw, "+", added_sw, "| PS5:", n_ps, "+", added_ps)

    for fname, items in (("switch2-full.json", sw_items), ("ps5-games.json", ps_items)):
        p = DATA / fname
        lst = json.loads(p.read_text(encoding="utf-8"))
        names = {(x.get("n") or "").strip().lower() for x in lst}
        lst.extend([it for it in items if it["n"].strip().lower() not in names])
        p.write_text(json.dumps(lst, ensure_ascii=False, indent=1), encoding="utf-8")
        print(fname, len(lst))


if __name__ == "__main__":
    main()
