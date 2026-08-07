"""
Database Models
================
SQLAlchemy ORM models mapped to SQLite tables.
Each class = one table. Relationships are defined
via foreign keys and back-references.
"""

from datetime import datetime, timezone
from flask_login import UserMixin
from app import db, login_manager


@login_manager.user_loader
def load_user(user_id):
    """Flask-Login callback to reload a user from the session."""
    return User.query.get(int(user_id))


class User(UserMixin, db.Model):
    """Registered user — stores credentials and profile info."""

    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # ── Relationships ──
    profile = db.relationship('UserProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    chat_sessions = db.relationship('ChatSession', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    career_assessments = db.relationship('CareerAssessment', backref='user', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.username}>'


class UserProfile(db.Model):
    """Extended profile — skills, interests, experience level."""

    __tablename__ = 'user_profiles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    full_name = db.Column(db.String(150))
    skills = db.Column(db.Text)            # comma-separated or JSON
    interests = db.Column(db.Text)
    experience_level = db.Column(db.String(50))  # entry / mid / senior
    education = db.Column(db.String(200))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))


class ChatSession(db.Model):
    """One conversation thread between a user and the Mistral AI."""

    __tablename__ = 'chat_sessions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), default='New Chat')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    messages = db.relationship('ChatMessage', backref='session', lazy='dynamic',
                               cascade='all, delete-orphan', order_by='ChatMessage.timestamp')


class ChatMessage(db.Model):
    """Individual message inside a chat session."""

    __tablename__ = 'chat_messages'

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('chat_sessions.id'), nullable=False)
    role = db.Column(db.String(20), nullable=False)   # 'user' | 'assistant' | 'system'
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class CareerAssessment(db.Model):
    """AI-generated career recommendation snapshot."""

    __tablename__ = 'career_assessments'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assessment_type = db.Column(db.String(50))       # skill_gap | career_path | resume_review
    input_data = db.Column(db.Text)                  # JSON of user inputs
    ai_response = db.Column(db.Text)                 # raw AI output
    score = db.Column(db.Float, nullable=True)       # optional numeric score
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
