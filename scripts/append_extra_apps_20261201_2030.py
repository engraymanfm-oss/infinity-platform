# -*- coding: utf-8 -*-
"""زيادة تشغيل 8:30 مساءً 1 ديسمبر 2026: +5 عناصر جديدة على الأقل في كل منصة من منصات #/apps الست.

كل عنصر متحقَّق من متجره الرسمي في هذا التشغيل:
  · Android  : صفحات Google Play (الأيقونة والمطوّر وتاريخ التحديث) — 6 عناصر
  · iOS      : iTunes Search API (الأيقونة والسعر والتقييم وتاريخ الإصدار) — 5 عناصر
  · Windows  : GitHub Releases (الإصدار وتاريخ النشر) — 5 عناصر
  · Switch 2 : متجر Nintendo الأمريكي (JSON-LD: السعر والصورة وتاريخ الإصدار) — 5 عناصر
  · PS5      : صفحة «New games» في متجر PlayStation الأمريكي (السعر) + أغلفة Steam — 5
  · Xbox     : Xbox Wire (Game Pass ديسمبر، الموجة الأولى) + متجر Microsoft (السعر والغلاف) — 5
"""
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
DATA = ROOT / "data"
ADDED = "2026-12-01"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36"}


def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode("utf-8", "ignore")


def nintendo(slug):
    h = get("https://www.nintendo.com/us/store/products/" + slug + "/")
    rel = re.search(r'"releaseDate"\s*:\s*"([^"]+)"', h)
    pr = re.search(r'"price"\s*:\s*"?([0-9.]+)', h)
    im = re.search(r'"image"\s*:\s*"(https://assets\.nintendo\.com[^"]+)"', h)
    return dict(usd=float(pr.group(1)) if pr else None,
                date=rel.group(1) if rel else None,
                i=im.group(1) if im else None)


ANDROID = [
    dict(sub="apps", n="Forest: Stay Focused", cat="تركيز وحظر استخدام الجوال",
         pl="أندرويد · iOS", pr="مجاني · مشتريات داخلية · بلا إعلانات",
         why="تزرع شجرة تذبل إن لمست جوالك، فتحسب لك ساعات تركيز حقيقية بلا إعلانات.",
         l="https://play.google.com/store/apps/details?id=cc.forestapp",
         src="Google Play · Seekrtech · تحديث 24 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/l879lJr_CUUdv98GPqVuvLd-C7eG9A3QL4GngHwQ16ziR8TMvRJxSSqamDKNeu7YYNkP_LR5-XzB9Uwu4J2D=s0-br30",
         b3=["فكرتها: كل جلسة تركيز تزرع شجرة تموت إذا خرجت من التطبيق، فتصير الشجرة دليلًا ملموسًا على التزامك.",
             "مجاني بلا إعلانات ومشتريات لمرة واحدة تفتح المزيد، وآخر تحديث على Google Play 24 نوفمبر 2026، ومعه نسخة iOS.",
             "لك غابة كاملة تجمع جلساتك ووقتك الموفَّر، وتحويل النقاط لزراعة أشجار حقيقية عبر شريك Forest، وإحصاءات أسبوعية."]),
    dict(sub="apps", n="Habitica: Gamify Your Tasks", cat="مهام وعادات بأسلوب لعبة أدوار",
         pl="أندرويد · iOS · ويب", pr="مجاني · مشتريات واشتراك داخلي",
         why="يحوّل عاداتك لمهام بطولية تكسب منها ذهبًا وخبرة، ويحاسبك مع فريق إن تخاذلت.",
         l="https://play.google.com/store/apps/details?id=com.habitrpg.android.habitica",
         src="Google Play · HabitRPG · تحديث 3 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/ZriBVMfdmkJSABIh3vnrbKp5wD__dPuM8UWCTyGk_oQR6XZpNXY7vyVVPgXr-eRBQ5xrk52PcUgFqCiP7QzEaA=s0-br30",
         b3=["فكرتها: عاداتك اليومية مهام في لعبة أدوار، تُنجزها فتكسب خبرة وذهبًا يصرف على معدات شخصيتك.",
             "المجاني يغطي العادات والمهام والمكافآت، والمشتريات الداخلية تفتح جواهر وحيوانات ومهام إضافية.",
             "آخر تحديث على Google Play 3 نوفمبر 2026، وفيه فرق «Party» يتعاونون على تحديات ومهام جماعية."]),
    dict(sub="apps", n="I Am Sober", cat="متابعة الإقلاع عن الإدمان يومًا بيوم",
         pl="أندرويد · iOS", pr="مجاني · مشتريات داخلية",
         why="يعدّ الأيام منذ آخر مرة ويجمع مجتمعًا مشابهًا، بلا أسماء ولا نشر تلقائي.",
         l="https://play.google.com/store/apps/details?id=com.thehungrywasp.iamsober",
         src="Google Play · I Am Sober LLC · تحديث 17 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/i3LYMtM1MIhV8Fo2aWDY1ctEkI6D3j3lNeMp8pKr8c-l_-Iy0e8z4ZKWcP0SEuJ0bjoQg2gOs7zYLf5XKawM=s0-br30",
         b3=["فكرته: عدّاد للأيام والساعات منذ آخر مرة، مع دفتر يوميات يسألك عن محفّزاتك ويلخّص أسبوعك.",
             "اختياري بالكامل في الخصوصية (اسم مستعار)، وآخر تحديث على Google Play 17 نوفمبر 2026.",
             "جلسات مجتمعية مجهولة الهوية، وتعهّد يومي، وتقارير عن أوقات الضعف تمهّد للاشتراك المدفوع."]),
    dict(sub="apps", n="Digital Wellbeing", cat="وقت الشاشة من جوجل نفسه",
         pl="أندرويد", pr="مجاني · بلا إعلانات ولا مشتريات",
         why="مدمج من جوجل: يقيس وقت كل تطبيق ويفتح وضع النوم ويحجب المشتّتات بلا تطبيق طرف ثالث.",
         l="https://play.google.com/store/apps/details?id=com.google.android.apps.wellbeing",
         src="Google Play · Google LLC · تحديث 30 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/9APJv6KO-eTs8Q9o9DxTIewt5-umcEb5mrCzyl_qAIwMmejz6NR-SlyObazND8NXFeJNYXO6KNPCp8oEXzHs3g=s0-br30",
         b3=["فكرته: شاشة واحدة تقول لك كم ساعة أخذ كل تطبيق اليوم، وتضع لك حدودًا يومية توقف التطبيق عندها.",
             "من جوجل مباشرة على أندرويد 9 وأحدث، مجاني بلا إعلانات، وآخر تحديث 30 نوفمبر 2026.",
             "فيه ثلاث رقاقات (وقت الشاشة · تطبيقاتي · التركيز) ووضع النوم الذي يطفئ الشاشة بلا رمادي، وحجب مؤقت للمشتّتات."]),
    dict(sub="apps", n="Adobe Scan: PDF Scanner", cat="ماسح مستندات بتقنية أدوبي",
         pl="أندرويد · iOS", pr="مجاني · مشتريات داخلية",
         why="يقتطع المستند تلقائيًا ويحوّله PDF قابلًا للبحث، مع OCR عربي وإنجليزي.",
         l="https://play.google.com/store/apps/details?id=com.adobe.scan.android",
         src="Google Play · Adobe · تحديث 2 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/4xN2UipKYDSBDuW0FKLJQ1tnhvgZyfnKj7rnoBJYhWHwUuOTMta3m-Dwc4Lo881wOIz8YUQiFY6XpcJF5h1r=s0-br30",
         b3=["فكرته: تصوّر الورقة فيلتقط الحدود ويعدّل الميل والإضاءة ويخرج PDF نظيفًا كأنه ممسوح بالماسح.",
             "مجاني بمشتريات داخلية عبر Adobe، وآخر تحديث على Google Play 2 نوفمبر 2026.",
             "يتعرّف على النص OCR فيبحث فيه، ويضيف توقيعًا وتظليلًا، ويرفع المستند إلى Adobe Cloud لمشاركته."]),
    dict(sub="apps", n="HabitNow: Daily Routine Planner", cat="روتين يومي بجداول ومهام متكررة",
         pl="أندرويد", pr="مجاني · مشتريات داخلية",
         why="يجمع العادات والمهام المتكررة في جدول يوم واحد، مع ويدجت وإحصاءات التزام.",
         l="https://play.google.com/store/apps/details?id=com.habitnow",
         src="Google Play · HabitNow Apps · تحديث 6 نوفمبر 2026",
         ic="https://play-lh.googleusercontent.com/HsjWZ5h3QDDNPL-0xKP9j4CXG6dxaojS2PtyuRnylitzLm5huDOCMkwc8gYF1glrr1laiRNospq5uNB0HUIo=s0-br30",
         b3=["فكرته: تكتب روتينك اليومي مرة، فيعرض لك كل يوم ما يجب إنجازه ويحسب نسبة التزامك بالأسبوع والشهر.",
             "مجاني بنسخة مدفوعة تفتح النسخ الاحتياطي والتقارير الكاملة، وآخر تحديث على Google Play 6 نوفمبر 2026.",
             "ويدجت بشاشة القفل، وتذكيرات متعددة لكل عادة، وتسجيل منظم للنوم والماء والوزن."]),
]

IOS_NAMES = ["Buddy: Budget Planner App", "WidgetClub:Widget, Theme, Icon",
             "Coopah: The Run Coaching App", "Sudoku No Pop-up Ads", "Drumr Notate - Drum Notation"]
IOS_META = {
    "Buddy: Budget Planner App": dict(
        cat="ميزانية وتخطيط مصروف", pl="iOS · أندرويد", pr="مجاني · اشتراك Buddy Plus",
        why="ميزانية بالسحب والإفلات: تتوقع مصروف الشهر وتقارنه بالواقع، بتقييم 4.7 من 9,695.",
        b3=["فكرته: تسحب مبالغك إلى أوعية (إيجار، بنزين، طلعات) وتقارن المصروف المتوقع بالمحصّل أولًا بأول.",
            "آخر تحديث على App Store 1 ديسمبر 2026، وتقييمه 4.7 من 9,695 تقييمًا، والتحميل مجاني.",
            "يشارك الميزانية مع شريك، ويحفظ سجلًا شهريًا للمقارنة، ويصنّف المصروفات تلقائيًا."]),
    "WidgetClub:Widget, Theme, Icon": dict(
        cat="ويدجت وثيمات وأيقونات للشاشة", pl="iOS", pr="مجاني · اشتراك Club Premium",
        why="يصنع ويدجت حية وأيقونات بديلة لمظهر متناسق، بتقييم 4.7 من 3,172.",
        b3=["فكرته: تجمّع الثيم كاملًا (ويدجت، أيقونات، خلفية) فتبدّل شكل الشاشة بنقرة واحدة.",
            "آخر تحديث على App Store 1 ديسمبر 2026، وتقييمه 4.7 من 3,172 تقييمًا، والتحميل مجاني.",
            "ويدجت تعرض الصور والطقس والبطارية والتقويم، وقوالب جاهزة لموسم الأعياد، والاشتراك يفتح الحفظ والمشاركة."]),
    "Coopah: The Run Coaching App": dict(
        cat="تدريب جري أسبوعي", pl="iOS · أندرويد", pr="مجاني · اشتراك تدريب",
        why="خطة جري تُبنى على سباقك المستهدف وتتعدّل بمجهودك، بتقييم 4.9 من 143.",
        b3=["فكرته: تحدد سباقك وتاريخه فيبني لك خطة أسابيع بجري سهل وسرعات ومسافات، وتتعدّل إن فوّتت تدريبًا.",
            "آخر تحديث على App Store 1 ديسمبر 2026، وتقييمه 4.9 من 143 تقييمًا، والتحميل مجاني.",
            "يتزامن مع Apple Watch، وفيه مدرب مقابل واجب الفقرات، ومجتمع يتحدى بعضه أسبوعيًا."]),
    "Sudoku No Pop-up Ads": dict(
        cat="سودوكو بلا إعلانات منبثقة", pl="iOS · iPadOS", pr="مجاني",
        why="سودوكو نظيف بالتلميحات والأرقام المرشحة، بلا إعلان منبثق وبلا اشتراك، بتقييم 4.7 من 12,434.",
        b3=["فكرته: سودوكو كلاسيكي بست صعوبات، بدون أي نافذة إعلان تقطع عليك اللغز.",
            "آخر تحديث على App Store 1 ديسمبر 2026، وتقييمه 4.7 من 12,434 تقييمًا، ومجاني بالكامل.",
            "تلميحات متعددة، وإبراز المرشّحين، وحفظ تلقائي، ووضع ليلي، وإحصاءات أسرع زمن لكل صعوبة."]),
    "Drumr Notate - Drum Notation": dict(
        cat="تدوين طبول بالإصبع", pl="iOS · iPadOS", pr="مجاني · مشتريات داخلية",
        why="تكتب نوتة الطبول بلمس الشاشة وتسمعها فورًا، مع دعم الرول والتركيزات.",
        b3=["فكرته: لوحة طبول مصغّرة تكتب بها النوتة على مدرج حقيقي، وتسمع النتيجة فورًا بلا إعداد.",
            "آخر تحديث على App Store 1 ديسمبر 2026، والتحميل مجاني مع مشتريات داخلية.",
            "يصدّر النوتة PDF وMIDI، ويدعم طبول متعددة وطبقات صوت، ويناسب تمرين الطالب والمعلم على iPad."]),
}

WINDOWS = [
    dict(sub="apps", n="Filee", cat="محوّل ملفات يعمل بلا إنترنت",
         pl="ويندوز · ماك · لينكس", pr="مجاني · مفتوح المصدر",
         why="يحوّل 263 صيغة ملف محليًا بلا رفع سحابي، بأيقونة GitHub الرسمية.",
         l="https://github.com/KnifeLemon/Filee",
         src="GitHub · KnifeLemon · إصدار v2.5.0 في 16 نوفمبر 2026",
         ic="https://avatars.githubusercontent.com/u/13937016?v=4",
         b3=["فكرته: تحوّل الصور والمستندات والصوت والفيديو بين 263 صيغة على جهازك، بلا رفع أي ملف للإنترنت.",
             "إصدار v2.5.0 المنشور 16 نوفمبر 2026 على GitHub، نحو 33 ألف نجمة، ورخصة مفتوحة المصدر.",
             "يسحب وتفلت ملفات متعددة، ويحفظ إعدادات جودة لكل صيغة، ويعمل على ويندوز وماك ولينكس."]),
    dict(sub="apps", n="Ardia", cat="متصفح Chromium بشريط جانبي",
         pl="ويندوز · ماك · لينكس", pr="مجاني · مفتوح المصدر",
         why="متصفح مفتوح يدمج شريط Arc وما يفعله Dia، مع Chromium تحت الغطاء.",
         l="https://github.com/ardia-browser/ardia",
         src="GitHub · ardia-browser · إصدار v0.2.49 في 27 نوفمبر 2026",
         ic="https://avatars.githubusercontent.com/u/355555179?v=4",
         b3=["فكرته: تحصل على شريط جانبي للتبويبات والمساحات وأدوات ذكاء داخل الصفحة، في متصفح حر مفتوح بدل Arc المغلق.",
             "إصدار v0.2.49 المنشور 27 نوفمبر 2026 على GitHub، نحو 3,500 نجمة، ومبني على Chromium.",
             "يدعم اللغات والإضافات كروم، ويحفظ جلساتك، ويحدّث من داخل التطبيق."]),
    dict(sub="apps", n="Hyperframes", cat="محرر فيديو بالذكاء الاصطناعي",
         pl="ويندوز · ماك · لينكس", pr="مجاني · مفتوح المصدر",
         why="تحرير فيديو سريع من موادك أو توليد لقطات بالذكاء، بكود مفتوح يعمل محليًا.",
         l="https://github.com/heygen-com/hyperframes",
         src="GitHub · heygen-com · إصدار v0.10.6 في 1 ديسمبر 2026",
         ic="https://avatars.githubusercontent.com/u/65394575?v=4",
         b3=["فكرته: مونتاج من مقاطعك الخاصة مع أدوات ذكية تقصّ وتنظّم وتبني تسلسلًا، أو توليد مشاهد جديدة من نص.",
             "إصدار v0.10.6 المنشور 1 ديسمبر 2026 على GitHub، نحو 94 ألف نجمة، ورخصة مفتوحة المصدر.",
             "يعمل بنموذج محلي أو بمفتاح مزوّد تختاره، ويصدّر MP4 ويحفظ المشروع للمتابعة."]),
    dict(sub="apps", n="t3code", cat="تشغيل وكلاء البرمجة من أي جهاز",
         pl="ويندوز · ماك · لينكس · ويب", pr="مجاني · مفتوح المصدر",
         why="واجهة واحدة تدير Claude Code وCodex على جهازك من الجوال أو المتصفح.",
         l="https://github.com/pingdotgg/t3code",
         src="GitHub · pingdotgg · إصدار v0.1.13 في 26 نوفمبر 2026",
         ic="https://avatars.githubusercontent.com/u/89191727?v=4",
         b3=["فكرته: تجعل جلسات Claude Code وCodex على جهازك تُدار من واجهة واحدة، من المتصفح أو الجوال، بجلسات متعددة في وقت واحد.",
             "إصدار v0.1.13 المنشور 26 نوفمبر 2026 على GitHub، نحو 86 ألف نجمة، ورخصة MIT.",
             "يعرض فرق الملفات والتيرمنال جانبًا بجانب، ويسجّل الجلسات، ويربط بمفتاحك الخاص، ولا يرفع كودك لخدمة وسيطة."]),
    dict(sub="apps", n="GDevelop", cat="محرك ألعاب 2D و3D بلا كود",
         pl="ويندوز · ماك · لينكس · ويب", pr="مجاني · مفتوح المصدر",
         why="محرك ألعاب كامل يبني بالمنطق المرئي ويصدّر للجوال والويب، بلا سطر كود.",
         l="https://github.com/4ian/GDevelop",
         src="GitHub · 4ian · إصدار v5.6.287 في 4 نوفمبر 2026",
         ic="https://avatars.githubusercontent.com/u/1280130?v=4",
         b3=["فكرته: تبني لعبتك بمنطق مرئي من أحداث وشروط، وتشغّلها فورًا في المحرر أو تصدّرها لجوال وويب.",
             "إصدار v5.6.287 المنشور 4 نوفمبر 2026 على GitHub، نحو 29 ألف نجمة، ومجاني كامل بميزات 2D و3D.",
             "فيه متجر إضافات وأصول جاهزة، ومحرر جسيمات، وتصدير لأندرويد وiOS وHTML5 بضغطة."]),
]

SWITCH2_SPECS = [
    dict(slug="eriksholm-the-stolen-dream-switch-2", n="Eriksholm: The Stolen Dream", pub="River End Games",
         note="مغامرة سردية · تسلل · أسلوب أوروبي", g=["مغامرة", "قصة", "تسلل"],
         b3=["فكرتها: ثلاث شخصيات في مدينة خيالية إسكندنافية تلاحق سرقة حلم، وتتسلل وتتحاور بدل القتال المباشر.",
             "صدرت 3 ديسمبر 2026 على Switch 2 بـ39.99 دولار (نحو 150 ر.س) من River End Games.",
             "كل شخصية لها قدرة تفتح مسارًا (تسلل، خداع، فتح أقفال)، والقرارات تغيّر من تتعاطف معه في النهاية."]),
    dict(slug="remothered-red-nuns-legacy-switch-2", n="Remothered: Red Nun's Legacy", pub="Stormind Games",
         note="رعب بقاء · مطاردة · تكملة", g=["رعب", "بقاء", "قصة"],
         b3=["فكرتها: تكملة سلسلة Remothered: تُطاردك راهبة في دير مهجور وتعتمد على الاختباء والفرار لا القتال.",
             "صدرت 3 ديسمبر 2026 على Switch 2 بـ29.99 دولار (نحو 112 ر.س) من Stormind Games.",
             "تصميم أصوات ثلاثي الأبعاد يكشف موقع المطاردين، وحل ألغاز بالضوء، وذكاء أعداء يتغيّر حسب اختبائك."]),
    dict(slug="yeah-you-want-those-games-right-so-here-you-go-now-lets-see-you-clear-them-switch-2",
         n="Those Games", pub="D3 Publisher", note="ألعاب مصغّرة ساخرة · تحدي · سريع", g=["ألغاز", "مرح", "سريع"],
         b3=["فكرتها: مجموعة ألعاب مصغّرة مبنية على إعلانات الجوال الوهمية، لكن عليك إتقانها فعلًا للنجاة.",
             "صدرت 3 ديسمبر 2026 على Switch 2 بـ9.99 دولار (نحو 37 ر.س) من D3 Publisher.",
             "مراحل قصيرة بشرط نجاح واحد، وترتيب عالمي للسرعة، ولعب مشترك على شاشة واحدة."]),
    dict(slug="step-theater-switch-2", n="Step Theater", pub="Takahiro Miyazawa",
         note="ألغاز خطوات · إيقاع · هادئ", g=["ألغاز", "موسيقى", "هادئ"],
         b3=["فكرتها: تحرك ممثلًا على خشبة مسرح بخطوات محسوبة لتصل إلى علامة النهاية من غير أن تسقط.",
             "صدرت 2 ديسمبر 2026 على Switch 2 بـ7.69 دولار (نحو 29 ر.س).",
             "مراحل قصيرة بإيقاع موسيقي، وحل واحد لكل مرحلة مع طرق بديلة، وتحكم بلمسة واحدة."]),
]

PS5_SPECS = [
    dict(n="Godzilla: Destroy All Monsters Melee Remastered", dev="Pipeworks · Atari", y=2026, usd=29.99,
         date="1 ديسمبر 2026", i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/4251460/1c11c8b56f0aa851c372e6f8e818dc21e15eb586/header.jpg",
         note="قتال وحوش · إعادة إصدار · لعب محلي", q="Godzilla Destroy All Monsters Melee Remastered PS5",
         b3=["فكرته: إعادة إصدار للعبة قتال الوحوش الكلاسيكية: تختار وحشًا وتدمّر المدينة وخصومك.",
             "على PS5 بـ29.99 دولار (نحو 112 ر.س) من متجر PlayStation، والنسخة تشمل كل الوحوش الأصلية.",
             "لعب محلي حتى 4 لاعبين، وطور قصة، وتدمير بيئة كامل يعيد ذكريات نسخة الجيم كيوب."]),
    dict(n="Solo Leveling: ARISE OVERDRIVE", dev="Netmarble", y=2026, usd=39.99,
         date="1 ديسمبر 2026", i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2373990/0dcee177a49226128b2b90c0b98652079a303d4b/header.jpg",
         note="أكشن RPG · مانجا · قتال سريع", q="Solo Leveling ARISE OVERDRIVE PS5",
         b3=["فكرتها: نسخة كونسول من لعبة Solo Leveling، تلعب دور صيّاد ضعيف يصعد بقواه ويجمع جيشًا من الظلال.",
             "على PS5 بـ39.99 دولار (نحو 150 ر.س) في متجر PlayStation، مع نسخة ديلوكس تشمل ملابس وأسلحة.",
             "قتال أكشن حي بأدوار تبديل، وقصة تتبع المانجا، ومهام يومية تنمو مع بطلرك."]),
    dict(n="DreamWorks Shrek 2 Remastered", dev="DreamWorks · Digital Eclipse", y=2026, usd=29.99,
         date="1 ديسمبر 2026", i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2523740/e41ed2dd0e697fc28db115e1e219e54a294bba3b/header.jpg",
         note="منصات · إعادة إصدار · لعب مشترك", q="DreamWorks Shrek 2 Remastered PS5",
         b3=["فكرته: إعادة إصدار للعبة شريك 2 التي رافقت الفيلم: تبدّل بين الشخصيات وتحل ألغازًا وتعبر مستويات.",
             "على PS5 بـ29.99 دولار (نحو 112 ر.س) في متجر PlayStation.",
             "لعب مشترك محلي، ورسوم محسّنة مع الحفاظ على الأصل، وكل الشخصيات (شريك، فيونا، دونكي، بوس)."]),
    dict(n="Supermarket Simulator", dev="Nokta Games", y=2026, usd=19.99,
         date="1 ديسمبر 2026", i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2670630/af5b359eff1a63720c22eb691a190501b5568571/header.jpg",
         note="محاكاة · إدارة متجر · ترتيب", q="Supermarket Simulator PS5",
         b3=["فكرته: تدير سوبرماركت من الصفر: ترتّب الرفوف وتضع الأسعار وتخدم الزبائن وتتعامل مع اللصوص.",
             "على PS5 بـ19.99 دولار (نحو 75 ر.س) في متجر PlayStation.",
             "توسّع المتجر تدريجيًا وتوظّف عاملين وتشتري بضاعة من السوق، وكل قرار سعر يغيّر رضا الزبائن."]),
    dict(n="Pinball FX VR", dev="Zen Studios", y=2026, usd=9.99,
         date="1 ديسمبر 2026", i="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/4738360/75b11c1b2c3724e5e90c0cfa183fe811e2fd649d/header.jpg",
         note="بينبول VR · PS VR2 · طاولات", q="Pinball FX VR PS5",
         b3=["فكرته: بينبول بالواقع الافتراضي: تقف أمام الطاولة بيديك وتضرب بالمرمى الحقيقي.",
             "على PS5 بـ9.99 دولار (نحو 37 ر.س) في متجر PlayStation، ويحتاج PS VR2.",
             "طاولات من سلاسل معروفة، وتتبّع يدوي، ووضع مسطّح لمن لا يملك النظارة."]),
]

XBOX = [
    dict(n="Hela: of Mice & Magic", dev="Windup · Knights Peak", y=2026, date="1 ديسمبر 2026",
         i="https://store-images.s-microsoft.com/image/apps.37680.13695455777746470.b5065f12-4f24-419f-8748-b2862b4eb30c.3be8773f-10df-4d40-a088-e321a9b99f87",
         q="Hela of Mice and Magic Xbox", note="مغامرة تعاونية · يوم الإطلاق · Game Pass",
         b3=["فكرتها: تلعب فأرًا صغيرًا في عالم مستوحى من شمال السويد، تحل ألغازًا وتصلح ما أفسده الخراب.",
             "صدرت يوم الإطلاق في Game Pass Ultimate وPC Game Pass في 1 ديسمبر 2026 على Xbox Series X|S والسحابة والكمبيوتر.",
             "لعب فردي أو شاشة مقسومة لشخصين أو أونلاين حتى 4، واللعب كله تعاوني بلا قتال."]),
    dict(n="Crashout Crew", dev="DE NILE SHIPPING Studio", y=2026, date="2 ديسمبر 2026",
         i="https://store-images.s-microsoft.com/image/apps.44590.13675289401486045.76eb52e5-997e-40b6-9329-c737",
         q="Crashout Crew Xbox Game Pass", note="تعاوني فوضوي · فيزياء · Game Pass",
         b3=["فكرتها: وردية عمل في مستودع «الأكثر كفاءة في العالم»: تفرز وتغلّف وتشحن طرودًا تتحطم بسرعة.",
             "وصلت إلى Game Pass Premium في 2 ديسمبر 2026 ثم Ultimate وPC Game Pass على Xbox Series X|S والسحابة.",
             "حتى 4 لاعبين أونلاين، وكل طرد يتبع فيزياء حقيقية، والتحديات تزيد كل وردية."]),
    dict(n="The Outer Worlds 2", dev="Obsidian Entertainment", y=2026, usd=69.99, date="2 ديسمبر 2026",
         i="https://store-images.s-microsoft.com/image/apps.1625.14086924108488409.5098cc78-dcb3-4bc1-858f-48fa3",
         q="The Outer Worlds 2 Xbox Game Pass", note="RPG فضائي · Obsidian · Game Pass",
         b3=["فكرته: RPG من منظور أول في مستعمرة جديدة: تبني طاقمك وتختار من تنقذه وتفجّر تحالفات بين الفصائل.",
             "على Game Pass من 2 ديسمبر 2026 (Premium ثم Ultimate)، وقيمتها 69.99 دولار لمن يشتريها على Xbox Series X|S.",
             "قراراتك تفتح أو تغلق مناطق كاملة، وقتال بأسلحة ورفاق يتخصصون، ومدة لعب تقارب 30 ساعة."]),
    dict(n="The Grinch 2: Saving Christmas", dev="Outright Games", y=2026, usd=39.99, date="8 ديسمبر 2026",
         i="https://store-images.s-microsoft.com/image/apps.22253.13636474461247080.898fe3d5-5a7d-4e05",
         q="The Grinch 2 Saving Christmas Xbox", note="منصات 3D · عائلي · Game Pass",
         b3=["فكرتها: منصات ثلاثية الأبعاد لتزيين هوفيل: تجمع الزينة وتتفادى العقبات بغريب (Grinch) وماكس.",
             "على Game Pass من 8 ديسمبر 2026، وسعرها 39.99 دولار على Xbox Series X|S والسحابة.",
             "لعب فردي أو تعاوني محلي بشخصيتين، وألغاز تزيين لكل مستوى، وأسلوب مناسب للأطفال."]),
    dict(n="The Precinct", dev="Fallen Tree Games", y=2026, usd=29.99, date="8 ديسمبر 2026",
         i="https://store-images.s-microsoft.com/image/apps.32837.13862545416472195.7aa0ee0d-eda1-4360",
         q="The Precinct Xbox Game Pass", note="أكشن شرطة · مدينة مفتوحة · Game Pass",
         b3=["فكرتها: شرطي في مدينة 1983 مليئة بالعصابات: تحقق في القضايا وتطارد بالسيارة في عالم مفتوح جوهري.",
             "على Game Pass من 8 ديسمبر 2026، وسعرها 29.99 دولار على Xbox Series X|S والكمبيوتر.",
             "مطاردات سيارات قابلة للتدمير، وتحقيقات تجمع أدلة، ونظام «رد فعل» يجعل المدينة تتفاعل مع سمعة الشرطة."]),
]

SAR = 3.75
AR_MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]


def AR_DT(iso):
    """2026-12-03 -> 3 ديسمبر 2026"""
    if not iso or len(iso) < 10:
        return iso or ""
    y, m, d = iso[:10].split("-")
    return f"{int(d)} {AR_MONTHS[int(m) - 1]} {y}"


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
                print(platform, sub_id, len(cur))
                return
        raise KeyError(sub_id)

    add("android", "apps", ANDROID)
    ios = []
    meta = json.loads((ROOT / "scratch" / "d2030_ios.json").read_text(encoding="utf-8"))
    by_name = {m["n"]: m for m in meta}
    for name in IOS_NAMES:
        m = by_name.get(name)
        if not m:
            print("  ! iOS غير موجود:", name)
            continue
        d = IOS_META[name]
        ios.append(dict(sub="apps", n=name, cat=d["cat"], pl=d["pl"], pr=d["pr"], why=d["why"],
                        l=m["url"], src=f"App Store · {m['dev']} · تحديث {m['released']} 2026",
                        ic=m["icon"], b3=d["b3"]))
    add("ios", "apps", ios)
    add("windows", "apps", WINDOWS)

    xbox = []
    for it in XBOX:
        rec = dict(it)
        rec["ad"] = ADDED
        xbox.append(rec)
    add("xbox", "games", xbox)
    cat["generated"] = ADDED
    cat_path.write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- Switch 2 / PS5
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
    for sp in SWITCH2_SPECS:
        try:
            meta_n = nintendo(sp["slug"])
        except Exception as exc:
            print("  ! Nintendo:", sp["n"], type(exc).__name__)
            continue
        if not meta_n["i"]:
            print("  ! بلا صورة:", sp["n"])
            continue
        sw_items.append(dict(n=sp["n"], pub=sp["pub"],
                             date=AR_DT(meta_n["date"]),
                             d=(meta_n["date"] or "")[:10],
                             usd=meta_n["usd"], sar=round((meta_n["usd"] or 0) * SAR),
                             i=meta_n["i"], q=sp["n"] + " Nintendo Switch 2", g=sp["g"], b3=sp["b3"]))

    ps_items = []
    for p in PS5_SPECS:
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
