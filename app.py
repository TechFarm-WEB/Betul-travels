# *&---------------------------------------------------------------------*
# *& BACKEND         : APP.PY - BETUL TRAVELS WEBSITE
# *&---------------------------------------------------------------------*
# * Author           : Gaurav Choudhary / TF-001
# * Creation Date    : 21-12-2026
# * Technical Design : Gaurav Choudhary
# * Application Area : Backend
# * Object ID        : 001
# * Transport Number : 000
# * Description      : Betul Travels Flask Backend and Vehicle Management
# *&---------------------------------------------------------------------*

import os
import logging
import hmac
from datetime import date

import psycopg2
from psycopg2.extras import RealDictCursor

from flask import (
    Flask,
    request,
    jsonify,
    send_from_directory,
    session,
    redirect,
    url_for
)


# ----------------------------------------------------------------------
# 1. APPLICATION CONFIGURATION
# ----------------------------------------------------------------------

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app.config["JSON_SORT_KEYS"] = False

app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY")

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

app.config["SESSION_COOKIE_SECURE"] = (
    os.environ.get("COOKIE_SECURE", "true").lower() == "true"
)

logging.basicConfig(level=logging.INFO)


# ----------------------------------------------------------------------
# 2. DATABASE CONNECTION
# ----------------------------------------------------------------------

def get_db_connection():

    database_url = os.environ.get("DATABASE_URL")

    if not database_url:
        raise RuntimeError(
            "DATABASE_URL environment variable is missing"
        )

    return psycopg2.connect(
        database_url,
        sslmode=os.environ.get("DB_SSLMODE", "require"),
        connect_timeout=10
    )


# ----------------------------------------------------------------------
# 3. DATABASE TABLE INITIALIZATION
# ----------------------------------------------------------------------

def init_db():

    try:

        with get_db_connection() as conn:

            with conn.cursor() as cursor:

                # Existing customer enquiry table

                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS betul_travels_enquiries (

                        id BIGSERIAL PRIMARY KEY,

                        service VARCHAR(100) NOT NULL,

                        vehicle VARCHAR(100) NOT NULL,

                        pickup VARCHAR(200) NOT NULL,

                        destination VARCHAR(200) NOT NULL,

                        travel_date DATE NOT NULL,

                        travel_time VARCHAR(20),

                        customer_name VARCHAR(120) NOT NULL,

                        phone VARCHAR(20) NOT NULL,

                        created_at TIMESTAMPTZ
                        DEFAULT CURRENT_TIMESTAMP

                    );
                """)

                # Vehicle management table

                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS betul_travels_vehicles (

                        id BIGSERIAL PRIMARY KEY,

                        name VARCHAR(120) NOT NULL,

                        category VARCHAR(100) NOT NULL,

                        seating_capacity INTEGER NOT NULL
                        CHECK (seating_capacity > 0),

                        description TEXT NOT NULL,

                        image_url TEXT NOT NULL,

                        is_active BOOLEAN NOT NULL DEFAULT TRUE,

                        created_at TIMESTAMPTZ
                        NOT NULL DEFAULT CURRENT_TIMESTAMP

                    );
                """)

        app.logger.info(
            "Betul Travels database tables initialized successfully."
        )

    except Exception:

        app.logger.exception(
            "Database initialization failed."
        )

        raise


# ----------------------------------------------------------------------
# 4. ADMIN AUTHENTICATION
# ----------------------------------------------------------------------

def is_admin_logged_in():

    return session.get("is_admin") is True


def admin_required():

    if not is_admin_logged_in():

        return jsonify({

            "success": False,

            "message": "Admin authentication required"

        }), 401

    return None


# ----------------------------------------------------------------------
# 5. ADMIN LOGIN PAGE
# ----------------------------------------------------------------------

@app.route("/admin/login", methods=["GET"])
def admin_login_page():

    if is_admin_logged_in():
        return redirect(url_for("admin_page"))

    return send_from_directory(
        BASE_DIR,
        "admin-login.html"
    )


# ----------------------------------------------------------------------
# 6. ADMIN DASHBOARD PAGE
# ----------------------------------------------------------------------

@app.route("/admin", methods=["GET"])
def admin_page():

    if not is_admin_logged_in():

        return redirect(url_for("admin_login_page"))

    return send_from_directory(
        BASE_DIR,
        "admin.html"
    )


# ----------------------------------------------------------------------
# 7. ADMIN LOGIN API
# ----------------------------------------------------------------------

@app.route("/api/admin/login", methods=["POST"])
def admin_login():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({

            "success": False,

            "message": "Invalid login data"

        }), 400

    username = data.get("username")

    password = data.get("password")

    admin_username = os.environ.get("ADMIN_USERNAME")

    admin_password = os.environ.get("ADMIN_PASSWORD")

    if not admin_username or not admin_password:

        app.logger.error(
            "Admin credentials are not configured."
        )

        return jsonify({

            "success": False,

            "message": "Admin credentials not configured"

        }), 503

    if not isinstance(username, str) or not isinstance(password, str):

        return jsonify({

            "success": False,

            "message": "Username and password are required"

        }), 400

    valid_username = hmac.compare_digest(
        username,
        admin_username
    )

    valid_password = hmac.compare_digest(
        password,
        admin_password
    )

    if not (valid_username and valid_password):

        return jsonify({

            "success": False,

            "message": "Invalid username or password"

        }), 401

    session.clear()

    session["is_admin"] = True

    return jsonify({

        "success": True,

        "message": "Admin login successful"

    }), 200


# ----------------------------------------------------------------------
# 8. ADMIN LOGOUT API
# ----------------------------------------------------------------------

@app.route("/api/admin/logout", methods=["POST"])
def admin_logout():

    session.clear()

    return jsonify({

        "success": True,

        "message": "Logout successful"

    }), 200


# ----------------------------------------------------------------------
# 9. ADMIN SESSION CHECK API
# ----------------------------------------------------------------------

@app.route("/api/admin/session", methods=["GET"])
def admin_session():

    if not is_admin_logged_in():

        return jsonify({

            "authenticated": False

        }), 401

    return jsonify({

        "authenticated": True

    }), 200


# ----------------------------------------------------------------------
# 10. WEBSITE ROUTES
# ----------------------------------------------------------------------

@app.route("/", methods=["GET"])
def home():

    return send_from_directory(
        BASE_DIR,
        "index.html"
    )


@app.route("/style.css", methods=["GET"])
def stylesheet():

    return send_from_directory(
        BASE_DIR,
        "style.css"
    )


@app.route("/script.js", methods=["GET"])
def javascript():

    return send_from_directory(
        BASE_DIR,
        "script.js"
    )


@app.route("/images/<path:filename>", methods=["GET"])
def images(filename):

    return send_from_directory(
        os.path.join(BASE_DIR, "images"),
        filename
    )


# ----------------------------------------------------------------------
# 11. HEALTH CHECK API
# ----------------------------------------------------------------------

@app.route("/api/health", methods=["GET"])
def health():

    try:

        with get_db_connection() as conn:

            with conn.cursor() as cursor:

                cursor.execute("SELECT 1")

        return jsonify({

            "status": "ok",

            "application": "Betul Travels",

            "database": "connected"

        }), 200

    except Exception:

        app.logger.exception(
            "Database health check failed."
        )

        return jsonify({

            "status": "error",

            "database": "unavailable"

        }), 503


# ----------------------------------------------------------------------
# 12. CREATE CUSTOMER BOOKING ENQUIRY API
# ----------------------------------------------------------------------

@app.route("/api/enquiries", methods=["POST"])
def create_enquiry():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({

            "success": False,

            "message": "Invalid request data"

        }), 400

    # Required fields

    required_fields = [
        "service",
        "vehicle",
        "pickup",
        "drop",
        "date",
        "name",
        "phone"
    ]

    # Validate mandatory fields

    if any(

        not isinstance(data.get(field), str)

        or not data[field].strip()

        for field in required_fields

    ):

        return jsonify({

            "success": False,

            "message": "Please fill all required fields"

        }), 400

    # Validate mobile number

    phone = (

        data["phone"]

        .strip()

        .replace(" ", "")

        .replace("-", "")

    )

    if not phone.isdigit() or len(phone) != 10:

        return jsonify({

            "success": False,

            "message": "Invalid mobile number"

        }), 400

    # Validate travel date

    try:

        travel_date = date.fromisoformat(

            data["date"].strip()

        )

    except ValueError:

        return jsonify({

            "success": False,

            "message": "Invalid travel date"

        }), 400

    if travel_date < date.today():

        return jsonify({

            "success": False,

            "message": "Travel date cannot be in the past"

        }), 400

    # Prepare booking information

    service = data["service"].strip()

    vehicle = data["vehicle"].strip()

    pickup = data["pickup"].strip()

    destination = data["drop"].strip()

    customer_name = data["name"].strip()

    travel_time = str(

        data.get("time") or ""

    ).strip() or None

    # Save enquiry in PostgreSQL

    try:

        with get_db_connection() as conn:

            with conn.cursor(

                cursor_factory=RealDictCursor

            ) as cursor:

                cursor.execute("""

                    INSERT INTO betul_travels_enquiries (

                        service,

                        vehicle,

                        pickup,

                        destination,

                        travel_date,

                        travel_time,

                        customer_name,

                        phone

                    )

                    VALUES (

                        %s, %s, %s, %s,

                        %s, %s, %s, %s

                    )

                    RETURNING id, created_at;

                """, (

                    service,

                    vehicle,

                    pickup,

                    destination,

                    travel_date,

                    travel_time,

                    customer_name,

                    phone

                ))

                saved = cursor.fetchone()

        return jsonify({

            "success": True,

            "message": "Enquiry saved successfully",

            "reference": saved["id"],

            "customer": customer_name

        }), 201

    except Exception:

        app.logger.exception(
            "Could not save booking enquiry."
        )

        return jsonify({

            "success": False,

            "message": "Unable to save enquiry right now"

        }), 500


# ----------------------------------------------------------------------
# 13. ADD NEW VEHICLE API
# ----------------------------------------------------------------------

@app.route("/api/vehicles", methods=["POST"])
def add_vehicle():

    auth_error = admin_required()

    if auth_error:
        return auth_error

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({

            "success": False,

            "message": "Invalid vehicle data"

        }), 400

    required_fields = [

        "name",

        "category",

        "description",

        "image_url"

    ]

    for field in required_fields:

        value = data.get(field)

        if not isinstance(value, str) or not value.strip():

            return jsonify({

                "success": False,

                "message": f"{field} is required"

            }), 400

    seats = data.get("seating_capacity")

    if isinstance(seats, bool) or not isinstance(seats, int) or seats <= 0:

        return jsonify({

            "success": False,

            "message": "Seating capacity must be a positive integer"

        }), 400

    name = data["name"].strip()

    category = data["category"].strip()

    description = data["description"].strip()

    image_url = data["image_url"].strip()

    if len(name) > 120 or len(category) > 100:

        return jsonify({

            "success": False,

            "message": "Vehicle name or category is too long"

        }), 400

    try:

        with get_db_connection() as conn:

            with conn.cursor(

                cursor_factory=RealDictCursor

            ) as cursor:

                cursor.execute("""

                    INSERT INTO betul_travels_vehicles (

                        name,

                        category,

                        seating_capacity,

                        description,

                        image_url,

                        is_active

                    )

                    VALUES (%s, %s, %s, %s, %s, TRUE)

                    RETURNING *;

                """, (

                    name,

                    category,

                    seats,

                    description,

                    image_url

                ))

                vehicle = cursor.fetchone()

        return jsonify({

            "success": True,

            "message": "Vehicle added successfully",

            "vehicle": vehicle

        }), 201

    except Exception:

        app.logger.exception(
            "Vehicle insertion failed."
        )

        return jsonify({

            "success": False,

            "message": "Unable to add vehicle"

        }), 500


# ----------------------------------------------------------------------
# 14. VIEW ALL VEHICLES API - ADMIN
# ----------------------------------------------------------------------

@app.route("/api/vehicles", methods=["GET"])
def get_all_vehicles():

    auth_error = admin_required()

    if auth_error:
        return auth_error

    try:

        with get_db_connection() as conn:

            with conn.cursor(

                cursor_factory=RealDictCursor

            ) as cursor:

                cursor.execute("""

                    SELECT *

                    FROM betul_travels_vehicles

                    ORDER BY id DESC;

                """)

                vehicles = cursor.fetchall()

        return jsonify({

            "success": True,

            "vehicles": vehicles,

            "total": len(vehicles),

            "active": sum(
                1 for vehicle in vehicles
                if vehicle["is_active"]
            ),

            "inactive": sum(
                1 for vehicle in vehicles
                if not vehicle["is_active"]
            )

        }), 200

    except Exception:

        app.logger.exception(
            "Vehicle listing failed."
        )

        return jsonify({

            "success": False,

            "message": "Unable to fetch vehicles"

        }), 500


# ----------------------------------------------------------------------
# 15. SOFT DELETE VEHICLE API
# ----------------------------------------------------------------------

@app.route("/api/vehicles/<int:vehicle_id>", methods=["DELETE"])
def delete_vehicle(vehicle_id):

    auth_error = admin_required()

    if auth_error:
        return auth_error

    try:

        with get_db_connection() as conn:

            with conn.cursor(

                cursor_factory=RealDictCursor

            ) as cursor:

                cursor.execute("""

                    UPDATE betul_travels_vehicles

                    SET is_active = FALSE

                    WHERE id = %s

                    RETURNING id, name, is_active;

                """, (vehicle_id,))

                vehicle = cursor.fetchone()

        if not vehicle:

            return jsonify({

                "success": False,

                "message": "Vehicle not found"

            }), 404

        return jsonify({

            "success": True,

            "message": "Vehicle deleted successfully",

            "vehicle": vehicle

        }), 200

    except Exception:

        app.logger.exception(
            "Vehicle soft delete failed."
        )

        return jsonify({

            "success": False,

            "message": "Unable to delete vehicle"

        }), 500


# ----------------------------------------------------------------------
# 16. UPDATE VEHICLE STATUS API
# ----------------------------------------------------------------------

@app.route(
    "/api/vehicles/<int:vehicle_id>/status",
    methods=["PATCH"]
)
def update_vehicle_status(vehicle_id):

    auth_error = admin_required()

    if auth_error:
        return auth_error

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({

            "success": False,

            "message": "Invalid status data"

        }), 400

    status = data.get("is_active")

    if not isinstance(status, bool):

        return jsonify({

            "success": False,

            "message": "is_active must be true or false"

        }), 400

    try:

        with get_db_connection() as conn:

            with conn.cursor(

                cursor_factory=RealDictCursor

            ) as cursor:

                cursor.execute("""

                    UPDATE betul_travels_vehicles

                    SET is_active = %s

                    WHERE id = %s

                    RETURNING id, name, is_active;

                """, (status, vehicle_id))

                vehicle = cursor.fetchone()

        if not vehicle:

            return jsonify({

                "success": False,

                "message": "Vehicle not found"

            }), 404

        return jsonify({

            "success": True,

            "message": "Vehicle status updated successfully",

            "vehicle": vehicle

        }), 200

    except Exception:

        app.logger.exception(
            "Vehicle status update failed."
        )

        return jsonify({

            "success": False,

            "message": "Unable to update vehicle status"

        }), 500


# ----------------------------------------------------------------------
# 17. PUBLIC VEHICLE LISTING API
# ----------------------------------------------------------------------

@app.route("/api/public/vehicles", methods=["GET"])
def get_public_vehicles():

    try:

        with get_db_connection() as conn:

            with conn.cursor(

                cursor_factory=RealDictCursor

            ) as cursor:

                cursor.execute("""

                    SELECT

                        id,

                        name,

                        category,

                        seating_capacity,

                        description,

                        image_url

                    FROM betul_travels_vehicles

                    WHERE is_active = TRUE

                    ORDER BY id DESC;

                """)

                vehicles = cursor.fetchall()

        return jsonify({

            "success": True,

            "vehicles": vehicles

        }), 200

    except Exception:

        app.logger.exception(
            "Public vehicle listing failed."
        )

        return jsonify({

            "success": False,

            "message": "Unable to fetch public vehicles"

        }), 500


# ----------------------------------------------------------------------
# 18. APPLICATION STARTUP
# ----------------------------------------------------------------------

if __name__ == "__main__":

    if not app.config["SECRET_KEY"]:

        raise RuntimeError(
            "FLASK_SECRET_KEY is missing"
        )

    init_db()

    app.run(

        host="0.0.0.0",

        port=int(os.environ.get("PORT", 10000))

    )