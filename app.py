from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "focusflow_secret_key"

# ==========================
# Database Connection
# ==========================
def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

# ==========================
# Home Page
# ==========================
@app.route("/")
def home():
    return render_template("index.html")

# ==========================
# Register
# ==========================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        conn = get_db_connection()

        try:
            conn.execute(
                "INSERT INTO users(name,email,password) VALUES(?,?,?)",
                (name, email, password)
            )
            conn.commit()

            flash("Registration Successful!")
            return redirect(url_for("login"))

        except:
            flash("Email already exists.")

        finally:
            conn.close()

    return render_template("register.html")

# ==========================
# Login
# ==========================
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()

        user = conn.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(user["password"], password):

            session["user"] = user["name"]
            session["user_id"] = user["id"]
            

            return redirect(url_for("dashboard"))

        flash("Invalid Email or Password")

    return render_template("login.html")

# ==========================
# Dashboard
# ==========================
@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    total_subjects = conn.execute(
        "SELECT COUNT(*) FROM subjects WHERE user_id=?",
        (session["user_id"],)
    ).fetchone()[0]

    completed_tasks = conn.execute(
        "SELECT COUNT(*) FROM study_plan WHERE status='Completed' AND user_id=?",
        (session["user_id"],)
    ).fetchone()[0]

    pending_tasks = conn.execute(
        "SELECT COUNT(*) FROM study_plan WHERE status='Pending' AND user_id=?",
        (session["user_id"],)
    ).fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        user=session["user"],
        total_subjects=total_subjects,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks
    )

# ==========================
# Subject Management
# ==========================
@app.route("/subjects", methods=["GET", "POST"])
def subjects():

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    if request.method == "POST":

        subject_name = request.form["subject_name"]

        conn.execute(
            "INSERT INTO subjects(user_id, subject_name) VALUES(?, ?)",
            (session["user_id"],subject_name)
        )

        conn.commit()

    all_subjects = conn.execute(
        "SELECT * FROM subjects WHERE user_id=?",
        (session["user_id"],)
    ).fetchall()

    conn.close()

    return render_template(
        "subjects.html",
        subjects=all_subjects,
        user=session["user"]
    )

# ==========================
# Delete Subject
# ==========================
@app.route("/delete_subject/<int:id>")
def delete_subject(id):

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM subjects WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("subjects"))

# ==========================
# Syllabus Management
# ==========================
@app.route("/syllabus", methods=["GET", "POST"])
def syllabus():

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    if request.method == "POST":

        subject_id = request.form["subject_id"]
        module_name = request.form["module_name"]
        topic_name = request.form["topic_name"]
        difficulty = request.form["difficulty"]
        estimated_hours = request.form["estimated_hours"]

        conn.execute("""
            INSERT INTO syllabus
            (user_id, subject_id, module_name, topic_name, difficulty, estimated_hours)
            VALUES (?, ?, ?, ?, ?, ?)
        """,
        (

            session["user_id"],
            subject_id,
            module_name,
            topic_name,
            difficulty,
            estimated_hours
        ))

        conn.commit()

    subjects = conn.execute(
        "SELECT * FROM subjects WHERE user_id=?",
        (session["user_id"],)
    ).fetchall()

    syllabus = conn.execute("""
        SELECT syllabus.*, subjects.subject_name
        FROM syllabus
        JOIN subjects
        ON syllabus.subject_id = subjects.id
        WHERE syllabus.user_id=?
    """, (session["user_id"],)).fetchall()

    conn.close()

    return render_template(
        "syllabus.html",
        subjects=subjects,
        syllabus=syllabus,
        user=session["user"]
    )

# ==========================
# Smart Study Planner
# ==========================
@app.route("/planner", methods=["GET", "POST"])
def planner():

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    if request.method == "POST":

        study_date = request.form["study_date"]
        study_hours = request.form["study_hours"]

        topics = conn.execute("""
            SELECT syllabus.*, subjects.subject_name
            FROM syllabus
            JOIN subjects
            ON syllabus.subject_id = subjects.id WHERE syllabus.user_id=?
        """, (session["user_id"],)).fetchall()

        for topic in topics:

            conn.execute("""
                INSERT INTO study_plan
                (user_id, subject_id, topic_name, study_date, study_hours, status)
                VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                session["user_id"],
                topic["subject_id"],
                topic["topic_name"],
                study_date,
                study_hours,
                "Pending"
            ))

        conn.commit()

    plans = conn.execute("""
        SELECT study_plan.*, subjects.subject_name
        FROM study_plan
        JOIN subjects
        ON study_plan.subject_id = subjects.id
        WHERE study_plan.user_id=?
    """, (session["user_id"],)).fetchall()

    conn.close()

    return render_template(
        "planner.html",
        plans=plans,
        user=session["user"]
    )

# ==========================
# Daily Study Page
# ==========================
@app.route("/daily")
def daily():

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    plans = conn.execute("""
        SELECT study_plan.*, subjects.subject_name
        FROM study_plan
        JOIN subjects
        ON study_plan.subject_id = subjects.id
        WHERE study_plan.user_id=? 
    """, (session["user_id"],)).fetchall()

    conn.close()

    return render_template(
        "daily.html",
        plans=plans,
        user=session["user"]
    )


# ==========================
# Progress Dashboard
# ==========================
@app.route("/progress")
def progress():

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    total_subjects = conn.execute(
        "SELECT COUNT(*) FROM subjects WHERE user_id=?",
        (session["user_id"],)
    ).fetchone()[0]

    completed = conn.execute(
        "SELECT COUNT(*) FROM study_plan WHERE status='Completed' AND user_id=?",
        (session["user_id"],)
    ).fetchone()[0]

    pending = conn.execute(
        "SELECT COUNT(*) FROM study_plan WHERE status='Pending' AND user_id=?",
        (session["user_id"],)
    ).fetchone()[0]

    total = completed + pending

    if total == 0:
        progress_percentage = 0
    else:
        progress_percentage = int((completed / total) * 100)

    conn.close()

    return render_template(
        "progress.html",
        user=session["user"],
        total_subjects=total_subjects,
        completed=completed,
        pending=pending,
        progress=progress_percentage
    )

# ==========================
# Complete Task
# ==========================
@app.route("/complete_task/<int:id>")
def complete_task(id):

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    conn.execute(
        "UPDATE study_plan SET status='Completed' WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("planner"))

# ==========================
# Revision Center
# ==========================
@app.route("/revision", methods=["GET", "POST"])
def revision():

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    if request.method == "POST":

        topic_name = request.form["topic_name"]
        notes = request.form["notes"]

        conn.execute("""
            INSERT INTO revision_notes
            (user_id, topic_name, notes)
            VALUES (?, ?, ?)
        """, (session["user_id"], topic_name, notes))

        conn.commit()

    revisions = conn.execute(
        "SELECT * FROM revision_notes WHERE user_id=? ORDER BY id DESC",
        (session["user_id"],)   
    ).fetchall()

    conn.close()

    return render_template(
        "revision.html",
        revisions=revisions,
        user=session["user"]
    )

# ==========================
# Settings
# ==========================
@app.route("/settings", methods=["GET", "POST"])
def settings():

    if "user" not in session:
        return redirect(url_for("login"))

    message = ""

    if request.method == "POST":

        session["study_hours"] = request.form["study_hours"]
        session["theme"] = request.form["theme"]

        message = "Settings Saved Successfully!"

    return render_template(
        "settings.html",
        user=session["user"],
        message=message,
        theme=session.get("theme", "Light")
    )

# ==========================
# REST API - Study Plan
# ==========================
from flask import jsonify

@app.route("/api/study-plan")
def api_study_plan():

    conn = get_db_connection()

    plans = conn.execute("""
        SELECT study_plan.id,
               subjects.subject_name,
               study_plan.topic_name,
               study_plan.study_date,
               study_plan.study_hours,
               study_plan.status
        FROM study_plan
        JOIN subjects
        ON study_plan.subject_id = subjects.id
    """).fetchall()

    conn.close()

    data = []

    for plan in plans:
        data.append({
            "id": plan["id"],
            "subject": plan["subject_name"],
            "topic": plan["topic_name"],
            "study_date": plan["study_date"],
            "study_hours": plan["study_hours"],
            "status": plan["status"]
        })

    return jsonify(data)

# ==========================
# Logout
# ==========================
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))



# ==========================
# Run Application
# ==========================
if __name__ == "__main__":
    app.run(host="0.0.0.0",port=5000,debug=True)