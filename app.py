"""
HireSense AI Ultra — Enterprise AI Career Intelligence Platform
Flask Backend - SQLite Version (Zero Configuration)
"""
import os
import re
import json
import random
import sqlite3
from datetime import datetime
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from flask import (Flask, render_template, request, redirect, url_for,
                   session, flash, jsonify)

app = Flask(__name__)
app.secret_key = "hiresense_ultra_secret_key_2026"
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024 # 10MB

# Upload folder setup
UPLOAD_FOLDER = "static/uploads/resumes"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# SQLite Database File (Automatically created)
DB_NAME = "hiresense.db"

ALLOWED_EXTENSIONS = {'pdf', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_db():
    """Get database connection"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row # Allows dictionary-like access (row['column'])
    return conn

# ---------- Decorators ----------
def login_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if "user_id" not in session:
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrap

def log_activity(user_id, action, details=""):
    try:
        db = get_db()
        db.execute("INSERT INTO activity_logs (user_id, action, details) VALUES (?,?,?)",
                   (user_id, action, details))
        db.commit()
        db.close()
    except Exception as e:
        print(f"Logging error: {e}")

# ---------- AI Engines ----------
KEYWORD_BANK = {
    "python": ["python", "django", "flask", "fastapi", "pandas", "numpy", "ml", "ai", "sql"],
    "java": ["java", "spring", "hibernate", "microservices", "junit", "maven", "kafka"],
    "javascript": ["javascript", "react", "node", "typescript", "nextjs", "redux", "graphql"],
    "data": ["sql", "python", "tableau", "powerbi", "pandas", "etl", "statistics", "ml"],
    "fullstack": ["react", "node", "mongodb", "postgresql", "aws", "docker", "typescript"],
}

def parse_resume_text(filename: str) -> str:
    return f"Resume content extracted from {filename}. " * 20

def analyze_resume(filename: str, target_role: str = "software engineer"):
    text = parse_resume_text(filename).lower()
    role = target_role.lower()
    bank = KEYWORD_BANK.get("fullstack", KEYWORD_BANK["fullstack"])
    for k in KEYWORD_BANK:
        if k in role: bank = KEYWORD_BANK[k]; break

    found = [kw for kw in bank if kw in text]
    missing = [kw for kw in bank if kw not in text]

    ats = min(98, 55 + len(found) * 5 + random.randint(0, 8))
    strength = min(99, 60 + len(found) * 4 + random.randint(0, 10))
    industry = min(97, 65 + len(found) * 3 + random.randint(0, 8))
    job_match = min(96, 50 + len(found) * 6 + random.randint(0, 10))

    summary = (f"Strong candidate profile with emphasis on "
               f"{', '.join(found[:4]) or 'core technical competencies'}. "
               f"Resume demonstrates clear alignment with {target_role} expectations. "
               f"Recommend strengthening {', '.join(missing[:3]) or 'advanced topics'} "
               f"to maximize impact.")

    return {
        "ats_score": ats, "strength_score": strength, "industry_match": industry, "job_match": job_match,
        "summary": summary, "missing_skills": missing[:5], "missing_keywords": missing[2:6],
        "grammar_issues": ["Consider quantifying achievements with metrics.", "Use active voice in bullet points."],
        "formatting_issues": ["Ensure consistent date formatting.", "Use a single-column layout for ATS compatibility."],
        "suggested_skills": ["System Design", "Cloud Architecture", "CI/CD", "Agile"],
        "suggested_certs": ["AWS Solutions Architect", "Google Cloud Professional", "Kubernetes CKA"],
        "found_skills": found,
    }

def generate_interview_questions(mode: str, company: str, difficulty: str):
    pools = {
        "hr": ["Tell me about yourself.", "Why are you interested in {company}?", "Describe a time you handled conflict."],
        "technical": ["Explain concurrency vs parallelism.", "How would you design a URL shortener?", "How does a DB index work?"],
        "behavioral": ["Tell me about a time you failed.", "Describe leading without authority.", "Disagreeing with a senior engineer."],
        "managerial": ["How do you prioritize urgent tasks?", "Approach to mentoring juniors?", "Handling underperforming members?"],
        "coding": ["Find two numbers that add up to a target.", "Reverse a linked list.", "Implement LRU Cache."]
    }
    qs = pools.get(mode, pools["technical"])
    if difficulty == "faang": qs = [q + " (FAANG-level depth expected)" for q in qs]
    return [q.format(company=company or "our company") for q in qs]

def evaluate_answer(question: str, answer: str):
    length = len(answer.split())
    keywords_hit = sum(1 for w in ["because", "therefore", "example", "result", "impact", "team", "designed", "built", "led", "improved"] if w in answer.lower())
    tech = min(95, 40 + length * 0.8 + keywords_hit * 6 + random.randint(0, 10))
    comm = min(95, 50 + length * 0.5 + random.randint(0, 15))
    conf = min(95, 55 + length * 0.4 + random.randint(0, 12))
    
    if tech > 80: feedback = "Excellent response. Clear structure, strong technical depth."
    elif tech > 60: feedback = "Good answer. Add a quantified outcome to strengthen it."
    else: feedback = "Needs improvement. Use the STAR method: Situation, Task, Action, Result."
    
    return {"technical_score": round(tech, 1), "communication_score": round(comm, 1), "confidence_score": round(conf, 1), "feedback": feedback}

def generate_roadmap(track: str):
    tracks = {
        "python developer": {"milestones": [{"title": "Python Fundamentals", "weeks": 4, "topics": ["Syntax", "OOP"]}, {"title": "Web Frameworks", "weeks": 6, "topics": ["Flask", "Django"]}], "skill_gaps": ["System Design", "Cloud"], "courses": ["Python Mastery"], "projects": ["REST API"], "certs": ["PCAP"]},
        "full stack developer": {"milestones": [{"title": "Frontend", "weeks": 6, "topics": ["React", "TS"]}, {"title": "Backend", "weeks": 6, "topics": ["Node", "Express"]}], "skill_gaps": ["DevOps", "Security"], "courses": ["Full Stack Open"], "projects": ["SaaS Dashboard"], "certs": ["AWS Solutions Architect"]},
        "data scientist": {"milestones": [{"title": "Stats & Python", "weeks": 6, "topics": ["Pandas", "NumPy"]}, {"title": "Machine Learning", "weeks": 8, "topics": ["Scikit-learn"]}], "skill_gaps": ["MLOps", "Big Data"], "courses": ["Andrew Ng ML"], "projects": ["Churn Prediction"], "certs": ["TensorFlow Developer"]}
    }
    data = tracks.get(track.lower(), tracks["full stack developer"])
    data["track"] = track
    return data

# ---------- Routes ----------
@app.route("/")
def index():
    if "user_id" in session: return redirect(url_for("dashboard"))
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        db.close()
        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["full_name"]
            session["role"] = user["role"]
            log_activity(user["id"], "login", email)
            flash(f"Welcome back, {user['full_name']}!", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            flash("Invalid email format.", "danger"); return redirect(url_for("signup"))
        if len(password) < 6:
            flash("Password must be at least 6 characters.", "danger"); return redirect(url_for("signup"))
        
        db = get_db()
        if db.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone():
            flash("Email already registered.", "warning"); db.close(); return redirect(url_for("login"))
        
        db.execute("INSERT INTO users (full_name, email, password_hash) VALUES (?,?,?)",
                   (name, email, generate_password_hash(password)))
        db.commit()
        user_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        db.close()
        log_activity(user_id, "signup", email)
        flash("Account created successfully! Please sign in.", "success")
        return redirect(url_for("login"))
    return render_template("signup.html")

@app.route("/logout")
def logout():
    if "user_id" in session: log_activity(session["user_id"], "logout", "")
    session.clear()
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    uid = session["user_id"]
    interviews = db.execute("SELECT COUNT(*) n FROM interviews WHERE user_id=?", (uid,)).fetchone()["n"]
    resumes = db.execute("SELECT COUNT(*) n FROM resumes WHERE user_id=?", (uid,)).fetchone()["n"]
    roadmaps = db.execute("SELECT COUNT(*) n FROM roadmaps WHERE user_id=?", (uid,)).fetchone()["n"]
    achievements = db.execute("SELECT COUNT(*) n FROM achievements WHERE user_id=?", (uid,)).fetchone()["n"]
    user = db.execute("SELECT xp, level, streak FROM users WHERE id=?", (uid,)).fetchone()
    mode_dist = db.execute("SELECT mode, COUNT(*) n FROM interviews WHERE user_id=? GROUP BY mode", (uid,)).fetchall()
    db.close()
    return render_template("dashboard.html", interviews=interviews, resumes=resumes,
                          roadmaps=roadmaps, achievements=achievements, user=user, mode_dist=mode_dist)

@app.route("/resume-analyzer", methods=["GET", "POST"])
@login_required
def resume_analyzer():
    result = None
    if request.method == "POST":
        if "resume" not in request.files: flash("No file uploaded.", "warning"); return redirect(url_for("resume_analyzer"))
        file = request.files["resume"]
        if file.filename == "": flash("No file selected.", "warning"); return redirect(url_for("resume_analyzer"))
        if not allowed_file(file.filename): flash("Only PDF and DOCX files are allowed.", "danger"); return redirect(url_for("resume_analyzer"))
        
        role = request.form.get("target_role", "software engineer")
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_filename = f"{timestamp}_{filename}"
        filepath = os.path.join(UPLOAD_FOLDER, safe_filename)
        file.save(filepath)
        
        analysis = analyze_resume(safe_filename, role)
        db = get_db()
        db.execute("""INSERT INTO resumes (user_id, filename, file_path, file_type, ats_score, strength_score,
            industry_match, job_match, summary, missing_skills, missing_keywords, grammar_issues, 
            formatting_issues, suggested_skills, suggested_certs) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (session["user_id"], safe_filename, filepath, filename.rsplit('.', 1)[1].lower(),
             analysis["ats_score"], analysis["strength_score"], analysis["industry_match"], analysis["job_match"],
             analysis["summary"], json.dumps(analysis["missing_skills"]), json.dumps(analysis["missing_keywords"]),
             json.dumps(analysis["grammar_issues"]), json.dumps(analysis["formatting_issues"]),
             json.dumps(analysis["suggested_skills"]), json.dumps(analysis["suggested_certs"])))
        db.commit(); db.close()
        log_activity(session["user_id"], "resume_analyzed", safe_filename)
        result = analysis; result["filename"] = safe_filename
        flash("Resume analyzed successfully!", "success")
    return render_template("resume_analyzer.html", result=result)

@app.route("/interview-coach", methods=["GET", "POST"])
@login_required
def interview_coach():
    companies = ["Google", "Microsoft", "Amazon", "Meta", "Netflix", "Adobe", "Oracle", "Infosys", "TCS"]
    modes = ["hr", "technical", "behavioral", "managerial", "coding"]
    difficulties = ["easy", "medium", "hard", "faang"]
    questions = None
    if request.method == "POST":
        mode = request.form.get("mode", "technical")
        company = request.form.get("company", "")
        difficulty = request.form.get("difficulty", "medium")
        questions = generate_interview_questions(mode, company, difficulty)
        db = get_db()
        cursor = db.execute("INSERT INTO interviews (user_id, mode, company, difficulty, status, started_at) VALUES (?,?,?,?,?,datetime('now'))",
                            (session["user_id"], mode, company, difficulty, 'in_progress'))
        iid = cursor.lastrowid
        for q in questions: db.execute("INSERT INTO interview_messages (interview_id, role, content) VALUES (?,?,?)", (iid, 'ai', q))
        db.commit(); db.close()
        log_activity(session["user_id"], "interview_started", f"{mode} @ {company or 'General'}")
    return render_template("interview_coach.html", companies=companies, modes=modes, difficulties=difficulties, questions=questions)

@app.route("/api/evaluate-answer", methods=["POST"])
@login_required
def api_evaluate():
    data = request.get_json() or {}
    return jsonify(evaluate_answer(data.get("question", ""), data.get("answer", "")))

@app.route("/career-roadmap", methods=["GET", "POST"])
@login_required
def career_roadmap():
    tracks = ["Python Developer", "Java Developer", "Full Stack Developer", "Data Analyst", "Data Scientist", "AI Engineer", "Software Engineer"]
    roadmap = None
    if request.method == "POST":
        track = request.form.get("track", "Full Stack Developer")
        roadmap = generate_roadmap(track)
        db = get_db()
        db.execute("""INSERT INTO roadmaps (user_id, track, title, description, milestones, skill_gaps,
            recommended_courses, recommended_projects, recommended_certs) VALUES (?,?,?,?,?,?,?,?,?)""",
            (session["user_id"], track, f"{track} Roadmap", f"Personalized roadmap to become a {track}.",
             json.dumps(roadmap["milestones"]), json.dumps(roadmap["skill_gaps"]), json.dumps(roadmap["courses"]),
             json.dumps(roadmap["projects"]), json.dumps(roadmap["certs"])))
        db.commit(); db.close()
        log_activity(session["user_id"], "roadmap_generated", track)
    return render_template("career_roadmap.html", tracks=tracks, roadmap=roadmap)

@app.route("/recruiter", methods=["GET", "POST"])
@login_required
def recruiter():
    report = None
    if request.method == "POST":
        if "resume" not in request.files: flash("Please upload a candidate resume.", "warning"); return redirect(url_for("recruiter"))
        file = request.files["resume"]
        if not file or not allowed_file(file.filename): flash("Invalid file.", "danger"); return redirect(url_for("recruiter"))
        role = request.form.get("target_role", "software engineer")
        analysis = analyze_resume(file.filename, role)
        tech, comm, conf, lead, ps = analysis["strength_score"], min(95, 60+random.randint(0,25)), min(95, 55+random.randint(0,30)), min(95, 50+random.randint(0,35)), min(95, 55+random.randint(0,30))
        avg = (tech + comm + conf + lead + ps) / 5
        rec = "strong_hire" if avg >= 85 else "hire" if avg >= 70 else "borderline" if avg >= 55 else "reject"
        levels = {"strong_hire": "Senior / Staff", "hire": "Mid-Level", "borderline": "Junior", "reject": "Not Recommended"}
        salaries = {"strong_hire": "$140K – $220K", "hire": "$95K – $150K", "borderline": "$65K – $95K", "reject": "—"}
        roles = {"strong_hire": ["Senior Engineer", "Tech Lead"], "hire": ["Software Engineer II"], "borderline": ["Junior Engineer"], "reject": []}
        report = {"technical_score": round(tech, 1), "communication_score": round(comm, 1), "confidence_score": round(conf, 1),
                  "leadership_score": round(lead, 1), "problem_solving_score": round(ps, 1), "recommendation": rec,
                  "experience_level": levels[rec], "expected_salary_range": salaries[rec], "suitable_roles": roles[rec],
                  "ats_score": analysis["ats_score"], "summary": analysis["summary"]}
        log_activity(session["user_id"], "recruiter_report", file.filename)
    return render_template("recruiter.html", report=report)

@app.route("/achievements")
@login_required
def achievements():
    badges = [("first_interview", "First Interview", "", "Complete your first interview"), ("score_90", "90% Club", "🏆", "Score 90%+"),
              ("python_expert", "Python Expert", "🐍", "Complete Python roadmap"), ("dsa_master", "DSA Master", "🧠", "Solve 50 problems"),
              ("comm_pro", "Communication Pro", "💬", "Maintain 85+ comm score"), ("recruiter_fav", "Recruiter Favorite", "⭐", "Get Strong Hire")]
    return render_template("achievements.html", badges=badges)

if __name__ == "__main__":
    print("🚀 HireSense AI Ultra starting...")
    print(f" Database: {DB_NAME} (SQLite)")
    app.run(debug=True, host="0.0.0.0", port=5000)