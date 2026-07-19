"""
languages.py
------------
A shared list of (code, name) language pairs used for the UI dropdowns and
passed straight through to whichever translation provider is active.
Codes follow ISO 639-1 where possible (the same codes Google Translate,
Microsoft Translator, and deep-translator all understand).
"""

LANGUAGES = [
    ("auto", "Detect language"),
    ("en", "English"),
    ("es", "Spanish"),
    ("fr", "French"),
    ("de", "German"),
    ("it", "Italian"),
    ("pt", "Portuguese"),
    ("nl", "Dutch"),
    ("ru", "Russian"),
    ("zh-CN", "Chinese (Simplified)"),
    ("zh-TW", "Chinese (Traditional)"),
    ("ja", "Japanese"),
    ("ko", "Korean"),
    ("ar", "Arabic"),
    ("hi", "Hindi"),
    ("te", "Telugu"),
    ("ta", "Tamil"),
    ("kn", "Kannada"),
    ("ml", "Malayalam"),
    ("mr", "Marathi"),
    ("bn", "Bengali"),
    ("gu", "Gujarati"),
    ("pa", "Punjabi"),
    ("ur", "Urdu"),
    ("tr", "Turkish"),
    ("vi", "Vietnamese"),
    ("th", "Thai"),
    ("id", "Indonesian"),
    ("pl", "Polish"),
    ("uk", "Ukrainian"),
    ("el", "Greek"),
    ("he", "Hebrew"),
    ("sv", "Swedish"),
    ("fi", "Finnish"),
    ("no", "Norwegian"),
    ("da", "Danish"),
    ("cs", "Czech"),
    ("ro", "Romanian"),
    ("hu", "Hungarian"),
    ("sw", "Swahili"),
]

# Quick lookup dict: code -> display name
LANGUAGE_NAMES = dict(LANGUAGES)

# Target dropdown should never offer "auto" (you can't translate *to*
# "detect language").
TARGET_LANGUAGES = [(code, name) for code, name in LANGUAGES if code != "auto"]
