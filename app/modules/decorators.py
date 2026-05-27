from functools import wraps
from flask import request, jsonify, g
from app.containers import inject
from app.services.auth_service import AuthService

def token_required(f):
    """
    Decorator to protect routes requiring JWT authentication.
    Injects AuthService from the container and validates the token.
    Saves user_id to flask.g.user_id.
    """
    @wraps(f)
    @inject
    def decorated(*args, auth_service: AuthService, **kwargs):
        token = None

        if "Authorization" in request.headers:
            auth_header = request.headers["Authorization"].split(" ")
            if len(auth_header) == 2 and auth_header[0].lower() == "bearer":
                token = auth_header[1]

        if not token:
            return jsonify({"message": "Authentication token is missing."}), 401

        user_id = auth_service.verify_token(token)
        if not user_id:
            return jsonify({"message": "Token is invalid or expired."}), 401

        # Store user_id in the request global context
        g.user_id = user_id
        return f(*args, **kwargs)

    return decorated
