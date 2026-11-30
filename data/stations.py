def S(name, icon, color, group, desc):
    return {"name": name, "icon": icon, "color": color, "group": group, "desc": desc}

R, N = "نوێبووەوە", "نانوێبووەوە"
STATIONS = {
    "thermal": S("Thermal Power Plant", "fa-fire-flame-curved", "#fb923c", N, "خەڵوز یان سووتەمەنی دەسووتێنرێت بۆ دروستکردنی هەڵم و سووڕاندنی تۆربین."),
    "hydro": S("Hydroelectric Power Plant", "fa-water", "#38bdf8", R, "هێزی ئاوی بەنداو یان ڕووبار تۆربین دەسووڕێنێت."),
    "nuclear": S("Nuclear Power Plant", "fa-radiation", "#4ade80", N, "گەرمی دابەشبوونی ئەتۆمی هەڵم دروست دەکات. هێزێکی زۆر بەڵام تێچووی گەورە."),
    "solar": S("Solar Power Plant", "fa-sun", "#facc15", R, "پانێڵی خۆر ڕووناکی دەکات بە کارەبا."),
    "wind": S("Wind Power Plant", "fa-wind", "#a3e635", R, "تەوەرەی گەورە بە هێزی با دەسووڕێنەوە."),
    "geo": S("Geothermal Power Plant", "fa-mountain", "#f87171", R, "گەرمی ناو زەوی بۆ دروستکردنی هەڵم بەکاردێت."),
    "biomass": S("Biomass Power Plant", "fa-leaf", "#84cc16", R, "پاشماوەی کشتوکاڵی و ڕووەکی دەسووتێنرێت."),
    "tidal": S("Tidal Power Plant", "fa-moon", "#818cf8", R, "بەرزبوونەوە و نزمبوونەوەی ئاوی دەریا تۆربین دەسووڕێنێت."),
    "wave": S("Wave Power Plant", "fa-wave-square", "#22d3ee", R, "جووڵەی شەپۆلەکانی دەریا دەگۆڕێت بە کارەبا."),
    "diesel": S("Diesel Power Plant", "fa-gas-pump", "#a8a29e", N, "بزوێنەری دیزڵ دینامۆ دەسووڕێنێت. خێرا و بۆ ئامادەباشی."),
    "gasturbine": S("Gas Turbine Power Plant", "fa-fan", "#f472b6", N, "گازی سووتاو ڕاستەوخۆ تۆربین دەسووڕێنێت."),
    "combined": S("Combined-Cycle Power Plant", "fa-arrows-spin", "#c084fc", N, "تۆربینی گاز و هەڵم پێکەوە، بەرزترین بەرهەمهێنان لە سووتەمەنی."),
    "fuelcell": S("Fuel Cell Power Plant", "fa-battery-full", "#2dd4bf", R, "کارەبا ڕاستەوخۆ لە کارلێکی کیمیایی بەبێ سووتان."),
    "ocean": S("Ocean Thermal Power Plant", "fa-temperature-half", "#0ea5e9", R, "جیاوازی گەرمی ئاوی سەرەوە و قوڵایی دەریا."),
    "hydrogen": S("Hydrogen Power Plant", "fa-atom", "#e879f9", R, "هایدرۆجین دەسووتێنرێت یان لە خانەی سووتەمەنیدا بەکاردێت."),
}

QUESTIONS = [
    {"q": "ئاوی شوێنەکە چۆنە؟", "icon": "fa-droplet", "opts": [
        ("ڕووبارێکی خێرا یان بەنداو (وەک دوکان و دەربەندیخان)", {"hydro": 3}),
        ("کانی و جۆگەی بچووک", {"hydro": 1}),
        ("ئاوی کەم", {})]},
    {"q": "خێرایی بای شوێنەکە چۆنە؟", "icon": "fa-wind", "opts": [
        ("بەهێز و بەردەوام", {"wind": 3}), ("مامناوەند", {"wind": 1}), ("کەم", {})]},
    {"q": "چەند ڕۆژی خۆرەتاوی هەیە؟", "icon": "fa-sun", "opts": [
        ("زۆربەی ساڵ", {"solar": 3}), ("مامناوەند", {"solar": 1}), ("کەم", {})]},
    {"q": "کام سووتەمەنی بەردەستە؟", "icon": "fa-fire", "opts": [
        ("گازی سرووشتی", {"gasturbine": 3, "combined": 3, "thermal": 1}),
        ("نەوت / دیزڵ", {"diesel": 3, "thermal": 2}),
        ("خەڵوز", {"thermal": 3}),
        ("هیچیان", {})]},
    {"q": "ئایا سەرچاوەیەکی تایبەت لە شوێنەکەدا هەیە؟", "icon": "fa-mountain", "opts": [
        ("ناوچەی ئاگرشاخی یان کانیاوی گەرم", {"geo": 3}),
        ("پاشماوەی کشتوکاڵی زۆر", {"biomass": 3}),
        ("سەرچاوەی هایدرۆجین", {"hydrogen": 3, "fuelcell": 2}),
        ("نەخێر", {})]},
    {"q": "بودجە و پسپۆڕی تەکنیکی چۆنە؟", "icon": "fa-coins", "opts": [
        ("بودجەی زۆر گەورە و پسپۆڕی بەرز", {"nuclear": 3, "combined": 1, "hydro": 1}),
        ("مامناوەند", {"thermal": 1, "wind": 1}),
        ("بودجەی کەم", {"diesel": 1, "solar": 1})]},
]


# گونجاوی هەر وێستگەیەک بۆ کوردستان (خەمڵاندنی پەروەردەیی)
KU = {
    "thermal": ("mid", "گونجاوە ئەگەر سووتەمەنی بەردەست بێت"),
    "hydro": ("high", "بەنداوەکانی دوکان و دەربەندیخان نموونەی سەرکەوتووە"),
    "nuclear": ("low", "پێویستی بە پسپۆڕی و ڕێگەپێدانی نێودەوڵەتی هەیە"),
    "solar": ("high", "خۆرەتاوی زۆر، بەتایبەت لە هاوین"),
    "wind": ("mid", "لە ناوچە شاخاوی و بەرزەکان باشترە"),
    "geo": ("low", "کانیاوی گەرم هەیە بەڵام بۆ کارەبا سنووردارە"),
    "biomass": ("mid", "پاشماوەی گەنم و جۆ لە دەشتەکان"),
    "tidal": ("none", "کوردستان دەریای نییە"),
    "wave": ("none", "کوردستان دەریای نییە"),
    "diesel": ("mid", "بۆ ئامادەباشی و گوندە دوورەکان"),
    "gasturbine": ("high", "کێڵگەی گازی خۆرمۆر لە ناوچەی چەمچەماڵ"),
    "combined": ("high", "باشترین بەکارهێنانی گازی خۆرمۆر"),
    "fuelcell": ("low", "تەکنەلۆژیای نوێ و تێچووی بەرز"),
    "ocean": ("none", "کوردستان دەریای نییە"),
    "hydrogen": ("low", "هێشتا لە کوردستان بەرفراوان نییە"),
}
for _k in STATIONS:
    STATIONS[_k]["ku"] = KU[_k]

KU_LABEL = {"high": "زۆر گونجاو", "mid": "گونجاو", "low": "کەم گونجاو", "none": "نەگونجاو"}

CITIES = {
    "hewler": {"name": "هەولێر", "note": "دەشتی فراوان، خۆرەتاوی زۆر، کشتوکاڵی گەنم و جۆ، نزیکی زێی گەورە.",
               "bonus": {"solar": 3, "biomass": 2, "gasturbine": 2, "combined": 2, "thermal": 1, "wind": 1, "hydro": 1}},
    "slemani": {"name": "سلێمانی", "note": "نزیکی دوکان و دەربەندیخان و کێڵگەی گازی خۆرمۆر، بای مامناوەند لە شاخەکان.",
                "bonus": {"hydro": 3, "gasturbine": 3, "combined": 3, "solar": 2, "wind": 1}},
    "duhok": {"name": "دهۆک", "note": "شاخاوی، باران و بەفری زۆر، نزیکی بەنداوی دهۆک.",
              "bonus": {"hydro": 3, "solar": 2, "wind": 1, "biomass": 1}},
    "halabja": {"name": "هەڵەبجە", "note": "نزیکی سیروان و دەربەندیخان، دەشتی بەپیت و شاخ.",
                "bonus": {"hydro": 2, "solar": 2, "biomass": 2}},
    "garmiyan": {"name": "گەرمیان (کەلار)", "note": "دەشتی گەرم و وشک، خۆرەتاوی زۆر، نزیکی کێڵگەکانی گاز و نەوت.",
                 "bonus": {"solar": 3, "gasturbine": 2, "combined": 2, "thermal": 2, "diesel": 1, "geo": 1}},
    "soran": {"name": "سۆران / ڕەواندز", "note": "شاخاوی و دەرەوەی زێی گەورە، بای بەهێز لە دەروازەکان.",
              "bonus": {"hydro": 3, "wind": 2, "solar": 1}},
}

# ---- زانیاری پیشاندانی کارتەکان (تیپیکی خەمڵێنراو، پەروەردەیی) ----
from logic.estimator import BASE
IMG = {"thermal": "thermal", "hydro": "hydro", "nuclear": "nuclear", "solar": "solar", "wind": "wind",
       "geo": "geo", "biomass": "biomass", "tidal": "tidal", "wave": "wave", "fuelcell": "fuelcell", "ocean": "ocean"}
MW = {"thermal": "300-1000", "hydro": "100-400", "nuclear": "1000", "solar": "50-200", "wind": "50-150",
      "geo": "20-100", "biomass": "5-50", "tidal": "10-250", "wave": "1-20", "diesel": "1-50",
      "gasturbine": "100-400", "combined": "400-1000", "fuelcell": "1-60", "ocean": "1-10", "hydrogen": "10-100"}
for _i, _k in enumerate(STATIONS):
    STATIONS[_k].update(img=(IMG[_k] + ".png") if _k in IMG else None, mw=MW[_k], code="PLT-%03d" % (_i + 1),
                        days=BASE[_k][0], cost=BASE[_k][1])
