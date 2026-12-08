# 👗 AI Fashion Designer

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)
![Gemini](https://img.shields.io/badge/Google-Gemini%20API-4285F4?logo=google&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![Status](https://img.shields.io/badge/Type-Academic%20Project-lightgrey)

A Flask web application that gives **personalised outfit recommendations** using Google Gemini, with saved chat history and a local rule-based fallback when the AI service is unavailable.

---

## 📌 Project Overview

The user describes what they need in plain language — occasion, gender, season/weather, style, favourite colours, budget, body type. The backend extracts that context, builds a focused prompt, asks Gemini for one practical outfit recommendation, and stores the conversation in SQLite so past chats can be reopened, renamed or deleted.

If Gemini is unreachable (missing key, network or API error), a **local rule-based fallback** keeps the app usable.

## ✨ Key Features

- 💬 Chat-style outfit advisor with quick-start cards and suggestion chips
- 🧠 Context extraction from free-text requests (occasion, colours, budget, etc.)
- 🤖 Gemini-powered recommendations via `google-genai`
- 🛟 Rule-based fallback if the AI provider fails
- 🗂️ Chat history: list, open, rename and delete conversations (SQLite)
- 📱 Responsive UI with a mobile sidebar menu
- 🩺 Health-check endpoint

## 🧰 Technologies Used

| Area | Tools |
|---|---|
| Backend | Python, Flask |
| AI | Google Gemini (`google-genai`) |
| Database | SQLite |
| Frontend | HTML, CSS, vanilla JavaScript |
| Config | python-dotenv |
| Other | pandas (listed in requirements) |

## 🏗️ Project Architecture

```text
Browser (HTML/CSS/JS)
        │  fetch()
        ▼
Flask app.py ── /api/chat ──▶ agents.py
        │                       ├─ extract_context()
        │                       ├─ create_fashion_prompt()
        │                       ├─ call_gemini()      ──▶ Gemini API
        │                       └─ _local_fallback()  (if Gemini fails)
        ▼
database.py ──▶ SQLite (chat_history.db, auto-created on first run)
```

**API endpoints**

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Main page |
| POST | `/api/chat` | Generate a recommendation |
| GET | `/api/conversations` | List chats |
| GET | `/api/conversations/<id>` | Open a chat |
| PUT | `/api/conversations/<id>` | Rename a chat |
| DELETE | `/api/conversations/<id>` | Delete a chat |
| GET | `/api/health` | Health check |

## 📁 Folder Structure

```text
AI-Fashion-Designer/
├── app.py                # Flask app & API routes
├── agents.py             # Context extraction, prompt building, Gemini call, fallback
├── database.py           # SQLite layer (auto-creates tables)
├── requirements.txt
├── .env.example          # Environment variable template
├── .gitignore
├── templates/
│   └── index.html
└── static/
    ├── css/style.css
    └── js/app.js
```

## ⚙️ Installation

```bash
# 1. Clone
git clone https://github.com/<your-username>/AI-Fashion-Designer.git
cd AI-Fashion-Designer

# 2. Create & activate a virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

# 3. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

## 🔑 Environment Variable Setup

Copy the template and add your own Gemini API key (get one from [Google AI Studio](https://aistudio.google.com/)):

```bash
# Windows
copy .env.example .env
# macOS / Linux
cp .env.example .env
```

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash
HOST=127.0.0.1
PORT=5000
```

> 🔒 Never commit your real `.env` file. It is already listed in `.gitignore`. Check that the model name in `GEMINI_MODEL` is available to your API key.

## ▶️ How to Run Locally

```bash
python app.py
```

Open `http://127.0.0.1:5000`. The `chat_history.db` database is created automatically on first start.

**Example prompt**

```text
I am a male college student. Suggest a comfortable outfit for a summer farewell.
I like black and beige, prefer a minimal style, and my budget is ₹2000.
```

## 🖼️ Screenshots

| Home | Recommendation |
|---|---|
| ![Home](screenshots/home.png) | ![Chat](screenshots/chat.png) |

| Chat History | Mobile View |
|---|---|
| ![History](screenshots/history.png) | ![Mobile](screenshots/mobile.png) |

> _Add your screenshots to a `screenshots/` folder and update the file names above._

## 📝 Notes

- Setup instructions were written from reading the code; the repository preparer has not run the app or called the Gemini API.

## 🚀 Future Improvements

- User accounts and per-user chat history
- Image-based outfit visualisation / wardrobe upload
- Streaming responses and multi-turn context awareness
- Shopping links and price-aware suggestions
- Docker support and cloud deployment
- Automated tests and CI

## 👨‍💻 Author

**Your Name**
- 🎓 Your College / Course — _e.g. TYBCA_
- 📧 your.email@example.com
- 🔗 [LinkedIn](https://linkedin.com/in/your-profile) · [GitHub](https://github.com/your-username)

## 📄 License

Add a license of your choice (e.g. MIT) — see [choosealicense.com](https://choosealicense.com/).
