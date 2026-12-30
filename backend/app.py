import os
import mysql.connector
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Allows frontend (port 8080) to call backend (port 5000)

DB_HOST = os.getenv("DB_HOST", "lms_db")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "lms_db")
APP_PORT = int(os.getenv("APP_PORT", "5000"))

def get_db_connection():
    return mysql.connector.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
    )

@app.route("/")
def index():
    return jsonify({"service": "LMS Backend", "endpoints": ["/api/health", "/api/courses", "/api/enroll"]}), 200

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "Backend is running"}), 200

@app.route("/api/courses", methods=["GET"])
def get_courses():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT c.*, COUNT(e.id) AS student_count
        FROM courses c
        LEFT JOIN enrollments e ON c.id = e.course_id
        GROUP BY c.id
        ORDER BY c.id DESC
    """)
    courses = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(courses), 200

@app.route("/api/courses", methods=["POST"])
def add_course():
    data = request.get_json()
    title = data.get("title")
    instructor = data.get("instructor")
    description = data.get("description", "")

    if not title or not instructor:
        return jsonify({"error": "Title and instructor are required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO courses (title, instructor, description) VALUES (%s, %s, %s)",
        (title, instructor, description)
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return jsonify({"message": "Course created", "id": new_id}), 201

@app.route("/api/courses/<int:course_id>", methods=["DELETE"])
def delete_course(course_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM courses WHERE id = %s", (course_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Course deleted"}), 200

@app.route("/api/enroll", methods=["POST"])
def enroll_student():
    data = request.get_json()
    student_name = data.get("student_name")
    course_id = data.get("course_id")

    if not student_name or not course_id:
        return jsonify({"error": "Student name and course ID are required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO enrollments (student_name, course_id) VALUES (%s, %s)",
        (student_name, course_id)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": f"{student_name} enrolled successfully!"}), 201

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=APP_PORT, debug=False)