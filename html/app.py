from flask import Flask, request, jsonify, send_from_directory, session, redirect
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "messpulse_secret"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "database.db")


# =========================================================
# 🔌 DATABASE CONNECTION (LEAVE AS IS)
# =========================================================
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# =========================================================
# 🧱 DATABASE SETUP (YOUR FRIEND WILL HANDLE THIS PART)
# =========================================================
def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # 👉 YOUR FRIEND CAN MODIFY THIS TABLE LATER
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT,
            email TEXT UNIQUE,
            password TEXT,
            role TEXT
        )
    """)

    conn.commit()
    conn.close()


# =========================================================
# 👑 DEFAULT ADMIN (OPTIONAL)
# =========================================================
def add_default_admin():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE email = ?", ("admin@gmail.com",))
    admin = cursor.fetchone()

    if admin is None:
        cursor.execute("""
            INSERT INTO users (full_name, email, password, role)
            VALUES (?, ?, ?, ?)
        """, ("Admin", "admin@gmail.com", "admin123", "admin"))

        conn.commit()

    conn.close()


# =========================================================
# 🌐 ROUTES (PAGES)
# =========================================================

@app.route("/")
def login_page():
    return send_from_directory("html", "Login.html")


@app.route("/home")
def home_page():
    if "user_email" not in session:
        return redirect("/")
    return send_from_directory("html", "home.html")


@app.route("/styles/<path:filename>")
def serve_styles(filename):
    return send_from_directory("styles", filename)


@app.route("/Thumbnails/<path:filename>")
def serve_thumbnails(filename):
    return send_from_directory("Thumbnails", filename)


# =========================================================
# 🔐 LOGIN API
# =========================================================
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    email = data.get("email", "").strip().lower()
    password = data.get("password", "").strip()

    if not email or not password:
        return jsonify({"message": "Email and password required"}), 400

    # =====================================================
    # 🔴 DATABASE CHECK STARTS HERE (IMPORTANT FOR YOU)
    # =====================================================
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()

    conn.close()
    # =====================================================
    # 🔴 DATABASE PART ENDS HERE
    # =====================================================

    # ❌ USER NOT FOUND
    if user is None:
        return jsonify({
            "message": "Access denied. Only registered university users allowed."
        }), 403

    # ❌ STUDENT EMAIL CHECK
    if user["role"] == "student" and not email.endswith("@bennett.edu.in"):
        return jsonify({
            "message": "Use your Bennett university email."
        }), 403

    # ❌ PASSWORD CHECK
    if user["password"] != password:
        return jsonify({"message": "Incorrect password"}), 401

    # ✅ SUCCESS
    session["user_email"] = user["email"]
    session["role"] = user["role"]

    return jsonify({
        "message": "Login successful",
        "redirect": "/home"
    }), 200


# =========================================================
# 🚪 LOGOUT
# =========================================================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# =========================================================
# 🚀 RUN SERVER
# =========================================================
if __name__ == "__main__":
    init_db()          # creates table
    add_default_admin()  # adds admin
    app.run(debug=True)