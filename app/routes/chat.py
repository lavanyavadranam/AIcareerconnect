"""
Chat Routes — Real-time AI chat interface powered by Mistral.
"""

from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import ChatSession, ChatMessage
from app.services.mistral_service import get_mistral_response

chat_bp = Blueprint('chat', __name__)


@chat_bp.route('/')
@login_required
def chat_page():
    """Render the chat UI."""
    sessions = ChatSession.query.filter_by(user_id=current_user.id).order_by(
        ChatSession.created_at.desc()
    ).all()
    return render_template('chat/chat.html', sessions=sessions)


@chat_bp.route('/api/send', methods=['POST'])
@login_required
def send_message():
    """Receive user message, call Mistral, persist both, return reply."""
    data = request.get_json()
    user_text = data.get('message', '').strip()
    session_id = data.get('session_id')

    if not user_text:
        return jsonify({'error': 'Empty message'}), 400

    # Get or create session
    if session_id:
        session = ChatSession.query.get(session_id)
    else:
        session = ChatSession(user_id=current_user.id, title=user_text[:50])
        db.session.add(session)
        db.session.commit()

    # Save user message
    user_msg = ChatMessage(session_id=session.id, role='user', content=user_text)
    db.session.add(user_msg)
    db.session.commit()

    # Build message history for context
    history = [
        {'role': m.role, 'content': m.content}
        for m in session.messages.order_by(ChatMessage.timestamp).all()
    ]

    # Call Mistral
    ai_reply = get_mistral_response(history)

    # Save assistant message
    ai_msg = ChatMessage(session_id=session.id, role='assistant', content=ai_reply)
    db.session.add(ai_msg)
    db.session.commit()

    return jsonify({
        'reply': ai_reply,
        'session_id': session.id,
    })
