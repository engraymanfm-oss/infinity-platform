# -*- coding: utf-8 -*-
"""زيادة تشغيل 7 صباحًا 1 ديسمبر 2026: +5 عناصر جديدة في كل منصة من منصات #/apps الست.

كل عنصر مُتحقَّق من متجره الرسمي في هذا التشغيل:
  · Android  : صفحة Google Play (الأيقونة والسعر) — 1 ديسمبر 2026
  · iOS      : iTunes Search API (الأيقونة والسعر وتاريخ الإصدار)
  · Windows  : مواقع البرامج الرسمية + GitHub (مجانية)
  · Switch 2 : متجر Nintendo الأمريكي (السعر من JSON-LD والصورة من assets.nintendo.com)
  · PS5      : أسعار متجر PlayStation المنشورة + أغلفة Steam الرسمية
  · Xbox     : Xbox Wire (Game Pass) + أغلفة Steam الرسمية

يكتب: data/apps-platforms.json · data/switch2-full.json · data/ps5-games.json
ويضيف إلى المصفوفات المدمجة SWITCH2 و PS5_GAMES داخل index.html.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
DATA = ROOT / "data"
ADDED = "2026-12-01"

ANDROID = [
    dict(sub="oss", n="Immich", cat="نسخ احتياطي للصور من جوالك لخادمك",
         pl="أندرويد · iOS", pr="مجاني · مفتوح المصدر",
         why="بديل جوجل صور تشغّله على خادمك: يرفع صور الجوال تلقائيًا ويعرف الوجوه والأماكن بلا سحابة أحد.",
         l="https://play.google.com/store/apps/details?id=app.alextran.immich",
         src="Google Play · FUTO · تحديث 18 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/4nlZIr2Np2yJ458OckbFs8FQmOpluMyLRyb8W5nt7_0GI5P7m9iOiVUQXpn5aDhj8yawSNZxxsV8sxTzCgE0l1o=s0-br30",
         b3=["تطبيق الصور المفتوح المصدر الذي تركّبه على خادمك أو NAS فتنسخ صور جوالك إليه تلقائيًا وتبقى ملكك.",
             "النسخة على Google Play ينشرها FUTO بآخر تحديث 18 نوفمبر 2026، ومجانية بلا اشتراك.",
             "فيه بحث بالوجوه والأماكن ومشاركة ألبومات، ويعمل على أندرويد وiOS من الخادم نفسه."]),
    dict(sub="oss", n="Ente Photos", cat="صور مشفّرة من الطرف للطرف",
         pl="أندرويد · iOS · سطح المكتب", pr="مجاني · خطط مدفوعة للخزن",
         why="ألبوم عائلي مشفّر بمفتاحك وحده: الخادم لا يرى صورك، ومعك 1 غيغا مجانًا أو خادمك الخاص.",
         l="https://play.google.com/store/apps/details?id=io.ente.photos",
         src="Google Play · Ente Technologies · تحديث 29 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/l4AGolaxeY9fAKWFFh1igSOmYgGA9Qt5U1uRy7NCVhdgrzv5gtm6ZhR8fKtAIvWykN0Y51bVX0TPPxNBmbsn=s0-br30",
         b3=["بديل مشفّر لجوجل صور: كل صورة تُشفَّر على جهازك قبل الرفع فلا يقدر الخادم يفتحها.",
             "نسخة Google Play محدّثة 29 نوفمبر 2026 ومجانية، والخطط المدفوعة تزيد الخزن والعائلة المشتركة.",
             "فيه كشف وجوه محلي ومشاركة ألبومات، وتقدر تشغّله على خادمك الخاص بلا رسوم."]),
    dict(sub="apps", n="Signal Private Messenger", cat="مراسلة مشفّرة بلا رقم حساب",
         pl="أندرويد · iOS · ويندوز · ماك", pr="مجاني · بلا إعلانات",
         why="مراسلة ومكالمات مشفّرة من الطرف للطرف بمؤسسة غير ربحية، ورسائلك تختفي من الخادم بعد التوصيل.",
         l="https://play.google.com/store/apps/details?id=org.thoughtcrime.securesms",
         src="Google Play · Signal Foundation · تحديث 23 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/HXEs85Okatm4_lZMmCaLFk3iXQ6_lrr00i8nsxaqBRSy6VGnsP7F50dKUfrO37Sj0nxtzSjMpKbjgWh6d0PTyEA=s0-br30",
         b3=["ماسنجر مجاني من مؤسسة غير ربحية، التشفير فيه افتراضي لكل رسالة ومكالمة بلا إعداد.",
             "آخر تحديث على Google Play 23 نوفمبر 2026، ويعمل برقم جوالك وحده بلا بريد أو اسم.",
             "فيه رسائل تختفي ونسخ احتياطي مشفّر، ونسخ رسمية لويندوز وماك ولينكس."]),
    dict(sub="apps", n="Proton Drive", cat="تخزين سحابي مشفّر بسويسرا",
         pl="أندرويد · iOS · ويندوز · ماك", pr="مجاني · خطط Proton المدفوعة",
         why="ملفاتك تُشفَّر قبل الرفع، ونسخ احتياطي تلقائي لصور الجوال من فريق Proton Mail.",
         l="https://play.google.com/store/apps/details?id=me.proton.android.drive",
         src="Google Play · Proton AG · تحديث 23 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/6JTFbU73WUQHtk4w032X2CYuKSOT6tXaVzEo3CV1sRjfTyOuVYJgMknovN25-ZdPvFsayIXa0_qrQ2a9ENuj=s0-br30",
         b3=["سحابة سويسرية تشفّر الملفات والأسماء على جهازك قبل الرفع، فحتى Proton لا تقرأها.",
             "النسخة على Google Play محدّثة 23 نوفمبر 2026 ومجانية بخزن أساسي، والزيادة باشتراك Proton.",
             "يسحب صور الجوال تلقائيًا، ويتزامن مع ويندوز وماك، ويفتح الملفات مشاركة برابط ينتهي."]),
    dict(sub="games", n="Number Tumbler", cat="لغز أرقام سريع",
         pl="أندرويد · iOS", pr="مجاني · إزالة الإعلانات بـ1.99$",
         why="لعبة أرقام من مطوّر شارك في GoldenEye وTomb Raider: طابق الرقم مع السير المتحرك قبل ما يهرب.",
         l="https://play.google.com/store/apps/details?id=com.prensoriumgames.numbertumbler",
         src="Google Play · Prensorium Games · تحديث 6 أكتوبر 2026",
         ic="https://play-lh.googleusercontent.com/BhUmi8uOat8Vh8Aax4fq-6M7NBE7k6zXExj12yiCuo122ZaC2X6p48VU1xMfF_lKV5Ioa9aUeyZydXIs-HPy=s0-br30",
         b3=["لغز سريع: دوّر الأرقام حتى يطابق العمود الأيسر ما يجي على السير المتحرك قبل نهاية الوقت.",
             "من Prensorium Games لمطوّر اشتغل على GoldenEye 007 Reloaded، ومجانية مع إعلانات.",
             "إزالة الإعلانات بـ1.99$ مرة واحدة، ولها نسخة على App Store باللعبة نفسها."]),
]

IOS = [
    dict(sub="apps", n="Misma – Grow Your Savings", cat="توفير وتحفيز بمزرعة تنمو",
         pl="iOS", pr="مجاني · اشتراك 2.99$ شهريًا",
         why="تقسّم دخلك إلى أهداف وتوفير، وكل ما التزمت بميزانيتك كبرت مزرعتك داخل التطبيق بلا سلاسل أيام تخسرها.",
         l="https://apps.apple.com/us/app/misma-grow-your-savings/id6749177293",
         src="App Store · Overstruck UG · إصدار 2 سبتمبر 2026 · 9to5Mac 28 نوفمبر 2026",
         ic="https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/ae/ed/89/aeed8979-f3f2-81af-a504-f09b297ca1cf/misma-balloon-logo-0-0-1x_U007epad-0-1-85-220.png/512x512bb.jpg",
         b3=["تطبيق توفير يلعّب الالتزام بالميزانية: تحدد أهدافًا وتوفيرًا وتكبر مزرعتك كل ما التزمت.",
             "بلا سلاسل أيام، فما تخسر شيئًا لو غبت، ومجاني بلا إعلانات على iOS 18 وأحدث.",
             "الاشتراك 2.99$ شهريًا أو 11.99$ سنويًا يفتح أهدافًا غير محدودة ويضاعف النقاط."]),
    dict(sub="apps", n="Filmlog: Movies & Theaters", cat="سجل أفلام وسينما",
         pl="iOS", pr="مجاني · شراء داخل التطبيق",
         why="دفتر أفلام شفته وتبي تشوفه، مع بحث بالدور والمواضيع وحتى الشخصيات، ورسوم متحركة مبنية على مشاهد أفلام.",
         l="https://apps.apple.com/us/app/filmlog-movies-theaters/id635642879",
         src="App Store · Simon Braun · تحديث 1 نوفمبر 2026 · Swipe 26 نوفمبر 2026",
         ic="https://is1-ssl.mzstatic.com/image/thumb/Purple211/v4/63/e4/55/63e45599-8d0d-829b-7779-058e5cbb967b/AppIcon-0-0-1x_U007epad-0-1-0-sRGB-85-220.png/512x512bb.jpg",
         b3=["سجل أفلام: تضيف كل فيلم شفته أو تبيه، وترتب قوائمك وتقيّماتك في مكان واحد.",
             "تحديث كبير في نوفمبر 2026 جاب مشغّل موسيقى الفيلم وبحثًا بدور السينما والمواضيع والشخصيات.",
             "واجهته فيها رسوم يدوية مأخوذة من مشاهد أفلام مشهورة، ومجاني مع شراء داخل التطبيق."]),
    dict(sub="apps", n="minulo: Block Reels & Shorts", cat="إسكات المقاطع القصيرة",
         pl="iOS", pr="مجاني",
         why="مو حجب كامل للسوشال: يبني لك خلاصة من منشورات أصدقائك ومتابعينك على إنستغرام ويوتيوب بدون الريلز والشورتس.",
         l="https://apps.apple.com/us/app/minulo-block-reels-shorts/id6809352229",
         src="App Store · ayumu kitabayashi · تحديث 30 نوفمبر 2026 · Swipe 26 نوفمبر 2026",
         ic="https://is1-ssl.mzstatic.com/image/thumb/Purple211/v4/63/14/94/631494da-88f6-2e80-6309-172375b4f1d2/AppIcon-0-0-1x_U007ephone-0-1-85-220.png/512x512bb.jpg",
         b3=["يخفف دوامة السكرول: تعطيه حسابك فيبني لك خلاصة بلا مقاطع قصيرة، فتتابع الناس بدون الإدمان.",
             "يشتغل مع إنستغرام ويوتيوب، ويخليك تشوف منشورات الأصدقاء والصنّاع اللي تختارهم.",
             "مجاني على App Store، وآخر تحديث في 30 نوفمبر 2026."]),
    dict(sub="apps", n="Tripod — Podcast Player", cat="بودكاست بترتيب بسيط",
         pl="iOS · Apple Watch", pr="مجاني · Plus من 2.99$",
         why="مشغّل بودكاست من مطوّر تطبيق الكاميرا Obscura: قائمة انتظار وصندوق وارد ومكتبة، وتقطيع الصمت بسلاسة، وساعة تدعمه.",
         l="https://apps.apple.com/us/app/tripod-podcast-player/id6824844745",
         src="App Store · Ben McCarthy · إصدار 11 نوفمبر 2026",
         ic="https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/e0/66/2c/e0662c33-6422-1061-0fe7-0bca196dd5f3/Tripod_-_Black-0-0-1x_U007epad-0-0-0-1-0-0-sRGB-85-220.png/512x512bb.jpg",
         b3=["مشغّل بودكاست جديد بأربع شاشات فقط: قائمة الانتظار، الصندوق الوارد، المكتبة، والبحث.",
             "يقطع الصمت بين الكلام بسلاسة، ويعرض وصف الحلقة والملاحظات والنص المكتوب.",
             "مجاني لخمس ساعات استماع، وبعدها Plus من 2.99$، وفيه تطبيق لساعة آبل."]),
    dict(sub="games", n="Number Tumbler", cat="لغز أرقام",
         pl="iOS · أندرويد", pr="مجاني · إزالة الإعلانات 1.99$",
         why="من Prensorium Games: دمج سريع بين عمود أرقام وسيور متحركة، ترفع مستوى وتعيد الكرّة بلا توقف.",
         l="https://apps.apple.com/us/app/number-tumbler/id6801471078",
         src="App Store · Prensorium Games · إصدار 9 نوفمبر 2026",
         ic="https://is1-ssl.mzstatic.com/image/thumb/Purple211/v4/5b/e3/80/5be380a8-e09f-c231-1dfc-dad742167d01/AppIcon-0-0-1x_U007emarketing-0-8-0-85-220.png/512x512bb.jpg",
         b3=["لعبة أرقام بسيطة الفكرة: خلّي العمود يطابق الرقم اللي يجي على السير المتحرك قبل ما تنتهي.",
             "الجولات قصيرة والسرعة تزيد، فتناسب دقائق الانتظار بدل السكرول.",
             "مجانية مع إعلانات، وإزالتها بـ1.99$، وصدرت في 9 نوفمبر 2026."]),
]

WINDOWS = [
    dict(n="Flow Launcher", cat="مشغّل تطبيقات وأوامر سريع", pl="ويندوز",
         pr="مجاني · مفتوح المصدر",
         why="بديل ويندوز مفتوح المصدر لـ Alfred Spotlight: تكتب حرفين فتفتح برنامجًا أو تبحث ملفات وتحسب وتنفّذ أوامر.",
         l="https://www.flowlauncher.com/", src="Flow Launcher · GitHub · مجاني",
         ic="https://github.com/Flow-Launcher.png",
         b3=["مشغّل أوامر لويندوز: تكتب اسم البرنامج أو الملف أو الحساب الحسابي فيظهر فورًا.",
             "مفتوح المصدر ومجاني، وفيه إضافات للبحث في جوجل ويوتيوب وترجمة وتشغيل سكربتات.",
             "يحل مكان أزرار البدء لكل شيء تقريبًا، وخفيف على الرام."]),
    dict(n="Espanso", cat="اختصارات نصوص في كل البرامج", pl="ويندوز · ماك · لينكس",
         pr="مجاني · مفتوح المصدر",
         why="تكتب اختصارًا قصيرًا مثل :salam فيتحول إلى نص طويل في أي حقل، مع متغيرات للتاريخ والحافظة.",
         l="https://espanso.org/", src="Espanso · GitHub · مجاني",
         ic="https://github.com/espanso.png",
         b3=["أداة استبدال نصوص تعمل في كل التطبيقات: اختصار قصير يتحول إلى جملة كاملة.",
             "مجانية ومفتوحة المصدر، وتدعم متغيرات مثل التاريخ وحافظة الحاسوب.",
             "مفيدة للردود الجاهزة والإيميلات المتكررة بصيغة عمل."]),
    dict(n="LM Studio", cat="نماذج لغوية على جهازك", pl="ويندوز · ماك · لينكس",
         pr="مجاني · للاستخدام الشخصي",
         why="تشغّل نماذج مثل Qwen وLlama وGemma على كرت الشاشة بلا إنترنت ولا حساب، مع واجهة دردشة وخادم محلي.",
         l="https://lmstudio.ai/", src="LM Studio · lmstudio.ai",
         ic="https://lmstudio.ai/assets/marketing/logo-192x192.png",
         b3=["برنامج يشغّل نماذج الذكاء الاصطناعي المفتوحة محليًا على جهازك.",
             "ينزّل النموذج من داخل البرنامج ويعرض سرعة توكنات ويشتغل بلا إنترنت.",
             "فيه خادم محلي متوافق مع OpenAI API تربط به أدواتك، ومجاني للاستخدام الشخصي."]),
    dict(n="Zed", cat="محرّر أكواد سريع بالتعاون", pl="ويندوز · ماك · لينكس",
         pr="مجاني · مفتوح المصدر",
         why="محرّر أكواد مكتوب بـRust يفتح فورًا، وفيه تعاون مباشر ومحادثة مع النموذج داخل الملف.",
         l="https://zed.dev/", src="Zed Industries · GitHub",
         ic="https://github.com/zed-industries.png",
         b3=["محرّر أكواد خفيف جدًا مكتوب بـRust، يفتح المشاريع الكبيرة بسرعة.",
             "فيه تحرير تعاوني مباشر ومساعد ذكاء اصطناعي على النص المحدد.",
             "مجاني ومفتوح المصدر، ونسخة ويندوز صارت متاحة."]),
    dict(n="Ollama", cat="تشغيل النماذج بأمر واحد", pl="ويندوز · ماك · لينكس",
         pr="مجاني · مفتوح المصدر",
         why="تنزّل نموذجًا وتشغّله بسطر واحد في الطرفية، ويخدم أدواتك على 127.0.0.1 بلا حساب.",
         l="https://ollama.com/", src="Ollama · GitHub",
         ic="https://ollama.com/public/apple-touch-icon.png",
         b3=["أسرع طريق لتشغيل نموذج محلي: الأمر ollama run يفتح دردشة فورًا.",
             "يخدم واجهة متوافقة مع OpenAI على 127.0.0.1، فتربطه بأي برنامج.",
             "مجاني ومفتوح المصدر، ويدعم نماذج الرؤية والبرمجة."]),
]

SWITCH2 = [
    dict(n="Hela: of Mice & Magic", pub="Knights Peak", date="1 ديسمبر 2026", d="2026-12-01",
         usd=29.99, sar=112,
         i="https://assets.nintendo.com/image/upload/c_fill,w_1200/q_auto/f_auto/dpr_2.0/store/software/switch2/70010000100021/29fbce2a483eff6f5994cd4b8491ff3e61afc572acd2830f537c1fcaf6f6a579",
         q="Hela of Mice and Magic Nintendo Switch 2", g=["مغامرة", "تعاوني", "عائلي"],
         b3=["فأر صغير يحمل رسالة ساحرة مريضة: تمشي في عالم شمال السويد وتفك ألغازًا وتساعد من تلقاه.",
             "مغامرة ثلاثية الأبعاد بتعاون حتى لاعبين، وصدرت 1 ديسمبر 2026 على Switch 2 بـ29.99 دولار.",
             "متاحة أيضًا على Xbox وPC، وعلى Game Pass يوم الإطلاق."]),
    dict(n="Waltz and Jam", pub="Flyway Games", date="3 ديسمبر 2026", d="2026-12-03",
         usd=24.99, sar=94,
         i="https://assets.nintendo.com/image/upload/c_fill,w_1200/q_auto/f_auto/dpr_2.0/store/software/switch2/70010000126596/226c23c0057c81fc3c157a211217cd112214529f28cb5e5a79af5e910f2e2bda",
         q="Waltz and Jam Nintendo Switch 2", g=["منصات", "موسيقى", "عائلي"],
         b3=["لعبة منصات كأنها قصة مصوّرة: تمشي في عالم ورقي وتقفز على أنغام موسيقى حية.",
             "من Flyway Games، وصدرت 3 ديسمبر 2026 على Switch 2 بـ24.99 دولار.",
             "أسلوبها هادئ وقصير، تناسب جلسة مسائية أو لعبًا مع الأطفال."]),
    dict(n="Eriksholm: The Stolen Dream", pub="River End Games", date="3 ديسمبر 2026", d="2026-12-03",
         usd=39.99, sar=150,
         i="https://assets.nintendo.com/image/upload/c_fill,w_1200/q_auto/f_auto/dpr_2.0/store/software/switch2/70010000138505/1ed5219291c9890c9204e01b0cec7c026d06d8b3108a420c3271274082ec6c0f",
         q="Eriksholm The Stolen Dream Nintendo Switch 2", g=["تسلل", "مغامرة", "قصة"],
         b3=["مدينة إسكندنافية في الثلاثينيات، وأخ يبحث عن أخيه المختفي في درب من الظلال والألغاز.",
             "تسلل أيزومتري بقصة مشوّقة، صدرت 3 ديسمبر 2026 على Switch 2 بـ39.99 دولار.",
             "النسخة الأصلية نزلت على PC وPS5 وXbox في يوليو 2025، وهذه نسخة Switch 2."]),
    dict(n="Thief: The Dark Project Remastered", pub="Nightdive Studios · Atari", date="3 ديسمبر 2026", d="2026-12-03",
         usd=29.99, sar=112,
         i="https://assets.nintendo.com/image/upload/c_fill,w_1200/q_auto/f_auto/dpr_2.0/store/software/switch2/70010000140787/d77995385355519a594e8f823ccf592fe246992f035777a17167ae926e54ad1d",
         q="Thief The Dark Project Remastered Nintendo Switch 2", g=["تسلل", "كلاسيكي", "إعادة إصدار"],
         b3=["إعادة بناء لأول لعبة تسلل في التاريخ (1998): غاريت السارق في مدينة بخارية وحراسة يقظة.",
             "Nightdive أعادت الإضاءة والموديلات والتحكم، وصدرت 3 ديسمبر 2026 على Switch 2 بـ29.99 دولار.",
             "نفس الإصدار على PS5 وXbox وPC، ويتضمن المهمات الأصلية كاملة."]),
    dict(n="Attack on Titan 3", pub="Omega Force · Koei Tecmo", date="10 ديسمبر 2026", d="2026-12-10",
         usd=69.99, sar=262,
         i="https://assets.nintendo.com/image/upload/c_fill,w_1200/q_auto/f_auto/dpr_2.0/store/software/switch2/70010000104377/ff5a2a4afa6e452b02c846bc83327edfeeac7d56c2b1155a687e4612d88afb16",
         q="Attack on Titan 3 Nintendo Switch 2", g=["أكشن", "أنمي", "قتال"],
         b3=["الجزء الثالث من سلسلة الهجوم على العمالقة: تقاتل بالمناورات ثلاثية الأبعاد على أسوار المدن.",
             "من Omega Force وKoei Tecmo، وصدرت 10 ديسمبر 2026 على Switch 2 بـ69.99 دولار.",
             "النسخة الرقمية المطوّرة بـ89.99 دولار تفتح اللعب 3 أيام قبل الإصدار في 7 ديسمبر."]),
    dict(n="Remothered: Red Nun's Legacy", pub="Stormind Games", date="3 ديسمبر 2026", d="2026-12-03",
         usd=29.99, sar=112,
         i="https://assets.nintendo.com/image/upload/c_fill,w_1200/q_auto/f_auto/dpr_2.0/store/software/switch2/70010000131092/11c2c5f8e9daa41d3c42f89bd83905f1d4d0f965f7d632dd7299fd4bacadd5d3",
         q="Remothered Red Nun's Legacy Nintendo Switch 2", g=["رعب", "بقاء", "قصة"],
         b3=["الجزء الثالث في سلسلة Remothered: راهبة حمراء وأسرار دير مهجور في قصة رعب بقاء إيطالية.",
             "صدرت 3 ديسمبر 2026 على Switch 2 بـ29.99 دولار، وهي نفس نسخة PS5 وXbox وPC.",
             "اللعب تسلل وهروب بلا أسلحة ثقيلة، والرعب نفسي أكثر من القفزات المفاجئة."]),
    dict(n="Ninja Baseball League-Man: Bases Loaded", pub="City Connection", date="9 ديسمبر 2026", d="2026-12-09",
         usd=26.99, sar=101,
         i="https://assets.nintendo.com/image/upload/c_fill,w_1200/q_auto/f_auto/dpr_2.0/store/software/switch2/70010000137909/94a98d3d2b697f3001f472ceacd7839e1cbf9dea635f912dbb43740943af7e77",
         q="Ninja Baseball League-Man Bases Loaded Nintendo Switch 2", g=["قتال", "أركيد", "لعب جماعي"],
         b3=["إعادة بناء للعبة أركيد إيريم من التسعينيات: فريق بيسبول نينجا يضرب الأشرار في ملاعب غريبة.",
             "من City Connection، وصدرت 9 ديسمبر 2026 على Switch 2 بـ26.99 دولار حتى 23 ديسمبر ثم 29.99 دولار.",
             "لعب حتى 4 لاعبين، وPink صارت قابلة للعب في هذه النسخة."]),
]

PS5 = [
    dict(n="Edge of Memories", dev="Midgar Studio · Nacon", y=2026, usd=39.99,
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2738170/d812bbb6afc42d5c3158ec8847adff93de021709/header_alt_assets_0.jpg",
         note="أكشن RPG · 3 ديسمبر 2026", q="Edge of Memories PS5",
         b3=["من مطوّري Edge of Eternity: عالم ألوانه ماء، تقاتل أعداءً محوّلين وتنقذ من تبقّى.",
             "تأجلت من 5 نوفمبر إلى 3 ديسمبر 2026، وسعرها على متجر PlayStation 39.99 دولار.",
             "نسخة Digital Deluxe بـ49.99 دولار تفتح اللعب مبكرًا من 1 ديسمبر."]),
    dict(n="Guns of Eschaton", dev="4Divinity", y=2026, usd=49.99,
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3734220/d1506ed1c83ae8b6df13c5ea86f68f6a5ec04b2f/header.jpg",
         note="تصويب وسولزلايك · غرب متوحش · 8 ديسمبر 2026", q="Guns of Eschaton PS5",
         b3=["تصويب من المنظور الأول بقواعد السولزلايك في غرب أمريكي mystical: كل طلقة تكلّفك.",
             "صدرت 8 ديسمبر 2026 على PS5 بـ49.99 دولار، ونسخة Pay to Lose بـ59.99 دولار.",
             "مشتركو PS Plus يدفعون 44.99 دولار لو حجزوا قبل الإصدار."]),
    dict(n="STAGE TOUR", dev="RedOctane", y=2026, usd=39.99,
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/4452700/7074777401ca32c928e7702567ee08c282ff7393/header.jpg",
         note="إيقاع وغيتار · 10 ديسمبر 2026", q="STAGE TOUR PS5",
         b3=["عودة RedOctane صاحبة Guitar Hero: لعبة إيقاع بغيتار وأكثر من 90 أغنية.",
             "صدرت 10 ديسمبر 2026 على PS5 بـ39.99 دولار، و35.99 دولار لمشتركي PS Plus بالحجز.",
             "تلعب حتى 4 لاعبين محليًا، واللعب أونلاين يحتاج PS Plus."]),
    dict(n="Path of Exile 2 — 1.0", dev="Grinding Gear Games", y=2026, usd=0,
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2694490/4de5b38ea6defe96eb537cc99c001075aefd94a3/header.jpg",
         note="أكشن RPG · مجانية · خروج من الوصول المبكر 11 ديسمبر 2026", q="Path of Exile 2 PS5",
         b3=["الإصدار 1.0 يخرج اللعبة من الوصول المبكر بعد سنتين، بستّ فصول وقصة كاملة.",
             "مجانية بالكامل على PS5 من 11 ديسمبر 2026، والدعم المالي عبر صناديق المظهر.",
             "مؤكدة من PlayStation Blog وGrinding Gear Games في أغسطس 2026."]),
    dict(n="FreeStyle Football 2", dev="JOYCITY", y=2026, usd=29.99,
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/4004820/0e131f5e9ca2918c342e8c8679341fee49b1b75e/header.jpg",
         note="كرة قدم شوارع 5 ضد 5 · 3 ديسمبر 2026", q="FreeStyle Football 2 PS5",
         b3=["خليفة FreeStyle Football: كرة قدم شوارع أونلاين 5 ضد 5 بحركات استعراضية وسرعة.",
             "صدرت 3 ديسمبر 2026 على PS5 بـ29.99 دولار، والنسخ الأعلى إلى 69.99 دولار.",
             "مشتركو PS Plus لهم خصم 10% بالحجز، واللعب أونلاين يحتاج الاشتراك."]),
]

XBOX = [
    dict(n="Rayman Legends Retold", dev="Ubisoft", y=2026, usd=39.99, date="3 ديسمبر 2026",
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/4084710/4fc23980ce04f33d7dc91bf38d74591ec00015cb/header.jpg",
         q="Rayman Legends Retold Xbox", note="منصات · إعادة تصور · لعب جماعي محلي",
         b3=["ريبوت لـRayman Legends برسوم جديدة ومفاجآت، ومعها Rayman Origins: Enhanced Edition كاملة هدية.",
             "صدرت 3 ديسمبر 2026 على Xbox Series X|S بـ39.99 دولار مثل نسختي PS5 وSwitch 2.",
             "لعب محلي حتى 4 لاعبين، وفيه تحديات أسبوعية ومستويات موسيقية."]),
    dict(n="Aeterna Lucis", dev="Aeternum Game Studios", y=2026, date="3 ديسمبر 2026",
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2710920/3ae36b3a33ff9071e57b1af4ed224c8caacadba8/header.jpg",
         q="Aeterna Lucis Xbox", note="أكشن مغامرة جانبية · 3 ديسمبر 2026",
         b3=["الجزء الثالث في عالم Aeterna: مغامرة جانبية بأسلوب ميترويدفينيا برسوم يدوية.",
             "صدرت 3 ديسمبر 2026 على Xbox Series X|S وPC وPS5 وSwitch.",
             "من نفس استوديو Aeterna Noctis، ويشترك معه في العالم لا في البطل."]),
    dict(n="A Game About Digging A Hole Together", dev="rokaplay", y=2026, date="4 ديسمبر 2026",
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/4018610/header.jpg",
         q="A Game About Digging A Hole Together Xbox", note="تعاوني · حفر واستكشاف · Game Pass",
         b3=["نسخة تعاونية من A Game About Digging A Hole: تحفر مع أصحابك وتلقى معادن وأسرارًا تحت البيت.",
             "صدرت 4 ديسمبر 2026 على Xbox Series X|S وPC، وهي على Game Pass يوم الإطلاق.",
             "لعبة قصيرة هادئة، مناسبة لجلسة مشتركة بلا التزام."]),
    dict(n="Luma Island", dev="Feel Free Games", y=2026, date="2 ديسمبر 2026",
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2408820/e65ffd9fbf0e49f9db54b74f795db641ae6a4aa7/header.jpg",
         q="Luma Island Xbox", note="زراعة ومغامرة · 4 لاعبين",
         b3=["جزيرة ألغاز وزراعة: تستكشف كهوفها وتزرع وتصنع، لحالك أو مع 3 من أصحابك.",
             "وصلت نسخة Xbox Series X|S في 2 ديسمبر 2026 بعد نجاحها على PC في 2024.",
             "أسلوبها هادئ وتعاوني، وتناسب من يحب Stardew Valley بعالم ألغاز."]),
    dict(n="The Falconeer: Revolution Remaster", dev="Tomas Sala · Wired Productions", y=2026, date="2 ديسمبر 2026",
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1135260/bb2be61f494965384b905307cc4803f56a1528df/header.jpg",
         q="The Falconeer Revolution Remaster Xbox", note="طيران وقتال · إعادة إصدار · 2 ديسمبر 2026",
         b3=["إعادة إصدار لـThe Falconeer: تطير على طائر عملاق وتحارب سفنًا هوائية فوق بحر مفتوح.",
             "النسخة Revolution تعيد الرسوم والإضاءة وتضيف محتوى، وصدرت 2 ديسمبر 2026 على Xbox.",
             "من تصميم Tomas Sala منفردًا، ومتاحة على Game Pass سابقًا بنسختها الأصلية."]),
]

SAR = 3.75


def main():
    cat_path = DATA / "apps-platforms.json"
    cat = json.loads(cat_path.read_text(encoding="utf-8"))
    platforms = {p["id"]: p for p in cat["platforms"]}

    def add(sub_parent, sub_id, items, extra=None):
        for s in sub_parent["subs"]:
            if s["id"] == sub_id:
                cur = s.setdefault("items", [])
                names = {x.get("n") for x in cur}
                for it in items:
                    if it["n"] in names:
                        print("  موجود مسبقًا:", it["n"])
                        continue
                    rec = dict(it)
                    rec.pop("sub", None)
                    rec.setdefault("added", ADDED)
                    if extra:
                        rec.update(extra)
                    cur.append(rec)
                    names.add(it["n"])
                return len(cur)
        raise KeyError(sub_id)

    a = platforms["android"]
    print("Android:", [add(a, "oss", [x for x in ANDROID if x["sub"] == "oss"]),
                       add(a, "apps", [x for x in ANDROID if x["sub"] == "apps"]),
                       add(a, "games", [x for x in ANDROID if x["sub"] == "games"])])
    i = platforms["ios"]
    print("iOS:", [add(i, "oss", [x for x in IOS if x["sub"] == "oss"]),
                   add(i, "apps", [x for x in IOS if x["sub"] == "apps"]),
                   add(i, "games", [x for x in IOS if x["sub"] == "games"])])
    w = platforms["windows"]
    print("Windows:", add(w, "apps", WINDOWS))
    x = platforms["xbox"]
    for it in XBOX:
        it.setdefault("ad", ADDED)
    print("Xbox:", add(x, "games", XBOX))
    cat["generated"] = ADDED
    cat_path.write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- Switch 2 / PS5: المصفوفات المدمجة + data/*.json
    html = INDEX.read_text(encoding="utf-8")

    def append_arr(html, var, items):
        i = html.index("const " + var + "=")
        st = html.index("=", i) + 1
        depth = 0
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
        names = {x.get("n") for x in cur}
        new = [it for it in items if it["n"] not in names]
        cur.extend(new)
        html = html[:st] + json.dumps(cur, ensure_ascii=False, separators=(",", ":")) + html[end:]
        return html, len(cur), len(new)

    html, n_sw, added_sw = append_arr(html, "SWITCH2", SWITCH2)
    html, n_ps, added_ps = append_arr(html, "PS5_GAMES", PS5)
    INDEX.write_text(html, encoding="utf-8")
    print("Switch2:", n_sw, "+", added_sw, "| PS5:", n_ps, "+", added_ps)

    for fname, items in (("switch2-full.json", SWITCH2), ("ps5-games.json", PS5)):
        p = DATA / fname
        lst = json.loads(p.read_text(encoding="utf-8"))
        names = {x.get("n") for x in lst}
        lst.extend([it for it in items if it["n"] not in names])
        p.write_text(json.dumps(lst, ensure_ascii=False, indent=1), encoding="utf-8")
        print(fname, len(lst))


if __name__ == "__main__":
    main()
