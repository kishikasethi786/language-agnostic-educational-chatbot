from flask import Flask, render_template, request, jsonify
from langdetect import detect, DetectorFactory
from deep_translator import GoogleTranslator

# Keep language detection deterministic.
DetectorFactory.seed = 0

app = Flask(__name__)

LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "pa": "Punjabi",
    "fr": "French",
    "es": "Spanish",
    "de": "German",
    "ja": "Japanese",
}

def translate_text(text, source="auto", target="en"):
    """Translate text when a translation is needed."""
    if not text or source == target:
        return text
    return GoogleTranslator(source=source, target=target).translate(text)

def detect_language(text):
    """Detect common Indic/CJK scripts first, then use langdetect."""
    # Script checks are much more reliable for short Hindi/Punjabi/Japanese messages.
    if any("\u0900" <= ch <= "\u097f" for ch in text):
        return "hi"  # Devanagari
    if any("\u0a00" <= ch <= "\u0a7f" for ch in text):
        return "pa"  # Gurmukhi
    if any("\u3040" <= ch <= "\u30ff" for ch in text):
        return "ja"  # Hiragana/Katakana
    try:
        detected = detect(text)
        return detected if detected in LANGUAGES else "en"
    except Exception:
        return "en"

def generate_answer(english_input):
    """Simple, reliable academic response engine used by the project."""
    text = english_input.lower().strip()

    topics = {
        ("math", "mathematics", "algebra", "calculus", "equation", "geometry", "fraction"):
            "Mathematics is the study of numbers, patterns, quantities, shapes, and logical relationships. If you tell me the exact topic or problem, I can explain the concept step by step.",
        ("science", "physics", "chemistry", "biology", "experiment"):
            "Science helps us understand the natural world through observation, experimentation, and evidence. Tell me the subject or concept you are studying and I can break it down simply.",
        ("artificial intelligence", "machine learning", " ai ", "neural network"):
            "Artificial Intelligence is the field of creating computer systems that can perform tasks that normally require human intelligence. Machine learning is a major part of AI that allows systems to learn patterns from data.",
        ("computer", "computing", "cpu", "ram", "operating system", "hardware", "software"):
            "A computer is an electronic system that receives data, processes it according to instructions, stores information, and produces useful output.",
        ("python", "programming", "coding", "java", "c++", "javascript", "algorithm"):
            "Programming is the process of giving a computer precise instructions. A good way to learn is to understand the problem, write an algorithm, implement it, test it, and improve it.",
        ("database", "dbms", "sql", "postgresql", "mongodb"):
            "A database is an organized collection of data that can be stored, searched, updated, and managed efficiently. SQL is commonly used to work with relational databases.",
        ("history", "historical"):
            "History is the study of past events, people, societies, and changes. A useful way to study it is to connect causes, important events, and their effects.",
        ("english", "grammar", "tense", "vocabulary"):
            "English learning becomes easier when you practice vocabulary, grammar, reading, listening, and speaking together. Tell me the grammar topic you need help with.",
        ("study plan", "study", "exam", "revision"):
            "A simple study plan is to divide your syllabus into small topics, set short focused study sessions, practice questions, and review difficult topics regularly.",
    }

    padded = f" {text} "
    for keywords, answer in topics.items():
        if any(keyword in padded for keyword in keywords):
            return answer

    if any(word in text for word in ("hello", "hi", "hey", "namaste", "bonjour")):
        return "Hello! I'm your multilingual academic assistant. Ask me about Math, Science, AI, Programming, DBMS, English, or any topic you want to explore."

    if any(word in text for word in ("who are you", "what can you do", "help")):
        return "I'm a multilingual educational chatbot. I can explain academic concepts in simple language and respond in English, Hindi, Punjabi, French, Spanish, German, or Japanese."

    return (
        "I can help with academic topics such as Mathematics, Science, AI, Programming, "
        "DBMS, English, and study planning. Try asking a specific question, for example: "
        "\"Explain artificial intelligence in simple words.\""
    )

@app.route("/")
def home():
    return render_template("index.html", languages=LANGUAGES)

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

@app.route("/get_response", methods=["POST"])
def get_response():
    data = request.get_json(silent=True) or request.form
    user_input = (data.get("message") or "").strip()
    selected_lang = (data.get("language") or "auto").lower()

    if not user_input:
        return jsonify({"reply": "Please enter a question first."}), 400

    try:
        if selected_lang in LANGUAGES:
            input_lang = selected_lang
        else:
            input_lang = detect_language(user_input)

        english_input = translate_text(user_input, source=input_lang, target="en").lower()
        english_reply = generate_answer(english_input)

        output_lang = selected_lang if selected_lang in LANGUAGES else input_lang
        final_reply = translate_text(english_reply, source="en", target=output_lang)

        return jsonify({
            "reply": final_reply,
            "language": output_lang,
            "language_name": LANGUAGES.get(output_lang, "English"),
        })
    except Exception:
        # The app still responds if an online translation service is temporarily unavailable.
        return jsonify({
            "reply": generate_answer(user_input.lower()),
            "language": "en",
            "language_name": "English",
            "translation_fallback": True,
        })

if __name__ == "__main__":
    app.run(debug=True)
