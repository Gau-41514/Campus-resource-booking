import os
from flask import Flask, request, jsonify, send_from_directory
from database import get_connection

app = Flask(__name__)

# ---------------- PATH SETUP ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "..", "frontend")

# ---------------- FRONTEND ----------------
@app.route("/")
def frontend():
    return send_from_directory(FRONTEND_DIR, "index.html")

@app.route("/<path:path>")
def static_files(path):
    return send_from_directory(FRONTEND_DIR, path)

# ---------------- API HEALTH ----------------
@app.route("/api")
def api_status():
    return jsonify({"message": "Campus Resource Booking API is running"})

# ---------------- RESOURCES ----------------
@app.route("/resources", methods=["GET"])
def get_resources():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, type FROM resources")
    rows = cursor.fetchall()
    conn.close()

    return jsonify([
        {"id": r["id"], "name": r["name"], "type": r["type"]}
        for r in rows
    ]), 200


@app.route("/resources", methods=["POST"])
def create_resource():
    data = request.get_json()
    name = data.get("name")
    resource_type = data.get("type")

    if not name or not resource_type:
        return jsonify({"error": "name and type are required"}), 400

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO resources (name, type) VALUES (?, ?)",
        (name, resource_type)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Resource created successfully"}), 201

# ---------------- BOOKINGS ----------------
@app.route("/bookings", methods=["POST"])
def create_booking():
    data = request.get_json()

    required = ["user_id", "resource_id", "start_time", "end_time"]
    if not all(data.get(k) for k in required):
        return jsonify({"error": "Missing required fields"}), 400

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO bookings (user_id, resource_id, start_time, end_time)
        VALUES (?, ?, ?, ?)
    """, (
        data["user_id"],
        data["resource_id"],
        data["start_time"],
        data["end_time"]
    ))
    conn.commit()
    conn.close()

    return jsonify({"message": "Booking created"}), 201


@app.route("/bookings", methods=["GET"])
def get_bookings():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            bookings.id,
            users.name AS user_name,
            resources.name AS resource_name,
            bookings.start_time,
            bookings.end_time,
            bookings.status
        FROM bookings
        JOIN users ON bookings.user_id = users.id
        JOIN resources ON bookings.resource_id = resources.id
    """)
    rows = cursor.fetchall()
    conn.close()

    return jsonify([
        {
            "id": r["id"],
            "user": r["user_name"],
            "resource": r["resource_name"],
            "start_time": r["start_time"],
            "end_time": r["end_time"],
            "status": r["status"]
        }
        for r in rows
    ]), 200


@app.route("/bookings/<int:booking_id>", methods=["PATCH"])
def update_booking_status(booking_id):
    data = request.get_json()
    status = data.get("status")

    if status not in ["approved", "rejected"]:
        return jsonify({"error": "Invalid status"}), 400

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE bookings SET status = ? WHERE id = ?",
        (status, booking_id)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": f"Booking {status}"}), 200


if __name__ == "__main__":
    app.run(debug=True)
