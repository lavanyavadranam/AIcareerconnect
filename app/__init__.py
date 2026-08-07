"""
AI Career Connect - Flask Application Factory
===============================================
This module initializes the Flask application using the Factory Pattern.
It registers blueprints, configures extensions, and sets up the database.
"""


from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_cors import CORS
from config import Config
import os

# ── Extension Instances (created here, initialized in create_app) ──
db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'


def create_app(config_class=Config):
    """Application Factory Pattern - creates and configures the Flask app."""

    app = Flask(
        __name__,
        template_folder='../templates',
        static_folder='../static'
    )
    app.config.from_object(config_class)

    # ── Initialize Extensions ──
    db.init_app(app)
    login_manager.init_app(app)
    CORS(app)

    # ── Register Blueprints ──
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.career import career_bp
    from app.routes.chat import chat_bp
    from app.routes.speech import speech_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    app.register_blueprint(career_bp, url_prefix='/career')
    app.register_blueprint(chat_bp, url_prefix='/chat')
    app.register_blueprint(speech_bp, url_prefix='/speech')

    # ── Create Database Tables ──
    with app.app_context():
        # Ensure the instance directory exists for SQLite
        instance_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'instance')
        os.makedirs(instance_path, exist_ok=True)

        from app import models  # noqa: F401
        db.create_all()

    return app

