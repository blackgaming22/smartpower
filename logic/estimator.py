# (ڕۆژی بنەڕەت، تێچووی بنەڕەت بە ملیۆن دۆلار) بۆ وێستگەیەکی نموونەیی - خەمڵاندنی پەروەردەیی
BASE = {"thermal": (540, 350), "hydro": (900, 600), "nuclear": (2000, 3000), "solar": (300, 120),
        "wind": (360, 180), "geo": (720, 300), "biomass": (450, 150), "tidal": (800, 400),
        "wave": (700, 350), "diesel": (240, 80), "gasturbine": (420, 250), "combined": (600, 500),
        "fuelcell": (300, 200), "ocean": (900, 500), "hydrogen": (500, 300)}
QUALITY = {"high": (1.10, 1.25), "mid": (1.0, 1.0), "low": (0.95, 0.80)}  # (کات، تێچوو)


def estimate(station, workers, quality, hours):
    days0, cost0 = BASE[station]
    tq, cq = QUALITY[quality]
    days = days0 * (200 / workers) ** 0.6 * (8 / hours) ** 0.8 * tq
    cost = cost0 * cq * (0.85 + 0.15 * workers / 200)
    return {"dmin": round(days * 0.92), "dmax": round(days * 1.12), "cost": round(cost, 1)}
