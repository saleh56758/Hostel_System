
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import sqlite3
import os

app = Flask(__name__)
CORS(app)

DB_NAME = "hostel_mess.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                gpa REAL NOT NULL,
                room_no TEXT,
                mess_fee INTEGER DEFAULT 3000,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        cursor.close()
        conn.close()
        print("Success: SQLite database initialized.")
    except Exception as e:
        print(f"Database Error: {e}")

# Routes
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/facilities")
def facilities():
    return render_template("facilities.html")

@app.route("/analytics")
def analytics():
    return render_template("analytics.html")

# Get all students
@app.route("/students", methods=["GET"])
def get_students():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students ORDER BY created_at DESC")
    data = [dict(row) for row in cursor.fetchall()]
    cursor.close()
    conn.close()
    return jsonify(data)

# Add student
@app.route("/students", methods=["POST"])
def add_student():
    data = request.json
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO students (name, department, gpa, room_no, mess_fee)
            VALUES (?, ?, ?, ?, ?)
        """, (data["name"], data["department"], data["gpa"], data["room_no"], 3000))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Student Recorded"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Stats
@app.route("/stats", methods=["GET"])
def get_stats():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(gpa) FROM students")
    avg_gpa = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT room_no) FROM students")
    rooms = cursor.fetchone()[0]

    cursor.execute("""
        SELECT department, COUNT(*) as count
        FROM students
        GROUP BY department
        ORDER BY count DESC
    """)
    departments = [dict(row) for row in cursor.fetchall()]

    cursor.close()
    conn.close()

    return jsonify({
        "total_students": total,
        "avg_gpa": round(avg_gpa, 2) if avg_gpa else 0,
        "rooms_occupied": rooms,
        "departments": departments
    })

@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

def create_directories():
    directories = ['templates', 'static/css', 'static/js', 'static/images']
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)

if __name__ == "__main__":
    create_directories()
    init_db()
    app.run(debug=True, port=5000)
