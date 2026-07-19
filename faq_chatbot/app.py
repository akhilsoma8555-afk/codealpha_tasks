"""
app.py
------
Flask web server for the FAQ chatbot.

Routes:
  GET  /                -> renders the chat UI
  POST /api/chat        -> {"message": "..."} -> {"answer": ..., "matched_question": ..., "confidence": ..., "matched": ...}
  GET  /api/faqs        -> returns the full FAQ list (used to show quick-suggestion chips in the UI)
  GET  /api/health      -> simple health check, also reports whether NLTK preprocessing is active
"""

from flask import Flask, request, jsonify, render_template

from chatbot import FAQChatbot
from nlp_utils import using_nltk

app = Flask(__name__)
bot = FAQChatbot()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()

    if not message:
        return jsonify({"error": "Please provide a non-empty 'message' field."}), 400

    result = bot.get_response(message)
    return jsonify(result)


@app.route("/api/faqs", methods=["GET"])
def faqs():
    return jsonify(bot.faqs)


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "faq_count": len(bot.faqs), "nltk_active": using_nltk()})


if __name__ == "__main__":
    # host 0.0.0.0 so it's reachable if run inside a container; change as needed.
    app.run(host="0.0.0.0", port=5000, debug=True)
