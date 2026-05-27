from flask import Blueprint, request, jsonify, g
from app.containers import inject
from app.services.auth_service import AuthService
from app.modules.decorators import token_required

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

@auth_bp.route("/register", methods=["POST"])
@inject
def register(auth_service: AuthService):
    """
    User Registration
    ---
    tags:
      - Authentication
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - username
            - password
          properties:
            username:
              type: string
              example: testuser
            password:
              type: string
              example: securepassword123
    responses:
      201:
        description: User registered successfully.
        schema:
          type: object
          properties:
            id:
              type: string
            username:
              type: string
            created_at:
              type: string
      400:
        description: Validation error or username already taken.
    """
    data = request.get_json() or {}
    username = data.get("username")
    password = data.get("password")

    try:
        user = auth_service.register(username, password)
        return jsonify(user), 201
    except ValueError as e:
        return jsonify({"message": str(e)}), 400


@auth_bp.route("/login", methods=["POST"])
@inject
def login(auth_service: AuthService):
    """
    User Login
    ---
    tags:
      - Authentication
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - username
            - password
          properties:
            username:
              type: string
              example: testuser
            password:
              type: string
              example: securepassword123
    responses:
      200:
        description: Authentication successful. Returns JWT.
        schema:
          type: object
          properties:
            token:
              type: string
            user:
              type: object
              properties:
                id:
                  type: string
                username:
                  type: string
      400:
        description: Invalid username or password.
    """
    data = request.get_json() or {}
    username = data.get("username")
    password = data.get("password")

    try:
        result = auth_service.login(username, password)
        return jsonify(result), 200
    except ValueError as e:
        return jsonify({"message": str(e)}), 400


@auth_bp.route("/me", methods=["GET"])
@token_required
@inject
def me(auth_service: AuthService):
    """
    Get Current User Profile
    ---
    tags:
      - Authentication
    security:
      - Bearer: []
    responses:
      200:
        description: Current user profile details.
        schema:
          type: object
          properties:
            id:
              type: string
            username:
              type: string
            created_at:
              type: string
      401:
        description: Unauthorized / invalid token.
    """
    user = auth_service.get_user_by_id(g.user_id)
    if not user:
        return jsonify({"message": "User not found."}), 404
    return jsonify(user), 200
