
from flask import Blueprint, request, jsonify
from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user
)

from src.security.authentication import AuthenticationService


auth_bp = Blueprint("auth", __name__)

auth_service = AuthenticationService()

login_manager = LoginManager()


@login_manager.user_loader
def load_user(user_id):
    return auth_service.get_user_by_id(user_id)


@auth_bp.route("/api/auth/register", methods=["POST"])
def register():

    data = request.get_json(silent=True) or {}

    try:
        user = auth_service.register_user(
            username=data.get("username"),
            email=data.get("email"),
            password=data.get("password")
        )

        return jsonify({
            "message": "Account created successfully.",
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email
            }
        }), 201

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


@auth_bp.route("/api/auth/login", methods=["POST"])
def login():

    if current_user.is_authenticated:
        return jsonify({
            "message": "Already authenticated."
        }), 200

    data = request.get_json(silent=True) or {}

    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({
            "error": "Email and password are required."
        }), 400

    user = auth_service.authenticate_user(
        email=email,
        password=password
    )

    if user is None:
        return jsonify({
            "error": "Invalid email or password."
        }), 401

    # Prevent session fixation.
    from flask import session
    session.clear()

    login_user(user, fresh=True)

    session.permanent = True

    return jsonify({
        "message": "Login successful.",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email
        }
    }), 200


@auth_bp.route("/api/auth/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    from flask import session
    session.clear()

    return jsonify({
        "message": "Logout successful."
    }), 200


@auth_bp.route("/api/auth/me", methods=["GET"])
@login_required
def current_account():

    return jsonify({
        "authenticated": True,
        "user": {
            "id": current_user.id,
            "username": current_user.username,
            "email": current_user.email
        }
    }), 200



