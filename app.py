import json, os
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session
from data.stations import STATIONS, QUESTIONS, CITIES, KU_LABEL
from data.users import USERS, ROLES
from logic.estimator import estimate
from logic.incidents import INCIDENTS, INCIDENT_META
from logic.requests import REQUESTS

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "smartpower-demo-key")
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "project.json")
db = {"p": None}  # ستەیتی هاوبەشی پرۆژە


def norm(p):  # خانە نوێیەکان بۆ پرۆژە کۆنەکانیش زیاد دەکات
    if p:
        p.setdefault("goals", {"long": "", "mid": "", "short": ""})
        p.setdefault("mode", "central")
        p.setdefault("decisions", [])
        p.setdefault("powers", {"legitimate": 0, "reward": 0, "coercive": 0, "expert": 0})
    return p

if os.path.exists(FILE):  # بارکردنەوەی پرۆژەی پاشەکەوتکراو
    try:
        db["p"] = json.load(open(FILE, encoding="utf-8"))
    except Exception:
        db["p"] = None
norm(db["p"])


@app.after_request
def persist(resp):  # دوای هەر گۆڕانکارییەک پاشەکەوت دەکرێت
    if request.method == "POST":
        try:
            with open(FILE, "w", encoding="utf-8") as f:
                json.dump(db["p"], f, ensure_ascii=False, indent=1)
        except OSError:
            pass  # ئەگەر سێرڤەر ڕێگەی نووسینی نەدا، پرۆژە لە مێموری دەمێنێتەوە
    return resp
STATUS = {"created": "چاوەڕێی پلانی ناوەند", "planned": "چاوەڕێی پەسەندکردنی باڵا",
          "running": "لە جێبەجێکردندایە", "incident": "کێشە ڕوویداوە", "done": "تەواو بوو"}


def need(*roles):
    def deco(f):
        @wraps(f)
        def w(*a, **k):
            u = session.get("u")
            if not u or (roles and USERS[u]["role"] not in roles):
                return redirect(url_for("login"))
            return f(*a, **k)
        return w
    return deco


def log(text):
    u = USERS[session["u"]]
    db["p"]["log"].insert(0, {"t": datetime.now().strftime("%H:%M"), "who": u["name"],
                              "role": ROLES[u["role"]]["title"].split(" (")[0], "text": text})


@app.context_processor
def inject():
    u = session.get("u")
    p = db["p"]
    cams_ok = bool(u and USERS[u]["role"] == "top" and p and p["status"] in ("running", "incident", "done"))
    return {"me": USERS.get(u), "roles": ROLES, "cams_ok": cams_ok}


@app.route("/")
def home():
    fit = sum(1 for v in STATIONS.values() if v["ku"][0] != "none")
    return render_template("index.html", stations=STATIONS, cities=CITIES, ku_label=KU_LABEL, fit=fit)


@app.route("/recommend", methods=["GET", "POST"])
def recommend():
    ranking = city = None
    if request.method == "POST":
        city = CITIES[request.form["city"]]
        scores = {k: city["bonus"].get(k, 0) for k in STATIONS}
        for i, q in enumerate(QUESTIONS):
            c = request.form.get(f"q{i}")
            if c is not None:
                for k, v in q["opts"][int(c)][1].items():
                    scores[k] += v
        usable = [k for k in STATIONS if STATIONS[k]["ku"][0] != "none"]
        best = max(scores[k] for k in usable) or 1
        ranking = sorted([(k, STATIONS[k], round(scores[k] / best * 100)) for k in usable],
                         key=lambda x: -x[2])[:5]
    return render_template("recommend.html", questions=QUESTIONS, ranking=ranking, city=city, cities=CITIES)


STRUCTURES = {
    "functional": {"name": "Functional Structure", "icon": "fa-sitemap",
                   "desc": "کارمەندان بەپێی کار و پسپۆڕی کۆدەکرێنەوە (دارایی، فرۆشتن، کارگێڕی...)."},
    "divisional": {"name": "Divisional Structure", "icon": "fa-code-branch",
                   "desc": "بەشەکان بەپێی بەرهەم، ناوچە یان جۆری کڕیار دابەش دەکرێن."},
    "matrix": {"name": "Matrix Structure", "icon": "fa-table-cells",
               "desc": "کارمەند هەم لە بەشی کارەکەی و هەم لە تیمی پرۆژەدایە (دوو بەڕێوەبەر). زۆر نەرمە."},
    "network": {"name": "Network Structure", "icon": "fa-network-wired",
                "desc": "کۆمەڵێک هاوپەیمانی ستراتیژی لەگەڵ دابینکەر و بەرهەمهێنەر و دابەشکەر."},
}
# هۆکارەکان (Lecture 3) -> خاڵ بۆ هەر ڕێکخستنێک
FACTORS = [
    ("env", "ژینگە (Environment)", [("گۆڕانی خێرا", {"matrix": 2, "network": 1, "divisional": 1}),
                                    ("جێگیر", {"functional": 2, "divisional": 1})]),
    ("strategy", "ستراتیژی (Strategy)", [("جیاکاری / Differentiation", {"matrix": 2, "network": 1}),
                                         ("تێچووی کەم / Low cost", {"functional": 2, "divisional": 1})]),
    ("tech", "تەکنەلۆژیا (Technology)", [("ئاڵۆز", {"matrix": 1, "divisional": 1}),
                                         ("سادە", {"functional": 2})]),
    ("hr", "کارمەندان (Human Resources)", [("شارەزا و کاری تیمی", {"matrix": 2, "network": 1}),
                                           ("ئاسایی", {"functional": 2})]),
]


@app.route("/structure", methods=["GET", "POST"])
def structure():
    ranking = None
    if request.method == "POST":
        sc = {k: 0 for k in STRUCTURES}
        for key, _, opts in FACTORS:
            for k, v in opts[int(request.form.get(key, 0))][1].items():
                sc[k] += v
        best = max(sc.values()) or 1
        ranking = sorted([(k, STRUCTURES[k], round(v / best * 100)) for k, v in sc.items()], key=lambda x: -x[2])
    return render_template("structure.html", structures=STRUCTURES, factors=FACTORS, ranking=ranking, p=db["p"])


@app.route("/login", methods=["GET", "POST"])
def login():
    err = None
    if request.method == "POST":
        key = request.form.get("username", "")
        u = USERS.get(key)
        if u and u["pass"] == request.form["password"]:
            session["u"] = key
            return redirect(url_for("dashboard"))
        err = "پاسۆردەکە بۆ ئەم ڕۆڵە هەڵەیە"
    return render_template("login.html", err=err, users=USERS)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))  # دوای چوونەدەرەوە ڕاستەوخۆ دەچێتە بەشی ئەندامەکان


@app.route("/dashboard")
@need()
def dashboard():
    p = db["p"]
    tot = None
    if p and p["plan"]:
        e = p["plan"]["est"]
        tot = {"dmin": e["dmin"] + p["extra_days"], "dmax": e["dmax"] + p["extra_days"],
               "cost": round(e["cost"] + p["extra_cost"], 1)}
    usable = {k: v for k, v in STATIONS.items() if v["ku"][0] != "none"}
    return render_template("dashboard.html", p=p, tot=tot, role=USERS[session["u"]]["role"], status=STATUS,
                           stations=usable, cities=CITIES, incidents=INCIDENTS, meta=INCIDENT_META, S=STATIONS, reqs=REQUESTS)


@app.route("/cameras")
@need("top")
def cameras():
    p = db["p"]
    if not p or p["status"] not in ("running", "incident", "done"):
        return redirect(url_for("dashboard"))
    e = p["plan"]["est"]
    total = round((e["dmin"] + e["dmax"]) / 2) + p["extra_days"]
    return render_template("cameras.html", p=p, cities=CITIES, total=total)


@app.route("/timeline")
@need("top")
def timeline():
    p = db["p"]
    if not p or p["status"] not in ("running", "incident", "done"):
        return redirect(url_for("dashboard"))
    e = p["plan"]["est"]
    total = round((e["dmin"] + e["dmax"]) / 2) + p["extra_days"]
    return render_template("timeline.html", p=p, total=total)


@app.post("/project/create")
@need("top")
def create():
    f = request.form
    db["p"] = {"name": f["name"], "city": f["city"], "station": f["station"], "budget": float(f["budget"]),
               "deadline": int(f["deadline"]), "status": "created", "progress": 0, "plan": None,
               "extra_days": 0, "extra_cost": 0.0, "incident": None, "log": [],
               "tasks": [], "reports": [], "requests": [], "incidents_n": 0,
               "goals": {"long": f.get("goal_long", "").strip(), "mid": f.get("goal_mid", "").strip(),
                         "short": f.get("goal_short", "").strip()},
               "mode": f.get("mode", "central"), "decisions": [],
               "powers": {"legitimate": 0, "reward": 0, "coercive": 0, "expert": 0}}
    log(f"پرۆژەی «{f['name']}» دروست کرد و ئامانجی دیاری کرد")
    return redirect(url_for("dashboard"))


@app.post("/project/plan")
@need("middle")
def plan():
    p, f = db["p"], request.form
    w, h = max(20, int(f["workers"])), min(16, max(4, int(f["hours"])))
    p["plan"] = {"workers": w, "hours": h, "quality": f["quality"], "est": estimate(p["station"], w, f["quality"], h)}
    p["status"] = "planned"
    log(f"پلانی نارد: {w} کارمەند، {h} کاتژمێر/ڕۆژ")
    if p["mode"] == "decentral":  # Decentralized: ناوەند خۆی بڕیار دەدات، پێویستی بە پەسەندی باڵا نییە
        p["status"] = "running"
        p["powers"]["legitimate"] += 1
        log("Decentralized: پلانەکە ڕاستەوخۆ جێبەجێ کرا بێ پەسەندکردنی بەڕێوەبەری باڵا")
    return redirect(url_for("dashboard"))


@app.post("/project/approve")
@need("top")
def approve():
    p = db["p"]
    ok = request.form["action"] == "approve"
    p["status"] = "running" if ok else "created"
    if not ok:
        p["plan"] = None
    if ok:
        p["powers"]["legitimate"] += 1
    log("پلانەکەی پەسەند کرد" if ok else "پلانەکەی ڕەتکردەوە و داوای پلانێکی نوێی کرد")
    return redirect(url_for("dashboard"))


@app.post("/project/progress")
@need("first")
def progress():
    p = db["p"]
    p["progress"] = max(p["progress"], min(100, int(request.form["value"])))
    log(f"پێشکەوتن گەیشتە {p['progress']}%")
    if p["progress"] >= 100:
        p["status"] = "done"
        log("پرۆژە تەواو بوو")
    return redirect(url_for("dashboard"))


@app.post("/project/incident")
@need("first")
def incident():
    p = db["p"]
    p["incident"] = request.form["kind"]
    p["incidents_n"] = p.get("incidents_n", 0) + 1
    p["status"] = "incident"
    log(f"کێشەی ڕاگەیاند: {INCIDENTS[p['incident']]['name']}")
    return redirect(url_for("dashboard"))


@app.post("/project/resolve")
@need("middle")
def resolve():
    p = db["p"]
    kind, i = p["incident"], int(request.form["opt"])
    text, days, pct = INCIDENTS[kind]["opts"][i]
    style, power = INCIDENT_META[kind]["opts"][i]
    p["decisions"].append({"kind": kind, "type": INCIDENT_META[kind]["type"], "text": text, "style": style,
                           "power": power, "days": days, "pct": pct, "feedback": None,
                           "t": datetime.now().strftime("%H:%M")})
    p["powers"][power] += 1
    p["extra_days"] += days
    p["extra_cost"] += p["plan"]["est"]["cost"] * pct / 100
    p["incident"], p["status"] = None, "running"
    log(f"بڕیاری دا: {text} (+{days} ڕۆژ، +{pct}% تێچوو)")
    return redirect(url_for("dashboard"))


@app.post("/project/task/add")
@need("middle")
def task_add():
    db["p"]["tasks"].append({"text": request.form["text"].strip(), "done": False})
    log(f"ئەرکێکی نوێی بۆ هێڵی یەکەم دیاری کرد: {request.form['text'].strip()}")
    return redirect(url_for("dashboard"))


@app.post("/project/task/done")
@need("first")
def task_done():
    t = db["p"]["tasks"][int(request.form["i"])]
    t["done"] = True
    log(f"ئەرکی تەواوکرد: {t['text']}")
    return redirect(url_for("dashboard"))


@app.post("/project/report")
@need("first")
def report():
    p, f = db["p"], request.form
    p["reports"].insert(0, {"t": datetime.now().strftime("%H:%M"), "workers": int(f["workers"]),
                            "note": f["note"].strip(), "progress": p["progress"]})
    log(f"ڕاپۆرتی ڕۆژانەی نارد ({f['workers']} کارمەند ئامادە)")
    return redirect(url_for("dashboard"))


@app.post("/project/request")
@need("first")
def make_request():
    k = request.form["kind"]
    db["p"]["requests"].append({"kind": k, "status": "pending", "t": datetime.now().strftime("%H:%M")})
    log(f"داواکاری نارد: {REQUESTS[k]['name']}")
    return redirect(url_for("dashboard"))


@app.post("/project/request/decide")
@need("middle")
def decide():
    p = db["p"]
    r = p["requests"][int(request.form["i"])]
    ok = request.form["action"] == "approve"
    r["status"] = "approved" if ok else "rejected"
    info = REQUESTS[r["kind"]]
    p["powers"]["reward" if ok else "legitimate"] += 1
    if ok:
        p["extra_days"] += info["days"]
        p["extra_cost"] += p["plan"]["est"]["cost"] * info["pct"] / 100
    log(("داواکارییەکەی پەسەند کرد: " if ok else "داواکارییەکەی ڕەتکردەوە: ") + info["name"])
    return redirect(url_for("dashboard"))


@app.post("/project/feedback")
@need("middle")
def feedback():  # هەنگاوی ٦ی بڕیاردان: Learn from feedback
    p = db["p"]
    d = p["decisions"][int(request.form["i"])]
    d["feedback"] = "good" if request.form["value"] == "good" else "bad"
    log(("بڕیارەکە سەرکەوتوو بوو: " if d["feedback"] == "good" else "بڕیارەکە باش نەبوو، دەبێت فێر ببین: ") + d["text"])
    return redirect(url_for("dashboard"))


@app.post("/project/reset")
@need("top")
def reset():
    db["p"] = None
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
