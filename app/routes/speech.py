"""
Speech Routes — STT upload & TTS download endpoints.
"""

import os
from flask import Blueprint, request, jsonify, send_file
from flask_login import login_required
from werkzeug.utils import secure_filename
from flask import current_app
from app.services.speech_service import speech_to_text, text_to_speech

speech_bp = Blueprint('speech', __name__)


def _allowed_file(filename: str) -> bool:
    ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
    return ext in current_app.config['ALLOWED_AUDIO_EXTENSIONS']


@speech_bp.route('/stt', methods=['POST'])
@login_required
def stt():
    """Speech-to-Text: accept audio upload, return transcribed text."""
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400

    audio_file = request.files['audio']
    if not _allowed_file(audio_file.filename):
        return jsonify({'error': 'Unsupported audio format'}), 400

    upload_folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)

    filename = secure_filename(audio_file.filename)
    filepath = os.path.join(upload_folder, filename)
    audio_file.save(filepath)

    result = speech_to_text(filepath)

    # Clean up temp file
    if os.path.exists(filepath):
        os.remove(filepath)

    return jsonify(result)


@speech_bp.route('/tts', methods=['POST'])
@login_required
def tts():
    """Text-to-Speech: accept text, return an MP3 audio file."""
    data = request.get_json()
    text = data.get('text', '').strip()

    if not text:
        return jsonify({'error': 'No text provided'}), 400

    result = text_to_speech(text)

    if result['success']:
        return send_file(result['file_path'], mimetype='audio/mpeg', as_attachment=True,
                         download_name=result['filename'])
    else:
        return jsonify({'error': result.get('error', 'TTS failed')}), 500
