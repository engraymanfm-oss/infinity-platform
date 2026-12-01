# -*- coding: utf-8 -*-
"""زيادة تشغيل 4 عصرًا 1 ديسمبر 2026: +5 عناصر جديدة على الأقل في كل منصة من منصات #/apps الست.

كل عنصر مُتحقَّق من متجره الرسمي في هذا التشغيل (1 ديسمبر 2026، 16:00 بتوقيت الرياض):
  · Android  : صفحة Google Play (الأيقونة والسعر وتاريخ التحديث) — 6 عناصر
  · iOS      : iTunes Search API (الأيقونة والسعر وتاريخ الإصدار) — 5 عناصر
  · Windows  : GitHub Releases (رقم الإصدار وتاريخ النشر) + مواقع رسمية — 5 عناصر
  · Switch 2 : متجر Nintendo الأمريكي (JSON-LD: الاسم والسعر والصورة وتاريخ الإصدار) — 5
  · PS5      : متجر PlayStation الأمريكي (السعر وتاريخ الإصدار) + أغلفة Steam — 5
  · Xbox     : Xbox Wire (Game Pass) + Steam — 5

يكتب: data/apps-platforms.json · data/switch2-full.json · data/ps5-games.json
ويضيف إلى المصفوفتين المدمجتين SWITCH2 و PS5_GAMES داخل index.html.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
DATA = ROOT / "data"
ADDED = "2026-12-01"

ANDROID = [
    dict(sub="oss", n="Grit: Habit Tracker", cat="عادات ومهام مفتوحة المصدر",
         pl="أندرويد", pr="مجاني · مفتوح المصدر · بلا إعلانات",
         why="تتبّع عادات ومهام بواجهة Material 3 وسلاسل أيام وإحصاءات، بلا حساب ولا إعلانات.",
         l="https://play.google.com/store/apps/details?id=com.shub39.grit",
         src="Google Play · shub39 · تحديث 29 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/B5h-vrNhZLzFyYn-bNk1KzP8-pOjYHDNNMecxBhRdQwOKLXe0x6NouKuf4XKdSvoPJPjyVYOz3_LsGUitOJlRQ=s0-br30",
         l2="https://github.com/shub39/Grit", l2n="GitHub",
         b3=["فكرته: تتبّع العادات والمهام في مكان واحد، بهدف يومي وسلسلة أيام تُحسب تلقائيًا.",
             "مفتوح المصدر على GitHub (shub39/Grit)، وآخر نسخة على Google Play محدّثة 29 نوفمبر 2026، مجاني بلا إعلانات.",
             "واجهة Material 3 بألوان ديناميكية، وإحصاءات أسبوعية وشهرية، وبياناتك محلية على جوالك."]),
    dict(sub="oss", n="Rethink: DNS + Firewall", cat="جدار حماية وDNS بلا روت",
         pl="أندرويد", pr="مجاني · مفتوح المصدر",
         why="يمنع التتبّع على مستوى الجهاز بقواعد لكل تطبيق، بلا روت وبلا حساب.",
         l="https://play.google.com/store/apps/details?id=com.celzero.bravedns",
         src="Google Play · Celzero · تحديث 16 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/NzmrQctmW9klpFCww8Cy1N246mX5fkDEijiXRIUR6mVJQvv09c--83MwmVi7ZBB01VSTyOAwDFC-T6k6z_nA=s0-br30",
         l2="https://github.com/celzero/rethink-app", l2n="GitHub",
         b3=["فكرته: يشتغل VPN محليًا فيصفّي طلبات الشبكة ويمنع التتبّع من غير ما تمرّ بياناتك بخادم أحد.",
             "مجاني ومفتوح المصدر (celzero/rethink-app)، وآخر تحديث على Google Play 16 نوفمبر 2026.",
             "تعطي كل تطبيق قواعده: حجب أو سماح أو تسجيل، مع سجلات حية وتصفية إعلانات ومالوير."]),
    dict(sub="apps", n="TickTick: To Do List", cat="مهام وتقويم وتذكير",
         pl="أندرويد · iOS · ويندوز · ماك · ويب", pr="مجاني · اشتراك Premium",
         why="مهام وتقويم مؤقتات وملاحظات في تطبيق واحد، مع تكرار ذكي يغطي الروتين.",
         l="https://play.google.com/store/apps/details?id=com.ticktick.task",
         src="Google Play · TickTick Limited · تحديث 27 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/cStkq8fqyxyFJc2mK1_MT8aNhsaU_Fy5cD5jd6-bsshZf-pC_WAdyR-iw7NIe99W5A2wNEXBGuzOtDorNcSSJIk=s0-br30",
         b3=["فكرته: قائمة مهام وتقويم في شاشة واحدة، تكتب المهمة وموعدها وتنسى متابعتها.",
             "المجاني يكفي للمهام والتذكير والتقويم، والاشتراك يفتح القوائم المشتركة وتقويم الأسابيع والتذكير الصوتي.",
             "آخر تحديث على Google Play 27 نوفمبر 2026، ومعه نسخ لويندوز وماك والويب تتزامن مع الجوال."]),
    dict(sub="apps", n="LifeUp: Gamify Tasks", cat="مهامك كلعبة بأدوار ومكافآت",
         pl="أندرويد", pr="4.99$ مرة واحدة · بلا اشتراك",
         why="يحوّل عاداتك ومهامك إلى لعبة: نقاط ومستويات وسوق مكافآت، ببيانات محلية بلا حساب.",
         l="https://play.google.com/store/apps/details?id=net.sarasarasa.lifeup",
         src="Google Play · LifeUp Apps · تحديث 30 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/3PcAh-2kHvqQ9-ugARRHnOmFdbYDCrb6q_NL2IP1MnvsytZvnbLOSLaIUTC3x6HDC_BYpYUvayLhlqfKFFDiMQ=s0-br30",
         b3=["فكرته: كل مهمة تنجزها تعطيك نقاطًا وخبرة، وتفتح بها مكافآت تشتريها لنفسك من سوق اللعبة.",
             "شراء مرة واحدة بـ4.99 دولار بلا اشتراك ولا إعلانات، وآخر تحديث على Google Play 30 نوفمبر 2026.",
             "فيه مهارات وسمات للبطل وإحصاءات أسبوعية، وبياناته محلية على الجهاز."]),
    dict(sub="apps", n="StayFree: Screen Time", cat="وقت الشاشة وحظر التطبيقات",
         pl="أندرويد · iOS", pr="مجاني · اشتراك Pro",
         why="يقيس وقت الشاشة لكل تطبيق ويحظره مجدولًا، بلا حساب وبلا إرسال بيانات.",
         l="https://play.google.com/store/apps/details?id=com.burockgames.timeclocker",
         src="Google Play · ST Pulse · تحديث 27 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/22tO7p_Fg39q4ygHie0WGHQiaxhbjDrG0ZcGMRJYHVoUcgK8nw51XnymZ5pM1dqhjqIw3MJ2NBhjYMqoeSyMZQ=s0-br30",
         b3=["فكرته: يعرض كم ساعة أخذها كل تطبيق اليوم وكم مرة فتحته، ويقطع عنك ما يسرق وقتك.",
             "مجاني بلا حساب ولا سيرفرات (بياناتك محلية)، وآخر تحديث على Google Play 27 نوفمبر 2026.",
             "فيه حظر مجدول وجلسات تركيز وتحدٍّ أسبوعي، والاشتراك يفتح تقارير أعمق وحجبًا متعدد التطبيقات."]),
    dict(sub="games", n="Words of Wonders", cat="لعبة كلمات من حروف دائرية",
         pl="أندرويد · iOS", pr="مجاني · إعلانات ومشتريات",
         why="كوّن كلمات من حروف حول معالم العالم، بلا مؤقّت وتعمل بلا إنترنت.",
         l="https://play.google.com/store/apps/details?id=com.fugo.wow",
         src="Google Play · Fugo Games · تحديث 27 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/AbIaYcBgzemtIlN18HxXA1pE8SEY9d2yK133iqNYw1IwKaXSoUXLt3Z-yPbfOjIN2njt5mQ6qUHSyvKZOyQaHys=s0-br30",
         b3=["فكرتها: تكوّن كلمات من حروف مرتبة حول معلم سياحي، وكل معلم يفتح مدينة جديدة.",
             "مجانية بإعلانات ومشتريات داخلية، وآخر تحديث على Google Play 27 نوفمبر 2026 من Fugo Games.",
             "بلا مؤقّت وبلا خسارة، وتحلّ المرحلة على راحتك، وتلعب بلا إنترنت."]),
]

IOS = [
    dict(sub="apps", n="Noteful: Notes & PDF", cat="ملاحظات وكتابة على PDF",
         pl="iOS · iPadOS", pr="مجاني · فتح كامل باشتراك",
         why="دفتر ملاحظات لـiPad يكتب فوق PDF ويبحث داخل الخط اليدوي، بتقييم 4.8 من 24,697.",
         l="https://apps.apple.com/us/app/noteful-notes-pdf-markup/id1587904334",
         src="App Store · Noteful Technologies · تحديث 1 ديسمبر 2026",
         ic="https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/5c/04/89/5c0489a0-0f12-cc6a-dfb8-7ef971b94bbb/AppIcon-0-0-1x_U007epad-0-1-0-P3-GLES2_U002c0-85-220.png/512x512bb.jpg",
         b3=["فكرته: تفتح المحاضرة أو العقد كـPDF وتكتب فوقه بالقلم، وتبني دفترًا بفواصل ووسوم.",
             "آخر تحديث على App Store 1 ديسمبر 2026، وتقييمه 4.8 من 24,697 تقييمًا، والتحميل مجاني.",
             "يبحث داخل الخط اليدوي، ويرفع للملاحظات إلى iCloud، ويدعم Apple Pencil بالضغط والميل."]),
    dict(sub="apps", n="Monarch: Budget & Track Money", cat="ميزانية شهرية وحسابات في شاشة",
         pl="iOS · أندرويد · ويب", pr="مجاني · اشتراك للربط البنكي",
         why="يجمع الحسابات في شاشة واحدة ويقارن مصروفك بخطة، بتقييم 4.9 من 120,819.",
         l="https://apps.apple.com/us/app/monarch-budget-track-money/id1459319842",
         src="App Store · Monarch Money · تحديث 30 نوفمبر 2026",
         ic="https://is1-ssl.mzstatic.com/image/thumb/Purple211/v4/c4/1b/f8/c41bf8cf-79f9-facf-672d-153a474ccfb5/AppIcon-Default-0-0-1x_U007epad-0-1-0-85-220.png/512x512bb.jpg",
         b3=["فكرته: ميزانية شهرية تُبنى على دخلك الحقيقي، وتصنيف تلقائي للمصروفات مع أهداف ادخار.",
             "آخر تحديث 30 نوفمبر 2026، وتقييمه 4.9 من 120,819 تقييمًا، ويشتغل على iOS وأندرويد والويب معًا.",
             "تشارك الميزانية مع شريكك أو مستشارك، وتقارن الشهر بشهور سابقة."]),
    dict(sub="apps", n="Bear: Markdown Notes", cat="كتابة وتنظيم بصيغة Markdown",
         pl="iOS · iPadOS · ماك", pr="مجاني · اشتراك Pro",
         why="محرر Markdown سريع بوسوم ومهام وربط ملاحظات، بتقييم 4.7 من 6,879.",
         l="https://apps.apple.com/us/app/bear-markdown-notes-journal/id1016366447",
         src="App Store · Shiny Frog · تحديث 30 نوفمبر 2026",
         ic="https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/54/04/37/540437fe-b71c-501e-eea2-afe151a0cbed/AppIcon-26-0-0-1x_U007epad-0-0-0-1-0-0-sRGB-85-220.png/512x512bb.jpg",
         b3=["فكرته: تحرير Markdown بلا معاناة، مع تنسيق فوري ووسوم تربط الملاحظات ببعضها.",
             "آخر تحديث 30 نوفمبر 2026، وتقييمه 4.7 من 6,879 تقييمًا، والتحميل مجاني.",
             "المجاني يكتب ويحفظ ويتزامن، والاشتراك يفتح التصدير بصيغ إضافية والمزامنة بين الأجهزة والقوالب."]),
    dict(sub="apps", n="Weather & Radar", cat="طقس ورادار أمطار مباشر",
         pl="iOS · أندرويد", pr="مجاني · إعلانات · اشتراك Pro",
         why="رادار أمطار مباشر وخريطة سحب وبرق، بتقييم 4.7 من 307,655.",
         l="https://apps.apple.com/us/app/weather-radar/id545993260",
         src="App Store · WetterOnline · تحديث 1 ديسمبر 2026",
         ic="https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/ed/c9/dd/edc9dd19-f0e1-66bb-c4a5-b72b7c5a9187/AppIcon-0-0-1x_U007epad-0-1-0-85-220.png/512x512bb.jpg",
         b3=["فكرته: تعرف وقت نزول المطر قبل ما تطلع، من رادار يتحدّث كل دقائق وحركة السحب فوق خريطتك.",
             "التطبيق من WetterOnline الألمانية، وآخر تحديث 1 ديسمبر 2026، وتقييمه 4.7 من 307,655 تقييمًا.",
             "فيه تحذيرات عواصف وبرق ونشرة ساعة بساعة، والاشتراك Pro يزيل الإعلانات ويطول التوقعات."]),
    dict(sub="games", n="Spades Plus", cat="ورق سبيدس أونلاين",
         pl="iOS · أندرويد", pr="مجاني · مشتريات داخلية",
         why="سبيدس أونلاين بغرف سريعة وأطقم NFL، بتقييم 4.7 من 188,035.",
         l="https://apps.apple.com/us/app/spades-plus-card-game/id834185106",
         src="App Store · Zynga · تحديث 1 ديسمبر 2026",
         ic="https://is1-ssl.mzstatic.com/image/thumb/Purple211/v4/bb/e3/42/bbe34247-a5b3-ae1b-895f-37282ceba8ca/AppIcon-0-0-1x_U007emarketing-0-8-0-85-220.png/512x512bb.jpg",
         b3=["فكرتها: سبيدس جماعي على طاولة أربعة، بعقود ومزادات سريعة ضد لاعبين حقيقيين.",
             "آخر تحديث على App Store 1 ديسمبر 2026 من Zynga، وتقييمه 4.7 من 188,035 تقييمًا، ومجاني.",
             "فيه طاولات خاصة وشات وبطولات، وطقم NFL مؤقت لتخصيص الورق والطاولة."]),
]

WINDOWS = [
    dict(n="QuickLook", cat="معاينة الملفات بزر المسافة",
         pl="ويندوز 10/11", pr="مجاني · مفتوح المصدر · GPL-3.0",
         why="يعطيك معاينة ملفات مثل الماك: تقف على الملف وتضغط المسافة فيُفتح بلا برنامج.",
         l="https://quicklookapp.vercel.app/", src="GitHub · QL-Win · إصدار 4.6.0 · 30 نوفمبر 2026",
         ic="https://opengraph.githubassets.com/1/QL-Win/QuickLook",
         l2="https://github.com/QL-Win/QuickLook", l2n="GitHub",
         b3=["فكرته: نفس معاينة الماك في ويندوز، تقف على الملف وتضغط مسافة فتشوف الصورة أو PDF أو الفيديو.",
             "آخر إصدار 4.6.0 نشر في 30 نوفمبر 2026 على GitHub، وحجمه صغير ويعمل من صينية النظام.",
             "يدعم الصور والفيديو والصوت وPDF والأوفيس وأرشيف ZIP، وفيه إضافات لصيغ إضافية."]),
    dict(n="Winhance", cat="ضبط ويندوز وإزالة الزوائد",
         pl="ويندوز 10/11", pr="مجاني · مفتوح المصدر",
         why="يطفئ مهام ويندوز الثقيلة ويحذف التطبيقات المسبقة ويرتّب القائمة والإعدادات بضغطة.",
         l="https://github.com/memstechtips/Winhance", src="GitHub · memstechtips · إصدار v26.11.27 · 27 نوفمبر 2026",
         ic="https://opengraph.githubassets.com/1/memstechtips/Winhance",
         l2="https://github.com/memstechtips/Winhance", l2n="GitHub",
         b3=["فكرته: أداة واحدة تجمع تفعيل الأداء وإطفاء التتبّع وحذف تطبيقات ويندوز غير المرغوبة.",
             "آخر إصدار v26.11.27 نشر 27 نوفمبر 2026، وهو مفتوح المصدر ويحتفظ بنقطة استعادة قبل أي تغيير.",
             "يرتّب قائمة ابدأ وشريط المهام، ويضبط التحديثات والخصوصية، ويعمل على ويندوز 10 و11."]),
    dict(n="KeePassXC", cat="خزنة كلمات مرور بلا سحابة",
         pl="ويندوز · ماك · لينكس", pr="مجاني · مفتوح المصدر",
         why="خزنة مشفّرة بملف على جهازك، بلا حساب ولا سحابة، ومعها إضافة للمتصفح.",
         l="https://keepassxc.org/", src="GitHub · KeePassXC · إصدار 2.8.0 · 21 أكتوبر 2026",
         ic="https://opengraph.githubassets.com/1/keepassxreboot/keepassxc",
         l2="https://github.com/keepassxreboot/keepassxc", l2n="GitHub",
         b3=["فكرته: كل كلماتك في ملف واحد مشفّر بمفتاحك، تفتحه من جهازك أو من فلاشة، بلا سيرفر ولا اشتراك.",
             "آخر إصدار 2.8.0 نشر 21 أكتوبر 2026، والبرنامج مفتوح المصدر ومجاني بالكامل.",
             "فيه مولّد كلمات وفحص تسريبات وTOTP، وإضافة للمتصفح تملأ الحقول تلقائيًا."]),
    dict(n="Ventoy", cat="فلاشة إقلاع لكل الأنظمة",
         pl="ويندوز · لينكس", pr="مجاني · مفتوح المصدر · GPL-3.0",
         why="تنسخ ملفات ISO إلى الفلاشة وتقلع منها مباشرة، بلا فورمات لكل نظام.",
         l="https://www.ventoy.net/", src="GitHub · Ventoy · إصدار 1.1.18 · 9 أكتوبر 2026",
         ic="https://opengraph.githubassets.com/1/ventoy/Ventoy",
         l2="https://github.com/ventoy/Ventoy", l2n="GitHub",
         b3=["فكرته: فلاشة واحدة تحمل ويندوز ولينكس وأدوات إنقاذ، تختار النظام من قائمة إقلاع بلا فورمات.",
             "آخر إصدار 1.1.18 نشر 9 أكتوبر 2026، والمشروع مفتوح المصدر ومجاني.",
             "يشتغل على BIOS وUEFI معًا، ويكفي تنسخ ملف ISO إلى الفلاشة وتقلع منها."]),
    dict(n="HandBrake", cat="تحويل وضغط الفيديو",
         pl="ويندوز · ماك · لينكس", pr="مجاني · مفتوح المصدر",
         why="يحوّل الفيديو لأي مقاس ويضغطه H.265/AV1 بجودة محسوبة، مع إعدادات جاهزة للجوال.",
         l="https://handbrake.fr/", src="GitHub · HandBrake · إصدار 1.11.2 · 7 يونيو 2026",
         ic="https://opengraph.githubassets.com/1/HandBrake/HandBrake",
         l2="https://github.com/HandBrake/HandBrake", l2n="GitHub",
         b3=["فكرته: يصغّر ملفات الفيديو أو يحوّلها لصيغة تشتغل على جوالك، بجودة تختارها بنفسك.",
             "آخر إصدار 1.11.2 نشر 7 يونيو 2026، والبرنامج مفتوح المصدر ومجاني بلا إعلانات.",
             "فيه قوائم جاهزة لأجهزة معروفة، ومعالجة دفعات لكل الملفات، ودعم H.265 وAV1 وضغط الصوت."]),
]

SWITCH2 = [
    dict(n="DRAGON QUEST MONSTERS: The Withered World", pub="Square Enix", date="3 ديسمبر 2026", d="2026-12-03",
         usd=59.99, sar=225,
         i="https://assets.nintendo.com/image/upload/q_auto/f_auto/store/software/switch2/70010000111167/e43f94d70499abe451f3bc452e47d3ca85c4ba7d0d55f89a976135620c2c3e90",
         q="Dragon Quest Monsters The Withered World Nintendo Switch 2", g=["RPG", "جمع وحوش", "قصة"],
         b3=["فكرته: تجمع وحوش Dragon Quest وتربيها وتدمجها لتصنع وحشًا أقوى، في عالم أصابه الذبول.",
             "صدرت 3 ديسمبر 2026 على Switch 2 بـ59.99 دولار (حوالي 225 ريال)، والنسخة الرقمية الفاخرة 94.99 دولار تفتح اللعب 1 ديسمبر.",
             "من Square Enix، وفيها قصة كاملة وأونلاين حتى 4 لاعبين، مع تحذير المتجر من نسخة Switch 1 المنفصلة."]),
    dict(n="Monster Hunter Wilds", pub="Capcom", date="4 ديسمبر 2026", d="2026-12-04",
         usd=29.99, sar=112,
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2246340/header.jpg",
         q="Monster Hunter Wilds Nintendo Switch 2", g=["أكشن", "صيد", "عالم مفتوح"],
         b3=["فكرته: نسخة Switch 2 من Monster Hunter Wilds: تصطاد وحوشًا في عالم مفتوح يتبدّل طقسه وفصوله لحظيًا.",
             "صدرت 4 ديسمبر 2026، وسعرها 29.99 دولار بالحجز حتى 3 ديسمبر ثم 39.99 دولار (حوالي 150 ريال).",
             "لعب محلي بين جهازي Switch 2، وأونلاين مشترك مع بقية المنصات، والنسخة الذهبية 79.99 دولار."]),
    dict(n="THE ASCENT ULTIMATE EDITION", pub="Neon Giant · Curve Games", date="2 ديسمبر 2026", d="2026-12-02",
         usd=26.99, sar=101,
         i="https://assets.nintendo.com/image/upload/q_auto/f_auto/store/software/switch2/70010000123180/4a24c6ac20ad0f71e59a50baa6460d221c4c9c0860fe9792580c5812574c01fc",
         q="The Ascent Ultimate Edition Nintendo Switch 2", g=["أكشن", "شوتر", "سايبربانك"],
         b3=["فكرته: شوتر أكشن من منظور علوي في مدينة سايبربانك مزدحمة، تلعب فيه لحالك أو مع 3 أصدقاء.",
             "صدرت 2 ديسمبر 2026 على Switch 2 بـ26.99 دولار بالحجز ثم 29.99 دولار (حوالي 112 ريال).",
             "النسخة Ultimate تضم كل الإضافات ومنها Cyber Heist وChongqing Pack، وهي نفس نسخة PS5 وXbox وPC."]),
    dict(n="The Great Villainess: Strategy of Lily", pub="Ninetail", date="2 ديسمبر 2026", d="2026-12-02",
         usd=26.99, sar=101,
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2454960/header.jpg",
         q="The Great Villainess Strategy of Lily Nintendo Switch 2", g=["استراتيجية", "أدوار", "قصة"],
         b3=["فكرتها: تلعب دور الشريرة في قصة مانجا، فتعيد كتابة الأحداث بخطط ودهاء بدل أن تُهزم في النهاية.",
             "صدرت 2 ديسمبر 2026 على Switch 2 بـ26.99 دولار (حوالي 101 ريال)، ونسخة Steam بـ29.99 دولار.",
             "قتال تكتيكي بالأدوار وتشكيل جيش، مع حوارات كاملة وقرارات تفتح مسارات مختلفة."]),
    dict(n="PICROSS S CLIMAX", pub="Jupiter", date="10 ديسمبر 2026", d="2026-12-10",
         usd=24.99, sar=94,
         i="https://assets.nintendo.com/image/upload/q_auto/f_auto/store/software/switch2/70010000132363/c8acd015ef3dbe6c1cdf335cfc874522d0ac7da7d472888346a430b0d1daa977",
         q="Picross S CLIMAX Nintendo Switch 2", g=["ألغاز", "بيكسل", "منطق"],
         b3=["فكرته: ألغاز صورة ملوّنة تُحل بالمنطق وحده، تلوّن المربّعات بالأرقام وتكشف الصورة بلا تخمين.",
             "صدرت 10 ديسمبر 2026 على Switch 2 بـ24.99 دولار (حوالي 94 ريال)، وهي أحدث إصدار في سلسلة Jupiter.",
             "مئات الألغاز بأحجام مختلفة، ولعب حتى 4 لاعبين على شاشة واحدة، وموسيقى وإحصاءات تقدّم."]),
    dict(n="Yooka-Laylee and the Impossible Lair: Definitive Edition", pub="Playtonic Friends", date="15 ديسمبر 2026", d="2026-12-15",
         usd=19.99, sar=75,
         i="https://assets.nintendo.com/image/upload/q_auto/f_auto/store/software/switch2/70010000140801/c76d72d212ef0447d6f6545fb07121e542c8d8d341d82058cf653473a107a3a3",
         q="Yooka-Laylee Impossible Lair Definitive Edition Nintendo Switch 2", g=["منصات", "مغامرة", "عائلي"],
         b3=["فكرته: منصات جانبية بروح Donkey Kong Country: مستويات تتغيّر بحالة النحل في كل مرة تعيدها.",
             "النسخة Definitive صدرت 15 ديسمبر 2026 على Switch 2 بـ19.99 دولار (حوالي 75 ريال).",
             "فيها 40 مستوى وطور تحدٍّ إضافي، ورسوم محسّنة و60 إطارًا على Switch 2."]),
    dict(n="Parcel Simulator", pub="Pixelsplit", date="9 ديسمبر 2026", d="2026-12-09",
         usd=17.99, sar=67,
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2424010/1d74e48a94902c5fed4a7bf15b703e628cf4eef1/header_alt_assets_3.jpg",
         q="Parcel Simulator Nintendo Switch 2", g=["محاكاة", "تعاوني", "ترتيب"],
         b3=["فكرته: محاكي مستودع طرود: تفرز وتفحص وتغلّف وتوصّل، وكل طرد خاطئ يكلّفك.",
             "صدرت 9 ديسمبر 2026 على Switch 2 بـ17.99 دولار (حوالي 67 ريال).",
             "لعب فردي وتعاوني، وتحديات سرعة تزيد مع كل مرحلة، وتطوير معداتك بين الورديات."]),
]

PS5 = [
    dict(n="Rayman Legends Retold", dev="Ubisoft", y=2026, usd=39.99, date="3 ديسمبر 2026",
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/4084710/4fc23980ce04f33d7dc91bf38d74591ec00015cb/header.jpg",
         note="منصات · إعادة تصور · لعب جماعي محلي", q="Rayman Legends Retold PS5",
         b3=["فكرته: ريبوت لـRayman Legends برسوم جديدة ومفاجآت، ومعها Rayman Origins: Enhanced Edition كاملة هدية.",
             "صدرت 3 ديسمبر 2026 على PS5 بـ39.99 دولار، والنسخة Deluxe بـ49.99 دولار.",
             "لعب محلي حتى 4 لاعبين، ونسخة PlayStation فيها زيّ Astro Bot الحصري."]),
    dict(n="Attack on Titan 3", dev="Koei Tecmo · Omega Force", y=2026, usd=69.99, date="10 ديسمبر 2026",
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2916700/4f8050e28af7bfa290b187dda2ecf776db7b6c85/header.jpg",
         note="أكشن · هجوم العمالقة · 10 ديسمبر 2026", q="Attack on Titan 3 PS5",
         b3=["فكرته: الجزء الثالث من سلسلة هجوم العمالقة، تقاتل العمالقة بمنظومة تحوّم وأسلحة جديدة.",
             "صدرت 10 ديسمبر 2026 على PS5 بـ69.99 دولار، والنسخة الرقمية الفاخرة 89.99 دولار تفتح اللعب 7 ديسمبر.",
             "نسخة PS5 لا تضم مفتاح الوصول المبكر الخاص بالنسخ الأخرى، والأونلاين يحتاج PS Plus."]),
    dict(n="Thief: The Dark Project Remastered", dev="Nightdive Studios", y=2026, usd=29.99, date="3 ديسمبر 2026",
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/4200960/20321014a4a5a0b71c8c70648eb37eef249466b1/header.jpg",
         note="تسلل · إعادة إصدار · 1998", q="Thief The Dark Project Remastered PS5",
         b3=["فكرته: إعادة إصدار Nightdive للعبة التسلل التي بدأت النوع في 1998: تسرق وتختبئ والضوء عدوّك.",
             "صدرت 3 ديسمبر 2026 على PS5 بـ29.99 دولار، والنسخة الفاخرة 34.99 دولار.",
             "النسخة الجديدة تعيد الإضاءة والرسوم وتضيف دعم أذرع التحكم وتلمس DualSense."]),
    dict(n="Silver Palace", dev="Silver Studio · Elementa", y=2026, usd=0, date="14 ديسمبر 2026",
         i="https://play-lh.googleusercontent.com/MtgEUppacG78tdQOmd8BfkKCNmK0XsMjO1BNU-cD4hfbbBU1vnfK0Iqieblr8n6eHoG4Ipmls4pUrL1_rQFxYw=s0-br30",
         note="RPG أكشن · تحقيق · مجانية · Unreal Engine 5", q="Silver Palace PS5 Elementa",
         b3=["فكرتها: RPG تحقيق في مدينة Silvernia الخيالية، تلعب دور محقق يعيد بناء القضايا من الأدلة والشهادات.",
             "مجانية بالكامل على PS5 من 14 ديسمبر 2026، ومؤكدة من الناشر Elementa في 31 أكتوبر 2026.",
             "من تطوير Silver Studio على Unreal Engine 5، مع قتال تكتيكي وتبديل رفاق لحظيًا، والدخل من مشتريات داخلية."]),
    dict(n="DRAGON QUEST MONSTERS: The Withered World", dev="Square Enix", y=2026, usd=59.99, date="3 ديسمبر 2026",
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3681610/54837fa7088e8e51dcb4852f017cd14e3e68e6c3/header.jpg",
         note="RPG · جمع وحوش · قصة", q="Dragon Quest Monsters The Withered World PS5",
         b3=["فكرته: تجمع وحوش Dragon Quest وتربيها وتدمجها لتصنع وحشًا أقوى، في قصة جديدة على كل المنصات.",
             "صدرت 3 ديسمبر 2026 على PS5 بـ59.99 دولار، وتجربتها المجانية متاحة على المتجر الآن.",
             "أونلاين حتى 4 لاعبين ويحتاج PS Plus، ولها نسخة Digital Deluxe بـ94.99 دولار تفتح اللعب 1 ديسمبر."]),
]

XBOX = [
    dict(n="The Outlast Trials", dev="Red Barrels", y=2026, date="1 ديسمبر 2026", usd=39.99,
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1304930/e3b17cf268afa51334b63124a2fe0aef3f1d136b/header_alt_assets_4.jpg",
         q="The Outlast Trials Xbox Game Pass", note="رعب بقاء تعاوني · Game Pass · 1 ديسمبر 2026",
         b3=["فكرته: رعب بقاء تعاوني تلعب فيه موضوع تجارب شركة Murkoff في الحرب الباردة، وتهرب أكثر مما تقاتل.",
             "انضمت إلى Game Pass (Ultimate وPremium وPC) في 1 ديسمبر 2026، وسعرها 39.99 دولار لمن يشتريها.",
             "حتى 4 لاعبين أو لحالك، والنسخة على Xbox Series X|S وPC وCloud بنفس المحتوى."]),
    dict(n="Dumpster Gang", dev="Curve Games", y=2026, date="3 ديسمبر 2026",
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2870790/ce7686f0081f5fd8a4d4a66e28ef473884cd504b/header_alt_assets_0.jpg",
         q="Dumpster Gang Xbox Game Pass", note="تعاوني فوضوي · راكونات · Game Pass",
         b3=["فكرتها: عصابة راكونات تنفّذ مهام سخيفة في ساحة مفتوحة، تسرق وترمي وتتسلق الهروب من مكافح الحشرات.",
             "صدرت 3 ديسمبر 2026 على Game Pass للـPC، من Curve Games، للعب 1 إلى 4 لاعبين.",
             "اللعب كله فيزياء مرحة: كل شيء يُرفع ويُرمى ويُكسّر، والمستويات مفتوحة للعب الحر."]),
    dict(n="Nubby's Number Factory", dev="Glumberland", y=2026, date="14 ديسمبر 2026", usd=4.99,
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3191030/header.jpg",
         q="Nubby's Number Factory Xbox Game Pass", note="روج‑لايت أرقام · Game Pass · 14 ديسمبر 2026",
         b3=["فكرتها: روج‑لايت أرقام: ترمي أقراصًا وتضاعفها لتصنع أكبر رقم ممكن قبل ما ينفد دورك.",
             "سعرها 4.99 دولار، وتنضم إلى Game Pass في 14 ديسمبر 2026.",
             "جلسات قصيرة وسريعة، وكل مرة تفتح ترقيات وأرقامًا جديدة، وأسلوبها بصري بسيط على شاشة واحدة."]),
    dict(n="World of Tanks Blitz", dev="Wargaming", y=2026, date="1 ديسمبر 2026",
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/444200/bd64dd64069d31a55e803ca181f4e1b6df7c9ae5/header.jpg",
         q="World of Tanks Blitz Xbox", note="دبابات 7 ضد 7 · مجانية · Game Pass",
         b3=["فكرتها: معارك دبابات 7 ضد 7 سريعة، كل جولة دقائق، ومئات الدبابات من الحرب العالمية إلى الحديثة.",
             "مجانية بالكامل، وانضمت إلى Game Pass في 1 ديسمبر 2026 مع حزمة شهرية لمشتركي كل الباقات.",
             "الترقيات والدبابات تُفتح باللعب أو الشراء، والجولات قصيرة تناسب الجلسات السريعة."]),
    dict(n="FreeStyle Football 2", dev="JOYCITY", y=2026, date="3 ديسمبر 2026", usd=29.99,
         i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/4004820/0e131f5e9ca2918c342e8c8679341fee49b1b75e/header.jpg",
         q="FreeStyle Football 2 Xbox Game Pass", note="كرة شوارع 5 ضد 5 · Game Pass يوم الإطلاق",
         b3=["فكرتها: كرة قدم شوارع 5 ضد 5 بأدوار وشخصيات وحركات استعراضية، لا أندية ولا تراخيص.",
             "تصل 3 ديسمبر 2026 على Xbox وPC، ومجانية لمشتركي Game Pass يوم الإطلاق، وسعرها في المتاجر 29.99 دولار.",
             "تنافس أونلاين بالمراتب، والأسلوب سريع يعتمد على المهارة والتنسيق لا على المحاكاة."]),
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
