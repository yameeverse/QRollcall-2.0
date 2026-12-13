from werkzeug.utils import secure_filename
import io
import base64
import qrcode
import os
import sqlite3
import uuid
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "qrollcall_project_key")

DATABASE = os.path.join("database", "qrollcall.db")

# PROFILE PICTURE SETTINGS

PROFILE_UPLOAD_FOLDER = os.path.join(
    "static",
    "uploads",
    "profile_pictures"
)

ALLOWED_PROFILE_EXTENSIONS = {
    "png",
    "jpg",
    "jpeg",
    "webp"
}

app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024


def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


# PROFILE PICTURE HELPERS

def allowed_profile_picture(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_PROFILE_EXTENSIONS
    )


def delete_profile_picture(filename):

    if not filename:
        return

    safe_filename = os.path.basename(filename)

    file_path = os.path.join(
        PROFILE_UPLOAD_FOLDER,
        safe_filename
    )

    if os.path.isfile(file_path):
        os.remove(file_path)


def create_database():
    os.makedirs("database", exist_ok=True)

    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            first_name TEXT NOT NULL,
            middle_name TEXT,
            last_name TEXT NOT NULL,
            student_id TEXT UNIQUE,
            employee_id TEXT UNIQUE,
            program TEXT,
            year_level TEXT,
            section TEXT,
            department TEXT,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            qr_token TEXT UNIQUE
        )
    """)

    columns = connection.execute(
        "PRAGMA table_info(users)"
    ).fetchall()

    column_names = [column["name"] for column in columns]

    if "qr_token" not in column_names:
        connection.execute("""
            ALTER TABLE users ADD COLUMN qr_token TEXT
        """)

    if "profile_picture" not in column_names:
        connection.execute("""
            ALTER TABLE users
            ADD COLUMN profile_picture TEXT
        """)

    students = connection.execute("""
        SELECT id FROM users
        WHERE role = 'student'
        AND (qr_token IS NULL OR qr_token = '')
    """).fetchall()

    for student in students:
        connection.execute("""
            UPDATE users
            SET qr_token = ?
            WHERE id = ?
        """, (uuid.uuid4().hex, student["id"]))

    connection.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_users_qr_token
        ON users(qr_token)
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS classes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            professor_id INTEGER NOT NULL,
            class_code TEXT UNIQUE NOT NULL,
            subject_code TEXT NOT NULL,
            subject_name TEXT NOT NULL,
            program TEXT NOT NULL,
            year_level TEXT NOT NULL,
            section TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (professor_id) REFERENCES users(id)
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE (class_id, student_id),
            FOREIGN KEY (class_id) REFERENCES classes(id),
            FOREIGN KEY (student_id) REFERENCES users(id)
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS attendance_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_id INTEGER NOT NULL,
            professor_id INTEGER NOT NULL,
            session_name TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            ended_at TIMESTAMP,
            FOREIGN KEY (class_id) REFERENCES classes(id),
            FOREIGN KEY (professor_id) REFERENCES users(id)
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS attendance_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            attendance_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT NOT NULL DEFAULT 'Present',
            UNIQUE (session_id, student_id),
            FOREIGN KEY (session_id) REFERENCES attendance_sessions(id),
            FOREIGN KEY (student_id) REFERENCES users(id)
        )
    """)

    connection.commit()
    connection.close()


@app.route("/")
def welcome():
    return render_template("welcome.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        role = request.form.get("role", "").strip().lower()
        first_name = request.form.get("first_name", "").strip()
        middle_name = request.form.get("middle_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        student_id = request.form.get("student_id", "").strip() or None
        program = request.form.get("program", "").strip()
        year_level = request.form.get("year_level", "").strip()
        section = request.form.get("section", "").strip()

        employee_id = request.form.get("employee_id", "").strip() or None
        department = request.form.get("department", "").strip()

        if role not in ["student", "professor"]:
            flash("Please select an account type.", "error")
            return redirect(url_for("signup"))

        if not all([first_name, last_name, email, password, confirm_password]):
            flash("Please complete all required fields.", "error")
            return redirect(url_for("signup"))

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(url_for("signup"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("signup"))

        if role == "student":

            if not all([student_id, program, year_level, section]):
                flash("Please complete your student information.", "error")
                return redirect(url_for("signup"))

            employee_id = None
            department = None
            qr_token = uuid.uuid4().hex

        else:

            if not all([employee_id, department]):
                flash("Please complete your professor information.", "error")
                return redirect(url_for("signup"))

            student_id = None
            program = None
            year_level = None
            section = None
            qr_token = None

        connection = get_db_connection()

        try:
            connection.execute("""
                INSERT INTO users (
                    role, first_name, middle_name, last_name,
                    student_id, employee_id, program, year_level,
                    section, department, email, password_hash,
                    qr_token
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                role,
                first_name,
                middle_name,
                last_name,
                student_id,
                employee_id,
                program,
                year_level,
                section,
                department,
                email,
                generate_password_hash(password),
                qr_token
            ))

            connection.commit()

            # AUTOMATICALLY LOG IN THE NEW USER
            new_user_id = connection.execute(
                "SELECT id FROM users WHERE email = ?",
                (email,)
            ).fetchone()["id"]

            session.clear()
            session["user_id"] = new_user_id
            session["role"] = role
            session["name"] = first_name

            return redirect(url_for("dashboard"))

        except sqlite3.IntegrityError:
            flash("That email or identification number is already registered.", "error")
            return redirect(url_for("signup"))

        finally:
            connection.close()

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db_connection()

        user = connection.execute("""
            SELECT * FROM users WHERE email = ?
        """, (email,)).fetchone()

        connection.close()

        if user and check_password_hash(user["password_hash"], password):

            session["user_id"] = user["id"]
            session["role"] = user["role"]
            session["name"] = user["first_name"]

            return redirect(url_for("dashboard"))

        flash("Incorrect email or password.", "error")
        return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session["role"] == "student":
        return redirect(url_for("stud_dashboard"))

    return redirect(url_for("prof_dashboard"))


# STUDENT DASHBOARD

@app.route("/stud-dashboard")
def stud_dashboard():

    if "user_id" not in session or session["role"] != "student":
        return redirect(url_for("login"))

    connection = get_db_connection()

    student_id = session["user_id"]

    user = connection.execute("""
        SELECT *
        FROM users
        WHERE id = ?
    """, (student_id,)).fetchone()

    classes = connection.execute("""
        SELECT
            classes.*,
            users.first_name,
            users.last_name
        FROM enrollments
        JOIN classes
            ON enrollments.class_id = classes.id
        JOIN users
            ON classes.professor_id = users.id
        WHERE enrollments.student_id = ?
        ORDER BY enrollments.enrolled_at DESC
    """, (student_id,)).fetchall()

    attendance_summary = connection.execute("""
        SELECT
            COUNT(*) AS total_sessions,

            SUM(
                CASE
                    WHEN attendance_records.status = 'Present'
                    THEN 1
                    ELSE 0
                END
            ) AS present_count,

            SUM(
                CASE
                    WHEN attendance_records.id IS NULL
                         OR attendance_records.status = 'Absent'
                    THEN 1
                    ELSE 0
                END
            ) AS absent_count

        FROM enrollments

        JOIN attendance_sessions
            ON enrollments.class_id = attendance_sessions.class_id

        LEFT JOIN attendance_records
            ON attendance_records.session_id = attendance_sessions.id
            AND attendance_records.student_id = enrollments.student_id

        WHERE enrollments.student_id = ?
        AND attendance_sessions.status = 'ended'
        AND datetime(attendance_sessions.created_at)
            >= datetime(enrollments.enrolled_at)
    """, (student_id,)).fetchone()

    present_count = attendance_summary["present_count"] or 0
    absent_count = attendance_summary["absent_count"] or 0
    total_sessions = attendance_summary["total_sessions"] or 0

    if total_sessions > 0:
        attendance_rate = round(
            (present_count / total_sessions) * 100
        )
    else:
        attendance_rate = 0

    recent_attendance = connection.execute("""
        SELECT
            attendance_sessions.session_name,
            attendance_sessions.created_at AS session_date,
            classes.subject_code,
            classes.subject_name,

            COALESCE(
                attendance_records.status,
                'Absent'
            ) AS attendance_status,

            attendance_records.attendance_time

        FROM enrollments

        JOIN attendance_sessions
            ON enrollments.class_id = attendance_sessions.class_id

        JOIN classes
            ON attendance_sessions.class_id = classes.id

        LEFT JOIN attendance_records
            ON attendance_records.session_id = attendance_sessions.id
            AND attendance_records.student_id = enrollments.student_id

        WHERE enrollments.student_id = ?
        AND attendance_sessions.status = 'ended'
        AND datetime(attendance_sessions.created_at)
            >= datetime(enrollments.enrolled_at)

        ORDER BY attendance_sessions.created_at DESC
        LIMIT 5
    """, (student_id,)).fetchall()

    connection.close()

    return render_template(
        "stud_dashboard.html",
        user=user,
        classes=classes,
        attendance_rate=attendance_rate,
        present_count=present_count,
        absent_count=absent_count,
        recent_attendance=recent_attendance
    )


# STUDENT ATTENDANCE HISTORY

@app.route("/stud-attendance-history")
def stud_attendance_history():

    if "user_id" not in session or session["role"] != "student":
        return redirect(url_for("login"))

    connection = get_db_connection()

    student_id = session["user_id"]

    user = connection.execute("""
        SELECT *
        FROM users
        WHERE id = ?
    """, (student_id,)).fetchone()

    attendance_history = connection.execute("""
        SELECT
            attendance_sessions.id,
            attendance_sessions.session_name,
            attendance_sessions.created_at AS session_date,
            attendance_records.attendance_time,

            classes.subject_code,
            classes.subject_name,

            COALESCE(
                attendance_records.status,
                'Absent'
            ) AS attendance_status

        FROM enrollments

        JOIN attendance_sessions
            ON enrollments.class_id = attendance_sessions.class_id

        JOIN classes
            ON attendance_sessions.class_id = classes.id

        LEFT JOIN attendance_records
            ON attendance_records.session_id = attendance_sessions.id
            AND attendance_records.student_id = enrollments.student_id

        WHERE enrollments.student_id = ?
        AND attendance_sessions.status = 'ended'
        AND datetime(attendance_sessions.created_at)
            >= datetime(enrollments.enrolled_at)

        ORDER BY attendance_sessions.created_at DESC
    """, (student_id,)).fetchall()

    connection.close()

    return render_template(
        "stud_attendance_history.html",
        user=user,
        attendance_history=attendance_history
    )


# STUDENT MY CLASSES

@app.route("/stud-classes")
def stud_classes():

    if "user_id" not in session or session["role"] != "student":
        return redirect(url_for("login"))

    connection = get_db_connection()

    user = connection.execute("""
        SELECT *
        FROM users
        WHERE id = ?
    """, (session["user_id"],)).fetchone()

    classes = connection.execute("""
        SELECT
            classes.*,
            users.first_name,
            users.last_name
        FROM enrollments
        JOIN classes
            ON enrollments.class_id = classes.id
        JOIN users
            ON classes.professor_id = users.id
        WHERE enrollments.student_id = ?
    """, (session["user_id"],)).fetchall()

    connection.close()

    return render_template(
        "stud_classes.html",
        user=user,
        classes=classes
    )


# STUDENT PROFILE

@app.route("/stud-profile")
def stud_profile():

    if "user_id" not in session or session["role"] != "student":
        return redirect(url_for("login"))

    connection = get_db_connection()

    user = connection.execute("""
        SELECT *
        FROM users
        WHERE id = ? AND role = 'student'
    """, (session["user_id"],)).fetchone()

    connection.close()

    if not user:
        flash("Student account not found.", "error")
        return redirect(url_for("login"))

    return render_template(
        "stud_profile.html",
        user=user
    )


# UPDATE STUDENT PROFILE

@app.route("/stud-update-profile", methods=["POST"])
def stud_update_profile():

    if "user_id" not in session or session.get("role") != "student":
        return redirect(url_for("login"))

    first_name = request.form.get("first_name", "").strip()
    middle_name = request.form.get("middle_name", "").strip()
    last_name = request.form.get("last_name", "").strip()
    email = request.form.get("email", "").strip().lower()

    if not all([first_name, last_name, email]):
        flash("First name, last name, and email are required.", "error")
        return redirect(url_for("stud_profile"))

    if "@" not in email or "." not in email:
        flash("Please enter a valid email address.", "error")
        return redirect(url_for("stud_profile"))

    connection = get_db_connection()

    try:

        existing_email = connection.execute("""
            SELECT id
            FROM users
            WHERE email = ?
            AND id != ?
        """, (
            email,
            session["user_id"]
        )).fetchone()

        if existing_email:
            flash("That email address is already registered.", "error")
            return redirect(url_for("stud_profile"))

        connection.execute("""
            UPDATE users
            SET
                first_name = ?,
                middle_name = ?,
                last_name = ?,
                email = ?
            WHERE id = ?
            AND role = 'student'
        """, (
            first_name,
            middle_name,
            last_name,
            email,
            session["user_id"]
        ))

        connection.commit()

        session["name"] = first_name

        flash("Your profile information was updated successfully!", "success")

    except sqlite3.Error:
        connection.rollback()
        flash("Unable to update your profile. Please try again.", "error")

    finally:
        connection.close()

    return redirect(url_for("stud_profile"))


# STUDENT QR CODE

@app.route("/stud-qr-code")
def stud_qr_code():

    if "user_id" not in session or session["role"] != "student":
        return redirect(url_for("login"))

    connection = get_db_connection()

    user = connection.execute("""
        SELECT *
        FROM users
        WHERE id = ? AND role = 'student'
    """, (session["user_id"],)).fetchone()

    connection.close()

    if not user or not user["qr_token"]:
        flash("Your QR code could not be generated.", "error")
        return redirect(url_for("stud_dashboard"))

    qr = qrcode.make(user["qr_token"])

    image_buffer = io.BytesIO()
    qr.save(image_buffer, format="PNG")

    qr_image = base64.b64encode(
        image_buffer.getvalue()
    ).decode("utf-8")

    return render_template(
        "stud_qr_code.html",
        user=user,
        qr_image=qr_image
    )


@app.route("/stud-qr-code/download")
def stud_qr_code_download():

    if "user_id" not in session or session["role"] != "student":
        return redirect(url_for("login"))

    connection = get_db_connection()

    user = connection.execute("""
        SELECT qr_token
        FROM users
        WHERE id = ? AND role = 'student'
    """, (session["user_id"],)).fetchone()

    connection.close()

    if not user or not user["qr_token"]:
        flash("Your QR code could not be downloaded.", "error")
        return redirect(url_for("stud_dashboard"))

    qr = qrcode.make(user["qr_token"])

    image_buffer = io.BytesIO()
    qr.save(image_buffer, format="PNG")
    image_buffer.seek(0)

    return send_file(
        image_buffer,
        mimetype="image/png",
        as_attachment=True,
        download_name="qrollcall_my_qr.png"
    )


# STUDENT JOIN CLASS

@app.route("/stud-join-class", methods=["GET", "POST"])
def stud_join_class():

    if "user_id" not in session or session["role"] != "student":
        return redirect(url_for("login"))

    if request.method == "POST":

        class_code = request.form.get("class_code", "").strip().upper()

        if not class_code:
            flash("Please enter a class code.", "error")
            return redirect(url_for("stud_join_class"))

        connection = get_db_connection()

        class_info = connection.execute(
            "SELECT * FROM classes WHERE class_code = ?",
            (class_code,)
        ).fetchone()

        if not class_info:
            connection.close()
            flash("Class code not found. Please check and try again.", "error")
            return redirect(url_for("stud_join_class"))

        existing_enrollment = connection.execute("""
            SELECT id FROM enrollments
            WHERE class_id = ? AND student_id = ?
        """, (
            class_info["id"],
            session["user_id"]
        )).fetchone()

        if existing_enrollment:
            connection.close()
            flash("You are already enrolled in this class.", "error")
            return redirect(url_for("stud_join_class"))

        connection.execute("""
            INSERT INTO enrollments (class_id, student_id)
            VALUES (?, ?)
        """, (
            class_info["id"],
            session["user_id"]
        ))

        connection.commit()
        connection.close()

        flash("You successfully joined the class!", "success")
        return redirect(url_for("stud_join_class"))

    return render_template("stud_join_class.html")


# PROFESSOR DASHBOARD

@app.route("/prof-dashboard")
def prof_dashboard():

    if "user_id" not in session or session["role"] != "professor":
        return redirect(url_for("login"))

    connection = get_db_connection()

    user = connection.execute("""
        SELECT *
        FROM users
        WHERE id = ?
    """, (session["user_id"],)).fetchone()

    total_classes = connection.execute("""
        SELECT COUNT(*) AS total
        FROM classes
        WHERE professor_id = ?
    """, (session["user_id"],)).fetchone()["total"]

    classes = connection.execute("""
        SELECT
            classes.*,
            COUNT(enrollments.id) AS student_count
        FROM classes
        LEFT JOIN enrollments
            ON classes.id = enrollments.class_id
        WHERE classes.professor_id = ?
        GROUP BY classes.id
        ORDER BY classes.created_at DESC
    """, (session["user_id"],)).fetchall()

    total_students = connection.execute("""
        SELECT COUNT(DISTINCT enrollments.student_id) AS total
        FROM enrollments
        JOIN classes
            ON enrollments.class_id = classes.id
        WHERE classes.professor_id = ?
    """, (session["user_id"],)).fetchone()["total"]

    attendance_stats = connection.execute("""
        SELECT
            COUNT(DISTINCT attendance_sessions.id) AS total_sessions,

            (
                SELECT COUNT(*)
                FROM attendance_records
                JOIN attendance_sessions
                    ON attendance_records.session_id = attendance_sessions.id
                WHERE attendance_sessions.professor_id = ?
                AND attendance_records.status = 'Present'
            ) AS total_present,

            (
                SELECT COALESCE(SUM(student_count), 0)
                FROM (
                    SELECT COUNT(*) AS student_count
                    FROM enrollments
                    JOIN classes
                        ON enrollments.class_id = classes.id
                    JOIN attendance_sessions
                        ON attendance_sessions.class_id = classes.id
                    WHERE classes.professor_id = ?
                    GROUP BY attendance_sessions.id
                )
            ) AS total_expected

        FROM attendance_sessions
        WHERE professor_id = ?
    """, (
        session["user_id"],
        session["user_id"],
        session["user_id"]
    )).fetchone()

    total_sessions = attendance_stats["total_sessions"]

    if attendance_stats["total_expected"] > 0:
        average_attendance = round(
            (attendance_stats["total_present"] /
             attendance_stats["total_expected"]) * 100
        )
    else:
        average_attendance = 0

    recent_sessions = connection.execute("""
        SELECT
            attendance_sessions.id,
            attendance_sessions.session_name,
            attendance_sessions.status,
            attendance_sessions.created_at,
            classes.subject_code,
            classes.subject_name,

            (
                SELECT COUNT(*)
                FROM attendance_records
                WHERE attendance_records.session_id = attendance_sessions.id
                AND attendance_records.status = 'Present'
            ) AS present_count,

            (
                SELECT COUNT(*)
                FROM enrollments
                WHERE enrollments.class_id = attendance_sessions.class_id
            ) AS total_students

        FROM attendance_sessions

        JOIN classes
            ON attendance_sessions.class_id = classes.id

        WHERE attendance_sessions.professor_id = ?

        ORDER BY attendance_sessions.created_at DESC
        LIMIT 5
    """, (session["user_id"],)).fetchall()

    connection.close()

    return render_template(
        "prof_dashboard.html",
        user=user,
        classes=classes,
        recent_sessions=recent_sessions,
        total_classes=total_classes,
        total_students=total_students,
        total_sessions=total_sessions,
        average_attendance=average_attendance
    )


# PROFESSOR CLASSES

@app.route("/prof-classes")
def prof_classes():

    if "user_id" not in session or session["role"] != "professor":
        return redirect(url_for("login"))

    connection = get_db_connection()

    user = connection.execute(
        "SELECT * FROM users WHERE id = ?",
        (session["user_id"],)
    ).fetchone()

    classes = connection.execute("""
        SELECT
            classes.*,
            COUNT(enrollments.id) AS student_count
        FROM classes
        LEFT JOIN enrollments
            ON classes.id = enrollments.class_id
        WHERE classes.professor_id = ?
        GROUP BY classes.id
        ORDER BY
            classes.program,
            classes.year_level,
            classes.section,
            classes.subject_name
    """, (session["user_id"],)).fetchall()

    connection.close()

    return render_template(
        "prof_classes.html",
        user=user,
        classes=classes
    )


# PROFESSOR CREATE CLASS

@app.route("/prof-create-class", methods=["GET", "POST"])
def prof_create_class():

    if "user_id" not in session or session["role"] != "professor":
        return redirect(url_for("login"))

    if request.method == "POST":

        subject_code = request.form.get("subject_code", "").strip()
        subject_name = request.form.get("subject_name", "").strip()
        program = request.form.get("program", "").strip()
        year_level = request.form.get("year_level", "").strip()
        section = request.form.get("section", "").strip()

        if not all([subject_code, subject_name, program, year_level, section]):
            flash("Please complete all fields.", "error")
            return redirect(url_for("prof_create_class"))

        connection = get_db_connection()

        class_code = uuid.uuid4().hex[:6].upper()

        while connection.execute(
            "SELECT id FROM classes WHERE class_code = ?",
            (class_code,)
        ).fetchone():
            class_code = uuid.uuid4().hex[:6].upper()

        connection.execute("""
            INSERT INTO classes (
                professor_id,
                class_code,
                subject_code,
                subject_name,
                program,
                year_level,
                section
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            session["user_id"],
            class_code,
            subject_code,
            subject_name,
            program,
            year_level,
            section
        ))

        connection.commit()
        connection.close()

        flash(f"Class created successfully! Class Code: {class_code}", "success")
        return redirect(url_for("prof_create_class"))

    # GET PROFESSOR INFORMATION
    connection = get_db_connection()

    user = connection.execute("""
        SELECT *
        FROM users
        WHERE id = ?
    """, (session["user_id"],)).fetchone()

    connection.close()

    return render_template(
        "prof_create_class.html",
        user=user
    )


# PROFESSOR CLASS DETAILS

@app.route("/prof-class/<int:class_id>")
def prof_class_details(class_id):

    if "user_id" not in session or session["role"] != "professor":
        return redirect(url_for("login"))

    connection = get_db_connection()

    # GET PROFESSOR INFORMATION
    user = connection.execute("""
        SELECT *
        FROM users
        WHERE id = ?
    """, (session["user_id"],)).fetchone()

    # GET CLASS INFORMATION
    class_info = connection.execute("""
        SELECT *
        FROM classes
        WHERE id = ? AND professor_id = ?
    """, (
        class_id,
        session["user_id"]
    )).fetchone()

    if not class_info:
        connection.close()
        flash("Class not found or you do not have permission to view it.", "error")
        return redirect(url_for("prof_dashboard"))

    # GET ENROLLED STUDENTS
    students = connection.execute("""
        SELECT
            users.id,
            users.first_name,
            users.middle_name,
            users.last_name,
            users.student_id,
            users.program,
            users.year_level,
            users.section,
            users.email,
            enrollments.enrolled_at
        FROM enrollments
        JOIN users
            ON enrollments.student_id = users.id
        WHERE enrollments.class_id = ?
        ORDER BY users.last_name, users.first_name
    """, (class_id,)).fetchall()

    connection.close()

    return render_template(
        "prof_class_details.html",
        user=user,
        class_info=class_info,
        students=students
    )


# PROFESSOR START ATTENDANCE

@app.route("/prof-start-attendance", methods=["GET", "POST"])
def prof_start_attendance():

    if "user_id" not in session or session.get("role") != "professor":
        return redirect(url_for("login"))

    connection = get_db_connection()

    if request.method == "POST":

        class_id = request.form.get("class_id")

        if not class_id:
            flash("Please select a class.", "error")
            connection.close()
            return redirect(url_for("prof_start_attendance"))

        selected_class = connection.execute("""
            SELECT *
            FROM classes
            WHERE id = ? AND professor_id = ?
        """, (class_id, session["user_id"])).fetchone()

        if not selected_class:
            flash("Invalid class selection.", "error")
            connection.close()
            return redirect(url_for("prof_start_attendance"))

        active_session = connection.execute("""
            SELECT id
            FROM attendance_sessions
            WHERE class_id = ? AND status = 'active'
        """, (class_id,)).fetchone()

        if active_session:
            connection.close()
            return redirect(url_for(
                "prof_qr_scanner",
                class_id=class_id
            ))

        session_name = "Attendance - " + datetime.now().strftime("%B %d, %Y")

        connection.execute("""
            INSERT INTO attendance_sessions
            (class_id, professor_id, session_name, status)
            VALUES (?, ?, ?, 'active')
        """, (
            class_id,
            session["user_id"],
            session_name
        ))

        connection.commit()
        connection.close()

        return redirect(url_for(
            "prof_qr_scanner",
            class_id=class_id
        ))

    classes = connection.execute("""
        SELECT *
        FROM classes
        WHERE professor_id = ?
        ORDER BY subject_code ASC
    """, (session["user_id"],)).fetchall()

    user = connection.execute("""
        SELECT *
        FROM users
        WHERE id = ?
    """, (session["user_id"],)).fetchone()

    connection.close()

    return render_template(
        "prof_start_attendance.html",
        classes=classes,
        user=user
    )


# PROFESSOR QR SCANNER

@app.route("/prof-qr-scanner/<int:class_id>")
def prof_qr_scanner(class_id):

    if "user_id" not in session or session.get("role") != "professor":
        return redirect(url_for("login"))

    connection = get_db_connection()

    class_info = connection.execute("""
        SELECT *
        FROM classes
        WHERE id = ? AND professor_id = ?
    """, (class_id, session["user_id"])).fetchone()

    if not class_info:
        connection.close()
        flash("Class not found.", "error")
        return redirect(url_for("prof_dashboard"))

    attendance_session = connection.execute("""
        SELECT *
        FROM attendance_sessions
        WHERE class_id = ? AND professor_id = ?
        AND status = 'active'
        ORDER BY id DESC
        LIMIT 1
    """, (class_id, session["user_id"])).fetchone()

    if not attendance_session:
        connection.close()
        flash("There is no active attendance session for this class.", "error")
        return redirect(url_for("prof_start_attendance"))

    user = connection.execute("""
        SELECT *
        FROM users
        WHERE id = ?
    """, (session["user_id"],)).fetchone()

    present_count = connection.execute("""
        SELECT COUNT(*) AS total
        FROM attendance_records
        WHERE session_id = ?
    """, (attendance_session["id"],)).fetchone()["total"]

    total_students = connection.execute("""
        SELECT COUNT(*) AS total
        FROM enrollments
        WHERE class_id = ?
    """, (class_id,)).fetchone()["total"]

    connection.close()

    return render_template(
        "prof_qr_scanner.html",
        class_info=class_info,
        attendance_session=attendance_session,
        user=user,
        present_count=present_count,
        total_students=total_students
    )


# PROFESSOR SCAN QR

@app.route("/prof-scan-qr", methods=["POST"])
def prof_scan_qr():

    if "user_id" not in session or session.get("role") != "professor":
        return {
            "success": False,
            "message": "Please log in again."
        }, 401

    data = request.get_json(silent=True)

    if not data or not data.get("qr_token") or not data.get("class_id"):
        return {
            "success": False,
            "message": "Invalid QR code information."
        }, 400

    qr_token = data["qr_token"].strip()

    try:
        class_id = int(data["class_id"])
    except (ValueError, TypeError):
        return {
            "success": False,
            "message": "Invalid class information."
        }, 400

    connection = get_db_connection()

    try:

        attendance_session = connection.execute("""
            SELECT id
            FROM attendance_sessions
            WHERE class_id = ?
            AND professor_id = ?
            AND status = 'active'
            ORDER BY id DESC
            LIMIT 1
        """, (
            class_id,
            session["user_id"]
        )).fetchone()

        if not attendance_session:
            return {
                "success": False,
                "message": "No active attendance session found."
            }, 404

        session_id = attendance_session["id"]

        student = connection.execute("""
            SELECT id, first_name, last_name, student_id
            FROM users
            WHERE qr_token = ?
            AND role = 'student'
        """, (qr_token,)).fetchone()

        if not student:
            return {
                "success": False,
                "message": "Invalid student QR code."
            }, 404

        student_name = (
            student["first_name"] + " " + student["last_name"]
        )

        enrollment = connection.execute("""
            SELECT id
            FROM enrollments
            WHERE class_id = ?
            AND student_id = ?
        """, (
            class_id,
            student["id"]
        )).fetchone()

        if not enrollment:
            return {
                "success": False,
                "message": "This student is not enrolled in this class.",
                "student_name": student_name,
                "student_id": student["student_id"]
            }, 403

        cursor = connection.execute("""
            INSERT OR IGNORE INTO attendance_records (
                session_id,
                student_id,
                status
            )
            VALUES (?, ?, 'Present')
        """, (
            session_id,
            student["id"]
        ))

        connection.commit()

        if cursor.rowcount == 0:
            return {
                "success": False,
                "message": "Attendance already recorded for this student.",
                "already_recorded": True,
                "student_name": student_name,
                "student_id": student["student_id"]
            }, 409

        return {
            "success": True,
            "message": "Attendance recorded successfully!",
            "student_name": student_name,
            "student_id": student["student_id"]
        }

    finally:
        connection.close()


# END ATTENDANCE

@app.route("/prof-end-attendance/<int:session_id>", methods=["POST"])
def prof_end_attendance(session_id):

    if "user_id" not in session or session.get("role") != "professor":
        return redirect(url_for("login"))

    connection = get_db_connection()

    attendance_session = connection.execute("""
        SELECT id
        FROM attendance_sessions
        WHERE id = ?
        AND professor_id = ?
        AND status = 'active'
    """, (
        session_id,
        session["user_id"]
    )).fetchone()

    if not attendance_session:
        connection.close()
        flash("Attendance session is already ended or could not be found.", "error")
        return redirect(url_for("prof_attendance_records"))

    connection.execute("""
        UPDATE attendance_sessions
        SET status = 'ended',
            ended_at = CURRENT_TIMESTAMP
        WHERE id = ?
        AND professor_id = ?
        AND status = 'active'
    """, (
        session_id,
        session["user_id"]
    ))

    connection.commit()
    connection.close()

    flash("Attendance session ended successfully!", "success")

    return redirect(url_for(
        "prof_attendance_session_details",
        session_id=session_id
    ))


# PROFESSOR ATTENDANCE RECORDS

@app.route("/prof-attendance-records")
def prof_attendance_records():

    if "user_id" not in session or session.get("role") != "professor":
        return redirect(url_for("login"))

    connection = get_db_connection()

    user = connection.execute("""
        SELECT *
        FROM users
        WHERE id = ?
    """, (session["user_id"],)).fetchone()

    sessions = connection.execute("""
        SELECT
            attendance_sessions.*,
            classes.subject_code,
            classes.subject_name,
            classes.program,
            classes.year_level,
            classes.section,

            (
                SELECT COUNT(*)
                FROM attendance_records
                WHERE attendance_records.session_id = attendance_sessions.id
                AND LOWER(attendance_records.status) = 'present'
            ) AS present_count,

            (
                SELECT COUNT(*)
                FROM enrollments
                WHERE enrollments.class_id = attendance_sessions.class_id
            ) AS total_students

        FROM attendance_sessions

        JOIN classes
            ON attendance_sessions.class_id = classes.id

        WHERE attendance_sessions.professor_id = ?

        ORDER BY attendance_sessions.created_at DESC
    """, (session["user_id"],)).fetchall()

    connection.close()

    return render_template(
        "prof_attendance_records.html",
        user=user,
        sessions=sessions,
        selected_session=None,
        attendance_records=[],
        total_students=0
    )


@app.route("/prof-attendance-records/<int:session_id>")
def prof_attendance_session_details(session_id):

    if "user_id" not in session or session.get("role") != "professor":
        return redirect(url_for("login"))

    connection = get_db_connection()

    user = connection.execute("""
        SELECT *
        FROM users
        WHERE id = ?
    """, (session["user_id"],)).fetchone()

    selected_session = connection.execute("""
        SELECT
            attendance_sessions.*,
            classes.subject_code,
            classes.subject_name,
            classes.program,
            classes.year_level,
            classes.section

        FROM attendance_sessions

        JOIN classes
            ON attendance_sessions.class_id = classes.id

        WHERE attendance_sessions.id = ?
        AND attendance_sessions.professor_id = ?
    """, (
        session_id,
        session["user_id"]
    )).fetchone()

    if not selected_session:
        connection.close()
        flash("Attendance session not found.", "error")
        return redirect(url_for("prof_attendance_records"))

    attendance_records = connection.execute("""
        SELECT
            users.id AS student_user_id,
            users.first_name,
            users.middle_name,
            users.last_name,
            users.student_id,

            attendance_records.attendance_time,

            COALESCE(attendance_records.status, 'Absent') AS status

        FROM enrollments

        JOIN users
            ON enrollments.student_id = users.id

        LEFT JOIN attendance_records
            ON attendance_records.student_id = users.id
            AND attendance_records.session_id = ?

        WHERE enrollments.class_id = ?

        ORDER BY users.last_name, users.first_name
    """, (
        session_id,
        selected_session["class_id"]
    )).fetchall()

    total_students = connection.execute("""
        SELECT COUNT(*) AS total
        FROM enrollments
        WHERE class_id = ?
    """, (selected_session["class_id"],)).fetchone()["total"]

    connection.close()

    return render_template(
        "prof_attendance_records.html",
        user=user,
        sessions=[],
        selected_session=selected_session,
        attendance_records=attendance_records,
        total_students=total_students
    )


# PROFESSOR REPORTS

@app.route("/prof-reports")
def prof_reports():

    if "user_id" not in session or session.get("role") != "professor":
        return redirect(url_for("login"))

    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()

    try:
        if start_date:
            datetime.strptime(start_date, "%Y-%m-%d")

        if end_date:
            datetime.strptime(end_date, "%Y-%m-%d")

        if start_date and end_date and start_date > end_date:
            flash("Start date cannot be later than end date.", "error")
            return redirect(url_for("prof_reports"))

    except ValueError:
        flash("Invalid date selection.", "error")
        return redirect(url_for("prof_reports"))

    connection = get_db_connection()

    user = connection.execute("""
        SELECT *
        FROM users
        WHERE id = ?
    """, (session["user_id"],)).fetchone()

    total_classes = connection.execute("""
        SELECT COUNT(*) AS total
        FROM classes
        WHERE professor_id = ?
    """, (session["user_id"],)).fetchone()["total"]

    query = """
        SELECT
            attendance_sessions.id,
            attendance_sessions.class_id,
            attendance_sessions.created_at,
            classes.subject_code,
            classes.subject_name,
            classes.section,

            (
                SELECT COUNT(*)
                FROM enrollments
                WHERE enrollments.class_id = attendance_sessions.class_id
                AND datetime(enrollments.enrolled_at)
                    <= datetime(attendance_sessions.created_at)
            ) AS expected_students,

            (
                SELECT COUNT(*)
                FROM attendance_records
                WHERE attendance_records.session_id = attendance_sessions.id
                AND LOWER(attendance_records.status) = 'present'
            ) AS present_count,

            (
                SELECT COUNT(*)
                FROM attendance_records
                WHERE attendance_records.session_id = attendance_sessions.id
                AND LOWER(attendance_records.status) = 'late'
            ) AS late_count

        FROM attendance_sessions

        JOIN classes
            ON attendance_sessions.class_id = classes.id

        WHERE attendance_sessions.professor_id = ?
        AND attendance_sessions.status = 'ended'
    """

    parameters = [session["user_id"]]

    if start_date:
        query += " AND date(attendance_sessions.created_at) >= date(?)"
        parameters.append(start_date)

    if end_date:
        query += " AND date(attendance_sessions.created_at) <= date(?)"
        parameters.append(end_date)

    query += " ORDER BY attendance_sessions.created_at DESC"

    sessions_data = connection.execute(
        query,
        parameters
    ).fetchall()

    connection.close()

    total_sessions = len(sessions_data)

    total_present = 0
    total_late = 0
    total_absent = 0
    total_expected = 0

    class_data = {}

    for attendance in sessions_data:

        expected = attendance["expected_students"]
        present = attendance["present_count"]
        late = attendance["late_count"]

        absent = max(0, expected - present - late)

        total_present += present
        total_late += late
        total_absent += absent
        total_expected += expected

        class_id = attendance["class_id"]

        if class_id not in class_data:

            class_data[class_id] = {
                "class_name": (
                    attendance["subject_code"] + " - " +
                    attendance["subject_name"]
                ),
                "section": attendance["section"],
                "total_sessions": 0,
                "present": 0,
                "late": 0,
                "absent": 0,
                "expected": 0
            }

        class_data[class_id]["total_sessions"] += 1
        class_data[class_id]["present"] += present
        class_data[class_id]["late"] += late
        class_data[class_id]["absent"] += absent
        class_data[class_id]["expected"] += expected

    if total_expected > 0:
        average_attendance = round(
            ((total_present + total_late) / total_expected) * 100
        )
    else:
        average_attendance = 0

    if total_expected > 0:
        present_percentage = round(
            (total_present / total_expected) * 100
        )

        late_percentage = round(
            (total_late / total_expected) * 100
        )

        absent_percentage = round(
            (total_absent / total_expected) * 100
        )
    else:
        present_percentage = 0
        late_percentage = 0
        absent_percentage = 0

    class_reports = []

    for class_id, class_info in class_data.items():

        expected = class_info["expected"]

        if expected > 0:
            attendance_rate = round(
                (
                    (class_info["present"] + class_info["late"])
                    / expected
                ) * 100
            )
        else:
            attendance_rate = 0

        class_reports.append({
            "class_name": class_info["class_name"],
            "section": class_info["section"],
            "total_sessions": class_info["total_sessions"],
            "present": class_info["present"],
            "late": class_info["late"],
            "absent": class_info["absent"],
            "attendance_rate": attendance_rate
        })

    report_summary = {
        "total_classes": total_classes,
        "total_sessions": total_sessions,
        "average_attendance": average_attendance
    }

    attendance_breakdown = {
        "present": total_present,
        "late": total_late,
        "absent": total_absent,
        "present_percentage": present_percentage,
        "late_percentage": late_percentage,
        "absent_percentage": absent_percentage
    }

    return render_template(
        "prof_reports.html",
        user=user,
        start_date=start_date,
        end_date=end_date,
        report_summary=report_summary,
        attendance_breakdown=attendance_breakdown,
        class_reports=class_reports
    )


# PROFESSOR PROFILE

@app.route("/prof-profile")
def prof_profile():

    if "user_id" not in session or session.get("role") != "professor":
        return redirect(url_for("login"))

    connection = get_db_connection()

    user = connection.execute("""
        SELECT *
        FROM users
        WHERE id = ? AND role = 'professor'
    """, (session["user_id"],)).fetchone()

    connection.close()

    if user is None:
        flash("Professor account not found.", "error")
        return redirect(url_for("login"))

    return render_template(
        "prof_profile.html",
        user=user
    )


# UPDATE PROFESSOR PROFILE

@app.route("/prof-update-profile", methods=["POST"])
def prof_update_profile():

    if "user_id" not in session or session.get("role") != "professor":
        return redirect(url_for("login"))

    first_name = request.form.get("first_name", "").strip()
    middle_name = request.form.get("middle_name", "").strip()
    last_name = request.form.get("last_name", "").strip()
    email = request.form.get("email", "").strip().lower()

    if not all([first_name, last_name, email]):
        flash("First name, last name, and email are required.", "error")
        return redirect(url_for("prof_profile"))

    if "@" not in email or "." not in email:
        flash("Please enter a valid email address.", "error")
        return redirect(url_for("prof_profile"))

    connection = get_db_connection()

    try:

        existing_email = connection.execute("""
            SELECT id
            FROM users
            WHERE email = ?
            AND id != ?
        """, (
            email,
            session["user_id"]
        )).fetchone()

        if existing_email:
            flash("That email address is already registered.", "error")
            return redirect(url_for("prof_profile"))

        connection.execute("""
            UPDATE users
            SET
                first_name = ?,
                middle_name = ?,
                last_name = ?,
                email = ?
            WHERE id = ?
            AND role = 'professor'
        """, (
            first_name,
            middle_name,
            last_name,
            email,
            session["user_id"]
        ))

        connection.commit()

        session["name"] = first_name

        flash(
            "Your profile information was updated successfully!",
            "success"
        )

    except sqlite3.Error:
        connection.rollback()
        flash(
            "Unable to update your profile. Please try again.",
            "error"
        )

    finally:
        connection.close()

    return redirect(url_for("prof_profile"))

# UPLOAD PROFILE PICTURE

@app.route("/upload-profile-picture", methods=["POST"])
def upload_profile_picture():

    if "user_id" not in session:
        return redirect(url_for("login"))

    picture = request.files.get("profile_picture")

    if not picture or picture.filename == "":
        flash("Please select a profile picture.", "error")
        return redirect(
            url_for(
                "stud_profile"
                if session.get("role") == "student"
                else "prof_profile"
            )
        )

    if not allowed_profile_picture(picture.filename):
        flash(
            "Only JPG, JPEG, PNG, and WEBP images are allowed.",
            "error"
        )
        return redirect(
            url_for(
                "stud_profile"
                if session.get("role") == "student"
                else "prof_profile"
            )
        )

    os.makedirs(PROFILE_UPLOAD_FOLDER, exist_ok=True)

    extension = secure_filename(
        picture.filename
    ).rsplit(".", 1)[1].lower()

    new_filename = (
        str(session["user_id"])
        + "_"
        + uuid.uuid4().hex
        + "."
        + extension
    )

    connection = get_db_connection()

    user = connection.execute("""
        SELECT profile_picture
        FROM users
        WHERE id = ?
    """, (session["user_id"],)).fetchone()

    if not user:
        connection.close()
        flash("Account not found.", "error")
        return redirect(url_for("login"))

    old_picture = user["profile_picture"]

    try:

        picture.save(
            os.path.join(
                PROFILE_UPLOAD_FOLDER,
                new_filename
            )
        )

        connection.execute("""
            UPDATE users
            SET profile_picture = ?
            WHERE id = ?
        """, (
            new_filename,
            session["user_id"]
        ))

        connection.commit()

    except Exception:
        connection.close()
        delete_profile_picture(new_filename)

        flash("Unable to upload your profile picture.", "error")
        return redirect(
            url_for(
                "stud_profile"
                if session.get("role") == "student"
                else "prof_profile"
            )
        )

    connection.close()

    if old_picture:
        delete_profile_picture(old_picture)

    flash("Profile picture updated successfully!", "success")

    return redirect(
        url_for(
            "stud_profile"
            if session.get("role") == "student"
            else "prof_profile"
        )
    )


# REMOVE PROFILE PICTURE

@app.route("/remove-profile-picture", methods=["POST"])
def remove_profile_picture():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    user = connection.execute("""
        SELECT profile_picture
        FROM users
        WHERE id = ?
    """, (session["user_id"],)).fetchone()

    if not user:
        connection.close()
        flash("Account not found.", "error")
        return redirect(url_for("login"))

    old_picture = user["profile_picture"]

    connection.execute("""
        UPDATE users
        SET profile_picture = NULL
        WHERE id = ?
    """, (session["user_id"],))

    connection.commit()
    connection.close()

    if old_picture:
        delete_profile_picture(old_picture)

    flash("Profile picture removed successfully.", "success")

    return redirect(
        url_for(
            "stud_profile"
            if session.get("role") == "student"
            else "prof_profile"
        )
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


create_database()

if __name__ == "__main__":
    app.run(debug=False)