"""
offline_fallback.py
--------------------
A tiny, dependency-free, no-internet-required translator used ONLY as a
last-resort fallback, so the app always returns *something* and never
crashes even with no internet access and no API keys configured (e.g. while
developing/testing offline). It is intentionally simple: exact known
phrases translate cleanly, everything else falls back to a word-by-word
lookup with untranslated words left in place.

This is clearly reported to the caller via `is_offline_demo=True` so the UI
can show a "limited offline demo" notice instead of pretending it's a full
translation engine.
"""

import re

# A handful of common phrases, translated by hand, keyed by (text.lower(), target_lang)
_PHRASES = {
    ("hello", "es"): "hola",
    ("hello", "fr"): "bonjour",
    ("hello", "de"): "hallo",
    ("hello", "hi"): "नमस्ते",
    ("hello", "te"): "నమస్కారం",
    ("hello", "ja"): "こんにちは",
    ("hello", "zh-cn"): "你好",
    ("good morning", "es"): "buenos días",
    ("good morning", "fr"): "bonjour",
    ("good morning", "de"): "guten morgen",
    ("good morning", "hi"): "सुप्रभात",
    ("good morning", "te"): "శుభోదయం",
    ("thank you", "es"): "gracias",
    ("thank you", "fr"): "merci",
    ("thank you", "de"): "danke",
    ("thank you", "hi"): "धन्यवाद",
    ("thank you", "te"): "ధన్యవాదాలు",
    ("how are you", "es"): "cómo estás",
    ("how are you", "fr"): "comment ça va",
    ("how are you", "de"): "wie geht es dir",
    ("how are you", "hi"): "आप कैसे हैं",
    ("how are you", "te"): "మీరు ఎలా ఉన్నారు",
    ("good night", "es"): "buenas noches",
    ("good night", "fr"): "bonne nuit",
    ("good night", "de"): "gute nacht",
    ("good night", "hi"): "शुभ रात्रि",
    ("good night", "te"): "శుభరాత్రి",
    ("yes", "es"): "sí",
    ("yes", "fr"): "oui",
    ("yes", "de"): "ja",
    ("yes", "hi"): "हाँ",
    ("yes", "te"): "అవును",
    ("no", "es"): "no",
    ("no", "fr"): "non",
    ("no", "de"): "nein",
    ("no", "hi"): "नहीं",
    ("no", "te"): "కాదు",
    ("what is your name", "es"): "cómo te llamas",
    ("what is your name", "fr"): "comment tu t'appelles",
    ("what is your name", "de"): "wie heißt du",
    ("what is your name", "hi"): "आपका नाम क्या है",
    ("what is your name", "te"): "మీ పేరు ఏమిటి",
    ("my name is", "es"): "me llamo",
    ("my name is", "fr"): "je m'appelle",
    ("my name is", "de"): "ich heiße",
    ("my name is", "hi"): "मेरा नाम है",
    ("my name is", "te"): "నా పేరు",
    ("i love you", "es"): "te amo",
    ("i love you", "fr"): "je t'aime",
    ("i love you", "de"): "ich liebe dich",
    ("i love you", "hi"): "मैं तुमसे प्यार करता हूं",
    ("i love you", "te"): "నేను నిన్ను ప్రేమిస్తున్నాను",
    ("nice to meet you", "es"): "mucho gusto",
    ("nice to meet you", "fr"): "enchanté",
    ("nice to meet you", "de"): "schön dich kennenzulernen",
    ("nice to meet you", "hi"): "आपसे मिलकर अच्छा लगा",
    ("nice to meet you", "te"): "మిమ్మల్ని కలవడం సంతోషంగా ఉంది",
    ("goodbye", "es"): "adiós",
    ("goodbye", "fr"): "au revoir",
    ("goodbye", "de"): "auf wiedersehen",
    ("goodbye", "hi"): "अलविदा",
    ("goodbye", "te"): "వీడ్కోలు",
    ("welcome", "es"): "bienvenido",
    ("welcome", "fr"): "bienvenue",
    ("welcome", "de"): "willkommen",
    ("welcome", "hi"): "स्वागत है",
    ("welcome", "te"): "స్వాగతం",
}

# Small word-level dictionary for a very rough word-by-word fallback when the
# whole phrase isn't recognized above. English -> {lang: word}
_WORDS = {
    "hello": {"es": "hola", "fr": "bonjour", "de": "hallo", "hi": "नमस्ते", "te": "నమస్కారం"},
    "good": {"es": "bueno", "fr": "bon", "de": "gut", "hi": "अच्छा", "te": "మంచి"},
    "morning": {"es": "mañana", "fr": "matin", "de": "morgen", "hi": "सुबह", "te": "ఉదయం"},
    "night": {"es": "noche", "fr": "nuit", "de": "nacht", "hi": "रात", "te": "రాత్రి"},
    "thank": {"es": "gracias", "fr": "merci", "de": "danke", "hi": "धन्यवाद", "te": "ధన్యవాదాలు"},
    "you": {"es": "tú", "fr": "tu", "de": "du", "hi": "आप", "te": "మీరు"},
    "how": {"es": "cómo", "fr": "comment", "de": "wie", "hi": "कैसे", "te": "ఎలా"},
    "are": {"es": "estás", "fr": "es", "de": "bist", "hi": "हैं", "te": "ఉన్నారు"},
    "yes": {"es": "sí", "fr": "oui", "de": "ja", "hi": "हाँ", "te": "అవును"},
    "no": {"es": "no", "fr": "non", "de": "nein", "hi": "नहीं", "te": "కాదు"},
    "please": {"es": "por favor", "fr": "s'il vous plaît", "de": "bitte", "hi": "कृपया", "te": "దయచేసి"},
    "water": {"es": "agua", "fr": "eau", "de": "wasser", "hi": "पानी", "te": "నీళ్ళు"},
    "friend": {"es": "amigo", "fr": "ami", "de": "freund", "hi": "दोस्त", "te": "స్నేహితుడు"},
    "food": {"es": "comida", "fr": "nourriture", "de": "essen", "hi": "खाना", "te": "ఆహారం"},
    "love": {"es": "amor", "fr": "amour", "de": "liebe", "hi": "प्यार", "te": "ప్రేమ"},
    "name": {"es": "nombre", "fr": "nom", "de": "name", "hi": "नाम", "te": "పేరు"},
    "what": {"es": "qué", "fr": "quoi", "de": "was", "hi": "क्या", "te": "ఏమిటి"},
    "is": {"es": "es", "fr": "est", "de": "ist", "hi": "है", "te": "ఉంది"},
    "my": {"es": "mi", "fr": "mon", "de": "mein", "hi": "मेरा", "te": "నా"},
    "i": {"es": "yo", "fr": "je", "de": "ich", "hi": "मैं", "te": "నేను"},
    "day": {"es": "día", "fr": "jour", "de": "tag", "hi": "दिन", "te": "రోజు"},
    "time": {"es": "tiempo", "fr": "temps", "de": "zeit", "hi": "समय", "te": "సమయం"},
    "home": {"es": "casa", "fr": "maison", "de": "zuhause", "hi": "घर", "te": "ఇల్లు"},
    "work": {"es": "trabajo", "fr": "travail", "de": "arbeit", "hi": "काम", "te": "పని"},
    "school": {"es": "escuela", "fr": "école", "de": "schule", "hi": "स्कूल", "te": "పాఠశాల"},
    "book": {"es": "libro", "fr": "livre", "de": "buch", "hi": "किताब", "te": "పుస్తకం"},
    "happy": {"es": "feliz", "fr": "heureux", "de": "glücklich", "hi": "खुश", "te": "సంతోషం"},
    "beautiful": {"es": "hermoso", "fr": "belle", "de": "schön", "hi": "सुंदर", "te": "అందమైన"},
    "help": {"es": "ayuda", "fr": "aide", "de": "hilfe", "hi": "मदद", "te": "సహాయం"},
    "sorry": {"es": "lo siento", "fr": "désolé", "de": "es tut mir leid", "hi": "माफ़ करना", "te": "క్షమించండి"},
    "welcome": {"es": "bienvenido", "fr": "bienvenue", "de": "willkommen", "hi": "स्वागत है", "te": "స్వాగతం"},
}

SUPPORTED_TARGETS = {"es", "fr", "de", "hi", "te", "ja", "zh-cn"}


def offline_translate(text: str, target_lang: str) -> dict:
    """
    Best-effort, no-internet translation. Returns a dict with:
      - translated_text
      - is_offline_demo: True (always, for this function)
      - fully_supported: bool -- whether the target language has real coverage
    """
    target = target_lang.lower()
    clean = re.sub(r"[.!?]+$", "", text.strip().lower())

    if (clean, target) in _PHRASES:
        return {
            "translated_text": _PHRASES[(clean, target)],
            "is_offline_demo": True,
            "fully_supported": target in SUPPORTED_TARGETS,
        }

    if target not in SUPPORTED_TARGETS:
        return {
            "translated_text": (
                f"[Offline demo mode: no internet-connected translation engine is "
                f"available, and '{target_lang}' isn't in the small offline demo "
                f"dictionary. Connect the app to the internet (or add an API key) "
                f"to translate into this language.]"
            ),
            "is_offline_demo": True,
            "fully_supported": False,
        }

    content_words = re.findall(r"[\w']+", text)
    words = re.findall(r"[\w']+|[.,!?;]", text)
    translated_words = []
    matched_count = 0
    for w in words:
        lw = w.lower()
        if lw in _WORDS and target in _WORDS[lw]:
            translated_words.append(_WORDS[lw][target])
            matched_count += 1
        else:
            translated_words.append(w)
    result = " ".join(translated_words)

    # Only show the word-substituted result if it covers most of the content
    # words -- a couple of translated words scattered in an otherwise-English
    # sentence (e.g. "where did మీరు come from") is more confusing than
    # helpful, so fall back to a clear notice instead in that case.
    coverage = matched_count / len(content_words) if content_words else 0
    if not content_words or coverage < 0.6:
        result = (
            f"[Offline demo mode: '{text}' isn't fully covered by the small "
            f"built-in demo dictionary (only {matched_count}/{len(content_words)} "
            f"words recognized). Get deep-translator working (see the setup hint "
            f"below) or add an API key to translate arbitrary text.]"
        )

    return {
        "translated_text": result,
        "is_offline_demo": True,
        "fully_supported": False,
    }
