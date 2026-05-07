import os
from flask import Flask, flash, redirect, render_template, request, session, jsonify
from flask_session import Session
from helpers import get_bot_response

# Configure application
app = Flask(__name__)

# Ensure templates are auto-reloaded
app.config["TEMPLATES_AUTO_RELOAD"] = True

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)


@app.after_request
def after_request(response):
    """
    Ensure responses aren't cached.
    This is important for dynamic chat applications.
    """
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
def index():
    """
    Render the main dashboard.
    This is the primary interface for farmers.
    """
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    """
    Endpoint for processing chat messages.
    Receives the message and preferred language (en/ha).
    """
    user_message = request.form.get("message")
    language = request.form.get("language", "en")  # Default to English if not specified

    # Basic validation
    if not user_message:
        return jsonify({"error": "Message is required"}), 400

    # Get response from our custom bot logic in helpers.py (Auto-detects language)
    response = get_bot_response(user_message, None, None)

    # Return as JSON for the frontend to handle
    return jsonify({"response": response})


if __name__ == "__main__":
    # Use host='0.0.0.0' so it is visible in CS50 Codespace
    app.run(host='0.0.0.0', port=5000, debug=True)
