"""
Dashboard Routes — Dynamic dashboard with Plotly charts.
"""

from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from app.services.dashboard_service import (
    get_user_stats,
    get_assessment_chart_data,
    get_skill_distribution,
)

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_required
def overview():
    """Render the main dashboard page."""
    stats = get_user_stats(current_user.id)
    return render_template('dashboard/overview.html', stats=stats)


@dashboard_bp.route('/api/chart/assessments')
@login_required
def api_assessments_chart():
    """JSON endpoint consumed by Plotly.js on the frontend."""
    data = get_assessment_chart_data(current_user.id)
    return jsonify(data)


@dashboard_bp.route('/api/chart/skills')
@login_required
def api_skills_chart():
    """JSON endpoint for skill distribution chart."""
    data = get_skill_distribution(current_user.id)
    return jsonify(data)
