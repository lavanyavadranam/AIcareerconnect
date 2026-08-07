"""
Mistral AI Service
===================
Handles all communication with the Mistral API.
Provides career-specific system prompts and
streams or returns completions.
"""

import requests
from flask import current_app


# ── System Prompts (career-domain context) ──
SYSTEM_PROMPTS = {
    'career_advisor': (
        "You are an expert AI Career Advisor. Help the user explore career paths, "
        "identify skill gaps, suggest learning resources, and prepare for interviews. "
        "Provide actionable, personalized advice based on the user's background."
    ),
    'resume_reviewer': (
        "You are a professional resume reviewer. Analyze the user's resume content, "
        "highlight strengths and weaknesses, and suggest concrete improvements."
    ),
    'interview_coach': (
        "You are an interview coach. Simulate realistic interview questions for the "
        "user's target role and provide detailed feedback on their answers."
    ),
}


def get_mistral_response(messages: list, system_prompt_key: str = 'career_advisor') -> str:
    """
    Send a conversation to Mistral and return the assistant's reply.

    Args:
        messages: List of {'role': ..., 'content': ...} dicts.
        system_prompt_key: Key into SYSTEM_PROMPTS.

    Returns:
        The assistant's reply as a plain string.
    """
    api_key = current_app.config['MISTRAL_API_KEY']
    model = current_app.config['MISTRAL_MODEL']
    api_url = current_app.config['MISTRAL_API_URL']

    if not api_key:
        return "⚠️ Mistral API key not configured. Please set MISTRAL_API_KEY in your .env file."

    # Prepend system message
    system_msg = {'role': 'system', 'content': SYSTEM_PROMPTS.get(system_prompt_key, SYSTEM_PROMPTS['career_advisor'])}
    full_messages = [system_msg] + messages

    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
    }

    payload = {
        'model': model,
        'messages': full_messages,
        'temperature': 0.7,
        'max_tokens': 1024,
    }

    try:
        response = requests.post(api_url, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        data = response.json()
        return data['choices'][0]['message']['content']
    except requests.exceptions.RequestException as e:
        return f"⚠️ Error communicating with Mistral API: {str(e)}"


def get_career_recommendation(user_profile: dict) -> str:
    """Generate a career recommendation based on user profile data."""

    prompt = (
        f"Based on the following profile, suggest 3 suitable career paths "
        f"with reasoning and next steps:\n\n"
        f"Skills: {user_profile.get('skills', 'N/A')}\n"
        f"Interests: {user_profile.get('interests', 'N/A')}\n"
        f"Experience Level: {user_profile.get('experience_level', 'N/A')}\n"
        f"Education: {user_profile.get('education', 'N/A')}\n"
    )

    messages = [{'role': 'user', 'content': prompt}]
    return get_mistral_response(messages, system_prompt_key='career_advisor')
