"""
Dashboard Service
==================
Builds Plotly chart data consumed by the dynamic dashboard.
Queries the database and returns JSON-serialisable structures
that the frontend renders via Plotly.js.
"""

from app.models import User, CareerAssessment, ChatSession
from app import db
from sqlalchemy import func


def get_user_stats(user_id: int) -> dict:
    """Aggregate statistics for a single user's dashboard."""

    total_chats = ChatSession.query.filter_by(user_id=user_id).count()
    total_assessments = CareerAssessment.query.filter_by(user_id=user_id).count()

    # Average assessment score (if available)
    avg_score = (
        db.session.query(func.avg(CareerAssessment.score))
        .filter(CareerAssessment.user_id == user_id, CareerAssessment.score.isnot(None))
        .scalar()
    ) or 0

    return {
        'total_chats': total_chats,
        'total_assessments': total_assessments,
        'avg_score': round(float(avg_score), 1),
    }


def get_assessment_chart_data(user_id: int) -> dict:
    """
    Returns Plotly-compatible data: assessment scores over time.
    """
    assessments = (
        CareerAssessment.query
        .filter_by(user_id=user_id)
        .order_by(CareerAssessment.created_at)
        .all()
    )

    dates = [a.created_at.strftime('%Y-%m-%d') for a in assessments]
    scores = [a.score or 0 for a in assessments]
    types = [a.assessment_type for a in assessments]

    return {
        'dates': dates,
        'scores': scores,
        'types': types,
    }


def get_skill_distribution(user_id: int) -> dict:
    """
    Parse a user's skills and return label + count for a pie/bar chart.
    """
    from app.models import UserProfile
    profile = UserProfile.query.filter_by(user_id=user_id).first()
    if not profile or not profile.skills:
        return {'labels': [], 'values': []}

    skills = [s.strip() for s in profile.skills.split(',') if s.strip()]
    return {
        'labels': skills,
        'values': [1] * len(skills),  # equal weight; refine later
    }
