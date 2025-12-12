from flask import Flask, render_template, request, redirect, url_for, session, flash
import json
import os
import PyPDF2
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash


# =====================================================================
# APP CONFIG
# =====================================================================

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-secret-change-me"

DOCTORS_PATH = "doctors_db.json"
HEALTH_PATH = "health_data.json"
ARTICLES_PATH = "articles.json"
EXPERTS_PATH = "experts.json"


# =====================================================================
# JSON HELPERS
# =====================================================================

def load_json(path, default=None):
    if not os.path.exists(path):
        return default if default is not None else {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def load_doctors_db():
    db = load_json(DOCTORS_PATH, default={"experts": []})
    if "experts" not in db:
        db["experts"] = []
    return db

def save_doctors_db(db):
    if "experts" not in db:
        db["experts"] = []
    save_json(DOCTORS_PATH, db)


# =====================================================================
# PDF EXTRACTION
# =====================================================================

def extract_pdf(path):
    text = ""
    with open(path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


# =====================================================================
# USER LOOKUP
# =====================================================================

def find_doctor_by_email(email):
    db = load_doctors_db()
    email = (email or "").strip().lower()
    for d in db["experts"]:
        if d.get("email", "").lower() == email:
            return d
    return None

def find_doctor_by_license(npi):
    db = load_doctors_db()
    for d in db["experts"]:
        if d.get("license") == npi:
            return d
    return None


# =====================================================================
# LOGIN REQUIRED DECORATOR
# =====================================================================

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_email"):
            flash("Please log in to access your dashboard.", "warning")
            return redirect(url_for("login_page"))
        return view(*args, **kwargs)
    return wrapped

@app.context_processor
def inject_user():
    return {"current_user_email": session.get("user_email")}


# =====================================================================
# HOME PAGE
# =====================================================================

@app.route("/")
def index():
    return render_template("index.html", result=None, uploaded_text=None)



# =====================================================================
# MAIN ANALYZER FOR TEXT + FILE UPLOAD
# =====================================================================

@app.route("/analyze", methods=["POST"])
def analyze_article():
    from detector import analyze_text

    # --------- TEXT INPUT ----------
    article_text = request.form.get("text", "").strip()

    # --------- FILE INPUT ----------
    uploaded = request.files.get("file")
    extracted_text = None

    if uploaded and uploaded.filename != "":
        filename = uploaded.filename.lower()
        os.makedirs("uploads", exist_ok=True)
        save_path = os.path.join("uploads", filename)
        uploaded.save(save_path)

        if filename.endswith(".pdf"):
            extracted_text = extract_pdf(save_path)
        elif filename.endswith(".txt"):
            extracted_text = open(save_path, "r", encoding="utf-8").read()

        article_text = extracted_text

    if not article_text:
        return render_template("index.html", 
                               result="⚠️ No text or file provided.", 
                               uploaded_text=None)

    # --------- LINKS ----------
    raw_links = request.form.get("expert_links", "")
    expert_links = [x.strip() for x in raw_links.splitlines() if x.strip()]

    # --------- DATABASES ----------
    doctors_db = load_doctors_db()
    health_db = load_json(HEALTH_PATH, default={})

    # --------- RUN DETECTOR ----------
    result = analyze_text(article_text, expert_links, doctors_db, health_db)

    return render_template("index.html",
                           result=result,
                           uploaded_text=article_text,
                           expert_links=expert_links)



# =====================================================================
# UPLOAD PAGE (OPTIONAL)
# =====================================================================

@app.route("/upload", methods=["GET"])
def upload_page():
    return render_template("upload.html")



# =====================================================================
# CALCULATOR
# =====================================================================

@app.route("/calculator")
def calculator():
    return render_template("calculator.html")

@app.route("/calculator_result", methods=["POST"])
def calculator_result():
    weight_lbs = float(request.form.get("weight_lbs", 0) or 0)
    height_cm = float(request.form.get("height_cm", 0) or 0)
    age = int(request.form.get("age", 0) or 0)
    sex = request.form.get("sex", "female")
    calories_in = float(request.form.get("calories_in", 0) or 0)
    activity = request.form.get("activity", "1.2")

    health_db = load_json(HEALTH_PATH, default={
        "constants": {"kcal_per_pound": 3500, "lbs_to_kg": 2.20462},
        "activity_levels": {"1.2": 1.2, "1.375": 1.375, "1.55": 1.55, "1.725": 1.725, "1.9": 1.9},
        "healthy_loss": {"lbs_per_week_min": 0.5, "lbs_per_week_max": 2.0}
    })

    kc = float(health_db["constants"]["kcal_per_pound"])
    lbs_to_kg = float(health_db["constants"]["lbs_to_kg"])
    activity_factor = float(health_db["activity_levels"].get(activity, 1.2))

    weight_kg = weight_lbs / lbs_to_kg if lbs_to_kg else 0

    if sex == "female":
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161
    else:
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5

    tdee = bmr * activity_factor
    deficit = calories_in - tdee
    weekly_lbs = (deficit * 7) / kc

    min_lbs = float(health_db["healthy_loss"]["lbs_per_week_min"])
    max_lbs = float(health_db["healthy_loss"]["lbs_per_week_max"])

    if weekly_lbs < -max_lbs * 2:
        classification = "MISINFORMATION (extremely unsafe deficit)"
    elif weekly_lbs < -max_lbs:
        classification = "RISKY (unsafe weight loss rate)"
    elif weekly_lbs < -min_lbs:
        classification = "OK (healthy weight loss)"
    elif weekly_lbs <= min_lbs:
        classification = "Neutral / No weight change"
    else:
        classification = "Weight gain"

    return render_template("calculator_result.html",
                           bmr=round(bmr),
                           tdee=round(tdee),
                           deficit=round(deficit),
                           weekly_lbs=round(weekly_lbs, 2),
                           classification=classification)



# =====================================================================
# LOGIN / LOGOUT / REGISTER
# =====================================================================

@app.route("/login", methods=["GET", "POST"])
def login_page():
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""

        user = find_doctor_by_email(email)
        if not user or not check_password_hash(user.get("password_hash", ""), password):
            flash("Invalid email or password.", "danger")
            return render_template("login.html"), 401

        session["user_email"] = user["email"]
        flash("Logged in successfully.", "success")
        return redirect(url_for("dashboard"))

    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register_page():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        license_npi = request.form.get("license", "").strip()
        state = request.form.get("state", "").strip()
        specialty = request.form.get("specialty", "").strip()

        errors = []
        if not name or not email or not password or not license_npi or not state or not specialty:
            errors.append("Please fill all fields.")
        if len(password) < 8:
            errors.append("Password must be at least 8 characters.")
        if not license_npi.isdigit() or len(license_npi) != 10:
            errors.append("License must be a valid NPI (10 digits).")
        if find_doctor_by_email(email):
            errors.append("Email already registered.")
        if find_doctor_by_license(license_npi):
            errors.append("This NPI is already registered.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("register.html"), 400

        serial = "MED-" + os.urandom(4).hex().upper()

        db = load_doctors_db()
        db["experts"].append({
            "name": name,
            "email": email,
            "password_hash": generate_password_hash(password),
            "license": license_npi,
            "state": state,
            "specialty": specialty,
            "serial": serial,
            "status": "ACTIVE"
        })
        save_doctors_db(db)

        flash("Account created successfully. You can now log in.", "success")
        return redirect(url_for("login_page"))

    return render_template("register.html")

@app.route("/logout")
def logout():
    session.pop("user_email", None)
    flash("Logged out.", "info")
    return redirect(url_for("index"))



# =====================================================================
# DASHBOARD (MEDICAL PROFILE)
# =====================================================================

@app.route("/dashboard")
@login_required
def dashboard():
    user = find_doctor_by_email(session.get("user_email"))
    return render_template("dashboard.html", user=user)



# =====================================================================
# EXPERTS PAGE (VERIFY + SEARCH)
# =====================================================================

@app.route("/experts", methods=["GET"])
def experts_page():
    query = (request.args.get("q") or "").strip().lower()

    json_experts = load_json(EXPERTS_PATH, default={"experts": []}).get("experts", [])
    doctors_db = load_doctors_db()
    registered_docs = doctors_db.get("experts", [])

    unified = []

    for d in registered_docs:
        unified.append({
            "name": d.get("name"),
            "specialty": d.get("specialty"),
            "verify_url": f"https://npiregistry.cms.hhs.gov/registry/search?number={d.get('license')}"
        })

    for e in json_experts:
        unified.append(e)

    if query == "":
        results = []
    else:
        results = [e for e in unified if query in e["name"].lower()]

    return render_template("experts.html", experts=results, search=query)



# =====================================================================
# FULL REPORT
# =====================================================================

@app.route("/full_report", methods=["POST"])
def full_report():
    data = json.loads(request.form.get("data"))

    verdict = data["verdict"]
    reasons = data["reasons"]
    score = data["score"]
    score_label = data["score_label"]
    valid_experts = data["valid_experts"]
    invalid_experts = data["invalid_experts"]
    text = data["text"]

    if score >= 80:
        color = "green"
    elif score >= 50:
        color = "yellow"
    elif score >= 30:
        color = "orange"
    else:
        color = "red"

    return render_template(
        "full_report.html",
        verdict=verdict,
        reasons=reasons,
        score=score,
        score_label=score_label,
        valid_experts=valid_experts,
        invalid_experts=invalid_experts,
        text=text,
        color=color
    )



# =====================================================================
# RUN
# =====================================================================

if __name__ == "__main__":
    app.run(debug=True)
