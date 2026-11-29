#!/usr/bin/env python3
"""v21 — فصل شباك التذاكر عن الأفلام والأنمي، فلترة شباك التذاكر، توحيد المختار الذكي
مع المقارن التفاعلي، «الزبدة في 3 نقاط» للألعاب والتطبيقات والأجهزة وشباك التذاكر،
وفلاتر العطور متعددة الاختيار مع قائمة Fragrantica الشاملة.

كل مرحلة دالة مستقلة؛ تشغيل السكربت أكثر من مرة آمن.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"

VOX = "https://ksa.voxcinemas.com/movies/"        # صفحة الفيلم (كان دومين البوسترات ويعطي 404)
VOX_POSTER = "https://assets.voxcinemas.com/posters/"
MUVI = "https://www.muvicinemas.com/en/movies/"
EMPIRE = "https://ksa.empirecinemas.com/en/movie-details/"
SCENE_NOW = "https://www.scenecinemas.sa/movies?val=nowplaying"
SCENE_SOON = "https://www.scenecinemas.sa/movies?val=comingsoon"


def read() -> str:
    return INDEX.read_text(encoding="utf-8")


def write(s: str) -> None:
    INDEX.write_text(s, encoding="utf-8")


def sub(s: str, old: str, new: str, *, required: bool = True) -> str:
    if old not in s:
        if required:
            raise SystemExit("!! not found: " + old[:140].replace("\n", "\\n"))
        return s
    return s.replace(old, new, 1)


# ---------------------------------------------------------------- box office data
def chain_map(vox=None, muvi=None, scene=None, empire=None):
    c, u = [], {}
    if vox:
        c.append("vox"); u["vox"] = VOX + vox
    if muvi:
        c.append("muvi"); u["muvi"] = MUVI + muvi
    if scene == "now":
        c.append("scene"); u["scene"] = SCENE_NOW
    elif scene == "soon":
        c.append("scene"); u["scene"] = SCENE_SOON
    if empire:
        c.append("empire"); u["empire"] = empire if str(empire).startswith("http") else EMPIRE + empire
    return c, u


DUR_AR = {"2س 30د": "ساعتان و30 دقيقة", "2س 0د": "ساعتان", "1س 43د": "ساعة و43 دقيقة",
          "1س 45د": "ساعة و45 دقيقة", "1س 30د": "ساعة و30 دقيقة"}


def item(id, t, en, y, g, r, lang, st, date, chains, syn, dur=""):
    c, u = chains
    return {"id": id, "t": t, "en": en, "y": y, "g": g, "r": r, "lang": lang,
            "st": st, "date": date, "c": c, "u": u, "syn": syn, "dur": dur, "_o": 0,
            "img": IMG.get(id, ""), "type": "film", "dur2": DUR_AR.get(dur, dur)}


IMG = {
    "thg-reaping": "P_HO00013542_1790335408400.png",
    "hadoota": "P_HO00013755_1793793510180.jpg",
    "hexed": "P_HO00013335_1795158985488.jpg",
    "focker-in-law": "P_HO00013100_1792992744914.jpg",
    "lela-bazit-khalis": "P_HO00013904_1795158862960.jpg",
    "paper-tiger": "P_HO00013773_1792993069513.jpg",
    "travellers-hell": "P_HO00013699_1792937580001.jpeg",
    "i-play-rocky": "P_HO00013824_1793870958335.jpg",
    "you-can-see-everything": "P_HO00013875_1795010215072.jpg",
    "crypto": "P_HO00013669_1795016162041.jpg",
    "clayface": "P_HO00013587_1792992609492.jpg",
    "cat-in-the-hat": "P_HO00012362_1793613218305.jpg",
    "rob-a-bank": "P_HO00013184_1793870929412.jpg",
    "sense-sensibility": "P_HO00013636_1789645652221.jpg",
    "ghost-soldier": "P_HO00013778_1793271949024.jpg",
    "fjord": "P_HO00013823_1793870893965.jpg",
    "grin": "P_HO00013918_1795522326203.jpg",
    "scorpion": "P_HO00013877_1795010121138.jpg",
    "al-oyoon-al-sahera": "P_HO00013928_1795441649586.jpg",
    "ebenezer": "https://upload.wikimedia.org/wikipedia/en/c/ca/Ebenezer_poster.jpg",
    "yeh-prem-mol-liya": "P_HO00013826_1793871106579.jpg",
    "hail-mary": "P_HO00013876_1795009975553.jpg",
    "om-chapter1": "P_HO00013803_1793271980321.jpg",
    "aakasamlo-oka-tara": "P_HO00013883_1794903034791.jpg",
    "cosmic-samson": "P_HO00013779_1792993182052.jpg",
    "bachelor-party-deux": "P_HO00013805_1793271848709.jpg",
    "scene-tamil": "P_HO00013752_1792133534777.jpg",
    "gun-maaster-g9": "P_HO00013754_1792992790280.jpg",
    "dune-1-re": "P_HO00013767_1795158819474.jpg",
    "dune-2-re": "P_HO00013768_1795158825707.jpg",
    "violent-night-2": "P_HO00013590_1787744179734.jpg",
    "mayan-ch1": "P_HO00013770_1794814859750.jpg",
    "maserati": "P_HO00013800_1793271925355.jpg",
    "spiderman-brand-new-day": "P_HO00013919_1795159425177.jpg",
    "train": "P_HO00013801_1793272171266.jpg",
    "eetha": "P_HO00013830_1793870868003.jpg",
    "hello-kadhal": "P_HO00013873_1795158967541.jpg",
    "vrushakarma": "P_HO00013915_1795159477426.jpg",
    "maatrubhumi": "P_HO00013923_1795159442210.jpg",
    "sophia": "P_HO00013909_1795159459330.jpg",
    "wicker": "https://upload.wikimedia.org/wikipedia/en/a/a3/Wicker_poster.jpeg",
    "above-below": "https://upload.wikimedia.org/wikipedia/en/a/ad/Above_the_Below_poster.jpeg",
    "dune-3": "P_HO00013132_1795009844803.jpg",
    "avengers-doomsday": "P_HO00013527_1784878779866.jpg",
    "jumanji-open-world": "https://upload.wikimedia.org/wikipedia/en/1/1d/Jumanji_Open_World_poster.jpg",
    "angry-birds-3": "https://upload.wikimedia.org/wikipedia/en/0/08/The_Angry_Birds_Movie_3_teaser_poster.jpg",
    "bts-arirang": "P_HO00013816_1793880287431.jpg",
}
for _k, _v in list(IMG.items()):
    if not _v.startswith("http"):
        IMG[_k] = VOX_POSTER + _v

NOW = [
    item("thg-reaping", "مباريات الجوع: شروق الشمس في الحصاد", "The Hunger Games: Sunrise on the Reaping",
         2026, ["أكشن", "مغامرة", "خيال علمي"], "PG15", "إنجليزي", "now", "2026-11-19",
         chain_map("the-hunger-games-sunrise-on-the-reaping", "the-hunger-games-sunrise-on-the-reaping", "now", "2043/1"),
         "قبل 24 سنة من كاتنيس: الدورة الخمسين لمباريات الجوع، وهيمتش أبيرناثي يدخل الساحة وهو يحمل ماضيه وعائلته. الفيلم مبني على رواية سوزان كولينز الأخيرة قبل ثلاثية كاتنيس.", "2س 30د"),
    item("hadoota", "حدوتة", "Hadoota", 2026, ["كوميديا", "دراما"], "PG15", "عربي (مصري)", "now", "2026-11-12",
         chain_map("hadoota-arabic", "hadoota-egyptian-", "now", "2172/1"),
         "الفيلم الأكثر عرضًا في السعودية هذا الأسبوع: أحمد حلمي وأمينة خليل في حكاية عائلية كوميدية درامية عن الأب الذي يحاول لمّ شمل بيته.", "2س 0د"),
    item("hexed", "مسحور", "Hexed", 2026, ["أنيميشن", "مغامرة", "فانتازيا"], "PG12", "إنجليزي", "now", "2026-11-25",
         chain_map("hexed", "hexed", "now", "2217/1"),
         "أنيميشن ديزني الجديد: حكاية سحر تفتح بابها على عائلة مشغولة بالتعاويذ والاختيارات الصعبة. يُعرض بنسختين: إنجليزية وعربية.", "1س 43د"),
    item("focker-in-law", "فوكر إن لو", "Focker In-Law", 2026, ["كوميديا"], "R18", "إنجليزي", "now", "2026-11-25",
         chain_map("focker-in-law", "focker-in-law", "now", "1896/1"),
         "العودة إلى عائلة فوكر: روبرت دي نيرو وبن ستيلر وأريانا غراندي في كوميديا الأصهار الجديدة التي تفتح كل الملفات الحساسة.", "1س 45د"),
    item("lela-bazit-khalis", "ليلة بازيط خالص", "Lela Bazit Khalis", 2026, ["كوميديا"], "R18", "عربي (مصري)", "now", "2026-11-26",
         chain_map("lela-bazit-khalis-arabic", "lela-bazit-khalis-egyptian-", "now", None),
         "كوميديا مصرية جديدة في سينمات السعودية، تدور حول ليلة واحدة تقلب ترتيب الأمور على أهلها."),
    item("paper-tiger", "نمر من ورق", "Paper Tiger", 2026, ["جريمة", "دراما"], "R15", "إنجليزي", "now", "2026-11-26",
         chain_map("paper-tiger", "paper-tiger", "now", "2138/1"),
         "شقيقان مصممان على الحلم الأمريكي، فتنتهي بهما الحكاية داخل شؤون المافيا الروسية. دراما جريمة عن الثمن الذي يتقاضاه الحلم."),
    item("travellers-hell", "جحيم المسافرين", "Traveller's Hell", 2026, ["دراما", "إثارة"], "R15", "عربي", "now", "2026-11-19",
         chain_map("travellers-hell-arabic", "traveller-s-hell-arabic-", "now", "2163/1"),
         "رحلة تتحول إلى كابوس: دراما عربية بإثارة تصعيدية عن مسافرين يجدون أنفسهم أمام قدر لم يخططوا له.", "1س 30د"),
    item("i-play-rocky", "أنا من سيؤدي دور روكي", "I Play Rocky", 2026, ["سيرة", "دراما"], "R15", "إنجليزي", "now", "2026-11-19",
         chain_map("i-play-rocky", "i-play-rocky", None, "2113/1"),
         "من إنتاج Amazon MGM: كيف يصنع ممثل مغمور تاريخه برفض الدور الأول، فتصل قصته إلى شاشة روكي. سيرة خلف الكواليس."),
    item("you-can-see-everything", "يمكنك أن ترى كل شيء", "You Can See Everything", 2026, ["دراما"], "R15", "إنجليزي", "now", "2026-11-19",
         chain_map("you-can-see-everything", "you-can-see-everything", "now", "2216/1"),
         "دراما A24 التي تُبني على صوت نساء جمعتهن أم واحدة غير عادية، وتحكي عن الذاكرة والحكم والقبول."),
    item("crypto", "كريبتو", "Crypto", 2026, ["دراما", "إثارة"], "PG15", "عربي (مصري)", "now", "2026-11-26",
         chain_map("crypto-arabic", "crypto-egyptian-", "now", "2135/1"),
         "فيلم مصري عن طفرة العملات الرقمية: مصائر صغيرة تُصعدها الشاشات وتُسقطها الأرقام. دراما اجتماعية بإيقاع إثارة."),
    item("clayface", "كلايفِيس", "Clayface", 2026, ["رعب", "إثارة"], "R18", "إنجليزي", "now", "2026-10-23",
         chain_map("clayface", "clayface", None, None),
         "من عالم DC: ممثل مشوّه يتحول إلى كتلة طين تتبدّل، فيغرق في هوس البطولة والانتقام. رعب جسدي عن ثقافة الشاشة."),
    item("cat-in-the-hat", "القط ذو القبعة", "The Cat in the Hat", 2026, ["أنيميشن", "كوميديا", "عائلي"], "PG", "إنجليزي · عربي", "now", "2026-11-05",
         chain_map("the-cat-in-the-hat", "the-cat-in-the-hat", "now", "1874/1"),
         "القط الأشهر في كتابات دكتور سوس يعود أنيميشن كاملًا: يوم فوضوي في بيت طفلين، فوضى منظمة بعناية. متاح بالعربية.", "1س 30د"),
    item("rob-a-bank", "كيف تسرق مصرفًا", "How to Rob a Bank", 2026, ["أكشن", "كوميديا", "جريمة"], "R15", "إنجليزي", "now", "2026-11-13",
         chain_map("how-to-rob-a-bank", "how-to-rob-a-bank", None, None),
         "سرقة مصرف تُدار بخطة محكمة على الورق، وتتشابك على الأرض. أكشن كوميدي من MGM و87North بأسلوب الحركة السريعة."),
    item("sense-sensibility", "العقل والعاطفة", "Sense and Sensibility", 2026, ["رومانسي", "دراما"], "PG15", "إنجليزي", "now", "2026-10-16",
         chain_map("sense-and-sensibility", None, None, None),
         "قراءة جديدة لرواية جين أوستن: شقيقتان بين العقل والحس في مجتمع يقيس الإنسان بما يملك. رومانسية كلاسيكية بإنتاج Focus Features."),
    item("ghost-soldier", "الجندي الشبح", "Ghost Soldier", 2026, ["أكشن"], "PG15", "إنجليزي", "now", "2026-11-11",
         chain_map("ghost-soldier", "ghost-soldier", None, "2187/1"),
         "جندي مدرّب على الاختفاء يعود من مهمة لا يُفترض أنه نجا منها. أكشن عسكري من Columbia وMandalay."),
    item("fjord", "فيورد", "Fjord", 2026, ["دراما"], "R15", "إنجليزي", "now", "2026-11-26",
         chain_map("fjord", "fjord", "now", "2210/1"),
         "عائلة مهاجرة تعيش في النرويج تحت تحقيق لا يترك أحدًا في حاله. دراما أوروبية عن الانتماء والشك، بتمثيل سيباستيان ستان."),
    item("grin", "غرين", "Grin", 2026, ["رعب"], "R18", "إنجليزي", "now", "2026-11-26",
         chain_map("grin", "grin", "now", "2232/1"),
         "لعبة لوحية قديمة تُطلق كيانًا يطارد من يخفي أسرارًا. رعب بيت مغلق على طريقة أفلام الاستحواذ."),
    item("scorpion", "العقرب", "Scorpion", 2026, ["أكشن"], "R15", "إنجليزي", "now", "2026-11-26",
         chain_map("scorpion", "scorpion", "now", "2178/1"),
         "آرون إيكهارت في أكشن انتقامي سريع الإيقاع حول رجل صنع نفسه في عالم لا يعطي فرصًا ثانية."),
    item("al-oyoon-al-sahera", "العيون الساهرة", "Al Oyoon Al Sahera", 2026, ["إثارة", "جريمة", "دراما"], "R18", "عربي", "now", "2026-11-12",
         chain_map("al-oyoon-al-sahera-arabic", "the-watchful-eyes-arabic-", "now", "2228/1"),
         "طفلة عمرها خمس سنوات تختفي من مول في الرياض. ضابط التحقيقات الجنائية الذي فقد ابنه يقود البحث، فيصل إلى شبكة مخدرات وسر عائلي.", "1س 30د"),
    item("ebenezer", "إبنزر", "Ebenezer", 2026, ["دراما"], "PG15", "إنجليزي", "now", "2026-11-12",
         (["muvi"], {"muvi": MUVI + "ebenezer"}),
         "قراءة جديدة لـ«ترنيمة عيد الميلاد»: رجل يملك كل شيء إلا نفسه، تطرق ليلته أرواح ماضيه. دراما عيد بإنتاج باراماونت."),
    item("yeh-prem-mol-liya", "Yeh Prem Mol Liya", "Yeh Prem Mol Liya", 2026, ["رومانسي", "دراما"], "PG15", "هندي", "now", "2026-11-27",
         chain_map("yeh-prem-mol-liya-hindi", "yeh-prem-mol-liya-hindi-", "now", "2218/1"),
         "من بوليوود: حكاية حب بأسعار عالية، بين ما يشترطه الأهل وما يختاره القلب."),
    item("hail-mary", "هيل ماري", "Hail Mary", 2026, ["أكشن", "إثارة"], "R18", "ملايايالم", "now", "2026-11-27",
         chain_map("hail-mary-malayalam", None, None, None),
         "من سينما ملايايالم: رجل يصل إلى بلدة صغيرة وتتبعه وجوه من ماضيه. أكشن جنوب هندي بجرعات عالية."),
    item("om-chapter1", "OM: الفصل الأول — أوديرام", "OM - Chapter 1: Udhiram - The Blood", 2026, ["أكشن"], "R15", "تاميل", "now", "2026-11-19",
         chain_map("om-chapter-1-udhiram-the-blood-tamil", None, None, "2191/1"),
         "الفصل الأول من ملحمة أكشن تاميلية عن الدم والثأر، بتصوير ضخم ومشاهد قتال مصممة للشاشة الكبيرة."),
    item("aakasamlo-oka-tara", "Aakasamlo Oka Tara", "Aakasamlo Oka Tara", 2026, ["دراما"], "PG15", "ملايايالم", "now", "2026-11-27",
         chain_map("aakasamlo-oka-tara-malayalam", None, None, None),
         "دراما ملايايالم عن فتاة تنظر إلى السماء وتعاند قدرها، بلغة بسيطة وموسيقى حاضرة."),
    item("cosmic-samson", "كوميك سامسون", "Cosmic Samson", 2026, ["أكشن", "كوميديا"], "R15", "ملايايالم", "now", "2026-11-27",
         chain_map("cosmic-samson-malayalam", None, None, None),
         "كوميديا أكشن ملايايالم عن بطل محلي يدّعي قوة كونية، فتجرّه دعاباته إلى مهمة أكبر من حجمه."),
    item("bachelor-party-deux", "Bachelor Party D'eux", "Bachelor Party D'eux", 2026, ["كوميديا"], "R18", "ملايايالم", "now", "2026-11-20",
         chain_map("bachelor-party-deux-malayalam", None, None, None),
         "حفلة عزوبية تخرج عن السيطرة في آخر ليلة قبل الزفاف. كوميديا ملايايالم على إيقاع الفوضى."),
    item("scene-tamil", "Scene", "Scene", 2026, ["جريمة", "إثارة"], "R18", "تاميل", "now", "2026-11-27",
         chain_map("scene-tamil", None, None, None),
         "فيلم تاميلي عن عالم يقرره من يملك المشهد. جريمة وإثارة بأسلوب جديد في السينما الجنوبية."),
    item("gun-maaster-g9", "Gun Maaster G9", "Gun Maaster G9", 2026, ["أكشن"], "R18", "هندي", "now", "2026-11-27",
         chain_map("gun-maaster-g9-hindi", "gun-maaster-g9-hindi-", None, None),
         "أكشن هندي عن قناص محترف يجمع بين الحرب والاختيار الشخصي، بمشاهد مطاردة ممتدة."),
    item("dolphin-boy-2", "Dolphin Boy 2", "Dolphin Boy 2", 2026, ["أنيميشن", "عائلي"], "PG", "مدبلج", "now", "2026-11-26",
         (["muvi"], {"muvi": MUVI + "dolphin-boy-2"}),
         "أنيميشن عائلي عن صبي يصادق الدلافين ويحرس البحر الذي يكبر فيه. مناسب للأطفال."),
    item("tad-magic-lamp", "Tad and the Magic Lamp", "Tad and the Magic Lamp", 2026, ["أنيميشن", "عائلي"], "PG", "مدبلج", "now", "2026-11-26",
         (["muvi"], {"muvi": MUVI + "tad-and-the-magic-lamp"}),
         "مغامرة أنيميشن عن فتى يجد مصباحًا سحريًا، فيتعلم أن الأمنيات ليست الحل دائمًا."),
]

SOON = [
    item("dune-1-re", "كثيب (إعادة عرض)", "Dune: Part One (Re-Release)", 2021, ["خيال علمي", "مغامرة"], "PG12", "إنجليزي", "soon", "2026-12-02",
         chain_map("dune-part-one-re-release", "dune-re-release-", "soon", "2237/1"),
         "إعادة عرض الجزء الأول على شاشات السعودية قبل الخاتمة: بول أتريدس يترك كوكبه إلى أراكيس، البداية التي صنعت الثلاثية."),
    item("dune-2-re", "كثيب: الجزء الثاني (إعادة عرض)", "Dune: Part Two (Re-Release)", 2024, ["خيال علمي", "مغامرة"], "R15", "إنجليزي", "soon", "2026-12-02",
         chain_map("dune-part-two-re-release", "dune-part-two-re-release-", "soon", "2236/1"),
         "الجزء الثاني يعود للشاشة: بول يتحد مع الفريمن في طريق الانتقام، ويقف بين حبه ومستقبل الكون."),
    item("violent-night-2", "ليلة عنيفة 2", "Violent Night 2", 2026, ["أكشن", "كوميديا"], "R18", "إنجليزي", "soon", "2026-12-03",
         chain_map("violent-night-2", "violent-night-2", "soon", "2075/1"),
         "سانتا فقد سحره، والمركز التجاري في خطر: ديفيد هاربر وكريستين بيل في أكشن عيد دموي وكوميدي. متاح بالعربية المترجمة."),
    item("mayan-ch1", "مايان: ما وراء الظلال — الفصل الأول", "Mayan: Beyond the Shadows: Chapter 1", 2026, ["غموض", "إثارة"], "R18", "ملايايالم", "soon", "2026-12-03",
         chain_map("mayan-beyond-the-shadows-chapter-1-malayalam", "mayan-chapter-1-malayalam-", "soon", "2209/1"),
         "ضابط شرطة يحقق في طقوس قديمة وأسرار تعود إلى كيرالا وخارجها. غموض ملايايالم بأجواء مظلمة."),
    item("maserati", "مازيراتي: الأخوان", "Maserati: The Brothers", 2026, ["دراما", "سيرة"], "R18", "إنجليزي", "soon", "2026-12-03",
         chain_map("maserati-the-brothers", "maserati-the-brothers", "soon", "2215/1"),
         "من ورشة بولونيا 1914 إلى إنديانابوليس 500: أنتوني هوبكنز وآل باتشينو وجيسيكا ألبا في دراما سباقات عن الإخوة الذين صنعوا مازيراتي."),
    item("spiderman-brand-new-day", "سبايدرمان: يوم جديد", "Spider-Man: Brand New Day", 2026, ["أكشن", "خيال علمي"], "R18", "إنجليزي", "soon", "2026-12-03",
         chain_map("spider-man-brand-new-brand-new-day", "spider-man-brand-new-day-re-release", None, None),
         "بيتر باركر في عالم لا يتذكره أحد: يعمل بدوام كامل كسبايدرمان، ويواجه تغيّرًا داخليًا قد يكون هو نفسه الخطر الجديد."),
    item("train", "Train", "Train", 2026, ["إثارة", "جريمة"], "R18", "تاميل", "soon", "2026-12-04",
         chain_map("train-tamil", "train-tamil-", None, None),
         "قطار واحد إلى تشيناي، وجرائم تتوالى على متنه: فيجايا سيثوباثي في إثارة تاميلية لا تخرج من المقصورة."),
    item("eetha", "Eetha", "Eetha", 2026, ["دراما", "سيرة"], "R18", "هندي", "soon", "2026-12-04",
         chain_map("eetha-hindi", "eetha", None, None),
         "سيرة فيثاباي نارايانغاونكار، فنانة تماشا ولاڤاني صعدت من قاع المجتمع إلى أشهر مسارح ماهاراشترا."),
    item("hello-kadhal", "Hello Kadhal", "Hello Kadhal", 2026, ["رومانسي", "كوميديا"], "R18", "تاميل", "soon", "2026-12-04",
         chain_map("hello-kadhal-tamil", "hello-kadhal", "soon", None),
         "ثلاثة غرباء يلتقون في رحلة غير متوقعة، فتتغير نظرتهم للحب والعلاقات. رومانسية تاميلية خفيفة."),
    item("vrushakarma", "Vrushakarma", "Vrushakarma", 2026, ["أكشن", "مغامرة"], "R18", "تيلوغو", "soon", "2026-12-04",
         chain_map("vrushakarma-telugu", "vrushakarma", "soon", None),
         "صائد كنوز وعالمة آثار وطالبة تاريخ يفككون نقوشًا قديمة تخص نبوءة مرتبطة بسلالة ملكية ونهاية قريبة. أكشن تيلوغو."),
    item("maatrubhumi", "Maatrubhmi: May War Rest in Peace", "Maatrubhmi: May War Rest in Peace", 2026, ["أكشن", "دراما"], "R18", "هندي", "soon", "2026-12-04",
         chain_map("maatrubhmi-may-war-rest-in-peace-hindi", "maatrubhumi", "soon", None),
         "سلمان خان في دراما حرب عن قائد يحمي رجاله في الميدان وعائلاتهم في البيت. عن التضحية لا عن الانتصار."),
    item("sophia", "صوفيا", "Sophia", 2026, ["إثارة", "دراما"], "R18", "عربي", "soon", "2026-12-10",
         chain_map("sophia-arabic", None, None, None),
         "أم تأخذ ابنتها إلى تونس للقاء زوج منفصل، فتختفي الطفلة ويحيط بالعائلة كذب من كل جهة. إثارة عربية ببطولة ذافر العابدين."),
    item("wicker", "Wicker", "Wicker", 2026, ["كوميديا", "رومانسي"], "R15", "إنجليزي", "soon", "2026-12-10",
         chain_map(None, None, "soon", None),
         "كوميديا رومانسية عن شخصين يلتقيان في المكان الخطأ للسبب الصحيح. من إنتاج Black Bear."),
    item("bury-the-devil", "Bury The Devil", "Bury The Devil", 2026, ["رعب"], "R18", "إنجليزي", "soon", "2026-12-10",
         chain_map(None, None, "soon", None),
         "رعب عن دفن لا يكتمل، وسر يعود إلى السطح كلما حاول أهله نسيانه."),
    item("above-below", "Above the Below", "Above the Below", 2026, ["إثارة"], "R18", "إنجليزي", "soon", "2026-12-03",
         chain_map(None, "above-the-below", "soon", None),
         "ثلاثة رواد فضاء محاصرون في أعماق المحيط بعد أن فقدوا الاتصال بالسطح. إثارة بقاء بإخراج وتمثيل إدريس إلبا."),
    item("monster-mia", "Monster Mia", "Monster Mia", 2026, ["أنيميشن", "عائلي"], "PG", "إنجليزي", "soon", "2026-12-03",
         chain_map(None, "monster-mia", None, None),
         "أنيميشن عائلي عن وحش صغير يكتشف أن الشجاعة ليست في الحجم. مناسب للأطفال."),
    item("gupi", "Gupi والملك الغاضب", "Gupi & the Grumpy King", 2026, ["أنيميشن", "عائلي"], "PG", "عربي مدبلج", "soon", "2026-12-03",
         chain_map(None, None, None, "https://ksa.empirecinemas.com/en"),
         "أنيميشن مدبلج بالعربية عن صبي يصل إلى مملكة ملكها غاضب دائمًا، ويحاول أن يُضحكه. مناسب للأطفال."),
    item("dune-3", "كثيب: الجزء الثالث", "Dune: Part Three", 2026, ["خيال علمي", "مغامرة"], "PG15", "إنجليزي", "soon", "2026-12-17",
         chain_map("dune-part-three", "dune-part-three", "soon", "2080/1"),
         "خاتمة ثلاثية فيلنوف عن رواية «مسيح كثيب»: تيموثي شالاميه وزندايا وفلورنس بيو في نهاية حكم بول أتريدس. عرض مبكر في VOX يوم 15 ديسمبر."),
    item("avengers-doomsday", "المنتقمون: يوم القيامة", "Avengers: Doomsday", 2026, ["أكشن", "خيال علمي", "مغامرة"], "R18", "إنجليزي", "soon", "2026-12-16",
         chain_map("avengers-doomsday", "avengers-doomsday", "soon", "2121/1"),
         "أبطال من ثلاثة عوالم يُجمعون أمام خطر واحد قد يمحو كل ما يعرفونه. كريس إيفانز وروبرت داوني جونيور وبيدرو باسكال. الحجز المسبق مفتوح."),
    item("jumanji-open-world", "جومانجي: العالم المفتوح", "Jumanji: Open World", 2026, ["مغامرة", "كوميديا"], "R18", "إنجليزي", "soon", "2026-12-24",
         chain_map("jumanji-open-world", "jumanji-open-world", "soon", "2235/1"),
         "هذه المرة اللعبة تخرج من الكونسول: دواين جونسون وكيفن هارت وجاك بلاك وكارين جيلان يعودون إلى الفوضى في عالمنا."),
    item("athimanoharam", "Athimanoharam", "Athimanoharam", 2026, ["دراما"], "R18", "ملايايالم", "soon", "2026-12-24",
         chain_map("athimanoharam-malayalam", "athimanoharam", None, None),
         "ضابط شرطة بين ضغط العمل وتفكك بيته، يحاول أن ينجو من يومين في الوقت نفسه. دراما ملايايالم بمشاركة موهان لال."),
    item("king", "King", "King", 2026, ["أكشن"], "R18", "هندي", "soon", "2026-12-24",
         chain_map("king-hindi", "king-hindi", None, None),
         "شاه روخ خان وديبيكا بادوكون في الفيلم الأضخم هنديًا هذا الموسم. أكشن واسع بمعايير IMAX."),
    item("angry-birds-3", "الطيور الغاضبة 3", "The Angry Birds Movie 3", 2026, ["أنيميشن", "عائلي"], "R18", "إنجليزي", "soon", "2026-12-24",
         chain_map("the-angry-birds-movie-3", "the-angry-birds-movie-3", "soon", "2239/1"),
         "الطيور الغاضبة تعود بمهمة جديدة: نجاة الأبوة وإنقاذ العالم في العطلة نفسها. عائلي للعطلة."),
    item("bts-arirang", "BTS World Tour 'Arirang' — عرض مباشر", "BTS WORLD TOUR 'ARIRANG' IN JAKARTA: LIVE VIEWING", 2026, ["موسيقي"], "PG15", "إنجليزي", "soon", "2026-12-29",
         chain_map("bts-world-tour-arirang-in-jakarta-live-viewing", None, None, None),
         "الحفل الختامي لجولة BTS في جاكرتا يُنقل إلى السينما: أداء كامل وصوت القاعة في صالة مغلقة."),
    item("mamsous", "ممسوس", "Mamsous", 2026, ["رعب"], "R18", "عربي", "soon", "2026-12-31",
         chain_map(None, None, "soon", None),
         "فريق شاب يبث رحلته إلى أماكن تُنسب للجن في مصر، فيوقظ كيانًا له حساب قديم مع عائلة أحدهم. رعب عربي."),
    item("voice-message", "Voice Message", "Voice Message", 2026, ["رعب"], "R18", "إنجليزي", "soon", "2027-01-07",
         chain_map(None, None, "soon", None),
         "رسالة صوتية أخيرة من أختها تفتح لنَايا بابًا لا يُغلق، والكيان نفسه يبحث عن مضيف جديد. رعب نفسي."),
    item("children-blood-bone", "أبناء الدم والعظم", "Children of Blood and Bone", 2026, ["فانتازيا", "أكشن"], "R18", "إنجليزي", "soon", "2027-01-14",
         chain_map(None, None, None, "2240/1"),
         "في عالم أوريشا، فتاة تبحث عن السحر الذي سُلب من شعبها، وتتحالف مع أبناء الملك ضده. فانتازيا ملحمية بإخراج جينا برينس-بيثوود."),
    item("love-on-tap", "Love on Tap", "Love on Tap", 2026, ["رومانسي", "كوميديا"], "R18", "إنجليزي", "soon", "2027-01-21",
         chain_map(None, None, "soon", None),
         "صاحبة مصنع جعة عنيدة ومسوّق لامع يحاولان إنقاذ العمل، فتختمر قصة حب لم تكن في الخطة. رومانسية خفيفة."),
    item("remain", "Remain", "Remain", 2026, ["رعب"], "R18", "إنجليزي", "soon", "2027-02-04",
         chain_map(None, None, "soon", None),
         "رعب عن مكان لا يسمح لمن يدخله أن يغادره كاملًا. من قوائم Scene القادمة."),
    item("cocomelon", "Cocomelon: الفيلم", "Cocomelon: The Movie", 2026, ["أنيميشن", "عائلي"], "PG", "مدبلج", "soon", "2027-02-04",
         chain_map(None, None, "soon", None),
         "عالم Cocomelon إلى الشاشة الكبيرة: أغانٍ وألوان وقصص صغيرة لأصغر الحاضرين."),
    item("narnia", "نارنيا: ابن أخ الساحر", "Narnia: The Magician's Nephew", 2026, ["فانتازيا", "مغامرة"], "PG", "إنجليزي", "soon", "2027-02-11",
         chain_map(None, None, "soon", None),
         "البداية الزمنية لنارنيا: حلقات سحرية تفتح بين العوالم، وأصل الأسد والبرّية. فانتازيا عائلية."),
    item("kpop-debut", "K-Pop: The Debut", "K-Pop: The Debut", 2026, ["موسيقي"], "PG", "إنجليزي", "soon", "2027-02-11",
         chain_map(None, None, None, "https://ksa.empirecinemas.com/en"),
         "فيلم موسيقي عن طريق فرقة كيبوب من التدريب إلى أول عرض. من قوائم Empire القادمة."),
]

GENRES = ["أكشن", "أنيميشن", "كوميديا", "دراما", "خيال علمي", "رعب", "مغامرة", "إثارة",
          "جريمة", "رومانسي", "عائلي", "سيرة", "غموض", "موسيقي", "فانتازيا"]

for _i, _x in enumerate(NOW + SOON):
    _x["_o"] = _i
BO21 = {
    "updated": "29 نوفمبر 2026",
    "chains": {"vox": "VOX Cinemas", "muvi": "muvi Cinemas", "scene": "Scene Cinemas", "empire": "Empire Cinemas"},
    "genres": GENRES,
    "items": NOW + SOON,
}


# ---------------------------------------------------------------- stage 1
def remove_boxoffice_from_news(s: str) -> str:
    # viewMovies — drop the catalog tabs/panel
    old = (
        "    + '<div class=\"segBar\" id=\"mvSeg\" role=\"tablist\"><button type=\"button\" class=\"on\" data-s=\"recent\" role=\"tab\" aria-selected=\"true\">صدر من شهرين</button>'\n"
        "    + '<button type=\"button\" data-s=\"soon\" role=\"tab\" aria-selected=\"false\">راح ينزل قريبًا</button><span class=\"segMeta\" id=\"mvSegMeta\"></span></div>'\n"
        "    + '<div id=\"mvCatPanel\"><div class=\"panel\">يجهز كتالوج الأفلام…</div></div>'\n"
    )
    s = sub(s, old, "")
    s = sub(s, "  mvMount();\n  mvCatMount('recent');\n  const seg=document.getElementById('mvSeg');\n  if(seg) seg.addEventListener('click',e=>{ const b=e.target.closest('button[data-s]'); if(!b) return;\n    seg.querySelectorAll('button').forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-selected',x===b?'true':'false');});\n    mvCatMount(b.dataset.s); });\n", "  mvMount();\n")
    s = sub(s, "setStatus('ok','أفضل 30 لكل تصنيف + كتالوج آخر شهرين والقادم');", "setStatus('ok','أفضل 30 فيلمًا لكل تصنيف · الأخبار والمراجعات هنا، وشباك التذاكر في صفحته');")
    s = sub(s, "+ '<p class=\"sub\">أفضل 30 لكل تصنيف فوق، وتحته الأفلام التي صدرت في آخر شهرين أو ستنزل — بوسترات حقيقية وتقييم IMDb وRotten Tomatoes.</p>'",
            "+ '<p class=\"sub\">أفضل 30 فيلمًا في كل تصنيف بتقييم IMDb وRotten Tomatoes وبوستر حقيقي — وشباك التذاكر (ما يُعرض الآن وقريبًا في السعودية) صار في صفحته المستقلة <a href=\"#/boxoffice\">شباك التذاكر</a>.</p>'")

    # viewAnime — same
    old_a = (
        "    + '<div class=\"segBar\" id=\"anSeg\" role=\"tablist\"><button type=\"button\" class=\"on\" data-s=\"recent\" role=\"tab\" aria-selected=\"true\">صدر من شهرين</button>'\n"
        "    + '<button type=\"button\" data-s=\"soon\" role=\"tab\" aria-selected=\"false\">راح ينزل قريبًا</button><span class=\"segMeta\" id=\"anSegMeta\"></span></div>'\n"
        "    + '<div id=\"anCatPanel\"><div class=\"panel\">يجهز كتالوج الأنمي…</div></div>'\n"
    )
    s = sub(s, old_a, "")
    s = sub(s, "  anCatMount('recent');\n  const seg=document.getElementById('anSeg');\n  if(seg) seg.addEventListener('click',e=>{ const b=e.target.closest('button[data-s]'); if(!b) return;\n    seg.querySelectorAll('button').forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-selected',x===b?'true':'false');});\n    anCatMount(b.dataset.s); });\n", "")
    s = sub(s, "+ '<p class=\"sub\">أفضل 30 لكل نوع فوق، وتحته ما صدر في آخر شهرين وما سينزل — بغلاف حقيقي وتقييم AniList.</p>'",
            "+ '<p class=\"sub\">أفضل 30 عملًا في كل نوع بغلاف حقيقي وتقييم AniList — أخبار الأنمي ومراجعاته هنا، وشباك التذاكر صار في <a href=\"#/boxoffice\">شباك التذاكر</a>.</p>'")
    return s


# ---------------------------------------------------------------- stage 2 + 3
BO21_JS = r"""
/* ===== v21 · شباك التذاكر السعودي الموثّق — يُعرض الآن وقريبًا في السعودية فقط =====
   المصدر: صفحات «What's On / Now Showing» و«Coming Soon» الرسمية لـ VOX Cinemas KSA
   وmuvi Cinemas وScene Cinemas وEmpire Cinemas، 29 نوفمبر 2026.
   قاعدة ثابتة: لا يُدرج عنوان لم تُدرجه سلسلة سعودية، ولا تُعرض سلسلة لا تعرضه. */
const BO21 = __BO21__;
const BO21_CHAIN_LABEL = BO21.chains;
const BO21_SHORT = {vox:"VOX", muvi:"muvi", scene:"Scene", empire:"Empire"};
const BO21_MONTHS = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'];
function bo21Date(iso){
  const m = String(iso || '').match(/^(\d{4})-(\d{2})-(\d{2})$/);
  if(!m) return '';
  return parseInt(m[3], 10) + ' ' + BO21_MONTHS[parseInt(m[2], 10) - 1] + ' ' + m[1];
}
function bo21State(){ return (window.__bo2 && window.__bo2.state) || {type:'all', genre:'all', status:'now'}; }
function bo21Chains(item){
  return (item.c || []).map(id => ({id:id, n:BO21_CHAIN_LABEL[id] || id, u:(item.u || {})[id] || ''}));
}
function bo21Bullets(x){
  const out = [];
  out.push(x.syn);
  const bits = [x.g.join(' · ')];
  if(x.r) bits.push(x.r);
  if(x.lang) bits.push(x.lang);
  if(x.dur2) bits.push(x.dur2);
  out.push(bits.filter(Boolean).join(' · ') + '.');
  const ch = bo21Chains(x).map(c => BO21_SHORT[c.id] || c.n).join(' · ');
  out.push(x.st === 'now'
    ? 'يُعرض الآن في السعودية في: ' + ch + '.'
    : 'يُعرض في سينمات السعودية من ' + bo21Date(x.date) + (ch ? ' في: ' + ch + '.' : '.'));
  return out;
}
function bo21Card(x){
  const now = x.st === 'now';
  const ch = bo21Chains(x);
  return '<article class="bo2card" data-bo21="' + escHtml(x.id) + '" tabindex="0" role="button">'
    + '<div class="bo2pic"><img loading="lazy" decoding="async" alt="" src="' + escHtml(x.img) + '" data-fb="' + fbImg(x.en || x.t, '🎬') + '">'
    + '<span class="bo2st ' + (now ? 'now' : 'soon') + '">' + (now ? 'يعرض الآن' : bo21Date(x.date)) + '</span></div>'
    + '<div class="bo2body"><b>' + escHtml(x.t) + '</b>'
    + (x.t !== x.en ? '<small>' + escHtml(x.en) + '</small>' : '')
    + '<div class="bo2tags">' + x.g.slice(0,2).map(g => '<em>' + escHtml(g) + '</em>').join('') + (x.r ? '<em>' + escHtml(x.r) + '</em>' : '') + '</div>'
    + '<div class="bo2ch">' + ch.map(c => BO21_SHORT[c.id] || c.n).join(' · ') + '</div>'
    + '</div></article>';
}
function bo21List(){
  const st = bo21State();
  let list = BO21.items.slice();
  if(st.type === 'anime') list = list.filter(x => x.type === 'anime');
  else if(st.type === 'film') list = list.filter(x => x.type !== 'anime');
  if(st.status === 'now') list = list.filter(x => x.st === 'now');
  else if(st.status === 'soon') list = list.filter(x => x.st === 'soon');
  if(st.genre !== 'all') list = list.filter(x => (x.g || []).indexOf(st.genre) >= 0);
  const t = x => new Date(x.date).getTime();
  list.sort((a, b) => {
    if(a.st !== b.st) return a.st === 'now' ? -1 : 1;
    return a.st === 'now' ? (a._o - b._o) : (t(a) - t(b));
  });
  return list;
}
function bo21Paint(){
  const grid = document.getElementById('bo2grid'); if(!grid) return;
  const list = bo21List();
  const cnt = document.getElementById('bo2count');
  if(cnt) cnt.innerHTML = '<b>' + list.length + '</b> عنوانًا مطابقًا';
  if(!list.length){
    grid.innerHTML = '<div class="panel bo2empty">' + (bo21State().type === 'anime'
      ? 'ما فيه عنوان أنمي في قوائم السينمات السعودية الآن: VOX وmuvi وScene وEmpire لا تُدرج أي أنمي هذا الأسبوع. القسم يعرض فقط ما تُدرجه السلسلة فعلًا، ويظهر الأنمي هنا أول ما يُدرج.'
      : 'ما فيه عنوان مطابق لهذه الفلاتر — جرّب «الكل».') + '</div>';
    return;
  }
  grid.innerHTML = list.map(bo21Card).join('');
  paintBooks();
}
function bo21Mount(){
  const bar = document.getElementById('bo2bar'); if(!bar) return;
  const state = {type:'all', genre:'all', status:'now'};
  window.__bo2 = {state:state, paint:bo21Paint};
  bar.addEventListener('click', e => {
    const b = e.target.closest('button[data-f]'); if(!b) return;
    const grp = b.dataset.f, val = b.dataset.v;
    state[grp] = val;
    bar.querySelectorAll('button[data-f="' + grp + '"]').forEach(x => x.classList.toggle('on', x === b));
    bo21Paint();
  });
  const grid = document.getElementById('bo2grid');
  if(grid && !grid.dataset.wired){
    grid.dataset.wired = '1';
    grid.addEventListener('click', e => { const c = e.target.closest('[data-bo21]'); if(c) bo21Open(c.dataset.bo21); });
    grid.addEventListener('keydown', e => { if(e.key !== 'Enter' && e.key !== ' ') return; const c = e.target.closest('[data-bo21]'); if(c){ e.preventDefault(); bo21Open(c.dataset.bo21); } });
  }
  bo21Paint();
}
function bo21Open(id){
  const x = BO21.items.filter(i => i.id === id)[0]; if(!x) return;
  const k = vReg({t:x.t, d:x.syn.slice(0, 110), s:'سينمات السعودية · ' + BO21.updated, l:'', img:x.img, p:Date.now(), sec:'boxoffice', b3:bo21Bullets(x)}, {bo21:x});
  openSheet(k);
}
function bo21Chips(grp, opts, cur){
  return '<div class="bo2chips" data-grp="' + grp + '">' + opts.map(o =>
    '<button type="button" data-f="' + grp + '" data-v="' + escHtml(o[0]) + '" class="' + (o[0] === cur ? 'on' : '') + '">' + escHtml(o[1]) + '</button>').join('') + '</div>';
}
"""

VIEW_BO = r"""
function viewBoxOffice(){
  vReset();
  killCharts(); document.title='شباك التذاكر — Infinity';
  document.body.dataset.route='boxoffice'; markNav('boxoffice');
  document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('on', b.dataset.r==='boxoffice'));
  const nowN = BO21.items.filter(x=>x.st==='now').length;
  const soonN = BO21.items.filter(x=>x.st==='soon').length;
  $('#view').innerHTML = '<div class="crumb"><a href="#/">الرئيسية</a> / شباك التذاكر</div>'
    + '<h1 class="view">' + IC.film + 'شباك التذاكر</h1>'
    + '<p class="sub">كل ما يُعرض في سينمات السعودية الآن وما سيُنزل، من صفحات VOX وmuvi وScene وEmpire الرسمية — مع فلترة بالنوع والتصنيف والحالة. <span class="status ok"><span class="dot"></span>محدَّث ' + escHtml(BO21.updated) + '</span></p>'
    + '<div class="kpis">'
    +   '<div class="kpi"><div class="ic">' + IC.film + '</div><div><div class="num">' + nowN + '</div><div class="lbl">يُعرض الآن في السعودية</div></div></div>'
    +   '<div class="kpi"><div class="ic">' + IC.clockIc + '</div><div><div class="num">' + soonN + '</div><div class="lbl">قريبًا بمواعيد معلنة</div></div></div>'
    +   '<div class="kpi"><div class="ic">' + IC.target + '</div><div><div class="num">4</div><div class="lbl">سلاسل سينما موثّقة</div></div></div>'
    +   '<div class="kpi"><div class="ic">' + IC.bolt + '</div><div><div class="num">29</div><div class="lbl">آخر تحديث للقوائم · نوفمبر</div></div></div>'
    + '</div>'
    + '<section class="boSec">'
    +   '<div class="bo2bar" id="bo2bar">'
    +     '<div class="bo2grp"><span class="bo2lbl">النوع</span>' + bo21Chips('type', [['all','الكل'],['film','أفلام'],['anime','أنمي']], 'all') + '</div>'
    +     '<div class="bo2grp"><span class="bo2lbl">التصنيف</span>' + bo21Chips('genre', [['all','الكل']].concat(BO21.genres.map(g=>[g,g])), 'all') + '</div>'
    +     '<div class="bo2grp"><span class="bo2lbl">الحالة</span>' + bo21Chips('status', [['now','يعرض في السينما الآن'],['soon','قريبًا'],['all','الكل']], 'now') + '</div>'
    +     '<div class="bo2count" id="bo2count"></div>'
    +   '</div>'
    +   '<div class="bo2grid" id="bo2grid"></div>'
    + '</section>'
    + '<section class="boSec"><h3 class="bo2h">شباك العالم هذا الأسبوع</h3>' + boBars() + '</section>'
    + '<section class="boSec"><h3 class="bo2h">سلاسل السينما السعودية</h3>' + saSectionHTML() + '</section>'
    + '<div class="boNote">كل عنوان هنا أُخذ من قائمة «يُعرض الآن» أو «قريبًا» الرسمية لـ VOX وmuvi وScene وEmpire يوم 29 نوفمبر 2026، ومواعيد السعودية من صفحات «Coming Soon» نفسها. البطاقة تفتح الزبدة في 3 نقاط والسينمات التي تعرضه فعلًا فقط — ولا تُعرض سلسلة لا تعرضه. وصلات Scene تفتح قائمتها التي فيها الفيلم.</div>';
  bo21Mount();
}
"""


def add_bo_data(s: str) -> str:
    payload = json.dumps(BO21, ensure_ascii=False, separators=(",", ":"))
    block = BO21_JS.replace("__BO21__", payload)
    if "const BO21 = {" in s:
        return s
    anchor = "const BOX_OFFICE={"
    if anchor not in s:
        anchor = "const BO_OFFICE={"
    i = s.find(anchor)
    if i < 0:
        raise SystemExit("!! BO_OFFICE anchor missing")
    return s[:i] + block.strip() + "\n" + s[i:]


def replace_view_bo(s: str) -> str:
    i = s.find("function viewBoxOffice(){")
    if i < 0:
        raise SystemExit("!! viewBoxOffice missing")
    j = s.find("/* v19: «في السينما الآن»", i)
    if j < 0:
        raise SystemExit("!! boShow marker missing")
    return s[:i] + VIEW_BO.strip() + "\n" + s[j:]


# ---------------------------------------------------------------- stage 4 · AI
OFFICE_SCORES = {
    "غاما": (94, "أسرع عرض أنيق وتصدير في السوق: فكرة أو ملف يدخل، شرائح مصممة تخرج — الأول في العروض التقديمية، وخارج الشرائح لا شيء."),
    "جينسبارك": (91, "ينشئ ويصدّر Word وPDF وExcel وSlides، والتعديل الجراحي أضعف من كلود، وعروضه أقل صقلاً من غاما."),
    "كلود": (90, "إضافات أوفيس وCowork تعدّل داخل الملف وتحفظ التنسيق والمعادلات — الأقوى في المستندات، وأضعف من غاما في بناء العرض."),
    "كوبايلوت": (89, "داخل وورد وإكسل وبوربوينت وأوتلوك على Graph وصلاحياتك، وأقل عمقًا خارج مايكروسوفت."),
    "شات جي بي تي": (87, "إضافة PowerPoint وتكامل Sheets وExcel وتحويل ملفات، بلا تصميم عرض بمستوى غاما."),
}


def unify_ai(s: str) -> str:
    # 1) rebalance the office axis so Gamma leads presentations (same axis, same numbers everywhere)
    a = s.find("const SHOWDOWN=")
    if a < 0:
        raise SystemExit("!! SHOWDOWN missing")
    b = s.find("\nconst ", a + 5)
    raw = s[a + len("const SHOWDOWN="):b].rstrip().rstrip(";")
    axes = json.loads(raw)
    for ax in axes:
        if ax.get("id") != "office":
            continue
        items = []
        for it in ax["items"]:
            name = it.get("name")
            if name in OFFICE_SCORES:
                sc, why = OFFICE_SCORES[name]
                it = dict(it, score=sc, why=why, gold=(name == "غاما"))
            items.append(it)
        items.sort(key=lambda x: x["name"] != "غاما")
        ax["items"] = items
    s = s[:a] + "const SHOWDOWN=" + json.dumps(axes, ensure_ascii=False, separators=(",", ":")) + ";" + s[b:]

    # 1b) المقارن التفاعلي: نفس مجموعة المختار الافتراضية (وفيها غاما) حتى يتطابق المتصدر
    s = sub(s,
            "const pick=['جيميناي','شات جي بي تي','كلود','جينسبارك','جروك','بيكل'].filter(n=>allNames.includes(n));",
            "const pick=['جينسبارك','غاما','كلود','كوبايلوت','جيميناي','شات جي بي تي','جروك','بيكل'].filter(n=>allNames.includes(n));")

    # 2) picker step4 — one source of truth with the interactive comparator
    old_start = "    const idx = goal.axes.map(a => ({ti:SHOWDOWN.findIndex(t => t.id === a.id), w:a.w})).filter(o => o.ti >= 0);"
    i = s.find(old_start)
    if i < 0:
        raise SystemExit("!! picker step4 missing")
    endmark = "}).filter(x => x && x.c > 0).sort((a, b) => b.fit - a.fit).slice(0, 3);"
    j = s.find(endmark, i)
    if j < 0:
        raise SystemExit("!! picker sort missing")
    new = """    const primary = goal.axes[0] && goal.axes[0].id;
    const ti = SHOWDOWN.findIndex(t => t.id === primary);
    const axis = ti >= 0 ? SHOWDOWN[ti] : null;
    const mustTi = SHOWDOWN.findIndex(t => t.id === goal.must);
    const prioList = prio && (prio.id === 'local' || prio.id === 'api') ? (AI_PRIO_NAMES[prio.id] || []) : null;
    /* مصدر واحد للترتيب والدرجات: نفس محور المقارن التفاعلي ونفس أرقامه */
    const res = (axis ? axis.items : []).map((it, ix) => {
      const n = it.name;
      if(!byName[n]) return null;
      const must = mustTi >= 0 ? scoreAxis(n, mustTi) : null;
      if(goal.must && (must == null || must < goal.min)) return null;
      if(prioList && prioList.indexOf(n) < 0) return null;
      const tier = AI_PRICE[n] != null ? AI_PRICE[n] : 1;
      if(budget.id !== 'any' && tier < budget.tier) return null;
      return {n:n, score:it.score, ix:ix, why:it.why, tag:it.tag, tier:tier};
    }).filter(Boolean).sort((a, b) => (b.score - a.score) || (a.ix - b.ix)).slice(0, 3);"""
    s = s[:i] + new + s[j + len(endmark):]

    # 3) the result cards show the comparator's own score
    s = sub(s,
            """          const why = (SHOWDOWN.find(t => t.id === (goal.must || (goal.axes[0] && goal.axes[0].id))) || {items:[]}).items.find(x => x.name === r.n);""",
            """          const why = r;""")
    s = sub(s,
            "+ '<div class=\"pkName\"><span class=\"pkRank\">' + (i + 1) + '</span>' + escHtml(r.n) + (r.n === best ? '<span class=\"crown\" style=\"position:static;inset:auto;padding:1px 7px;font-size:.6rem\">الأول</span>' : '') + '<span class=\"pkMatch\">' + Math.max(0, Math.min(99, r.fit)) + '%</span></div>'",
            "+ '<div class=\"pkName\"><span class=\"pkRank\">' + (i + 1) + '</span>' + escHtml(r.n) + (r.n === best ? '<span class=\"crown\" style=\"position:static;inset:auto;padding:1px 7px;font-size:.6rem\">الأول</span>' : '') + '<span class=\"pkMatch\">' + r.score + '%</span></div>'")
    s = sub(s,
            "+ '<div class=\"pkWhy\">' + escHtml((why && why.why) || byName[r.n].cat || '') + '</div>'\n            + '<span class=\"pkTag\">' + escHtml((why && why.tag) || '') + '</span>'",
            "+ '<div class=\"pkWhy\">' + escHtml(r.why || byName[r.n].cat || '') + '</div>'\n            + '<span class=\"pkTag\">' + escHtml(r.tag || '') + '</span>'")
    s = sub(s,
            "+ '<div class=\"pkNote\" style=\"margin-top:8px\">التوافق = درجات محاور الهدف مرجّحة + بوابة المجال + وزن الميزانية + الأولوية. <button class=\"pkBack\" id=\"pkRestart\" style=\"margin-inline-start:8px\">↺ من جديد</button></div>';",
            "+ '<div class=\"pkNote\" style=\"margin-top:8px\">النسبة هي درجة المحور نفسه في «المقارن التفاعلي» — نفس المحور ونفس الأرقام ونفس الترتيب. الميزانية والأولوية تضيّق المرشحين فقط ولا تغيّر ترتيب الباقي. <button class=\"pkBack\" id=\"pkRestart\" style=\"margin-inline-start:8px\">↺ من جديد</button></div>';")
    return s


# ---------------------------------------------------------------- stage 5 · bullets
def bullets(s: str) -> str:
    old = """function bullets3(it){
  if(!it) return [];
  if(Array.isArray(it.b3) && it.b3.length >= 3) return it.b3.slice(0,3);"""
    new = """function bullets3(it){
  if(!it) return [];
  if(Array.isArray(it.b3) && it.b3.length >= 3) return it.b3.slice(0,3);
  /* v21: الزبدة في 3 نقاط للتطبيقات والألعاب والأجهزة وشباك التذاكر */
  const app = it.app;
  if(app){
    return [
      (app.cat || 'تطبيق') + ' · ' + (app.pl || 'منصات متعددة') + '.',
      String(app.why || app.n || ''),
      (app.pr || 'الأسعار حسب الخطة') + (app.src ? ' · المصدر: ' + app.src : '') + (app.added ? ' · أضيف ' + app.added : '') + '.'
    ];
  }
  const gm = it.game;
  if(gm){
    const price = gm.usd ? '$' + (typeof gm.usd === 'number' ? gm.usd.toFixed(2) : gm.usd) : 'السعر حسب المتجر';
    const who = gm.pub || gm.dev || '';
    const when = gm.date || gm.y || '';
    const tags = (gm.g || []).join(' · ');
    return [
      (who + (when ? ' · ' + when : '') + '.').trim(),
      price + (gm.sar ? ' · نحو ' + gm.sar + ' ر.س في السعودية' : '') + (tags ? ' · ' + tags : '') + '.',
      gm.note ? String(gm.note) : 'الغلاف والبيانات من صفحة اللعبة الرسمية، وروابط الشراء أسفل الورقة.'
    ];
  }
  const dv = it.dev;
  if(dv){
    return [
      'الشاشة: ' + (dv.sc || '—') + ' · المعالج: ' + (dv.ch || '—') + '.',
      'الكاميرا ' + ((dv.s && dv.s.ca) || '—') + '/10 · البطارية ' + (dv.ba || '—') + (dv.chg ? ' · ' + dv.chg : '') + '.',
      'السعر ' + (dv.pr || '—') + ' · التقييم العام ' + (typeof overall === 'function' ? overall(dv).toFixed(1) : '—') + '/10 عبر 5 محاور.'
    ];
  }
  const b21 = it.bo21;
  if(b21) return bo21Bullets(b21);"""
    s = sub(s, old, new)

    old2 = """function richDetailHTML(it){
  const mv = it.mv, an = it.an;
  if(!mv && !an) return '';"""
    new2 = """function richDetailHTML(it){
  const mv = it.mv, an = it.an;
  if(it.bo21) return bo21DetailHTML(it.bo21);
  if(!mv && !an) return '';"""
    s = sub(s, old2, new2)

    # cinema block: only chains that actually screen the title, no fallback, no "search yourself"
    anchor = "function saSectionHTML(){"
    i = s.find(anchor)
    if i < 0:
        raise SystemExit("!! saSectionHTML missing")
    block = r"""function bo21DetailHTML(x){
  const ch = bo21Chains(x);
  const rows = [
    ['النوع', x.g.join(' · ') || '—'],
    ['التصنيف', x.r || '—'],
    ['اللغة', x.lang || '—'],
    ['المدة', x.dur2 || '—'],
    [x.st === 'now' ? 'الحالة' : 'موعد العرض في السعودية', x.st === 'now' ? 'يُعرض الآن' : bo21Date(x.date)]
  ].map(r => '<div class="boRow"><span>' + r[0] + '</span><b>' + escHtml(String(r[1])) + '</b></div>').join('');
  let out = '<div class="boPanel"><h3>بطاقة العرض في السعودية</h3><div class="boGrid">' + rows + '</div></div>';
  out += '<div class="saBox"><h3>' + (x.st === 'now' ? 'السينمات التي تعرضه الآن' : 'السينمات التي ستعرِضه') + '</h3>';
  if(ch.length){
    out += '<div class="saChains">' + ch.map(c => '<a class="saChain" href="' + escHtml(c.u || '#') + '" target="_blank" rel="noopener noreferrer"><b>' + escHtml(c.n) + '</b><small>' + (c.id === 'scene' ? 'افتح قائمة Scene التي فيها الفيلم ←' : 'افتح صفحة الفيلم والمواعيد ←') + '</small></a>').join('') + '</div>';
  } else {
    out += '<p class="saNone">لا تُدرجه أي سلسلة سعودية في قوائمها الرسمية الآن.</p>';
  }
  out += '<p class="saNote">مأخوذ من صفحات «يُعرض الآن» و«قريبًا» الرسمية لـ VOX وmuvi وScene وEmpire يوم 29 نوفمبر 2026 — السلسلة التي لا تعرضه لا تُذكر هنا.</p></div>';
  return out;
}

"""
    s2 = s[:i] + block + s[i:]
    # بطاقات Switch 2 وPS5/Android كانت بلا فتح تفاصيل — تُضاف إلى مفوَّض النقر
    s2 = sub(s2,
             "const sb = e.target.closest('.sbtn[data-k], .v8card[data-k], .tlNode[data-k], .catCard[data-k], .mvCard[data-k]');",
             "const sb = e.target.closest('.sbtn[data-k], .v8card[data-k], .tlNode[data-k], .catCard[data-k], .mvCard[data-k], .sw2Card[data-k], .gmCard[data-k]');")
    return s2


# ---------------------------------------------------------------- stage 6 · devices
def devices_detail(s: str) -> str:
    old = "${sorted.map((p,i)=>`<tr class=\"prow\" data-i=\"${i}\"><th class=\"phCell\">${DEV_IMG[p.n] ? '<img class=\"devPhotoMini\""
    if old not in s:
        raise SystemExit("!! device row missing")
    new = "${sorted.map((p,i)=>{ const dk=vReg({t:p.n,d:'الشاشة '+p.sc+' · '+p.ch,s:'مقارنة الأجهزة · '+g.src,l:'',img:DEV_IMG[p.n]||'',p:Date.now(),sec:'devices'},{dev:p});\n    return `<tr class=\"prow\" data-i=\"${i}\"><th class=\"phCell\">${DEV_IMG[p.n] ? '<img class=\"devPhotoMini\""
    s = sub(s, old, new)
    # close the template literal call: the original ends with `</tr>`).join('')}</tbody>
    s = sub(s,
            "<td>${p.pr}</td></tr>`).join('')}</tbody></table></div>",
            "<td>${p.pr}</td><td><button type=\"button\" class=\"devBtn\" data-k=\"${dk}\">التفاصيل ◀</button></td></tr>`;}).join('')}</tbody></table></div>")
    s = sub(s,
            "<th>البطارية والشحن</th><th>السعر</th></tr></thead><tbody>",
            "<th>البطارية والشحن</th><th>السعر</th><th></th></tr></thead><tbody>")
    # wire the detail buttons (stop the row's compare selection)
    s = sub(s,
            "  drawCmp();\n  const ds=document.getElementById('dsort');",
            "  document.querySelectorAll('#view .devBtn').forEach(b=>b.addEventListener('click',e=>{ e.stopPropagation(); openSheet(+b.dataset.k); }));\n  drawCmp();\n  const ds=document.getElementById('dsort');")
    return s


# ---------------------------------------------------------------- stage 7 · perfumes
NEW_PERF = [
    {"id": "vulcan-feu", "en": "Vulcan Feu", "full": "Vulcan Feu", "brand": "French Avenue", "brandAr": "فرنش أفينيو",
     "dom": "french-avenue.com", "perf": "", "year": 2025, "rating": 4.32, "family": "Floral Fruity", "gender": "women and men",
     "img": "https://fimgs.net/mdimg/perfume-thumbs/375x500.105520.jpg",
     "top": ["مانجو", "ليمون", "زنجبيل", "راوند"], "heart": ["فلفل وردي", "ياسمين", "بنفسج", "برالين"],
     "base": ["حبة التونكا", "خشب الأرز", "عنبر الأشهب", "طحلب"], "notes": [],
     "tags": ["صيف", "ربيع", "نهار"], "occ": ["مناسبات"],
     "url": "https://www.fragrantica.com/perfume/French-Avenue/Vulcan-Feu-105520.html"},
    {"id": "naxos", "en": "XJ 1861 Naxos", "full": "XJ 1861 Naxos", "brand": "Xerjoff", "brandAr": "زيرجوف",
     "dom": "xerjoff.com", "perf": "", "year": 2015, "rating": 4.49, "family": "Citrus Gourmand", "gender": "women and men",
     "img": "https://fimgs.net/mdimg/perfume-thumbs/375x500.30529.jpg",
     "top": ["لافندر", "برغموت", "ليمون"], "heart": ["عسل", "قرفة", "كشميران", "ياسمين سامباك"],
     "base": ["ورق التبغ", "فانيلا", "حبة التونكا"], "notes": [],
     "tags": ["شتاء", "خريف", "ليل"], "occ": ["خاص", "مناسبات"],
     "url": "https://www.fragrantica.com/perfume/Xerjoff/XJ-1861-Naxos-30529.html"},
    {"id": "le-male-elixir", "en": "Le Male Elixir", "full": "Le Male Elixir", "brand": "Jean Paul Gaultier", "brandAr": "جان بول غوتييه",
     "dom": "jeanpaulgaultier.com", "perf": "Quentin Bisch", "year": 2023, "rating": 4.50, "family": "Oriental Fougere", "gender": "men",
     "img": "https://fimgs.net/mdimg/perfume-thumbs/375x500.81642.jpg",
     "top": ["لافندر", "نعناع"], "heart": ["فانيلا", "بنزوين"], "base": ["عسل", "حبة التونكا", "تبغ"], "notes": [],
     "tags": ["شتاء", "خريف", "ليل"], "occ": ["حميمة", "رومانسية"],
     "url": "https://www.fragrantica.com/perfume/Jean-Paul-Gaultier/Le-Male-Elixir-81642.html"},
    {"id": "angels-share", "en": "Angels' Share", "full": "Angels' Share", "brand": "By Kilian", "brandAr": "باي كيليان",
     "dom": "bykilian.com", "perf": "Benoist Lapouza", "year": 2020, "rating": 4.35, "family": "Oriental Vanilla", "gender": "women and men",
     "img": "https://fimgs.net/mdimg/perfume-thumbs/375x500.62615.jpg",
     "top": ["كونياك"], "heart": ["قرفة", "حبة التونكا", "خشب البلوط", "هيديون"],
     "base": ["فانيلا", "برالين", "خشب الصندل", "لوز مسكّر"], "notes": [],
     "tags": ["شتاء", "خريف", "ليل"], "occ": ["مناسبات", "خاص"],
     "url": "https://www.fragrantica.com/perfume/By-Kilian/Angels-Share-62615.html"},
    {"id": "bois-imperial", "en": "Bois Impérial", "full": "Bois Impérial", "brand": "Essential Parfums", "brandAr": "إيسنشال بارفان",
     "dom": "essentialparfums.com", "perf": "Quentin Bisch", "year": 2020, "rating": 4.16, "family": "Aromatic Woody", "gender": "women and men",
     "img": "https://fimgs.net/mdimg/perfume-thumbs/375x500.64338.jpg",
     "top": ["أكيجالاوود", "ريحان", "تيمور"], "heart": ["نجيل الهند", "أمبروكسان"], "base": ["باتشولي", "أخشاب"], "notes": [],
     "tags": ["ربيع", "خريف", "نهار"], "occ": ["خاص"],
     "url": "https://www.fragrantica.com/perfume/Essential-Parfums/Bois-Imperial-64338.html"},
    {"id": "by-the-fireplace", "en": "By the Fireplace", "full": "Replica By the Fireplace", "brand": "Maison Margiela", "brandAr": "ميزون مارجيلا",
     "dom": "maisonmargiela.com", "perf": "Marie Salamagne", "year": 2015, "rating": 4.20, "family": "Woody", "gender": "women and men",
     "img": "https://fimgs.net/mdimg/perfume-thumbs/375x500.31623.jpg",
     "top": ["قرنفل", "فلفل وردي", "زهر البرتقال"], "heart": ["كستناء", "خشب الغاياك", "عرعر"],
     "base": ["فانيلا", "بلسم بيرو", "كشميران"], "notes": [],
     "tags": ["شتاء", "ليل"], "occ": ["حميمة"],
     "url": "https://www.fragrantica.com/perfume/Maison-Martin-Margiela/By-the-Fireplace-31623.html"},
    {"id": "myslf", "en": "MYSLF EDP", "full": "MYSLF Eau de Parfum", "brand": "Yves Saint Laurent", "brandAr": "إيف سان لوران",
     "dom": "ysl.com", "perf": "Christophe Raynaud · Antoine Maisondieu · Daniela Andrier", "year": 2023, "rating": 4.34,
     "family": "Aromatic Floral", "gender": "men",
     "img": "https://fimgs.net/mdimg/perfume-thumbs/375x500.84094.jpg",
     "top": ["برغموت كالابريا"], "heart": ["زهر البرتقال التونسي"], "base": ["أمبروفيكس", "باتشولي"], "notes": [],
     "tags": ["ربيع", "صيف", "نهار"], "occ": ["مناسبات"],
     "url": "https://www.fragrantica.com/perfume/Yves-Saint-Laurent/MYSLF-Eau-de-Parfum-84094.html"},
    {"id": "bleu-de-chanel-edp", "en": "Bleu de Chanel EDP", "full": "Bleu de Chanel Eau de Parfum", "brand": "Chanel", "brandAr": "شانيل",
     "dom": "chanel.com", "perf": "Jacques Polge", "year": 2014, "rating": 4.42, "family": "Woody Aromatic", "gender": "men",
     "img": "https://fimgs.net/mdimg/perfume-thumbs/375x500.25967.jpg",
     "top": ["جريب فروت", "ليمون", "نعناع", "برغموت", "فلفل وردي", "ألدهيدات", "كزبرة"],
     "heart": ["زنجبيل", "ياسمين", "جوزة الطيب", "شمّام"],
     "base": ["لبان", "عنبر", "أرز", "صندل", "خشب العنبر", "باتشولي", "لبدانوم"], "notes": [],
     "tags": ["ربيع", "صيف", "خريف", "نهار", "ليل"], "occ": ["مناسبات"],
     "url": "https://www.fragrantica.com/perfume/Chanel/Bleu-de-Chanel-Eau-de-Parfum-25967.html"},
    {"id": "le-beau-le-parfum", "en": "Le Beau Le Parfum", "full": "Le Beau Le Parfum", "brand": "Jean Paul Gaultier", "brandAr": "جان بول غوتييه",
     "dom": "jeanpaulgaultier.com", "perf": "Quentin Bisch", "year": 2022, "rating": 4.50, "family": "Oriental Woody", "gender": "men",
     "img": "https://fimgs.net/mdimg/perfume-thumbs/375x500.72158.jpg",
     "top": ["أناناس", "سوسن", "زنجبيل", "سرو"], "heart": ["جوز الهند", "أخشاب"],
     "base": ["حبة التونكا", "صندل", "عنبر", "عنبر الأشهب"], "notes": [],
     "tags": ["صيف", "ربيع", "ليل"], "occ": ["رومانسية", "حميمة"],
     "url": "https://www.fragrantica.com/perfume/Jean-Paul-Gaultier/Le-Beau-Le-Parfum-72158.html"},
    {"id": "jazz-club", "en": "Jazz Club", "full": "Replica Jazz Club", "brand": "Maison Margiela", "brandAr": "ميزون مارجيلا",
     "dom": "maisonmargiela.com", "perf": "Alienor Massenet", "year": 2013, "rating": 4.19, "family": "Leather", "gender": "men",
     "img": "https://fimgs.net/mdimg/perfume-thumbs/375x500.20541.jpg",
     "top": ["فلفل وردي", "نيرولي", "ليمون"], "heart": ["رم", "نجيل جاوة", "مرمية"],
     "base": ["ورق التبغ", "فانيلا", "ستيراكس"], "notes": [],
     "tags": ["شتاء", "خريف", "ليل"], "occ": ["ليل", "حميمة"],
     "url": "https://www.fragrantica.com/perfume/Maison-Martin-Margiela/Jazz-Club-20541.html"},
    {"id": "valentino-bir-intense", "en": "Born In Roma Intense", "full": "Valentino Uomo Born In Roma Intense", "brand": "Valentino", "brandAr": "فالنتينو",
     "dom": "valentino.com", "perf": "Antoine Maisondieu · Guillaume Flavigny", "year": 2023, "rating": 4.50,
     "family": "Oriental Vanilla", "gender": "men",
     "img": "https://fimgs.net/mdimg/perfume-thumbs/375x500.78740.jpg",
     "top": ["فانيلا"], "heart": ["لافندر"], "base": ["نجيل الهند"], "notes": [],
     "tags": ["شتاء", "ليل"], "occ": ["رومانسية", "حميمة"],
     "url": "https://www.fragrantica.com/perfume/Valentino/Valentino-Uomo-Born-In-Roma-Intense-78740.html"},
    {"id": "tobacco-vanille", "en": "Tobacco Vanille", "full": "Tobacco Vanille", "brand": "Tom Ford", "brandAr": "توم فورد",
     "dom": "tomford.com", "perf": "Olivier Gillotin", "year": 2007, "rating": 4.16, "family": "Oriental Spicy", "gender": "women and men",
     "img": "https://fimgs.net/mdimg/perfume-thumbs/375x500.1825.jpg",
     "top": ["ورق التبغ", "توابل"], "heart": ["فانيلا", "كاكاو", "حبة التونكا", "زهر التبغ"],
     "base": ["فواكه مجففة", "أخشاب"], "notes": [],
     "tags": ["شتاء", "ليل"], "occ": ["خاص", "مناسبات"],
     "url": "https://www.fragrantica.com/perfume/Tom-Ford/Tobacco-Vanille-1825.html"},
    {"id": "vibrato", "en": "Vibrato", "full": "Vibrato", "brand": "Sospiro Perfumes", "brandAr": "سوسبيرو",
     "dom": "sospiro.com", "perf": "Christian Provenzano", "year": 2022, "rating": 4.53, "family": "Citrus Aromatic", "gender": "women and men",
     "img": "https://fimgs.net/mdimg/perfume-thumbs/375x500.75930.jpg",
     "top": ["جريب فروت", "برغموت", "ياسمين", "ماغنوليا"], "heart": ["زنجبيل", "أعشاب", "نوتات بودرية"],
     "base": ["مسك", "أرز", "عنبر", "باتشولي", "جذر السوسن"], "notes": [],
     "tags": ["صيف", "ربيع", "نهار"], "occ": ["مناسبات"],
     "url": "https://www.fragrantica.com/perfume/Sospiro-Perfumes/Vibrato-75930.html"},
]

PERF_OCC = {
    "the-one-edp": ["مناسبات", "حميمة"], "ombre-leather": ["خاص", "مناسبات"],
    "spicebomb-extreme": ["مناسبات", "حميمة"], "eros": ["حميمة", "رومانسية"],
    "black-xs": ["رومانسية"], "sauvage-elixir": ["مناسبات", "خاص"],
    "aventus": ["مناسبات", "خاص"], "oud-minerale": ["مناسبات"],
    "sauvage-parfum": ["مناسبات"], "layton": ["مناسبات", "خاص"],
    "burberry-hero": ["مناسبات"], "blue-oud": ["خاص", "مناسبات"],
    "woody": ["مناسبات"], "arabian-leather": ["خاص", "حميمة"],
    "liquid-brun": ["مناسبات", "خاص"], "swy-intensely": ["رومانسية", "حميمة"],
    "khamrah": ["مناسبات", "حميمة"], "supremacy-collector": ["مناسبات"],
    "imagination": ["مناسبات"], "khamrah-qahwa": ["مناسبات", "حميمة"],
    "y-edp": ["مناسبات"], "club-de-nuit": ["مناسبات"], "hawas-ice": ["مناسبات"],
}

PERF_RANK = ["liquid-brun", "swy-intensely", "supremacy-collector", "khamrah", "imagination",
             "le-male-le-parfum", "khamrah-qahwa", "y-edp", "club-de-nuit", "hawas-ice",
             "vulcan-feu", "naxos", "le-male-elixir", "angels-share", "bois-imperial",
             "by-the-fireplace", "myslf", "bleu-de-chanel-edp", "le-beau-le-parfum", "jazz-club",
             "valentino-bir-intense", "tobacco-vanille", "vibrato", "aventus"]

PERF_FILTER_JS = r"""
/* ===== v21 · فلاتر العطور متعددة الاختيار + قائمة Fragrantica كاملة مرتبة بالأفضل ===== */
const PERF_RANK_IDS = __RANK__;
const PERF_FILTERS = [
  {id:'men',   label:'رجالية',  test:p => /^men$/.test(String(p.gender||'').toLowerCase())},
  {id:'women', label:'نسائية',  test:p => /^women$/.test(String(p.gender||'').toLowerCase())},
  {id:'unisex',label:'للجنسين', test:p => /women and men/.test(String(p.gender||'').toLowerCase())},
  {id:'winter',label:'شتوية',   test:p => (p.tags||[]).indexOf('شتاء') >= 0},
  {id:'summer',label:'صيفية',   test:p => (p.tags||[]).indexOf('صيف') >= 0},
  {id:'spring',label:'ربيع',    test:p => (p.tags||[]).indexOf('ربيع') >= 0},
  {id:'autumn',label:'خريف',    test:p => (p.tags||[]).indexOf('خريف') >= 0},
  {id:'intimate',label:'حميمة', test:p => (p.occ||[]).indexOf('حميمة') >= 0},
  {id:'romantic',label:'رومانسية', test:p => (p.occ||[]).indexOf('رومانسية') >= 0},
  {id:'night',  label:'ليل',    test:p => (p.tags||[]).indexOf('ليل') >= 0},
  {id:'day',    label:'نهار',   test:p => (p.tags||[]).indexOf('نهار') >= 0},
  {id:'occasion',label:'مناسبات', test:p => (p.occ||[]).indexOf('مناسبات') >= 0},
  {id:'special',label:'خاص',    test:p => (p.occ||[]).indexOf('خاص') >= 0}
];
function perfRankOf(p){
  const i = PERF_RANK_IDS.indexOf(p.id);
  return i >= 0 ? i + 1 : null;
}
function perfFilterMount(){
  const bar = document.getElementById('perfFilterBar');
  const grid = document.getElementById('perfFiltered');
  const cnt = document.getElementById('perfFilterCount');
  if(!bar || !grid) return;
  const sel = {};
  bar.innerHTML = '<div class="pfRow">' + PERF_FILTERS.map(f =>
      '<button type="button" class="pfChip" data-pf="' + f.id + '">' + f.label + '</button>').join('')
    + '<button type="button" class="pfChip pfClear" data-pf="__clear">إلغاء الفلاتر</button></div>'
    + '<div class="pfNote" id="perfFilterCount"></div>';
  const paint = () => {
    const active = Object.keys(sel).filter(k => sel[k]);
    let list = PERF.slice();
    active.forEach(id => { const f = PERF_FILTERS.filter(x => x.id === id)[0]; if(f) list = list.filter(f.test); });
    const pos = p => { const i = PERF.indexOf(p); return i < 0 ? 999 : i; };
    list.sort((a, b) => {
      const ra = perfRankOf(a), rb = perfRankOf(b);
      if(ra && rb) return ra - rb;
      if(ra) return -1;
      if(rb) return 1;
      const dr = (b.rating || 0) - (a.rating || 0);
      return dr || (pos(a) - pos(b));
    });
    const c = document.getElementById('perfFilterCount');
    if(c) c.innerHTML = (active.length
      ? 'مختار: <b>' + active.map(id => (PERF_FILTERS.filter(x => x.id === id)[0] || {}).label).join(' + ') + '</b> · '
      : 'كل العطور · ') + '<b>' + list.length + '</b> عطرًا';
    grid.innerHTML = list.map(p => perfCard(p.id, 0, {rank: perfRankOf(p)})).join('') || '<div class="panel">ما فيه عطر يجمع كل هذه الأنواع — جرّب أقل فلاتر.</div>';
    paintBooks();
    grid.querySelectorAll('.perfCard').forEach(card => {
      card.addEventListener('click', () => perfDetailSheet(card.dataset.perf));
      card.addEventListener('keydown', e => { if(e.key === 'Enter' || e.key === ' ') { e.preventDefault(); perfDetailSheet(card.dataset.perf); } });
    });
  };
  bar.addEventListener('click', e => {
    const b = e.target.closest('[data-pf]'); if(!b) return;
    const id = b.dataset.pf;
    if(id === '__clear'){ Object.keys(sel).forEach(k => sel[k] = false); }
    else sel[id] = !sel[id];
    bar.querySelectorAll('[data-pf]').forEach(x => { if(x.dataset.pf !== '__clear') x.classList.toggle('on', !!sel[x.dataset.pf]); });
    paint();
  });
  paint();
}
"""


def perfumes(s: str) -> str:
    if '"vulcan-feu"' in s:
        return s
    # 1) append the new perfumes to the PERF array
    i = s.find("const PERF = [")
    j = s.find("\nconst PERF_BY_ID", i)
    if i < 0 or j < 0:
        raise SystemExit("!! PERF array missing")
    arr = s[i + len("const PERF = "):j].rstrip().rstrip(";")
    data = json.loads(arr)
    for p in NEW_PERF:
        data.append(p)
    for p in data:
        if "occ" not in p:
            p["occ"] = PERF_OCC.get(p["id"], [])
    s = s[:i] + "const PERF = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";" + s[j:]

    # 2) filters block after PERF_FTOP10 definition
    k = s.find("const DNA = {")
    if k < 0:
        raise SystemExit("!! DNA missing")
    block = PERF_FILTER_JS.replace("__RANK__", json.dumps(PERF_RANK, ensure_ascii=False))
    s = s[:k] + block.strip() + "\n" + s[k:]

    # 3) the page: full ranked list with multi-select filters instead of Top 10 only
    old = ("    + '<section class=\"bk\"><div class=\"bkHead\"><h2>Fragrantica Top 10</h2><span class=\"more\">الأكثر رواجًا على Fragrantica — 28 نوفمبر 2026</span></div>'\n"
           "    + '<div class=\"perfGrid\">' + PERF_FTOP10.map((id, i) => perfCard(id, i, {rank: i + 1})).join('') + '</div></section>'\n")
    new = ("    + '<section class=\"bk\"><div class=\"bkHead\"><h2>Fragrantica · الأكثر رواجًا (24)</h2><span class=\"more\">ترتيب الموقع نفسه — 29 نوفمبر 2026</span></div>'\n"
           "    + '<div class=\"perfGrid\">' + PERF_FTOP10.map((id, i) => perfCard(id, i, {rank: i + 1})).join('') + '</div></section>'\n"
           "    + '<section class=\"bk perfFilterSec\"><div class=\"bkHead\"><h2>كل العطور — فلترة متعددة الاختيار</h2><span class=\"more\">اختر أكثر من نوع معًا: رجالية + شتوية + ليل + مناسبات</span></div>'\n"
           "    + '<div class=\"pfBar\" id=\"perfFilterBar\"></div><div class=\"perfGrid\" id=\"perfFiltered\"></div></section>'\n")
    s = sub(s, old, new)
    s = sub(s, "  perfPyrShow(0);\n  paintBooks();\n}", "  perfPyrShow(0);\n  paintBooks();\n  try{ perfFilterMount(); }catch(e){ console.warn('perfFilter', e); }\n}")
    s = sub(s, "'<p class=\"sub\">بصمة Infinity DNA · أفضل 3 · مجموعته · Fragrantica Top 10 <span class=\"status ok\" id=\"st\"><span class=\"dot\"></span>Fragrantica · ' + PERF.length + ' عطرًا</span></p>'",
            "'<p class=\"sub\">بصمة Infinity DNA · أفضل 3 · مجموعته · وقائمة Fragrantica كاملة بفلترة متعددة (نوع · موسم · وقت · مناسبة) <span class=\"status ok\" id=\"st\"><span class=\"dot\"></span>Fragrantica · ' + PERF.length + ' عطرًا</span></p>'")
    s = sub(s, "document.querySelectorAll('#view .perfCard').forEach(c => {\n    c.addEventListener('click', () => perfDetailSheet(c.dataset.perf));",
            "document.querySelectorAll('#view .perfCard').forEach(c => {\n    c.addEventListener('click', () => perfDetailSheet(c.dataset.perf));")
    return s


# ---------------------------------------------------------------- stage 8 · CSS
CSS = r"""
/* ===== v21 ===== */
.bo2bar{background:linear-gradient(165deg,rgba(11,60,122,.35),rgba(0,34,75,.55));border:1px solid var(--line);border-radius:16px;padding:12px 14px;margin:10px 0 14px;display:flex;flex-direction:column;gap:10px}
.bo2grp{display:flex;align-items:flex-start;gap:10px;flex-wrap:wrap}
.bo2lbl{color:var(--gold);font-size:.76rem;font-weight:700;min-width:52px;padding-top:6px}
.bo2chips{display:flex;gap:6px;flex-wrap:wrap}
.bo2chips button{background:rgba(11,60,122,.35);color:var(--mut);border:1px solid var(--line);border-radius:999px;padding:5px 12px;font-family:inherit;font-size:.76rem;cursor:pointer;transition:.16s}
.bo2chips button:hover{border-color:rgba(240,225,196,.45);color:#fff}
.bo2chips button.on{background:var(--gold);color:#050506;border-color:var(--gold);font-weight:700}
.bo2count{color:var(--mut);font-size:.76rem;padding-top:2px}
.bo2count b{color:var(--gold);font-size:.9rem}
.bo2grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(148px,1fr));gap:12px}
.bo2card{background:rgba(0,34,75,.5);border:1px solid var(--line);border-radius:14px;overflow:hidden;cursor:pointer;transition:.18s;display:flex;flex-direction:column}
.bo2card:hover{border-color:rgba(240,225,196,.5);transform:translateY(-2px)}
.bo2pic{position:relative;aspect-ratio:2/3;background:#00224B;overflow:hidden}
.bo2pic img{width:100%;height:100%;object-fit:cover;display:block}
.bo2st{position:absolute;top:8px;inset-inline-start:8px;font-size:.62rem;font-weight:700;padding:3px 8px;border-radius:999px;background:rgba(5,5,6,.78);color:var(--gold);border:1px solid rgba(240,225,196,.45)}
.bo2st.soon{color:#7FB2E5;border-color:rgba(127,178,229,.55)}
.bo2body{padding:8px 9px 10px;display:flex;flex-direction:column;gap:4px}
.bo2body b{font-size:.82rem;line-height:1.45;color:#fff}
.bo2body small{font-size:.66rem;color:var(--mut);direction:ltr;text-align:right;opacity:.85}
.bo2tags{display:flex;gap:4px;flex-wrap:wrap}
.bo2tags em{font-style:normal;font-size:.6rem;color:var(--mut);border:1px solid var(--line);border-radius:6px;padding:1px 5px}
.bo2ch{font-size:.6rem;color:var(--blue);letter-spacing:.02em}
.bo2empty{grid-column:1/-1;line-height:1.9}
.bo2h{color:var(--gold);font-size:1rem;margin:18px 0 8px}
/* perfumes */
.pfBar{display:flex;flex-direction:column;gap:8px;margin-bottom:12px}
.pfRow{display:flex;gap:6px;flex-wrap:wrap}
.pfChip{background:rgba(11,60,122,.35);color:var(--mut);border:1px solid var(--line);border-radius:999px;padding:6px 13px;font-family:inherit;font-size:.78rem;cursor:pointer;transition:.16s}
.pfChip:hover{border-color:rgba(240,225,196,.45);color:#fff}
.pfChip.on{background:var(--gold);color:#050506;border-color:var(--gold);font-weight:700}
.pfChip.pfClear{border-style:dashed;color:var(--blue)}
.pfNote{color:var(--mut);font-size:.78rem}
.pfNote b{color:var(--gold)}
.devBtn{background:rgba(11,60,122,.4);color:var(--gold);border:1px solid var(--line);border-radius:8px;padding:4px 9px;font-family:inherit;font-size:.7rem;cursor:pointer;white-space:nowrap}
.devBtn:hover{border-color:rgba(240,225,196,.5)}
@media (max-width:520px){
  .bo2lbl{min-width:auto;width:100%;padding-top:0}
  .bo2chips{overflow-x:auto;flex-wrap:nowrap;padding-bottom:2px;max-width:100%}
  .bo2chips button{white-space:nowrap}
  .bo2grid{grid-template-columns:repeat(auto-fill,minmax(128px,1fr));gap:9px}
}
"""


def add_css(s: str) -> str:
    if "/* ===== v21 ===== */" in s:
        return s
    anchor = "</style>"
    i = s.find(anchor)
    if i < 0:
        raise SystemExit("!! no </style>")
    return s[:i] + CSS + "\n" + s[i:]


def route_alias(s: str) -> str:
    if "if(p[0]==='movies') return renderNews('movies');" in s:
        return s
    return sub(s,
               "  if(p[0]==='anime') return renderNews('anime');",
               "  if(p[0]==='anime') return renderNews('anime');\n  if(p[0]==='movies') return renderNews('movies');")


def main() -> None:
    s = read()
    s = remove_boxoffice_from_news(s)
    s = route_alias(s)
    s = add_bo_data(s)
    s = replace_view_bo(s)
    s = unify_ai(s)
    s = bullets(s)
    s = devices_detail(s)
    s = perfumes(s)
    s = add_css(s)
    write(s)
    print("v21 patched ·", len(s), "bytes")


if __name__ == "__main__":
    main()
