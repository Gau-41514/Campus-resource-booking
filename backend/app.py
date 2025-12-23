from flask import Flask, request, jsonify, send_from_directory

from database import get_connection

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({"message": "Campus Resource Booking API is running"})


@app.route("/resources", methods=["GET"])
def get_resources():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, type FROM resources")
    rows = cursor.fetchall()
    conn.close()

    resources = []
    for row in rows:
        resources.append({
            "id": row["id"],
            "name": row["name"],
            "type": row["type"]
        })

    return jsonify(resources), 200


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


@app.route("/bookings", methods=["POST"])
def create_booking():
    data = request.get_json()

    user_id = data.get("user_id")
    resource_id = data.get("resource_id")
    start_time = data.get("start_time")
    end_time = data.get("end_time")

    if not all([user_id, resource_id, start_time, end_time]):
        return jsonify({"error": "Missing required fields"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO bookings (user_id, resource_id, start_time, end_time)
        VALUES (?, ?, ?, ?)
    """, (user_id, resource_id, start_time, end_time))

    conn.commit()
    conn.close()

    return jsonify({"message": "Booking request created"}), 201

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

    bookings = []
    for row in rows:
        bookings.append({
            "id": row["id"],
            "user": row["user_name"],
            "resource": row["resource_name"],
            "start_time": row["start_time"],
            "end_time": row["end_time"],
            "status": row["status"]
        })

    return jsonify(bookings), 200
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
@app.route("/")
def frontend():
    return send_from_directory("../frontend", "index.html")
@app.route("/<path:path>")
def static_files(path):
    return send_from_directory("../frontend", path)

if __name__ == "__main__":
    app.run(debug=True)
