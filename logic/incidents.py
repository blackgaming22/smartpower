# هەر بژاردەیەک: (دەق، ڕۆژی زیاد، سەدی تێچووی زیاد)
INCIDENTS = {
    "motor": {"name": "مۆتۆرێک لە کار کەوت", "icon": "fa-gears", "opts": [
        ("مۆتۆری یەدەک دادەنێین (تێچووی زیاتر، بەڵام کات دەگەڕێتەوە)", 3, 5),
        ("پرۆژە ڕادەگرین، کۆبوونەوە و ڕاپرسی کارمەندان بۆ باشترین چارەسەر", 15, 1),
        ("خۆمان چاکی دەکەینەوە و پرۆژە ڕاناگرین", 7, 2)]},
    "material": {"name": "کەلوپەل دواکەوت", "icon": "fa-truck", "opts": [
        ("کەلوپەلی خێرا لە دابینکەرێکی تر دەکڕین", 4, 6),
        ("چاوەڕێی دابینکەری سەرەکی دەکەین", 14, 0),
        ("کارەکان دووبارە دابەش دەکەین بۆ بەشەکانی تر", 8, 2)]},
    "staff": {"name": "کەمبوونی کارمەند", "icon": "fa-user-minus", "opts": [
        ("کارمەندی کاتی دەگرین", 5, 4),
        ("کاتژمێری کار زیاد دەکەین (Overtime)", 6, 3),
        ("پرۆژە بە هێواشی بەردەوام دەبێت", 20, 0)]},
}


# Lecture 6 (Decision Making) + Lecture 4 (Leadership):
# type   = programmed (دووبارە، یاسای ئامادە هەیە) یان non (نوێ، ئاسایی نییە)
# policy = ژمارەی بژاردەی سیاسەتی ئامادە (تەنها بۆ programmed)
# opts   = بۆ هەر بژاردەیەک: (ستایل: manager/leader ، جۆری دەسەڵات: legitimate/reward/coercive/expert)
INCIDENT_META = {
    "motor":    {"type": "non", "policy": None,
                 "opts": [("manager", "legitimate"), ("leader", "expert"), ("manager", "expert")]},
    "material": {"type": "programmed", "policy": 0,
                 "opts": [("manager", "legitimate"), ("manager", "legitimate"), ("leader", "expert")]},
    "staff":    {"type": "programmed", "policy": 0,
                 "opts": [("manager", "legitimate"), ("manager", "reward"), ("manager", "legitimate")]},
}
