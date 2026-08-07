"""
Career Routes — Assessments, recommendations, profile management.
"""

from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from app import db
from app.models import UserProfile, CareerAssessment
from app.services.mistral_service import get_career_recommendation

career_bp = Blueprint('career', __name__)


@career_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """View / update user profile (skills, interests, etc.)."""
    user_profile = UserProfile.query.filter_by(user_id=current_user.id).first()

    if request.method == 'POST':
        if not user_profile:
            user_profile = UserProfile(user_id=current_user.id)
            db.session.add(user_profile)

        user_profile.full_name = request.form.get('full_name')
        user_profile.skills = request.form.get('skills')
        user_profile.interests = request.form.get('interests')
        user_profile.experience_level = request.form.get('experience_level')
        user_profile.education = request.form.get('education')
        db.session.commit()
        flash('Profile updated.', 'success')
        return redirect(url_for('career.profile'))

    return render_template('career/profile.html', profile=user_profile)


@career_bp.route('/recommend')
@login_required
def recommend():
    """Ask Mistral for career recommendations based on the user's profile."""
    user_profile = UserProfile.query.filter_by(user_id=current_user.id).first()

    if not user_profile:
        flash('Please complete your profile first.', 'warning')
        return redirect(url_for('career.profile'))

    profile_data = {
        'skills': user_profile.skills,
        'interests': user_profile.interests,
        'experience_level': user_profile.experience_level,
        'education': user_profile.education,
    }

    recommendation = get_career_recommendation(profile_data)

    # Persist the assessment
    assessment = CareerAssessment(
        user_id=current_user.id,
        assessment_type='career_path',
        input_data=str(profile_data),
        ai_response=recommendation,
    )
    db.session.add(assessment)
    db.session.commit()

    return render_template('career/recommendation.html', recommendation=recommendation)
