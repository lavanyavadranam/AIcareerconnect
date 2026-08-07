"""
Speech Service
===============
Speech-to-Text (STT) : converts uploaded audio → text using SpeechRecognition.
Text-to-Speech (TTS) : converts text → audio file using gTTS / pyttsx3.
"""

import os
import uuid
import speech_recognition as sr
from gtts import gTTS
from flask import current_app


def speech_to_text(audio_path: str) -> dict:
    """
    Convert an audio file to text.

    Args:
        audio_path: Absolute path to the audio file (WAV preferred).

    Returns:
        dict with 'success' (bool), 'text' (str), and optional 'error'.
    """
    recognizer = sr.Recognizer()

    try:
        with sr.AudioFile(audio_path) as source:
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data)
            return {'success': True, 'text': text}
    except sr.UnknownValueError:
        return {'success': False, 'text': '', 'error': 'Could not understand the audio.'}
    except sr.RequestError as e:
        return {'success': False, 'text': '', 'error': f'Speech recognition service error: {e}'}
    except Exception as e:
        return {'success': False, 'text': '', 'error': str(e)}


def text_to_speech(text: str, lang: str = 'en') -> dict:
    """
    Convert text to an MP3 audio file.

    Args:
        text: The text to synthesize.
        lang: Language code (default 'en').

    Returns:
        dict with 'success' (bool) and 'file_path' (str).
    """
    try:
        upload_folder = current_app.config['UPLOAD_FOLDER']
        os.makedirs(upload_folder, exist_ok=True)

        filename = f"tts_{uuid.uuid4().hex[:8]}.mp3"
        file_path = os.path.join(upload_folder, filename)

        tts = gTTS(text=text, lang=lang)
        tts.save(file_path)

        return {'success': True, 'file_path': file_path, 'filename': filename}
    except Exception as e:
        return {'success': False, 'file_path': '', 'error': str(e)}
