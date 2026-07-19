"""
app.py
------
Flask web server for the Language Translation Tool.

Routes:
  GET  /                 -> renders the translator UI
  POST /api/translate     -> {"text":..., "source":..., "target":...} -> translation result
  GET  /api/languages      -> list of supported languages for the dropdowns
  GET  /api/health          -> status check, reports which translation provider is active
"""

from flask import Flask, request, jsonify, render_template

from translator import (
    translate_text,
    GOOGLE_API_KEY,
    AZURE_KEY,
    _HAS_DEEP_TRANSLATOR,
    _DEEP_TRANSLATOR_IMPORT_ERROR,
)
from languages import LANGUAGES, TARGET_LANGUAGES

app = Flask(__name__)


def _active_provider_name() -> str:
    if GOOGLE_API_KEY:
        return "Google Cloud Translation API"
    if AZURE_KEY:
        return "Microsoft Translator API"
    if _HAS_DEEP_TRANSLATOR:
        return "Google Translate (deep-translator, no key needed)"
    return "Offline demo dictionary (limited -- connect internet or add an API key for full translation)"


def _setup_hint() -> str:
    """Explain, in plain terms, why we're not using a real translation engine,
    so it's obvious what to fix."""
    if GOOGLE_API_KEY or AZURE_KEY or _HAS_DEEP_TRANSLATOR:
        return ""
    return (
        "The 'deep-translator' package isn't installed in the Python environment "
        "running this server (import error: "
        f"{_DEEP_TRANSLATOR_IMPORT_ERROR}). Fix: run "
        "`pip install deep-translator` using the SAME python/pip you use to run "
        "app.py (e.g. `python -m pip install deep-translator`), then restart the "
        "server. No API key needed for this option."
    )


@app.route("/")
def index():
    return render_template("index.html", languages=LANGUAGES, target_languages=TARGET_LANGUAGES)


@app.route("/api/translate", methods=["POST"])
def api_translate():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    source = (data.get("source") or "auto").strip()
    target = (data.get("target") or "es").strip()

    if not text:
        return jsonify({"error": "Please provide non-empty 'text' to translate."}), 400
    if not target:
        return jsonify({"error": "Please provide a 'target' language."}), 400

    result = translate_text(text, source, target)
    return jsonify(result)


@app.route("/api/languages", methods=["GET"])
def api_languages():
    return jsonify({"source_languages": LANGUAGES, "target_languages": TARGET_LANGUAGES})


@app.route("/api/health", methods=["GET"])
def api_health():
    return jsonify({
        "status": "ok",
        "active_provider": _active_provider_name(),
        "setup_hint": _setup_hint(),
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
