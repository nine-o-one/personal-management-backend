from flask import Blueprint, request, jsonify, g
from datetime import datetime
from app.containers import inject
from app.services.health_service import HealthService
from app.modules.decorators import token_required

health_bp = Blueprint("health", __name__, url_prefix="/api/health")

# Exercises Catalog
@health_bp.route("/exercises", methods=["POST"])
@token_required
@inject
def create_exercise(health_service: HealthService):
    """
    Add a Gym Exercise to Catalog
    ---
    tags:
      - Health Management
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - name
            - category
          properties:
            name:
              type: string
              example: Bench Press
            category:
              type: string
              enum: [chest, back, legs, shoulders, arms, core, cardio]
              example: chest
            machine_name:
              type: string
              example: Flat Bench Press Rack
            notes:
              type: string
              example: Keep feet flat on the floor.
    responses:
      201:
        description: Exercise added to catalog successfully.
      400:
        description: Validation error.
    """
    data = request.get_json() or {}
    name = data.get("name")
    category = data.get("category")
    machine_name = data.get("machine_name")
    notes = data.get("notes")

    if not name or not category:
        return jsonify({"message": "name and category are required."}), 400

    try:
        exercise = health_service.create_exercise(name, category, machine_name, notes)
        return jsonify(exercise), 201
    except ValueError as e:
        return jsonify({"message": str(e)}), 400


@health_bp.route("/exercises", methods=["GET"])
@token_required
@inject
def get_exercises(health_service: HealthService):
    """
    List Exercises Catalog
    ---
    tags:
      - Health Management
    security:
      - Bearer: []
    parameters:
      - name: category
        in: query
        type: string
        enum: [chest, back, legs, shoulders, arms, core, cardio]
        required: false
        description: Filter exercises by muscle group category
    responses:
      200:
        description: List of exercises.
    """
    category = request.args.get("category")
    exercises = health_service.get_exercises(category)
    return jsonify(exercises), 200


# Gym Sessions
@health_bp.route("/gym/sessions", methods=["POST"])
@token_required
@inject
def create_gym_session(health_service: HealthService):
    """
    Log a Gym Training Session
    ---
    tags:
      - Health Management
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - date
            - sets
          properties:
            date:
              type: string
              format: date-time
              example: "2026-05-25T10:00:00"
            duration_minutes:
              type: integer
              example: 60
            notes:
              type: string
              example: Heavy chest day
            sets:
              type: array
              items:
                type: object
                required:
                  - exercise_id
                  - weight
                  - repetitions
                properties:
                  exercise_id:
                    type: string
                    example: "550e8400-e29b-41d4-a716-446655440002"
                  set_number:
                    type: integer
                    example: 1
                  weight:
                    type: number
                    example: 80.0
                  repetitions:
                    type: integer
                    example: 10
                  rpe:
                    type: integer
                    minimum: 1
                    maximum: 10
                    example: 8
                  notes:
                    type: string
                    example: Feeds solid
    responses:
      201:
        description: Session and sets logged successfully.
      400:
        description: Validation error.
    """
    data = request.get_json() or {}
    date_str = data.get("date")
    duration = data.get("duration_minutes")
    notes = data.get("notes")
    sets = data.get("sets")

    if not date_str or not sets:
        return jsonify({"message": "date and sets array are required."}), 400

    try:
        session_date = datetime.fromisoformat(date_str)
    except ValueError:
        return jsonify({"message": "Invalid date format. Use ISO format YYYY-MM-DDTHH:MM:SS."}), 400

    try:
        session = health_service.create_gym_session(
            user_id=g.user_id,
            session_date=session_date,
            duration_minutes=duration,
            notes=notes,
            sets_data=sets
        )
        return jsonify(session), 201
    except ValueError as e:
        return jsonify({"message": str(e)}), 400


@health_bp.route("/gym/sessions", methods=["GET"])
@token_required
@inject
def get_gym_sessions(health_service: HealthService):
    """
    List Logged Gym Sessions
    ---
    tags:
      - Health Management
    security:
      - Bearer: []
    responses:
      200:
        description: List of gym sessions with sets details.
    """
    sessions = health_service.get_gym_sessions(g.user_id)
    return jsonify(sessions), 200


@health_bp.route("/gym/history/<exercise_id>", methods=["GET"])
@token_required
@inject
def get_exercise_history(exercise_id, health_service: HealthService):
    """
    Get Strength Progression (Weight History) per Exercise
    ---
    tags:
      - Health Management
    security:
      - Bearer: []
    parameters:
      - name: exercise_id
        in: path
        type: string
        required: true
        description: UUID of the exercise
    responses:
      200:
        description: Timeseries data representing lifting history for the exercise.
    """
    try:
        history = health_service.get_exercise_history(g.user_id, exercise_id)
        return jsonify(history), 200
    except ValueError as e:
        return jsonify({"message": str(e)}), 400


# Shoes
@health_bp.route("/shoes", methods=["POST"])
@token_required
@inject
def create_shoe(health_service: HealthService):
    """
    Log Running Shoes
    ---
    tags:
      - Health Management
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - name
            - brand
            - purchase_date
          properties:
            name:
              type: string
              example: Speedgoat 5
            brand:
              type: string
              example: Hoka One One
            purchase_date:
              type: string
              format: date
              example: "2026-01-10"
    responses:
      201:
        description: Shoes added successfully.
      400:
        description: Validation error.
    """
    data = request.get_json() or {}
    name = data.get("name")
    brand = data.get("brand")
    date_str = data.get("purchase_date")

    if not name or not brand or not date_str:
        return jsonify({"message": "name, brand, and purchase_date are required."}), 400

    try:
        p_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return jsonify({"message": "Invalid date format. Use YYYY-MM-DD."}), 400

    shoe = health_service.create_shoe(g.user_id, name, brand, p_date)
    return jsonify(shoe), 201


@health_bp.route("/shoes", methods=["GET"])
@token_required
@inject
def get_shoes(health_service: HealthService):
    """
    List Running Shoes
    ---
    tags:
      - Health Management
    security:
      - Bearer: []
    parameters:
      - name: retired
        in: query
        type: boolean
        required: false
        description: Filter by retired status (true/false)
    responses:
      200:
        description: List of shoes.
    """
    retired_param = request.args.get("retired")
    retired = None
    if retired_param is not None:
        retired = retired_param.lower() == "true"

    shoes = health_service.get_shoes(g.user_id, retired)
    return jsonify(shoes), 200


@health_bp.route("/shoes/<shoe_id>/retire", methods=["POST"])
@token_required
@inject
def retire_shoe(shoe_id, health_service: HealthService):
    """
    Retire Running Shoes
    ---
    tags:
      - Health Management
    security:
      - Bearer: []
    parameters:
      - name: shoe_id
        in: path
        type: string
        required: true
        description: UUID of the shoe to retire
    responses:
      200:
        description: Shoe retired successfully.
      404:
        description: Shoe not found or access denied.
    """
    success = health_service.retire_shoe(g.user_id, shoe_id)
    if not success:
        return jsonify({"message": "Shoe not found or access denied."}), 404
    return jsonify({"message": "Shoe retired successfully."}), 200


# Cardio activities
@health_bp.route("/cardio", methods=["POST"])
@token_required
@inject
def create_cardio(health_service: HealthService):
    """
    Log Running / Trail Running Workout
    ---
    tags:
      - Health Management
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - type
            - date
            - distance_km
            - duration_seconds
          properties:
            type:
              type: string
              enum: [running, trail_running, cycling, hiking]
              example: trail_running
            date:
              type: string
              format: date-time
              example: "2026-05-25T08:30:00"
            distance_km:
              type: number
              example: 12.45
            duration_seconds:
              type: integer
              example: 4500
            elevation_gain_m:
              type: number
              example: 450.0
            avg_heart_rate:
              type: integer
              example: 155
            max_heart_rate:
              type: integer
              example: 178
            perceived_effort:
              type: integer
              minimum: 1
              maximum: 10
              example: 7
            shoe_id:
              type: string
              example: "550e8400-e29b-41d4-a716-446655440003"
            gps_route_data:
              type: object
              description: JSON metadata containing GPX stats or summary tracks
              example: {"laps": [1, 2, 3], "points": []}
            notes:
              type: string
              example: Sunny day on the mountains. Felt great.
    responses:
      201:
        description: Workout logged successfully.
      400:
        description: Validation error.
    """
    data = request.get_json() or {}
    activity_type = data.get("type")
    date_str = data.get("date")
    distance_km = data.get("distance_km")
    duration_seconds = data.get("duration_seconds")
    elevation_gain_m = data.get("elevation_gain_m", 0.0)
    avg_hr = data.get("avg_heart_rate")
    max_hr = data.get("max_heart_rate")
    perceived_effort = data.get("perceived_effort")
    shoe_id = data.get("shoe_id")
    gps_route_data = data.get("gps_route_data")
    notes = data.get("notes")

    if not activity_type or not date_str or distance_km is None or duration_seconds is None:
        return jsonify({"message": "type, date, distance_km, and duration_seconds are required."}), 400

    try:
        activity_date = datetime.fromisoformat(date_str)
    except ValueError:
        return jsonify({"message": "Invalid date format. Use ISO format YYYY-MM-DDTHH:MM:SS."}), 400

    try:
        activity = health_service.create_cardio_activity(
            user_id=g.user_id,
            activity_type=activity_type,
            activity_date=activity_date,
            distance_km=float(distance_km),
            duration_seconds=int(duration_seconds),
            elevation_gain_m=float(elevation_gain_m),
            avg_heart_rate=avg_hr,
            max_heart_rate=max_hr,
            perceived_effort=perceived_effort,
            shoe_id=shoe_id,
            gps_route_data=gps_route_data,
            notes=notes
        )
        return jsonify(activity), 201
    except ValueError as e:
        return jsonify({"message": str(e)}), 400


@health_bp.route("/cardio", methods=["GET"])
@token_required
@inject
def get_cardio(health_service: HealthService):
    """
    List Logged Cardio Activities
    ---
    tags:
      - Health Management
    security:
      - Bearer: []
    parameters:
      - name: type
        in: query
        type: string
        enum: [running, trail_running, cycling, hiking]
        required: false
        description: Filter by activity type
    responses:
      200:
        description: List of cardio activities.
    """
    activity_type = request.args.get("type")
    activities = health_service.get_cardio_activities(g.user_id, activity_type)
    return jsonify(activities), 200
