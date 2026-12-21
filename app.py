
# *&---------------------------------------------------------------------*
# *& BACKEND         : APP.PY - BETUL TRAVELS WEBSITE
# *&---------------------------------------------------------------------*
# * Author           : Gaurav Choudhary / TF-001
# * Creation Date    : 21-12-2026
# * Technical Design  : Gaurav Choudhary
# * Application Area  : Backend
# * Object ID         : 001
# * Transport Number  : 000
# * Description       : Betul Travels Flask Backend and Booking API
# *&---------------------------------------------------------------------*

import os
import logging
from datetime import date

import psycopg2
from psycopg2.extras import RealDictCursor

from flask import Flask, request, jsonify, send_from_directory


# ----------------------------------------------------------------------
# 1. APPLICATION CONFIGURATION
# ----------------------------------------------------------------------

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app.config["JSON_SORT_KEYS"] = False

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
        sslmode="require",
        connect_timeout=10
    )


# ----------------------------------------------------------------------
# 3. DATABASE TABLE INITIALIZATION
# ----------------------------------------------------------------------

def init_db():

    try:

        with get_db_connection() as conn:

            with conn.cursor() as cursor:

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

        app.logger.info(
            "Betul Travels database table initialized successfully."
        )

    except Exception:

        app.logger.exception(
            "Database initialization failed."
        )

        raise


# ----------------------------------------------------------------------
# 4. WEBSITE ROUTES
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
# 5. HEALTH CHECK API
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
# 6. CREATE CUSTOMER BOOKING ENQUIRY API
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
# 7. APPLICATION STARTUP
# ----------------------------------------------------------------------

if __name__ == "__main__":

    init_db()

    app.run(

        host="0.0.0.0",

        port=int(os.environ.get("PORT", 10000))

    )
