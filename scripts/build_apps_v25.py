#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v25 — توحيد قسم التطبيقات والألعاب في 6 منصات (Android · iOS · Windows · Switch 2 · PS5 · Xbox).

يقرأ البيانات الحالية من index.html، يرحّل APPS_DB إلى منصاته، يضيف العناصر الجديدة
الموثّقة (30 نوفمبر 2026)، ثم:
  · يكتب data/apps-platforms.json + يحدّث data/switch2-full.json وps5-games.json وandroid-games.json
  · يحقن كتالوج المنصات داخل index.html كتلة JSON مزامنة
  · يستبدل viewApps بالواجهة الجديدة (6 تبويبات ← تبويبات فرعية ← بحث ← بطاقات)
"""
import json
import re
from pathlib import Path

import esprima

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
DATA = ROOT / "data"
TODAY = "2026-11-30"
SAR = 3.75


# ---------------------------------------------------------------- قراءة الحالي
def extract_var(s: str, var: str) -> str:
    i = s.index("const " + var + "=")
    start = s.index("=", i) + 1
    depth = 0
    for k in range(start, len(s)):
        c = s[k]
        if c in "[{(":
            depth += 1
        elif c in "]})":
            depth -= 1
        if depth == 0 and k > start:
            return s[start:k + 1]
    raise ValueError(var)


def val(d):
    if not isinstance(d, dict):
        return d
    t = d["type"]
    if t == "ArrayExpression":
        return [val(x) for x in d["elements"]]
    if t == "ObjectExpression":
        out = {}
        for p in d["properties"]:
            k = p["key"].get("name") or p["key"].get("value")
            out[k] = val(p["value"])
        return out
    if t == "Literal":
        return d.get("value")
    if t == "Identifier":
        return d["name"]
    if t == "UnaryExpression":
        return -val(d["argument"])
    if t == "TemplateLiteral":
        return "".join((q.get("value") or {}).get("cooked", "") for q in d["quasis"])
    if t == "BinaryExpression":
        return val(d["left"]) + val(d["right"])
    return None


def get_var(s: str, var: str):
    node = esprima.parseScript("x=" + extract_var(s, var)).body[0].expression.toDict()
    return val(node["right"])


HTML = INDEX.read_text(encoding="utf-8")
OLD_APPS = get_var(HTML, "APPS_DB")
ITUNES = json.loads((ROOT / "scratch" / "itunes.json").read_text(encoding="utf-8"))

# تصحيحان: Streaks ليس "Do Habits"، وMonument Valley 3 نُبقيها من ustwo
ITUNES["Streaks"] = {
    "name": "Streaks",
    "price": "$5.99",
    "seller": "Crunchy Bagel Pty Ltd",
    "url": "https://apps.apple.com/us/app/streaks/id963034692",
    "icon": "https://is1-ssl.mzstatic.com/image/thumb/Purple221/v4/e5/45/49/e54549c4-3a60-e1df-3033-6deb56a97872/orange_normal-0-0-1x_U007epad-0-1-0-85-220.png/512x512bb.jpg",
}

GH = {
    "powerToys": "https://avatars.githubusercontent.com/u/6154722?v=4",
    "files": "https://avatars.githubusercontent.com/u/65931357?v=4",
    "unigetui": "https://avatars.githubusercontent.com/u/6097418?v=4",
    "sharex": "https://avatars.githubusercontent.com/u/5548736?v=4",
    "debloat": "https://avatars.githubusercontent.com/u/9938813?v=4",
    "zen": "https://avatars.githubusercontent.com/u/165225155?v=4",
    "icecubes": "https://avatars.githubusercontent.com/u/535509?v=4",
    "damus": "https://avatars.githubusercontent.com/u/104653694?v=4",
    "keepassium": "https://avatars.githubusercontent.com/u/38399598?v=4",
    "signal": "https://avatars.githubusercontent.com/u/702459?v=4",
    "element": "https://avatars.githubusercontent.com/u/13446337?v=4",
    "vlc": "https://avatars.githubusercontent.com/u/1389585?v=4",
    "obtainium": "https://avatars.githubusercontent.com/u/30463115?v=4",
    "seal": "https://avatars.githubusercontent.com/u/69683722?v=4",
    "libretube": "https://avatars.githubusercontent.com/u/96022078?v=4",
    "antennapod": "https://avatars.githubusercontent.com/u/10713470?v=4",
    "thunderbird": "https://avatars.githubusercontent.com/u/15187237?v=4",
}

# أيقونات Google Play (s128) من صفحات المتجر الرسمية
PLAY_ICON = {
    "tailscale": "https://play-lh.googleusercontent.com/s4pxmoQQZ4gfnE6p1BKau2e0fxSAKTDVItN-M4zu_9yXbDVtfF15xzgTsiaxYTVlILS5Mk45ic7TTa-PZdhM3Q=s128",
    "protonvpn": "https://play-lh.googleusercontent.com/EGR63h0hAxDiC733DHJoEp5lRAtCTjGitgD5kG20ovpVyQaacHxmR0cPMhrAf0GAow68jbywWwYPpPKckVIWJQ=s128",
    "perplexity": "https://play-lh.googleusercontent.com/vg7sPhgWiPr0L2cK_NLLcCl0mrkEmNNv7C-aUkBdIUEa-9uSnCi5x4z_3Mw0vNYWKoSVWHfgri7THMOsOZKQuA=s128",
    "balatro": "https://play-lh.googleusercontent.com/A3TixeAj-tHxxvfuIPvkPZxXGdG7c9wynmbZq0m4HSwcogS4KdLn1Ia69_xZ67hL2wwEySv2--O5f79PVYRy=s128",
    "slay": "https://play-lh.googleusercontent.com/WxZuH1cpH6aR9AwI7WjuTRgKPWvNvKabTzDhZyaWALreOpX09JqzIZWLb2JqHgS96GJKfrE4rMxm45-GSPpy=s128",
    "vampire": "https://play-lh.googleusercontent.com/zd4o5rr_xntwwppSohdJkXarNipn2TeqN8lWqVXmA6AxttvfcGqMXIRL5GbJzGp9kORU48jgig7qcKFK_bB-=s128",
    "bloons": "https://play-lh.googleusercontent.com/N2JpkxPvCZJzPhOAfEliPkIdqx7dW7bTOugKujPN4yxCKP5ybK6TGK2t4SJAMzhEwe_blzSIhLocObB1zxpOtoo=s128",
    "terraria": "https://play-lh.googleusercontent.com/47ylywbi2wh_pogL2XorXhg5HEbRDW1k_IqacSd3_2t-6sh7PIniak-k2lhTE0Y360TmO0coyJ7U_Ea_g-ym=s128",
}

PLAY = "https://play.google.com/store/apps/details?id="


def it(key, suffix=""):
    """رابط/أيقونة iTunes مع مفتاح الاسم."""
    d = ITUNES.get(key, {})
    return d.get("url", ""), d.get("icon", "")


def app(n, cat, pl, pr, why, l, src, *, ic="", lios="", l2="", l2n="", added=TODAY, b3=None):
    item = {
        "n": n, "cat": cat, "pl": pl, "pr": pr, "added": added,
        "why": why, "l": l, "src": src,
    }
    if ic:
        item["ic"] = ic
    if lios:
        item["lios"] = lios
    if l2:
        item["l2"] = l2
        item["l2n"] = l2n or "GitHub"
    if b3:
        item["b3"] = b3
    return item


# ---------------------------------------------------------------- الترحيل
# اسم البرنامج القديم ← [(منصة, قسم), ...]
MIGRATE = {
    # v25/v24/v23/v20
    "Houfy": [("android", "apps"), ("ios", "apps")],
    "Lumo Desktop": [("windows", "apps")],
    "Chatterfly": [("windows", "apps"), ("android", "apps"), ("ios", "apps")],
    "Google Antigravity": [("windows", "apps")],
    "Gemini": [("android", "apps"), ("ios", "apps")],
    "Claude": [("android", "apps"), ("ios", "apps"), ("windows", "apps")],
    "ChatGPT Work": [("windows", "apps")],
    "Z.ai Chat": [("windows", "apps")],
    "Devin Desktop": [("windows", "apps")],
    "Kimi": [("android", "apps"), ("ios", "apps"), ("windows", "apps")],
    # أندرويد — غريبة ونادرة
    "Pixel Clock": [("android", "apps")],
    "Key Launcher": [("android", "apps")],
    "Vela Maps": [("android", "oss")],
    "Bare Browser": [("android", "apps")],
    "Adaptive Theme": [("android", "apps")],
    "AI Hub": [("android", "apps")],
    "Fossify Documents": [("android", "oss")],
    "Gradient Weather": [("android", "apps")],
    "Emberr": [("android", "apps")],
    "Syncthing-Fork": [("android", "oss")],
    # أندرويد مفتوح المصدر
    "NewPipe": [("android", "oss")],
    "PipePipe": [("android", "oss")],
    "LocalSend": [("android", "oss"), ("ios", "oss"), ("windows", "apps")],
    "Joplin": [("android", "oss"), ("ios", "oss"), ("windows", "apps")],
    "Bitwarden": [("android", "oss"), ("ios", "oss")],
    "Termux": [("android", "oss")],
    "Organic Maps": [("android", "oss"), ("ios", "oss")],
    "Aegis Authenticator": [("android", "oss")],
    "Mihon": [("android", "oss")],
    "KeePassDX": [("android", "oss")],
    "F-Droid": [("android", "oss")],
    "Komi Store": [("android", "oss")],
    "android-foss": [("android", "oss")],
    # iOS
    "Callsheet": [("ios", "apps")],
    "Paste": [("ios", "apps")],
    "Flighty": [("ios", "apps")],
    "Drafts": [("ios", "apps")],
    "Carrot Weather": [("ios", "apps")],
    "DateSmith": [("ios", "apps")],
    "ElevenReader": [("ios", "apps"), ("android", "apps")],
    "Crouton": [("ios", "apps")],
    "The Human Chain Project": [("ios", "apps")],
    "World Clock Pro": [("ios", "apps")],
    # ويندوز
    "WindowSill": [("windows", "apps")],
    "Blip": [("windows", "apps"), ("android", "apps"), ("ios", "apps")],
    "MagicPods": [("windows", "apps")],
    "AppControl Manager": [("windows", "apps")],
    "PeekDesktop": [("windows", "apps")],
    "TopNotify": [("windows", "apps")],
    "Context Menu Manager": [("windows", "apps")],
    "Raycast": [("windows", "apps")],
}

# أيقونات/روابط App Store لعناصر قديمة (لتحسين البطاقة داخل iOS)
IOS_FIX = {
    "Callsheet": ("Callsheet", ""),
    "Paste": ("Paste", ""),
    "Flighty": ("Flighty", ""),
    "Drafts": ("Drafts", ""),
    "Carrot Weather": ("Carrot Weather", ""),
    "DateSmith": ("DateSmith", ""),
    "ElevenReader": ("ElevenReader", ""),
    "Crouton": ("Crouton", ""),
    "The Human Chain Project": ("The Human Chain Project", ""),
    "World Clock Pro": ("World Clock Pro", ""),
    "Houfy": ("Houfy", ""),
    "Gemini": ("Gemini", ""),
    "Claude": ("Claude", ""),
    "Kimi": ("Kimi", ""),
    "Blip": ("Blip", ""),
    "LocalSend": ("LocalSend", ""),
    "Joplin": ("Joplin", ""),
    "Bitwarden": ("Bitwarden", ""),
    "Organic Maps": ("Organic Maps", ""),
    "ElevenReader": ("ElevenReader", ""),
}
GH_FIX = {
    "NewPipe": "https://avatars.githubusercontent.com/u/22159318?v=4",
    "PipePipe": "https://avatars.githubusercontent.com/u/131221379?v=4",
    "LocalSend": "https://avatars.githubusercontent.com/u/120677616?v=4",
    "Joplin": "https://avatars.githubusercontent.com/u/1285584?v=4",
    "Bitwarden": "https://avatars.githubusercontent.com/u/15990069?v=4",
    "Termux": "https://avatars.githubusercontent.com/u/8104776?v=4",
    "Organic Maps": "https://avatars.githubusercontent.com/u/76659619?v=4",
    "Aegis Authenticator": "https://avatars.githubusercontent.com/u/47433933?v=4",
    "Mihon": "https://avatars.githubusercontent.com/u/156513628?v=4",
    "KeePassDX": "https://avatars.githubusercontent.com/u/22522604?v=4",
    "F-Droid": "https://avatars.githubusercontent.com/u/8239603?v=4",
    "Vela Maps": "https://avatars.githubusercontent.com/u/16398290?v=4",
}

# ---------------------------------------------------------------- كتالوج المنصات
CAT = {
    "android": {"label": "Android", "subs": {"oss": [], "apps": []}},
    "ios": {"label": "iOS", "subs": {"oss": [], "apps": [], "games": []}},
    "windows": {"label": "Windows", "subs": {"apps": []}},
    "xbox": {"label": "Xbox", "subs": {"games": []}},
}

seen = set()
for lst in OLD_APPS["lists"]:
    for old in lst["items"]:
        name = old["n"]
        targets = MIGRATE.get(name)
        if not targets:
            print("!! لم يُرحّل:", name)
            continue
        for plat, sub in targets:
            key = (plat, sub, name)
            if key in seen:
                continue
            seen.add(key)
            item = {k: v for k, v in old.items()}
            if plat == "ios":
                if name in IOS_FIX:
                    url, icon = it(IOS_FIX[name][0])
                    if url:
                        item["lios"] = url
                    if icon:
                        item["ic"] = icon
                if not item.get("lios"):
                    # بلا رابط App Store: نبقيه على موقعه الرسمي
                    pass
            if name in GH_FIX and not item.get("ic"):
                item["ic"] = GH_FIX[name]
            CAT[plat]["subs"][sub].append(item)

# ---------------------------------------------------------------- إضافات Android
A_OSS = CAT["android"]["subs"]["oss"]
A_OSS += [
    app("Obtainium", "تحديث التطبيقات من مصدرها", "أندرويد", "مجاني · مفتوح · GPL-3.0",
        "يثبّت تطبيقات أندرويد من صفحات إصدارات GitHub وGitLab وF-Droid ويتابع تحديثاتها بدل متجر Play.",
        "https://github.com/ImranR98/Obtainium", "GitHub", ic=GH["obtainium"], l2="https://github.com/ImranR98/Obtainium", l2n="GitHub",
        b3=[
            "إيمران رضا · 22.1 ألف نجمة على GitHub ورخصة GPL-3.0، ويعمل على أندرويد 7 فما فوق.",
            "تضيف رابط صفحة الإصدارات فيتعرّف على آخر نسخة ويحمّلها ويثبّتها، ويعرض كل تطبيق مع تحديثه المتاح.",
            "الحل لمن يريد تطبيقات لا تُنشر في Play، بلا حساب ولا تتبع، وبإشعار تحديث لكل تطبيق على حدة.",
        ]),
    app("Seal", "تنزيل فيديو وصوت", "أندرويد", "مجاني · مفتوح · GPL-3.0",
        "واجهة أندرويد لـ yt-dlp تنزّل من أكثر من 1000 موقع بصيغة MP4 أو MP3 مع الجودة والترجمة.",
        "https://github.com/JunkFood02/Seal", "GitHub", ic=GH["seal"],
        b3=[
            "جَنك فود · 31.2 ألف نجمة على GitHub، ورخصة GPL-3.0، ويُنشر أيضًا على F-Droid.",
            "يعتمد على yt-dlp فيدعم يوتيوب وأكثر من 1000 موقع، مع قوائم التشغيل والجودة العالية ودمج الترجمة في الفيديو.",
            "بلا إعلانات ولا تتبع، ويكفي أن تشارك الرابط من أي تطبيق ليبدأ التنزيل.",
        ]),
    app("LibreTube", "يوتيوب بلا إعلانات", "أندرويد", "مجاني · مفتوح · GPL-3.0",
        "واجهة يوتيوب مفتوحة تعمل عبر Piped بلا إعلانات ولا حساب ولا تتبع.",
        "https://github.com/libre-tube/LibreTube", "GitHub", ic=GH["libretube"],
        b3=[
            "فريق LibreTube · 13.1 ألف نجمة على GitHub ورخصة GPL-3.0.",
            "تشغيل مباشر وسحب الاشتراكات وقوائم التشغيل والتنزيل، مع دعم حسابات متعددة عبر Piped.",
            "بلا إعلانات ولا توصيات تتبعك، وتعمل بلا حساب Google.",
        ]),
    app("AntennaPod", "مدير بودكاست", "أندرويد", "مجاني · مفتوح · GPL-3.0",
        "أفضل مدير بودكاست مفتوح: اشتراكات RSS وتنزيل تلقائي وسرعات تشغيل وتخطي المقدمة.",
        "https://github.com/AntennaPod/AntennaPod", "GitHub", ic=GH["antennapod"],
        b3=[
            "فريق AntennaPod · 8.4 ألف نجمة على GitHub، ورخصة GPL-3.0، ويُنشر في F-Droid وGoogle Play.",
            "يبحث عن البودكاست عبر iTunes ويدعم RSS مباشرة، وينزّل الحلقات للاستماع بلا إنترنت.",
            "بلا إعلانات ولا حساب، مع سرعة تشغيل وتخطي صامت ومدير حلقات كامل.",
        ]),
    app("Thunderbird for Android", "بريد إلكتروني مفتوح", "أندرويد", "مجاني · مفتوح · Apache-2.0",
        "موزيلا ثندربيرد لجوالك: بريد متعدد الحسابات بواجهة حديثة ومفتوحة المصدر.",
        "https://github.com/thunderbird/thunderbird-android", "GitHub", ic=GH["thunderbird"],
        b3=[
            "موزيلا · الإصدار الجديد من K-9 Mail، 14.3 ألف نجمة على GitHub ورخصة Apache-2.0.",
            "يدعم IMAP وPOP3 وGmail وOutlook، مع مجلد موحّد لكل حساباتك وتشفير OpenPGP.",
            "بلا إعلانات ولا تتبع، ومتاح على Google Play وF-Droid.",
        ]),
]

A_APPS = CAT["android"]["subs"]["apps"]
A_APPS += [
    app("Tailscale", "شبكة خاصة مشفرة", "أندرويد · iOS · ويندوز · ماك · لينكس", "مجاني · خطة شخصية",
        "تشبك أجهزتك في شبكة WireGuard خاصة واحدة بلا فتح منافذ، فتصل لملفاتك وراوترك من أي مكان.",
        PLAY + "com.tailscale.ipn", "Google Play · Tailscale", ic=PLAY_ICON["tailscale"], lios=it("Tailscale")[0],
        b3=[
            "تايلسكيل إنك · تقييم 4.2 من 5 على Google Play في نوفمبر 2026، ومجاني على App Store أيضًا.",
            "يبني شبكة خاصة بين أجهزتك بمفاتيح تصدرها بنفسك، فتصل من جوالك إلى خادمك أو راوتر المنزل بلا IP ثابت ولا فتح منفذ.",
            "الخطة الشخصية مجانية لعدد محدود من المستخدمين والأجهزة، والمدفوعة للفرق والشركات.",
        ]),
    app("Proton VPN", "VPN وخصوصية", "أندرويد · iOS · ويندوز · ماك · لينكس", "مجاني · Plus مدفوع",
        "بروتون: VPN مجاني بلا إعلانات ولا سجل نشاط، بخوادم في عشرات الدول وحماية من التسريب.",
        PLAY + "ch.protonvpn.android", "Google Play · Proton", ic=PLAY_ICON["protonvpn"], lios=it("Proton VPN")[0],
        b3=[
            "بروتون إيه جي · تقييم 4.7 من 5 على Google Play، ومقرها سويسرا وتعمل بلا إعلانات ولا تتبع.",
            "نفق WireGuard وOpenVPN مع Kill Switch وحماية من تسريب DNS، وشبكة خوادم في عشرات الدول.",
            "المجاني بسرعة محدودة وخوادم أقل، وPlus يفتح كل الدول وP2P وعشرة أجهزة.",
        ]),
    app("Perplexity", "بحث بالذكاء الاصطناعي", "أندرويد · iOS", "مجاني · Pro مدفوع",
        "محرك بحث يجيبك بجواب مركّز مع المصادر المرقّمة، ويفتح لك الصفحة الأصلية لكل معلومة.",
        PLAY + "ai.perplexity.app.android", "Google Play · Perplexity", ic=PLAY_ICON["perplexity"], lios=it("Perplexity")[0],
        b3=[
            "بيربليكسيتي إيه آي · تقييم 4.6 من 5 على Google Play، ومتاح على App Store مجانًا.",
            "يجمع البحث والمساعد: سؤال متابعة، بحث صوتي، رفع ملفات وصور للسؤال عنها، ومصادر مرقّمة في كل جواب.",
            "المجاني بعدد محدود من أسئلة Pro يوميًا، وPro وMax للحساب الأسرع والنماذج الأقوى.",
        ]),
    app("Obsidian", "ملاحظات Markdown", "أندرويد · iOS · ويندوز · ماك · لينكس", "مجاني · Sync وPublish مدفوعان",
        "ملاحظاتك ملفات Markdown على جهازك، تربطها بروابط وقواعد ورسوم وتشتغل بلا إنترنت ولا حساب.",
        PLAY + "md.obsidian", "Google Play · Obsidian", ic=it("Obsidian")[1], lios=it("Obsidian")[0],
        b3=[
            "دايناليست · التطبيق مجاني على كل الأنظمة، وملاحظاتك ملفات Markdown مفتوحة تملكها بنفسك.",
            "الروابط الثنائية والقواعد والرسوم تحوّل الملاحظات إلى شبكة معرفة، مع إضافات مجتمع بالمئات.",
            "Sync للمزامنة المشفرة بين الأجهزة وPublish للنشر على الويب خدمتان اختياريتان مدفوعتان.",
        ]),
    app("Notion", "ملاحظات ومهام وقواعد بيانات", "أندرويد · iOS · ويندوز · ماك · الويب", "مجاني · Plus وBusiness",
        "مساحة عمل واحدة للملاحظات والمهام وقواعد البيانات والصفحات، مع مزامنة فورية بين أجهزتك.",
        PLAY + "notion.id", "Google Play · Notion", ic=it("Notion")[1], lios=it("Notion")[0],
        b3=[
            "نوشن لابز · الخطة الشخصية مجانية بصفحات غير محدودة للاستخدام الفردي.",
            "تطبيق الجوال يحرر ويعلّق ويرفع الملفات ويتابع المهام، ويبني قواعد بيانات وجداول من الجوال نفسه.",
            "Plus وBusiness للفرق والأذونات الكاملة والذكاء الاصطناعي المدمج.",
        ]),
]

# ---------------------------------------------------------------- إضافات Android — ألعاب
ANDROID_NEW_GAMES = [
    {"n": "Balatro", "pkg": "com.playstack.balatro.android", "i": PLAY_ICON["balatro"], "dev": "Playstack · LocalThunk",
     "price": "9.99$ · شراء مرة واحدة", "note": "بوكر روجلايك · 4.7★", "l": PLAY + "com.playstack.balatro.android",
     "ad": TODAY,
     "b3": ["Playstack · نزلت على Google Play بسعر 9.99 دولار (نحو 37 ر.س) بلا إعلانات ولا مشتريات داخلية.",
            "باني مجموعات بأوراق بوكر «غير قانونية» وجوكرات تغيّر القواعد كل جولة، وكل محاولة تختلف عن غيرها.",
            "تقييم 4.7 من 5 على Google Play · تدعم العربية · تعمل بلا إنترنت."]},
    {"n": "Slay the Spire", "pkg": "com.humble.SlayTheSpire", "i": PLAY_ICON["slay"], "dev": "Balor Games · Mega Crit",
     "price": "9.99$ · شراء مرة واحدة", "note": "باني مجموعات وروجلايك · 4.3★", "l": PLAY + "com.humble.SlayTheSpire",
     "ad": TODAY,
     "b3": ["ميغا كريت · نسخة الجوال الكاملة من لعبة بناء المجموعات الشهيرة بسعر 9.99 دولار (نحو 37 ر.س).",
            "أربع شخصيات لكل واحدة مجموعتها، وطريق صاعد بخريطة متغيّرة وآثار وأعداء زعماء في كل جولة.",
            "تقييم 4.3 من 5 على Google Play · واجهة لمس مُعاد تصميمها · تعمل بلا إنترنت."]},
    {"n": "Vampire Survivors", "pkg": "com.poncle.vampiresurvivors", "i": PLAY_ICON["vampire"], "dev": "Poncle",
     "price": "مجاني · إعلانات اختيارية ومشتريات", "note": "بقاء وأعداد هائلة · 4.4★",
     "l": PLAY + "com.poncle.vampiresurvivors", "ad": TODAY,
     "b3": ["بونكل · مجانية على Google Play مع إعلانات اختيارية ومشتريات داخلية، وتقييمها 4.4 من 5.",
            "تبقى حيًّا وسط مئات الأعداء وتجمع الأسلحة والترقيات، وكل دقيقة تصير الشاشة أكثر ازدحامًا.",
            "عشرات الشخصيات والمراحل وأسلحة تتطوّر، مع إمكانية اللعب بلا إنترنت."]},
    {"n": "Bloons TD 6", "pkg": "com.ninjakiwi.bloonstd6", "i": PLAY_ICON["bloons"], "dev": "Ninja Kiwi",
     "price": "6.99$ · شراء مرة واحدة", "note": "دفاع بالأبراج · 4.8★", "l": PLAY + "com.ninjakiwi.bloonstd6",
     "ad": TODAY,
     "b3": ["نينجا كيوي · نسخة أندرويد الكاملة بسعر 6.99 دولار (نحو 26 ر.س) مع مشتريات اختيارية للقرود والمظهر.",
            "دفاع بالأبراج: 23 خريطة وعشرات القرود بمهارات ومسارات ترقية، وموجات لا تنتهي من البالونات.",
            "تقييم 4.8 من 5 على Google Play · طور تعاوني حتى 4 لاعبين · تعمل بلا إنترنت."]},
    {"n": "Terraria", "pkg": "com.and.games505.TerrariaPaid", "i": PLAY_ICON["terraria"], "dev": "505 Games · Re-Logic",
     "price": "4.99$ · مخفّضة إلى 2.50$ الآن", "note": "بناء واستكشاف 2D · 4.5★",
     "l": PLAY + "com.and.games505.TerrariaPaid", "ad": TODAY,
     "b3": ["ري-لوجيك · النسخة الكاملة على Google Play بسعر 4.99 دولار، وهي الآن مخفّضة إلى 2.50 دولار.",
            "عالم 2D يُولّد عشوائيًا: تعدين وبناء وقتال زعماء وأكثر من 5000 عنصر، مع طور متعدد اللاعبين عبر الشبكة.",
            "تقييم 4.5 من 5 على Google Play · تحديث 1.4.4.9 هو الأخير للجوال · تعمل بلا إنترنت."]},
]

# ---------------------------------------------------------------- إضافات iOS — مفتوحة المصدر
I_OSS = CAT["ios"]["subs"]["oss"]
ios_oss = [
    ("Ice Cubes", "عميل ماستدون", "Ice Cubes", "https://github.com/Dimillian/IceCubesApp", "AGPL-3.0", "7.1",
     "توماس ريكوار · عميل ماستدون أصلي بـ SwiftUI، مفتوح المصدر برخصة AGPL-3.0.",
     "شاشة موحّدة للخط الزمني والتنبيهات والرسائل، ودعم أكثر من حساب وخوادم ماستدون المتعددة.",
     "مجاني على App Store، والكود على GitHub يسمح ببناء نسختك أو المساهمة فيه."),
    ("Damus", "عميل Nostr", "Damus", "https://github.com/damus-io/damus", "GPL-3.0", "2.2",
     "داموس · أول عميل Nostr كامل على App Store، مفتوح المصدر برخصة GPL-3.0.",
     "شبكة اجتماعية لامركزية: حسابك مفاتيح تملكها، ومنشوراتك تمر عبر المرحّلات (relays) التي تختارها.",
     "مجاني بلا إعلانات · دعم zaps بالبيتكوين عبر Lightning · الكود على GitHub."),
    ("KeePassium", "مدير كلمات مرور KeePass", "KeePassium", "https://github.com/keepassium/KeePassium", "GPL-3.0", "1.8",
     "كيباسيوم لابز · قارئ وكاتب لملفات KeePass (kdbx) على iPhone وiPad وMac.",
     "يفتح ملفك المحلي أو من iCloud/Drive/Dropbox، مع ملء تلقائي في المتصفح والتطبيقات عبر AutoFill.",
     "مجاني للاستخدام الشخصي، وPro يفتح المزامنة والتقارير الحيوية؛ الكود مفتوح على GitHub."),
    ("Signal", "مراسلة مشفرة", "Signal", "https://github.com/signalapp/Signal-iOS", "AGPL-3.0", "12.4",
     "سيجنال مسنجر · 12.4 ألف نجمة على GitHub، ورخصة AGPL-3.0، ومؤسسة غير ربحية.",
     "تشفير من الطرف إلى الطرف لكل الرسائل والمكالمات، مع اختفاء الرسائل وحماية من لقطات الشاشة.",
     "مجاني بلا إعلانات ولا تتبع، والعملاء والبروتوكول مفتوحان للمراجعة."),
    ("Element X", "Matrix مشفّر", "Element X", "https://github.com/element-hq/element-x-ios", "AGPL-3.0", "975",
     "إلمنت · الجيل الجديد من عميل Matrix على iOS، مبني بـ SwiftUI فوق matrix-rust-sdk.",
     "محادثات مشفرة من الطرف إلى الطرف، وغرف ومكالمات، وإمكانية تشغيل خادمك الخاص أو اختيار مزوّد.",
     "مفتوح المصدر برخصة AGPL-3.0 · مجاني على App Store · جزء من شبكة Matrix المفتوحة."),
    ("VLC", "مشغل وسائط", "VLC", "https://github.com/videolan/vlc-ios", "GPL-2.0", "1.3",
     "فيديو لان · مشغل وسائط مفتوح يشغّل كل الصيغ تقريبًا بلا تحويل.",
     "يدعم MKV وAVI وMP4 والترجمات والمسارات الصوتية المتعددة، ويشغّل الملفات من iCloud والويب والشبكة المحلية.",
     "مجاني بلا إعلانات ولا تتبع · الكود على GitHub تحت GPL."),
]
for name, cat, key, ghurl, lic, stars, b1, b2, b3line in ios_oss:
    url, icon = it(key)
    I_OSS.append(app(name, cat, "iOS", f"مجاني · مفتوح · {lic}", b2, url or ghurl,
                     "GitHub · App Store", ic=icon, l2=ghurl, l2n="GitHub",
                     b3=[b1, b2, b3line]))

# ---------------------------------------------------------------- إضافات iOS — تطبيقات
I_APPS = CAT["ios"]["subs"]["apps"]
ios_apps = [
    ("Things 3", "مهام وتنظيم", "Things 3", "6.99$ · شراء مرة واحدة",
     "مدير مهام أنيق بأقسام اليوم والقادم، وسحب وإفلات وتكرار ذكي — من أفضل تطبيقات المهام على iOS.",
     "كالتشرد كود · نسخة iPhone وiPad وMac شراء واحد، بسعر 6.99 دولار على App Store.",
     "قائمة اليوم و«القادم» و«في أي وقت» تُرتّب مهامك تلقائيًا، مع مواعيد وتكرار ووسوم ومناطق.",
     "يدعم Siri واختصارات iOS والواجهة الداكنة، والمزامنة عبر Things Cloud مجانًا."),
    ("Fantastical", "تقويم", "Fantastical", "مجاني · Premium مدفوع",
     "تقويم يقرأ مواعيدك بلغة طبيعية: «غدًا 5 العصر اجتماع» وتضيفه في سطر واحد.",
     "فليكسيبتس · مجاني على App Store، وPremium يفتح المهام والطقس والاقتراحات.",
     "يجمع Google وiCloud وOutlook في تقويم واحد، مع عرض يوم/أسبوع/شهر وعناصر واجهة.",
     "الكتابة الطبيعية بالعربية والإنجليزية تُنشئ المواعيد والتذكيرات، والودجت يعرض جدولك بلمحة."),
    ("Halide Mark III", "كاميرا احترافية", "Halide", "مجاني · Pro مدفوع",
     "كاميرا احترافية بواجهة لمس: تحكم يدوي كامل، وتصوير RAW وProRAW مع معالجة تفضّلها أنت.",
     "لوكس أوبتكس · الإصدار الثالث من Halide، مجاني مع اشتراك Pro يفتح الميزات الكاملة.",
     "تحكم بالتعريض والتركيز وISO وسرعة الغالق بلمسة، ومؤشرات ذكية للتركيز والتكوين.",
     "تصوير RAW وProRAW وHeic، ووضع ماكرو وتقريب بصري، مع معالجة تُراعي ذوقك لا ذوق المصنع."),
    ("Overcast", "بودكاست", "Overcast", "مجاني · Premium مدفوع",
     "مشغل بودكاست خفيف بصوت ذكي: تقصير الصمت، وتوازن الحجم، وسرعة تُحفظ لكل برنامج.",
     "أوفركاست راديو · مجاني بلا إعلانات في المشغل، وPremium يفتح التنزيلات والسحب والثيمات.",
     "قوائم تشغيل ذكية تُرتّب الحلقات الجديدة، ومزامنة بين الأجهزة عبر حساب مجاني.",
     "يدعم CarPlay وApple Watch والودجت، والبحث عن الحلقات داخل البودكاست الواحد."),
    ("Structured", "تنظيم اليوم", "Structured", "مجاني · Pro مدفوع",
     "خط زمني واحد لليوم: مهام ومواعيد وعادات على شريط وقت، تسحب وتؤجل بلمسة.",
     "أن أوردرلي · مجاني على App Store، وPro يفتح المزامنة والتكرار والتكامل مع التقويم.",
     "يجمع مهامك ومواعيدك في شاشة واحدة، ويحسب الوقت الفائض بينها تلقائيًا.",
     "ودجت وشاشة قفل ومزامنة مع التقويم والتذكيرات، وواجهة داكنة أنيقة."),
    ("Streaks", "عادات", "Streaks", "5.99$ · شراء مرة واحدة",
     "متتبّع عادات بحد أقصى 24 عادة، يكسر السلسلة إذا فاتك يوم ويحسبها إذا التزمت.",
     "كرانشي بيجل · شراء واحد بـ5.99 دولار على App Store، بلا اشتراك.",
     "كل عادة مرتبطة بإجراء صحي عبر تطبيق الصحة: مشي، صلاة، قراءة، ماء — وتُسجَّل تلقائيًا.",
     "يدعم Apple Watch والودجت والاختصارات، ومزامنة iCloud بين أجهزتك."),
]
for name, cat, key, pr, why, b1, b2, b3line in ios_apps:
    url, icon = it(key)
    I_APPS.append(app(name, cat, "iOS", pr, why, url, "App Store", ic=icon, b3=[b1, b2, b3line]))

# ---------------------------------------------------------------- إضافات iOS — ألعاب
I_GAMES = CAT["ios"]["subs"]["games"]
ios_games = [
    ("Balatro", "بوكر روجلايك", "Balatro", "9.99$ · شراء مرة واحدة",
     "باني مجموعات بأوراق بوكر غير قانونية وجوكرات تغيّر القواعد — لعبة العام في جوائز كثيرة.",
     ["Playstack · 9.99 دولار على App Store بلا إعلانات ولا مشتريات داخلية.",
      "تجمع يدًا من أوراق البوكر وتضاعف النقاط بجوكرات تغيّر القواعد، وكل جولة تختلف عن غيرها.",
      "تدعم العربية · تعمل بلا إنترنت · نفس اللعبة على أندرويد والكمبيوتر."]),
    ("Slay the Spire", "باني مجموعات", "Slay the Spire", "9.99$ · شراء مرة واحدة",
     "روجلايك ببناء مجموعات: اصعد البرج بأربع شخصيات واختر بطاقاتك وأثريك في كل طابق.",
     ["ميغا كريت · 9.99 دولار على App Store، ونفس النسخة على أندرويد والكمبيوتر.",
      "أربع شخصيات لكل واحدة مجموعتها الخاصة، وخريطة طريق متغيّرة وآثار ونقاط قوة.",
      "تقييم App Store 4.8 من 5 · تعمل بلا إنترنت · واجهة لمس مُعاد تصميمها."]),
    ("Dead Cells", "أكشن روجلايك", "Dead Cells", "3.99$ · شراء مرة واحدة",
     "أكشن منصات روجلايك بإيقاع سريع: تتسلح وتتحسّن وتموت وتعود أقوى في كل مرة.",
     ["بلاي ديجيوس · 3.99 دولار على App Store مع كل التحديثات، ونحو 15 ر.س.",
      "ستة أسلحة وثلاث مهارات في وقت واحد، وخمس مراحل تتغيّر في كل محاولة، وزعماء في كل مستوى.",
      "تدعم وحدة تحكم وأزرار لمس · تعمل بلا إنترنت · إضافات Castlevania متاحة داخل اللعبة."]),
    ("Stardew Valley", "زراعة وحياة", "Stardew Valley", "4.99$ · شراء مرة واحدة",
     "زراعة ومواعدة وصيد وتعدين في قرية صغيرة — النسخة الكاملة على جوالك.",
     ["كونكرند إيب · 4.99 دولار على App Store، نسخة كاملة بكل تحديثات 1.6.",
      "تبني مزرعتك وتزرع وتصطاد وتعدن وتتزوج، وأكثر من 30 ساعة لعب و40 ساعة للمكتملين.",
      "تدعم العربية · تعمل بلا إنترنت · تتحكم باللمس أو بوحدة تحكم."]),
    ("Vampire Survivors", "بقاء وأعداد", "Vampire Survivors", "مجاني · مشتريات داخلية",
     "تبقى حيًّا 30 دقيقة وسط مئات الأعداء، وتطوّر أسلحتك حتى تملأ الشاشة.",
     ["بونكل · مجانية على App Store مع مشتريات اختيارية داخل التطبيق.",
      "أسلحة وترقيات لا نهائية تقريبًا: كل دقيقة تصير الشاشة أكثر ازدحامًا وأنت أقوى.",
      "عشرات الشخصيات والمراحل · إضافات Castlevania وAmong Us · تعمل بلا إنترنت."]),
    ("Bloons TD 6", "دفاع بالأبراج", "Bloons TD 6", "6.99$ · شراء مرة واحدة",
     "دفاع بالأبراج: 23 خريطة وعشرات القرود بمهارات وترقيات، وموجات بالونات لا تنتهي.",
     ["نينجا كيوي · 6.99 دولار على App Store، ونفس السعر على Google Play.",
      "كل قرد له مسارا ترقية وعشرات المستويات، مع أبطال وطور تعاوني حتى 4 لاعبين.",
      "تقييم App Store 4.7 من 5 · تعمل بلا إنترنت · تحديثات مجانية مستمرة."]),
    ("Terraria", "بناء واستكشاف", "Terraria", "4.99$ · شراء مرة واحدة",
     "عالم 2D يُولَّد عشوائيًا: تعدين وبناء وقتال زعماء وأكثر من 5000 عنصر.",
     ["505 جيمز · 4.99 دولار على App Store، ونحو 19 ر.س.",
      "خريطة ضخمة بثلاث صعوبات وأكثر من 20 زعيمًا و400 عدو، وبناء بلا حدود.",
      "تعمل بلا إنترنت · تدعم وحدة تحكم · طور متعدد اللاعبين عبر الشبكة المحلية."]),
    ("Mini Metro", "ألغاز وتصميم", "Mini Metro", "3.99$ · شراء مرة واحدة",
     "تصميم شبكة مترو لمدينة تنمو: وصّل المحطات بخطوط ووازن بين الازدحام والموارد.",
     ["ديناصور بولو كلوب · 3.99 دولار على App Store، ونحو 15 ر.س.",
      "كل مدينة لها خريطة وخطوط وأشكال محطات مختلفة، واللعبة تتدرّج في الصعوبة حتى تختنق الشبكة.",
      "وضع يومي ومدن جديدة تُضاف · تصميم بسيط وأنيق · تعمل بلا إنترنت."]),
    ("Monument Valley 3", "ألغاز بصرية", "Monument Valley 3", "مجاني · مشتريات داخلية",
     "ألغاز بصرية ثلاثية الأبعاد بمستويات مستوحاة من العمارة، وتكملة للسلسلة الشهيرة من ustwo.",
     ["أستوو جيمز · الجزء الثالث من سلسلة Monument Valley الحائزة على جوائز.",
      "تتحكم بنوّة صغيرة تعبر عوالم تُخدع فيها العين: أدِر الممرات لتصل إلى المخرج.",
      "مستويات قصيرة أنيقة بموسيقى هادئة · تعمل بلا إنترنت · مجانية مع مشتريات."]),
]
for name, cat, key, pr, why, b3 in ios_games:
    url, icon = it(key)
    I_GAMES.append({"n": name, "cat": cat, "pl": "iOS", "pr": pr, "added": TODAY, "why": why,
                    "l": url, "src": "App Store", "ic": icon, "b3": b3})

# ---------------------------------------------------------------- إضافات Windows
W = CAT["windows"]["subs"]["apps"]
W += [
    app("Microsoft PowerToys", "أدوات ويندوز", "ويندوز", "مجاني · مفتوح · MIT",
        "حزمة مايكروسوفت الرسمية: تقسيم الشاشة، تسمية النوافذ، تحويل الصور، وأوامر سريعة.",
        "https://github.com/microsoft/PowerToys", "GitHub · Microsoft", ic=GH["powerToys"],
        b3=[
            "مايكروسوفت · 141.6 ألف نجمة على GitHub ورخصة MIT، تُحدّث عبر Microsoft Store وwinget.",
            "FancyZones لتقسيم الشاشة، وPowerToys Run للبحث والتشغيل، وAdvanced Paste وImage Resizer وText Extractor.",
            "تعمل على ويندوز 10 و11، وتُثبَّت كحزمة واحدة تختار منها الأدوات."]),
    app("Files", "مدير ملفات", "ويندوز", "مجاني · مفتوح · MIT",
        "مدير ملفات حديث لويندوز بتبويبات ولوحة جانبية وإقران مع OneDrive — بديل مستكشف الملفات.",
        "https://github.com/files-community/Files", "GitHub", ic=GH["files"],
        b3=[
            "فايلز كوميونيتي · 46.9 ألف نجمة على GitHub ورخصة MIT.",
            "تبويبات ونوافذ متعددة ونسخ بالطابور، ومعاينات ومحرر علامات، ودمج مع OneDrive وGit.",
            "متاح مجانًا من Microsoft Store، ويعمل على ويندوز 10 و11."]),
    app("UniGetUI", "مدير حزم", "ويندوز", "مجاني · مفتوح · MIT",
        "واجهة رسومية واحدة تدير winget وChocolatey وScoop وpip وnpm وتحدّث كل برامجك.",
        "https://github.com/Devolutions/UniGetUI", "GitHub", ic=GH["unigetui"],
        b3=[
            "ديفولوشنز · 27.3 ألف نجمة على GitHub ورخصة MIT (كان اسمه WingetUI).",
            "يجمع مديري الحزم في واجهة واحدة: تثبيت وتحديث وإزالة، مع تحديث جماعي بضغطة.",
            "يُظهر الحزم المثبّتة وتوافر التحديثات لكل مدير حزم في لوحة واحدة."]),
    app("ShareX", "لقطات وتسجيل", "ويندوز", "مجاني · مفتوح · GPL-3.0",
        "لقطات شاشة وتسجيل فيديو ورفع تلقائي: أكثر من 80 وجهة، وسير عمل كامل باختصار واحد.",
        "https://github.com/ShareX/ShareX", "GitHub", ic=GH["sharex"],
        b3=[
            "شير إكس · 41.5 ألف نجمة على GitHub ورخصة GPL-3.0، ومتاح عبر Microsoft Store وwinget.",
            "تصوير الشاشة والنوافذ والتمرير والتسجيل، مع أدوات رسم وتحرير بعد الالتقاط مباشرة.",
            "رفع تلقائي إلى imgur وGitHub وS3 وخدمات كثيرة، وتخصيص كامل للاختصارات وسير العمل."]),
    app("Win11Debloat", "تنظيف ويندوز", "ويندوز", "مجاني · مفتوح · MIT",
        "سكربت PowerShell رسمي من المجتمع يزيل تطبيقات ويندوز المسبقة ويعطّل التتبع ويخفّف الواجهة.",
        "https://github.com/Raphire/Win11Debloat", "GitHub", ic=GH["debloat"],
        b3=[
            "رافير · 64 ألف نجمة على GitHub ورخصة MIT، ويعمل على ويندوز 10 و11.",
            "يزيل تطبيقات Bing وCopilot وOneDrive المسبقة، ويعطّل الإعلانات والاقتراحات وبيانات التشخيص.",
            "يشتغل بأمر واحد من PowerShell مع واجهة اختيارات، ويُنشئ نقطة استعادة قبل التعديل."]),
    app("Zen Browser", "متصفح", "ويندوز · ماك · لينكس", "مجاني · مفتوح · MPL-2.0",
        "متصفح مبني على فايرفوكس بواجهة هادئة: تقسيم الشاشة، مساحات عمل، وشريط جانبي عمودي.",
        "https://github.com/zen-browser/desktop", "GitHub", ic=GH["zen"],
        b3=[
            "زِن براوزر · 46 ألف نجمة على GitHub ورخصة MPL-2.0، مبني على محرك Gecko.",
            "تقسيم النوافذ داخل المتصفح ومساحات عمل منفصلة وشريط تبويبات عمودي، مع وضع تركيز.",
            "يدعم إضافات فايرفوكس ومزامنة الحساب، ويأتي بإعدادات خصوصية افتراضية قوية."]),
]

# ---------------------------------------------------------------- Xbox
XG = CAT["xbox"]["subs"]["games"]
WIKI = "https://upload.wikimedia.org/wikipedia/"
xbox_games = [
    ("Gears of War: E-Day", "The Coalition · Xbox Game Studios", 2026, 69.99,
     "6 أكتوبر 2026", "تصويب من منظور ثالث · قصة أصل",
     WIKI + "en/9/9e/Gears_of_War_E-Day_cover_art.png",
     ["The Coalition · صدرت 6 أكتوبر 2026 على Xbox Series X|S والكمبيوتر بسعر 69.99 دولار (نحو 262 ر.س).",
      "قصة أصل تعود بك 14 سنة قبل Gears of War: يوم الظهور، بماركوس فينيكس ودوم قبل أن يصيرا أسطورتين.",
      "متاحة من يوم الإطلاق على Game Pass Ultimate وPC Game Pass · طور تعاوني حتى ثلاثة لاعبين."]),
    ("Forza Horizon 5", "Playground Games · Xbox Game Studios", 2021, 59.99,
     "9 نوفمبر 2021", "سباقات عالم مفتوح · المكسيك",
     WIKI + "en/8/86/Forza_Horizon_5_cover_art.jpg",
     ["بلاي جراوند جيمز · صدرت 2021 بسعر 59.99 دولار، وهي على Game Pass منذ الإطلاق.",
      "أكثر من 900 سيارة في عالم مفتوح بالمكسيك، مع مهرجان وسباقات طرق وعرة وغبار وتغير فصول.",
      "تقييم Metacritic 92 · تعمل 4K/60 على Series X · طور متعدد اللاعبين وHorizon Arcade."]),
    ("Halo Infinite", "343 Industries · Xbox Game Studios", 2021, 59.99,
     "8 ديسمبر 2021", "تصويب منظور أول · طور تعاوني",
     WIKI + "en/1/14/Halo_Infinite.png",
     ["343 إندستريز · الطور الجماعي مجاني للعب، والحملة بسعر 59.99 دولار، واللعبة على Game Pass.",
      "حملة الماستر تشيف في حلقة Zeta Halo بطور تعاوني حتى أربعة لاعبين، ومحرر Forgers.",
      "طور Arena وBig Team Battle مجاني · دعم 120 إطارًا على Series X · تحديثات موسمية."]),
    ("Starfield", "Bethesda Game Studios · Bethesda Softworks", 2023, 69.99,
     "6 سبتمبر 2023", "تقمص أدوار فضائي",
     WIKI + "commons/f/fb/Starfield_-_game_cover.png",
     ["بيثيسدا · صدرت 2023 بسعر 69.99 دولار، وهي على Game Pass.",
      "أكثر من 1000 كوكب في أكثر من 100 نظام، مع بناء سفن وقواعد وتعديلات ومهارات.",
      "تقييم Steam Mixed لأسباب تقنية، وMetacritic 83 · إضافة Shattered Space وإضافات مجانية."]),
    ("Indiana Jones and the Great Circle", "MachineGames · Bethesda Softworks", 2024, 69.99,
     "9 ديسمبر 2024", "مغامرة · منظور أول",
     WIKI + "en/8/8d/Indiana_Jones_and_the_Great_Circle-box_art.jpg",
     ["ماشين جيمز · صدرت 2024 بسعر 69.99 دولار، وأُضيفت إلى Game Pass يوم الإطلاق.",
      "مغامرة إنديانا جونز بين روما ومصر والهيمالايا، بقتال بالأيدي وألغاز وأماكن سرية.",
      "أداء صوتي من Troy Baker · منظور أول مع مشاهد سينمائية · نسخة PS5 صدرت 2025."]),
    ("Avowed", "Obsidian Entertainment · Xbox Game Studios", 2025, 69.99,
     "18 فبراير 2025", "تقمص أدوار · عالم مفتوح",
     WIKI + "en/4/4d/Avowed_key_art.jpeg",
     ["أوبسيديان · صدرت 18 فبراير 2025 بسعر 69.99 دولار، وعلى Game Pass يوم الإطلاق.",
      "لعبة تقمص أدوار في عالم Pillars of Eternity بمنظور أول، بسحر وسيوف وخيارات تحاور.",
      "أربع مناطق كبيرة على Living Lands · بناء شخصية بالخلفيات والرفاق · تقييم Metacritic 80."]),
    ("South of Midnight", "Compulsion Games · Xbox Game Studios", 2025, 39.99,
     "8 أبريل 2025", "أكشن ومغامرة · فولكلور جنوبي",
     WIKI + "en/8/83/South_of_Midnight_cover_art.jpeg",
     ["كومبوليشن جيمز · صدرت 8 أبريل 2025 بسعر 39.99 دولار، وعلى Game Pass يوم الإطلاق.",
      "حكاية هازل في جنوب أمريكا الخيالي، بفولكلور وحوش وتراث موسيقي جنوبي.",
      "أسلوب بصري بمحرك Unreal 5 يشبه الرسوم المتحركة · تقييم Metacritic 77 · 12 ساعة تقريبًا."]),
    ("DOOM: The Dark Ages", "id Software · Bethesda Softworks", 2025, 69.99,
     "15 مايو 2025", "تصويب · عصور وسطى",
     WIKI + "en/7/7f/DOOM%2C_The_Dark_Ages_Game_Cover.jpeg",
     ["آي دي سوفتوير · صدرت 15 مايو 2025 بسعر 69.99 دولار، وعلى Game Pass يوم الإطلاق.",
      "قصة أصل لسفّاح الجحيم في عالم قروسطي، بدرع ودرع طائر ومطرقة وسلاح يعمل كسلسلة.",
      "قتال بموجات وحوش على مساحات مفتوحة · 4K/60 على Series X · تقييم Metacritic 88."]),
    ("The Outer Worlds 2", "Obsidian Entertainment · Xbox Game Studios", 2025, 69.99,
     "29 أكتوبر 2025", "تقمص أدوار · خيال علمي",
     WIKI + "en/d/d9/The_Outer_Worlds_2_cover_art.png",
     ["أوبسيديان · صدرت 29 أكتوبر 2025 بسعر 69.99 دولار، وعلى Game Pass يوم الإطلاق.",
      "مستعمرة فضائية جديدة بحرب بين فصائل، وقرارات تحوّل مسار القصة والرفاق.",
      "طور تعاوني حتى ثلاثة لاعبين لأول مرة في السلسلة · تقييم Metacritic 82."]),
    ("Senua's Saga: Hellblade II", "Ninja Theory · Xbox Game Studios", 2024, 49.99,
     "21 مايو 2024", "أكشن ومغامرة · سرد سينمائي",
     WIKI + "en/e/ed/Senua%27s_Saga_Hellblade_II_cover_art.png",
     ["نينجا ثيري · صدرت 21 مايو 2024 بسعر 49.99 دولار، وعلى Game Pass يوم الإطلاق.",
      "رحلة سينوا عبر آيسلندا لمواجهة العمالقة، بصوت ثنائي محيطي يعكس ذهانها.",
      "صُورت بأسلوب سينمائي بتقنية MetaHuman · 4K/30 على Series X · تقييم Metacritic 81."]),
    ("Microsoft Flight Simulator 2024", "Asobo Studio · Xbox Game Studios", 2024, 69.99,
     "19 نوفمبر 2024", "محاكاة طيران",
     WIKI + "en/1/18/Microsoft_Flight_Simulator_2024_cover_art.png",
     ["أسوبو ستوديو · صدرت 19 نوفمبر 2024 بسعر 69.99 دولار، وعلى Game Pass.",
      "طيران مدني فوق أرض ثلاثية الأبعاد من بيانات الأقمار، مع طائرات ومهام وظروف جوية حقيقية.",
      "أكثر من 65 طائرة و150 مطارًا ومسارات إطفاء وإنقاذ · تحتاج اتصالًا سريعًا للبث."]),
    ("Sea of Thieves", "Rare · Xbox Game Studios", 2018, 39.99,
     "20 مارس 2018", "قراصنة · عالم مشترك",
     WIKI + "en/7/77/Sea_of_thieves_cover_art.jpg",
     ["رير · صدرت 2018 بسعر 39.99 دولار، وعلى Game Pass منذ الإطلاق، وبنسخة Series X|S في 2020.",
      "عالم بحري مشترك بقراصنة وكنوز ومعارك سفن، وطاقم حتى أربعة لاعبين.",
      "كل التحديثات مجانية ·Safer Seas للعب الفردي · نسخة PS5 صدرت 2024."]),
    ("Psychonauts 2", "Double Fine · Xbox Game Studios", 2021, 59.99,
     "25 أغسطس 2021", "منصات ومغامرة",
     WIKI + "en/2/23/Psychonauts_2_cover.png",
     ["دبل فاين · صدرت 2021 بسعر 59.99 دولار، وعلى Game Pass يوم الإطلاق.",
      "راز يغوص في عقول الشخصيات ليحلّ ألغازها ويقاتل مخاوفها، بأسلوب فكاهي ومبتكر.",
      "تقييم Metacritic 87 · 15 ساعة تقريبًا · ترجمة عربية كاملة في الواجهة."]),
    ("Grounded", "Obsidian Entertainment · Xbox Game Studios", 2022, 39.99,
     "27 سبتمبر 2022", "بقاء · تصغير",
     WIKI + "en/a/ab/Grounded_game_cover_art.jpg",
     ["أوبسيديان · صدرت كاملة 27 سبتمبر 2022 بسعر 39.99 دولار، وعلى Game Pass.",
      "أربعة أطفال مصغّرين في حديقة منزل: اجمع الموارد واصنع أسلحة وواجه عناكب وحشرات.",
      "طور تعاوني حتى أربعة لاعبين · عالم حي بدورة ليل ونهار · تقييم Metacritic 82."]),
    ("Ninja Gaiden 4", "Team Ninja · PlatinumGames · Xbox Game Studios", 2025, None,
     "21 أكتوبر 2025", "أكشن سريع · نينجا",
     WIKI + "en/8/8e/Ninja_Gaiden_4_cover_art.jpg",
     ["تيم نينجا وبلاتينوم جيمز · صدرت 21 أكتوبر 2025، وعلى Game Pass يوم الإطلاق.",
      "أكشن سريع بإيقاع عالٍ: ياكومو الجديد وسلسلة حركات PlatinumGames مع أسلحة وأدوات نينجا.",
      "طور صعب ومحترف · 60 إطارًا على Series X · جزء من سلسلة تعود إلى 1988."]),
]
for n, dev, y, usd, date, note, img, b3 in xbox_games:
    XG.append({"n": n, "dev": dev, "y": y, "usd": usd, "date": date, "note": note,
               "i": img, "q": n + " Xbox", "b3": b3, "ad": TODAY})

# ---------------------------------------------------------------- PS5
PS5_NEW = [
    {"n": "Ghost of Yōtei", "dev": "Sucker Punch Productions · Sony", "y": 2025, "usd": 69.99,
     "date": "2 أكتوبر 2025", "i": WIKI + "en/1/18/Ghost_of_Y%C5%8Dtei_cover_art.png",
     "note": "أكشن ومغامرة · اليابان 1603", "q": "Ghost of Yotei", "ad": TODAY,
     "b3": ["سكر بنش · صدرت 2 أكتوبر 2025 بسعر 69.99 دولار، وتقييمها في PS Store 4.78 من 5 من 99 ألف تقييم.",
            "قصة آتسو في هوكايدو عام 1603، بأسلحة جديدة وسلاسل حركة ومسارات جانبية في عالم مفتوح.",
            "نسخة PS5 Pro Enhanced · دعم عربي · إضافة Legends مجانية لأصحاب اللعبة."]},
    {"n": "Death Stranding 2: On the Beach", "dev": "Kojima Productions · Sony", "y": 2025, "usd": 69.99,
     "date": "26 يونيو 2025", "i": WIKI + "en/e/e0/Death_Stranding_2_Icon.jpg",
     "note": "مغامرة · خيال علمي", "q": "Death Stranding 2 On the Beach", "ad": TODAY,
     "b3": ["كوجيما برودكشن · صدرت 26 يونيو 2025 بسعر 69.99 دولار على PS5.",
            "سام بورتر يعبر المكسيك وأستراليا وما بعدها، ببناء طرق وحبال ونقل شحنات في عالم مفتوح.",
            "تقييم Metacritic 90 · دعم DualSense · ترجمة عربية في الواجهة والقوائم."]},
    {"n": "Silent Hill f", "dev": "NeoBards Entertainment · Konami", "y": 2025, "usd": 69.99,
     "date": "25 سبتمبر 2025", "i": WIKI + "en/7/7b/Silent_Hill_f_cover_art.png",
     "note": "رعب وبقاء · اليابان الستينات", "q": "Silent Hill f", "ad": TODAY,
     "b3": ["نيوباردز · صدرت 25 سبتمبر 2025 بسعر 69.99 دولار، وتقييمها في PS Store 4.35 من 5 من 18 ألف تقييم.",
            "أول جزء من السلسلة يُحدث في اليابان (قرية إيبيسوغاو عام 1960)، بقصة هيناكو وسيف ودم.",
            "PS5 Pro Enhanced · قتال بالأسلحة البيضاء · دعم عربي."]},
    {"n": "SAROS", "dev": "Housemarque · Sony", "y": 2026, "usd": 69.99,
     "date": "30 أبريل 2026", "i": WIKI + "en/9/95/Saros_cover_art.jpg",
     "note": "أكشن روجلايك · خيال علمي", "q": "Saros PS5", "ad": TODAY,
     "b3": ["هاوسمارك · صدرت 30 أبريل 2026 بسعر 69.99 دولار، وتقييمها في PS Store 4.54 من 5 من 11 ألف تقييم.",
            "أكشن روجلايك بخريطة تتغيّر بعد كل موت، وأسلحة وقدرات تتراكم بين المحاولات.",
            "الوريث الروحي لـ Returnal · PS5 Pro Enhanced · دعم DualSense الكامل."]},
    {"n": "Marvel's Wolverine", "dev": "Insomniac Games · Sony", "y": 2026, "usd": None,
     "date": "2026", "i": WIKI + "en/3/3d/Marvel%27s_Wolverine_cover_art.jpg",
     "note": "أكشن ومغامرة · مارفل", "q": "Marvel's Wolverine PS5", "ad": TODAY,
     "b3": ["إنسومنياك · صدرت 2026 على PS5، والسعر الحالي في متجر PlayStation يظهر عند فتح الصفحة.",
            "قصة لوجان الأصلية بأسلوب إنسومنياك في الأكشن السينمائي، بشخصيات من عالم مارفل.",
            "PS5 Pro Enhanced · دعم عربي · بلا طور متعدد اللاعبين في الإطلاق."]},
    {"n": "Helldivers 2", "dev": "Arrowhead Game Studios · Sony", "y": 2024, "usd": 39.99,
     "date": "8 فبراير 2024", "i": WIKI + "en/9/96/Helldivers_2_cover_art.jpg",
     "note": "تصويب تعاوني · حتى 4 لاعبين", "q": "Helldivers 2", "ad": TODAY,
     "b3": ["أروهيد · صدرت 8 فبراير 2024 بسعر 39.99 دولار على PS5 والكمبيوتر.",
            "تصويب من منظور ثالث بأطقم من أربعة لاعبين ضد حشرات وآليين، مع نيران صديقة حقيقية.",
            "تحديثات مجانية مستمرة · تقييم Steam Very Positive · دعم عربي."]},
    {"n": "Monster Hunter Wilds", "dev": "Capcom", "y": 2025, "usd": 69.99,
     "date": "28 فبراير 2025", "i": WIKI + "en/5/52/Monster_Hunter_Wilds_cover.png",
     "note": "صيد وتعاوني · عالم مفتوح", "q": "Monster Hunter Wilds", "ad": TODAY,
     "b3": ["كابكوم · صدرت 28 فبراير 2025 بسعر 69.99 دولار على PS5 وXbox وPC.",
            "صيد في بيئات مفتوحة تتغيّر طقسها، ب14 سلاحًا ورفاق وقطيع وحوش.",
            "تحديثات مجانية أضافت وحوشًا جديدة · تقييم Metacritic 90 · دعم عربي."]},
    {"n": "Clair Obscur: Expedition 33", "dev": "Sandfall Interactive · Kepler", "y": 2025, "usd": 49.99,
     "date": "24 أبريل 2025", "i": WIKI + "en/5/5a/Clair_Obscur%2C_Expedition_33_Cover_1.webp",
     "note": "تقمص أدوار بالأدوار · فانتازيا", "q": "Clair Obscur Expedition 33", "ad": TODAY,
     "b3": ["ساندفول · صدرت 24 أبريل 2025 بسعر 49.99 دولار، وحصدت جوائز أفضل لعبة في 2025.",
            "قتال بالأدوار بدوران: اضرب بنقاط دقيقة وتفادَ بهجمات مضادة، بفريق من ست شخصيات.",
            "أسلوب بصري مستوحى من فرنسا القرن التاسع عشر · تقييم Metacritic 93 · دعم عربي."]},
]

# ---------------------------------------------------------------- Switch 2
SW_NEW = [
    {"n": "Eriksholm: The Stolen Dream", "pub": "River End Games · Nordcurrent Labs", "date": "3 ديسمبر 2026",
     "d": "2026-12-03", "usd": 39.99, "sar": 150,
     "i": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2377280/header.jpg",
     "q": "Eriksholm The Stolen Dream", "ad": TODAY,
     "g": ["مغامرات", "استراتيجية", "تسلل"],
     "b3": ["ريفر إند جيمز · تصدر 3 ديسمبر 2026 على Switch 2 بسعر 39.99 دولار (نحو 150 ر.س).",
            "مغامرة تسلل بإسقاط متساوي القياس في مدينة إريكشولم، تلعب فيها هانا باحثة عن أخيها المفقود.",
            "قصة بأصوات وأدوار مصوّرة وممرات متعددة للتسلل · صدرت على الكمبيوتر في يوليو 2025."]},
    {"n": "Remothered: Red Nun's Legacy", "pub": "Stormind Games", "date": "3 ديسمبر 2026",
     "d": "2026-12-03", "usd": 29.99, "sar": 112,
     "i": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3335310/header.jpg",
     "q": "Remothered Red Nun's Legacy", "ad": TODAY,
     "g": ["رعب", "مغامرات", "أكشن"],
     "b3": ["ستورميند جيمز · تصدر 3 ديسمبر 2026 على Switch 2 بسعر 29.99 دولار (نحو 112 ر.س).",
            "رعب وبقاء: ابنتك مختطفة وتدخل كابوسًا لتنجو وتكشف سر الراهبة الحمراء.",
            "قدرات استرجاع الماضي والمرايا والتحكم بالفراشات · صدرت على الكمبيوتر في 27 أكتوبر 2026."]},
    {"n": "Thief: The Dark Project Remastered", "pub": "Nightdive Studios · Atari", "date": "3 ديسمبر 2026",
     "d": "2026-12-03", "usd": 29.99, "sar": 112,
     "i": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/4200960/header.jpg",
     "q": "Thief The Dark Project Remastered", "ad": TODAY,
     "g": ["تسلل", "مغامرات", "أكشن"],
     "b3": ["نايت دايف ستوديوز · تصدر 3 ديسمبر 2026 على Switch 2 بسعر 29.99 دولار (نحو 112 ر.س).",
            "إعادة بناء للعبة التسلل الكلاسيكية 1998 بدقة أعلى وتحكم حديث، بدور اللص غاريت.",
            "أول لعبة تسلل من منظور أول · ترقية مجانية لمستخدمي النسخة الأصلية · دعم Switch 2 الكامل."]},
    {"n": "Aeterna Lucis", "pub": "Aeternum Game Studios", "date": "3 ديسمبر 2026",
     "d": "2026-12-03", "usd": 24.99, "sar": 94,
     "i": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2710920/header.jpg",
     "q": "Aeterna Lucis", "ad": TODAY,
     "g": ["أكشن", "مغامرات", "RPG"],
     "b3": ["أيترنوم جيمز · تصدر 3 ديسمبر 2026 على Switch 2 بسعر 24.99 دولار (نحو 94 ر.س).",
            "مترويدفينيا مرسوم يدويًا وتكملة Aeterna Noctis، تلعب فيها ملكة النور في عالم متصل.",
            "قدرات جديدة وزعماء ملحميون وخرائط متشعبة · مناسبة لمحبي Hollow Knight وOri."]},
    {"n": "Professor Layton and the New World of Steam", "pub": "LEVEL5", "date": "9 ديسمبر 2026",
     "d": "2026-12-09", "usd": None, "sar": None,
     "i": "https://www.nintendo.com/eu/media/images/assets/nintendo_switch_2_games/professorlaytonandthenewworldofsteam_ns2/16x9_ProfessorLaytonAndTheNewWorldOfSteam_NS2_EN_New_image800w.jpg",
     "q": "Professor Layton and the New World of Steam", "ad": TODAY,
     "g": ["ألعاب ذهنية", "مغامرات", "عائلة"],
     "b3": ["ليفل 5 · تصدر 9 ديسمبر 2026 على Switch 2 وSwitch، والسعر يظهر في متجر Nintendo عند الطلب المسبق.",
            "عودة البروفيسور ليتون ولوك في مدينة Steam Bison الأمريكية، بألغاز وأحاجٍ وصور متحركة.",
            "أكثر من 20 مليون نسخة بيعت من السلسلة · تعريب غير معلن · نسخة Switch 2 بتحسينات."]},
]

# ---------------------------------------------------------------- كتابة الكتالوج
CATALOG = {
    "generated": "2026-11-30",
    "note": "كتالوج قسم التطبيقات والألعاب — 6 منصات. ألعاب Switch 2 وPS5 وAndroid تُقرأ من مصفوفاتها المدمجة (SWITCH2 · PS5_GAMES · ANDROID_GAMES) لتفادي التكرار.",
    "platforms": [
        {"id": "android", "label": "Android",
         "note": "كل تطبيقات أندرويد: مفتوحة المصدر، تطبيقات، وألعاب — الأيقونة والسعر ورابط Google Play داخل كل بطاقة.",
         "subs": [
             {"id": "oss", "label": "تطبيقات مفتوحة المصدر", "items": CAT["android"]["subs"]["oss"]},
             {"id": "apps", "label": "تطبيقات", "items": CAT["android"]["subs"]["apps"]},
             {"id": "games", "label": "ألعاب", "source": "ANDROID_GAMES"},
         ]},
        {"id": "ios", "label": "iOS",
         "note": "كل تطبيقات iOS: مفتوحة المصدر، تطبيقات، وألعاب — الأيقونة والسعر ورابط App Store داخل كل بطاقة.",
         "subs": [
             {"id": "oss", "label": "تطبيقات مفتوحة المصدر", "items": CAT["ios"]["subs"]["oss"]},
             {"id": "apps", "label": "تطبيقات", "items": CAT["ios"]["subs"]["apps"]},
             {"id": "games", "label": "ألعاب", "items": CAT["ios"]["subs"]["games"]},
         ]},
        {"id": "windows", "label": "Windows",
         "note": "برامج ويندوز بسعرها ورابط Microsoft Store أو GitHub — مرتبة من الأحدث.",
         "subs": [{"id": "apps", "label": "تطبيقات وبرامج", "items": CAT["windows"]["subs"]["apps"]}]},
        {"id": "switch2", "label": "Nintendo Switch 2",
         "note": "ألعاب Switch 2 من متجر Nintendo الرسمي · أسعار رسمية بالدولار · الريال تقديري ×3.75 · تصفية بالتصنيف.",
         "subs": [{"id": "games", "label": "ألعاب", "source": "SWITCH2", "genres": True}]},
        {"id": "ps5", "label": "PS5",
         "note": "ألعاب PlayStation 5 — الغلاف والمطوّر وسنة الإصدار والسعر من متجر PlayStation.",
         "subs": [{"id": "games", "label": "ألعاب", "source": "PS5_GAMES"}]},
        {"id": "xbox", "label": "Xbox",
         "note": "ألعاب Xbox Series X|S وGame Pass — الغلاف والمطوّر والسعر، وما هو متاح على Game Pass.",
         "subs": [{"id": "games", "label": "ألعاب", "items": CAT["xbox"]["subs"]["games"]}]},
    ],
}

DATA.mkdir(exist_ok=True)

# v26: «الزبدة في 3 نقاط» تبدأ دائمًا بملخص الفكرة/القصة ثم التفاصيل
try:
    from normalize_bullets import order_bullets as _order
    for _pl in CATALOG.get("platforms") or []:
        for _sub in _pl.get("subs") or []:
            for _it in _sub.get("items") or []:
                if isinstance(_it.get("b3"), list):
                    _it["b3"], _ = _order(_it["b3"])
except Exception as _e:                                   # noqa: BLE001
    print("تحذير: لم يُطبَّق ترتيب الزبدة:", _e)

(DATA / "apps-platforms.json").write_text(json.dumps(CATALOG, ensure_ascii=False, indent=1), encoding="utf-8")

# تحديث ملفات البيانات المفردة
for fname, new in (("android-games.json", ANDROID_NEW_GAMES), ("switch2-full.json", SW_NEW), ("ps5-games.json", PS5_NEW)):
    path = DATA / fname
    old = json.loads(path.read_text(encoding="utf-8"))
    names = {x["n"] for x in old}
    old.extend([x for x in new if x["n"] not in names])
    path.write_text(json.dumps(old, ensure_ascii=False, indent=1), encoding="utf-8")

# ---------------------------------------------------------------- حقن الكتالوج في index.html
payload = json.dumps(CATALOG, ensure_ascii=False, separators=[",", ":"]).replace("</", "<\\/")
block = ('<!-- v25: كتالوج التطبيقات والألعاب الموحّد (6 منصات) — يُزامن من data/apps-platforms.json -->\n'
         '<script src="data/apps-platforms.js"></script>\n'
         '<script>const APPS_CAT=blockData("appsPlatformsData")||{};</script>\n')

# v30: الكتالوج لم يعد يُدمج داخل index.html — يُكتب في data/apps-platforms.js ويُزامن في الدورة
apps_js = ROOT / "data" / "apps-platforms.js"
apps_js.write_text(
    '/* data/apps-platforms.js — نسخة قابلة للتحميل منفصلة عن index.html */\n'
    'window.__INF_D=window.__INF_D||{};window.__INF_D["appsPlatformsData"]=' + payload + ';\n',
    encoding="utf-8")

if '<script src="data/apps-platforms.js"' in HTML:
    pass                                    # الوسم موجود — لا شيء نضيفه
elif "id=\"appsPlatformsData\"" in HTML:
    # إعادة بناء: نستبدل الكتلة القديمة
    HTML = re.sub(r'<!-- v25:.*?APPS_CAT=[^<]*</script>\n', lambda m: block, HTML, count=1, flags=re.S)
else:
    # قبل وسم <script> الرئيسي الذي يحوي APPS_DB — لا داخل سكربت قائم
    j = HTML.rindex("<script", 0, HTML.index("const APPS_DB="))
    HTML = HTML[:j] + block + HTML[j:]

# ---------------------------------------------------------------- دالة المنصات والواجهة
NEW_JS = r'''
/* ---------- v25: قسم التطبيقات والألعاب — 6 منصات ---------- */
function appsPlatforms(){
  const g={ANDROID_GAMES:(typeof ANDROID_GAMES!=='undefined'?ANDROID_GAMES:[]),
           SWITCH2:(typeof SWITCH2!=='undefined'?SWITCH2:[]),
           PS5_GAMES:(typeof PS5_GAMES!=='undefined'?PS5_GAMES:[])};
  const cat=(typeof APPS_CAT!=='undefined'&&APPS_CAT&&APPS_CAT.platforms)?APPS_CAT.platforms:[];
  return cat.map(function(p){
    return {id:p.id,label:p.label,note:p.note||'',subs:(p.subs||[]).map(function(s){
      let items = s.source ? (g[s.source]||[]) : (s.items||[]);
      return {id:s.id,label:s.label,items:items,source:s.source||'',genres:!!s.genres};
    })};
  });
}
function appTs(x){
  const raw=x.added||x.ad||(x.d||'')||(x.y?x.y+'-01-01':'');
  const t=Date.parse(raw);
  return isNaN(t)?0:t;
}
function platSorted(list){
  return list.map(function(x,i){return {x:x,i:i};}).sort(function(a,b){
    const d=appTs(b.x)-appTs(a.x);
    return d||a.i-b.i;
  }).map(function(o){return o.x;});
}
function platLinks(a,platId){
  const out=[];
  const main = (platId==='ios' && a.lios) ? a.lios : a.l;
  if(main){
    const label = /play\.google/.test(main) ? 'Google Play' : (/apps\.apple\.com/.test(main) ? 'App Store' : (/github\.com/.test(main) ? 'GitHub' : 'الموقع'));
    out.push([label,main]);
  }
  if(a.l2) out.push([a.l2n||'GitHub',a.l2]);
  return out;
}
function platAppCard(a,platId){
  const link=(platId==='ios'&&a.lios)?a.lios:(a.l||'');
  const k=vReg({t:a.n,d:(a.cat||'')+' · '+(a.pl||''),s:a.src||'الموقع الرسمي',l:link,img:a.ic||'',p:appTs(a)||Date.now(),sec:'apps',b3:a.b3},{app:a});
  const links=platLinks(a,platId).slice(0,2).map(function(x){return '<a href="'+escHtml(x[1])+'" target="_blank" rel="noopener noreferrer">'+escHtml(x[0])+' ↗</a>';}).join('');
  return '<article class="gmCard appIcon" data-k="'+k+'">'
    + '<div class="gmPic"><img loading="lazy" alt="'+escHtml(a.n)+'" src="'+escHtml(a.ic||fbImg(a.n,"📱"))+'" data-fb="'+fbImg(a.n,"📱")+'"></div>'
    + '<div class="gmBody"><b>'+escHtml(a.n)+'</b><small>'+escHtml(a.cat||'')+'</small>'
    + '<span class="gmPrice">'+escHtml(a.pr||'السعر حسب المتجر')+'</span>'
    + '<div class="gmBuy">'+links+'</div></div></article>';
}
function platGameCard(g,platId){
  const square = (platId==='android'||platId==='ios');
  const img=(g.i||g.ic||'').replace(/^http:\/\//,'https://');
  const link = g.l || (platId==='ps5' ? 'https://store.playstation.com/search/'+encodeURIComponent(g.q||g.n)
                    : 'https://www.xbox.com/en-US/search?q='+encodeURIComponent(g.q||g.n));
  const k=vReg({t:g.n,d:(g.dev||g.pub||'')+(g.date?' · '+g.date:(g.y?' · '+g.y:'')),s:platId==='ps5'?'PlayStation':(platId==='xbox'?'Xbox':(platId==='ios'?'App Store':'Google Play')),l:link,img:img,p:appTs(g)||Date.now(),sec:'apps',b3:g.b3},{game:g});
  const price = (g.usd?'$'+g.usd:(g.pr||'السعر حسب المتجر'));
  const sar = g.sar? '<b>~'+g.sar+' ر.س</b>' : (g.usd? '<b>~'+Math.round(g.usd*3.75)+' ر.س</b>' : '');
  const buy = platId==='ps5'
    ? '<a href="https://store.playstation.com/search/'+encodeURIComponent(g.q||g.n)+'" target="_blank" rel="noopener noreferrer">متجر PS ↗</a>'
    : (platId==='xbox'
      ? '<a href="https://www.xbox.com/en-US/search?q='+encodeURIComponent(g.q||g.n)+'" target="_blank" rel="noopener noreferrer">متجر Xbox ↗</a>'
      : '<a href="'+escHtml(link)+'" target="_blank" rel="noopener noreferrer">'+(platId==='ios'?'App Store':'Google Play')+' ↗</a>');
  return '<article class="gmCard'+(square?' appIcon':'')+'" data-k="'+k+'">'
    + '<div class="gmPic"><img loading="lazy" alt="'+escHtml(g.n)+'" src="'+escHtml(img)+'" data-fb="'+fbImg(g.n,"🎮")+'"></div>'
    + '<div class="gmBody"><b>'+escHtml(g.n)+'</b><small>'+escHtml((g.dev||g.pub||''))+(g.date?' · '+escHtml(g.date):(g.y?' · '+g.y:''))+'</small>'
    + '<span class="gmPrice">'+escHtml(price)+(sar?' <span>'+sar.replace(/<\/?b>/g,'')+'</span>':'')+'</span>'
    + '<div class="gmBuy">'+buy+'</div></div></article>';
}
async function viewApps(sec,force){
  killCharts(); document.title='التطبيقات والألعاب — Infinity';
  document.body.dataset.route='apps';
  document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('on', b.dataset.r==='apps'));
  const P=appsPlatforms();
  if(!P.length){ $('#view').innerHTML='<div class="panel">ما وصل كتالوج المنصات — أعد تحميل الصفحة.</div>'; return; }
  const counts={}; P.forEach(p=>{counts[p.id]=p.subs.reduce((s,x)=>s+x.items.length,0);});
  const total=Object.values(counts).reduce((a,b)=>a+b,0);
  setStatus('ok',P.map(p=>p.label+' '+counts[p.id]).join(' · '));
  const tabs=P.map(p=>'<button type="button" data-p="'+p.id+'">'+escHtml(p.label)+' ('+counts[p.id]+')</button>').join('');
  $('#view').innerHTML='<div class="crumb"><a href="#/">الرئيسية</a> / التطبيقات والألعاب</div>'
    +'<h1 class="view">'+IC.apps+'التطبيقات والألعاب</h1>'
    +'<p class="sub">ست منصات فقط: Android · iOS · Windows · Nintendo Switch 2 · PS5 · Xbox — وداخل Android وiOS ثلاثة أقسام: مفتوحة المصدر، تطبيقات، ألعاب. كل بطاقة بأيقونتها أو غلافها وسعرها ورابط متجرها. <span class="status load" id="st"><span class="dot"></span>يجهز…</span></p>'
    +'<div class="gmTabs" id="platTabs">'+tabs+'</div><div id="ax"></div>';
  const ax=document.getElementById('ax');
  const state={p:'android',sub:0,q:''};
  const draw=function(){
    const pl=P.find(x=>x.id===state.p)||P[0];
    if(state.sub>=pl.subs.length) state.sub=0;
    const sub=pl.subs[state.sub]||pl.subs[0];
    document.querySelectorAll('#platTabs button').forEach(b=>b.classList.toggle('on',b.dataset.p===state.p));
    vReset();
    if(pl.id==='switch2'){
      ax.innerHTML=sw2SectionHTML();
      sw2Mount(ax);
      setStatus('ok',counts[pl.id]+' لعبة Switch 2');
      return;
    }
    const subBar = pl.subs.length>1
      ? '<div class="leagues" id="subTabs">'+pl.subs.map((s,i)=>'<button type="button" data-s="'+i+'" class="'+(i===state.sub?'on':'')+'">'+escHtml(s.label)+' ('+s.items.length+')</button>').join('')+'</div>'
      : '';
    ax.innerHTML=subBar
      +'<div class="filterBar"><input id="af" type="search" placeholder="دوّر في '+escHtml(sub.label)+'… اسم أو تصنيف أو مطوّر" autocomplete="off"><span id="afCount"></span></div>'
      +'<div class="gmGrid" id="pgrid"></div>'
      +'<div class="pickNote">'+escHtml(pl.note||'')+'</div>';
    const grid=document.getElementById('pgrid');
    const all=platSorted(sub.items);
    const isGames = sub.id==='games';
    const paint=function(){
      const q=AR_NORM(String(state.q||''));
      const list=all.filter(function(x){
        if(!q) return true;
        return AR_NORM((x.n||'')+' '+(x.cat||'')+' '+(x.dev||x.pub||'')+' '+(x.pl||'')+' '+(x.pr||'')+' '+(x.note||'')).indexOf(q)>=0;
      });
      grid.innerHTML=list.map(function(x){ return isGames?platGameCard(x,pl.id):platAppCard(x,pl.id); }).join('')
        || '<div class="panel">ما فيه عنصر مطابق — جرّب كلمة أوسع.</div>';
      const cEl=document.getElementById('afCount');
      if(cEl) cEl.textContent=list.length+' من '+all.length;
      try{ paintBooks(); }catch(e){}
    };
    const af=document.getElementById('af');
    if(af){
      af.value=state.q||'';
      af.oninput=function(){ state.q=af.value; paint(); };
    }
    paint();
    const sb=document.getElementById('subTabs');
    if(sb) sb.addEventListener('click',function(e){
      const b=e.target.closest('button[data-s]'); if(!b) return;
      state.sub=+b.dataset.s; state.q=''; draw();
    });
    setStatus('ok',sub.label+' — '+all.length+' عنصرًا · '+pl.label);
  };
  document.getElementById('platTabs').addEventListener('click',function(e){
    const b=e.target.closest('button[data-p]'); if(!b) return;
    state.p=b.dataset.p; state.sub=0; state.q=''; draw();
    window.scrollTo({top:0,behavior:'smooth'});
  });
  draw();
}
'''

# استبدال viewApps القديمة
start = HTML.index("async function viewApps(sec,force){")
depth = 0
end = None
for k in range(HTML.index("{", start), len(HTML)):
    c = HTML[k]
    if c == "{":
        depth += 1
    elif c == "}":
        depth -= 1
        if depth == 0:
            end = k + 1
            break
HTML = HTML[:start] + NEW_JS.strip() + HTML[end:]

# أيقونة البطاقة: احترام ic إن وُجد
HTML = HTML.replace(
    "function appIconTag(a){\n  const mapped = (typeof APP_ICONS !== 'undefined' && a && APP_ICONS[a.n]) ? APP_ICONS[a.n] : '';",
    "function appIconTag(a){\n  const own = (a && a.ic) ? a.ic : '';\n  if(own) return `<img class=\"appIc\" loading=\"lazy\" alt=\"\" src=\"${escHtml(own)}\" onerror=\"this.onerror=null;this.src='${fbImg((a&&a.n)||'app','📱')}'\">`;\n  const mapped = (typeof APP_ICONS !== 'undefined' && a && APP_ICONS[a.n]) ? APP_ICONS[a.n] : '';",
    1,
)

# إلحاق العناصر الجديدة بمصفوفات الألعاب المدمجة
def js_literal(items):
    return json.dumps(items, ensure_ascii=False, separators=(",", ":"))


append_js = (
    "\n/* ---------- v25 · إضافات 30 نوفمبر 2026 (5+ لكل منصة) ---------- */\n"
    "SWITCH2.push.apply(SWITCH2," + js_literal(SW_NEW) + ");\n"
    "PS5_GAMES.push.apply(PS5_GAMES," + js_literal(PS5_NEW) + ");\n"
    "ANDROID_GAMES.push.apply(ANDROID_GAMES," + js_literal(ANDROID_NEW_GAMES) + ");\n"
)
if "v25 · إضافات 30 نوفمبر 2026" not in HTML:
    # بعد إغلاق مصفوفة SWITCH2 — هي آخر مصفوفة الألعاب تعريفًا، فلا نقع في TDZ
    i = HTML.index("const SWITCH2=[")
    j = HTML.index("];", i) + 2
    HTML = HTML[:j] + append_js + HTML[j:]

INDEX.write_text(HTML, encoding="utf-8")
print("platform counts:")
for p in CATALOG["platforms"]:
    line = []
    for s in p["subs"]:
        n = len(s.get("items") or []) if "items" in s else "-"
        line.append(f"{s['id']}={n}")
    print("  ", p["id"], " ".join(line))
print("apps total:", sum(len(x["items"]) for p in CATALOG["platforms"] for x in p["subs"] if "items" in x))
print("index size:", len(HTML))
