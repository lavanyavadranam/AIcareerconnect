"""
Configuration Module
====================
Centralizes ALL application settings — database URI, API keys,
secret keys, and feature flags. Uses environment variables for
sensitive values so nothing is hard-coded.
"""

import os
from dotenv import load_dotenv

# Load .env file from project root
load_dotenv()


class Config:
    """Base configuration class."""

    # ── Flask Core ──
    SECRET_KEY = os.getenv('SECRET_KEY', 'change-me-in-production')
    DEBUG = False
    TESTING = False

    # ── Database Configuration ──
    BASEDIR = os.path.abspath(os.path.dirname(__file__))
    _db_url = os.getenv('DATABASE_URL')
    if _db_url and _db_url.startswith('postgres://'):
        _db_url = _db_url.replace('postgres://', 'postgresql://', 1)
    SQLALCHEMY_DATABASE_URI = _db_url or f"sqlite:///{os.path.join(BASEDIR, 'instance', 'career_connect.db')}"

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ── Mistral AI API ──
    MISTRAL_API_KEY = os.getenv('MISTRAL_API_KEY', '')
    MISTRAL_MODEL = os.getenv('MISTRAL_MODEL', 'mistral-large-latest')
    MISTRAL_API_URL = 'https://api.mistral.ai/v1/chat/completions'

    # ── Speech Services ──
    UPLOAD_FOLDER = os.path.join(BASEDIR, 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload
    ALLOWED_AUDIO_EXTENSIONS = {'wav', 'mp3', 'ogg', 'webm', 'flac'}

    # ── Session ──
    SESSION_TYPE = 'filesystem'


class DevelopmentConfig(Config):
    """Development-specific settings."""
    DEBUG = True


class ProductionConfig(Config):
    """Production-specific settings."""
    DEBUG = False


class TestingConfig(Config):
    """Testing-specific settings."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'


# Quick lookup dict
config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
}
