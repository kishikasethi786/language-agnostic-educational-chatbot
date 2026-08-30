# Nexus Learn AI — Multilingual Educational Chatbot

A polished dark-mode educational chatbot built with Flask, HTML, Tailwind CSS (CDN), and vanilla JavaScript.

## Features
- Multilingual responses: English, Hindi, Punjabi, French, Spanish, German, Japanese
- Automatic language detection
- Academic topic explanations
- Responsive premium dark UI with glassmorphism and gradient glow
- Suggestion cards
- Settings panel and language selector
- Chat clear button
- Loading state and error handling
- `/health` endpoint for quick deployment checks

## Run locally

1. Open a terminal in this folder.
2. Create/activate a virtual environment (recommended).
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Start the app:

```bash
python app.py
```

5. Open http://127.0.0.1:5000

### Important
The multilingual translation feature uses an online translation service through `deep-translator`, so translated replies need an internet connection. The chatbot still has an English fallback if translation fails.

## GitHub
Do not commit `.env` files, API keys, virtual environments, or `__pycache__`. The included `.gitignore` covers the common cases.
