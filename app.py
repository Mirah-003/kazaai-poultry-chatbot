"""Main Flask server entrypoint for KazaAI poultry triage chatbot."""
import os
from flask import Flask, render_template, request, jsonify
from helpers import get_bot_response, detect_language

app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.secret_key = os.getenv("FLASK_SECRET_KEY", "kazaai-secret-key-2026")


@app.after_request
def after_request(response):
    """Ensure dynamic chat responses aren't cached and add CORS support."""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


@app.route("/")
def index():
    """Render the primary interactive web dashboard."""
    return render_template("index.html")


@app.route("/health", methods=["GET"])
def health_check():
    """API health check endpoint for monitoring and CI/CD validation."""
    return jsonify({
        "status": "ok",
        "service": "KazaAI Bilingual Poultry Triage Engine",
        "supported_languages": ["en", "ha"],
        "version": "1.0.0"
    }), 200


@app.route("/chat", methods=["POST"])
def chat():
    """
    Core conversational endpoint processing user symptom descriptions.
    Supports both Form data and JSON payloads.
    """
    user_message = ""
    user_lang = None

    if request.is_json:
        data = request.get_json()
        user_message = data.get("message", "")
        user_lang = data.get("language")
    else:
        user_message = request.form.get("message", "")
        user_lang = request.form.get("language")

    if not user_message or not user_message.strip():
        return jsonify({"error": "Message is required"}), 400

    detected_lang = user_lang if user_lang and user_lang in ["en", "ha"] else detect_language(user_message)
    response_text = get_bot_response(user_message, detected_lang, None)

    return jsonify({
        "response": response_text,
        "language": detected_lang,
        "status": "success"
    }), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
