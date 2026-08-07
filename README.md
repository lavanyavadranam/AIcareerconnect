# AI Career Connect 🚀

AI Career Connect is a modern, Flask-powered web application that leverages the power of **Mistral AI** to provide users with personalized career guidance. The platform features intelligent career recommendations, an interactive AI chat coach with built-in voice support (Speech-to-Text and Text-to-Speech), user profile management, and a dynamic dashboard displaying visualized analytics using Plotly.

---

## 🌟 Key Features

*   **🔒 Secure Authentication:** Complete user registration, login, and session management system powered by Flask-Login.
*   **📋 AI Career Profiles:** User profiles tracking experience level, education, technical skills, non-technical skills, and industry interests.
*   **🤖 AI Career Advice & Recommendations:** Generates customized career paths, skill gap analysis, and tailored recommendations via **Mistral AI (Large Model)**.
*   **💬 Interactive Chat Interface:** A real-time chat window allowing users to ask career questions and receive contextual answers.
*   **🎤 Voice Integration:**
    *   **Speech-to-Text (STT):** Integrates standard Web Speech API for in-browser recording/speech recognition, alongside a backup speech processing service using Python's `SpeechRecognition` library.
    *   **Text-to-Speech (TTS):** Generates and streams spoken audio responses using the Google Text-to-Speech (`gTTS`) engine.
*   **📊 Dynamic Analytical Dashboard:** Visualizes assessment counts, career recommendation patterns, and user metrics using interactive charts generated via **Plotly.js** and backed by SQLite aggregate queries.

---

## 🏗️ System Architecture & Data Flow

The project is structured according to clean MVC/layered patterns, isolating concerns between the UI, controllers (Flask Blueprints), services (business logic/external APIs), and data persistence:

```
  ┌──────────────────────────────────────────────────────────┐
  │                   User's Browser (UI)                    │
  └────────────────────────────┬─────────────────────────────┘
                               │ HTTP / JSON API
                               ▼
  ┌──────────────────────────────────────────────────────────┐
  │               Flask Routes (Blueprints)                  │
  └────────────────────────────┬─────────────────────────────┘
                               │ calls
                               ▼
  ┌──────────────────────────────────────────────────────────┐
  │                 Business Logic Services                  │
  │   (Mistral AI API, TTS/STT Engine, Dashboard Analysis)    │
  └──────────────────────────┬───────────┬───────────────────┘
                             │           │
                    queries  │           │ calls
                             ▼           ▼
             ┌─────────────────┐       ┌─────────────────┐
             │   SQLAlchemy    │       │   Mistral AI    │
             │   (SQLite DB)   │       │   (Remote API)  │
             └─────────────────┘       └─────────────────┘
```

---

## 📂 Project Structure

Here is a breakdown of the repository layout and the purpose of each directory/file:

```
ai careerconnect/
│
├── run.py                        # Application entry point (starts the Flask app)
├── config.py                     # Central configuration class for dev, test, & prod settings
├── requirements.txt              # Pinned Python package dependencies
├── .env.example                  # Template showing required environment variables
├── .gitignore                    # Specifies untracked files that Git should ignore
│
├── app/                          # Core Python application package
│   ├── __init__.py               # Application factory (Flask app setup & DB init)
│   ├── models.py                 # SQLAlchemy ORM schemas (User, Profile, Chat, etc.)
│   │
│   ├── routes/                   # Flask Blueprints (controllers handling URLs)
│   │   ├── __init__.py
│   │   ├── main.py               # Landing and static description pages
│   │   ├── auth.py               # Register, login, and logout endpoints
│   │   ├── dashboard.py          # Dashboard routes and charts data API
│   │   ├── career.py             # Career profiles and AI recommendations controller
│   │   ├── chat.py               # Conversational AI interface endpoints
│   │   └── speech.py             # Speech processing (STT / TTS) endpoints
│   │
│   ├── services/                 # Business logic modules (isolated from routing)
│   │   ├── __init__.py
│   │   ├── mistral_service.py    # Wrapper classes for Mistral AI prompts & completion APIs
│   │   ├── speech_service.py     # Local speech recognition and text-to-speech generators
│   │   └── dashboard_service.py  # Data formatting and aggregation for Plotly graphs
│   │
│   └── utils/                    # Common utility helpers
│       ├── __init__.py
│       └── helpers.py            # Upload verification, directory checks, and formats
│
├── templates/                    # Server-rendered Jinja2 HTML templates
│   ├── base.html                 # Main layout base (navbar, footer, global assets)
│   ├── index.html                # Hero page layout
│   ├── about.html                # App explanation / documentation page
│   ├── auth/                     # Authentication views (login, register)
│   ├── dashboard/                # Analytical charts overview page
│   ├── career/                   # Forms for editing profile & displaying recommendations
│   └── chat/                     # Dynamic voice-enabled chat template
│
├── static/                       # Static frontend assets
│   ├── css/
│   │   └── style.css             # Main styling sheet for the application
│   └── js/
│       ├── main.js               # Common script (handles alerts auto-dismiss)
│       └── chat.js               # Frontend chat state and speech recognition bindings
│
├── instance/                     # Directory for the SQLite database file (ignored in git)
├── uploads/                      # Temporary storage for processing speech audio files
└── tests/                        # Automated smoke/unit tests folder
    ├── __init__.py
    └── test_app.py               # Flask application factory and basic integration tests
```

---

## 🛠️ Technology Stack

*   **Backend:** [Flask](https://flask.palletsprojects.com/) (Python micro-framework)
*   **Database:** SQLite using [Flask-SQLAlchemy](https://flask-sqlalchemy.palletsprojects.com/) ORM
*   **AI Integration:** [Mistral AI client library](https://github.com/mistralai/client-python) (`mistral-large-latest` model)
*   **Speech Processing:** `SpeechRecognition`, Google Text-to-Speech (`gTTS`), and `pydub`
*   **Data Visualization:** [Plotly.js](https://plotly.com/javascript/) + Pandas (for database queries aggregation)
*   **Testing:** `pytest`

---

## 🚀 Setup & Installation

### Prerequisites
Make sure you have **Python 3.8+** installed on your system.

### 1. Clone & Navigate to Project Directory
```bash
cd "ai careerconnect"
```

### 2. Create and Activate a Virtual Environment
*   **On Windows:**
    ```bash
    python -m venv env
    env\Scripts\activate
    ```
*   **On macOS/Linux:**
    ```bash
    python3 -m venv env
    source env/bin/activate
    ```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy the `.env.example` file to `.env` and fill in the parameters:
```bash
copy .env.example .env    # On Windows
# or
cp .env.example .env      # On macOS/Linux
```

Open `.env` and configure:
*   `SECRET_KEY`: Set a secure random key for session encryption.
*   `MISTRAL_API_KEY`: Input your API key from the [Mistral Console](https://console.mistral.ai/).
*   `FLASK_ENV`: Set to `development` for local testing.

---

## 💻 Running the Application

To launch the local development server:
```bash
python run.py
```
By default, the server will start at: **`http://127.0.0.1:5000`**

On initial start, the application will automatically create the `instance/` folder and initialize the SQLite database tables in `career_connect.db`.

---

## 🧪 Running Tests

To verify that the routes, app factory, and configuration behave correctly, run the test suite:
```bash
pytest
```
This runs the test suite in the `tests/` directory utilizing an isolated in-memory SQLite database configuration to ensure no mock data leaks into your main database.
