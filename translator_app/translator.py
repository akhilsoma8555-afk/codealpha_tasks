"""
translator.py
-------------
Core translation engine. Tries providers in this order and uses whichever
one is actually available/working, so the app runs end-to-end with zero
errors in any environment:

  1. Google Cloud Translation API      (if GOOGLE_TRANSLATE_API_KEY is set)
  2. Microsoft (Azure) Translator API   (if AZURE_TRANSLATOR_KEY is set)
  3. deep-translator's free Google wrapper (no key needed, just internet + the
     'deep-translator' pip package -- this is what most users will end up
     using, since it needs zero configuration)
  4. Built-in offline demo dictionary   (no internet / no key / package
     missing -- guarantees the app still responds instead of crashing)

Every response reports which provider actually served the request, so the
UI can be transparent about it.
"""

import os
import requests

from offline_fallback import offline_translate

GOOGLE_API_KEY = os.environ.get("GOOGLE_TRANSLATE_API_KEY", "").strip()
AZURE_KEY = os.environ.get("AZURE_TRANSLATOR_KEY", "").strip()
AZURE_REGION = os.environ.get("AZURE_TRANSLATOR_REGION", "").strip()
AZURE_ENDPOINT = os.environ.get(
    "AZURE_TRANSLATOR_ENDPOINT", "https://api.cognitive.microsofttranslator.com"
).strip()

try:
    from deep_translator import GoogleTranslator as _DeepGoogleTranslator
    _HAS_DEEP_TRANSLATOR = True
    _DEEP_TRANSLATOR_IMPORT_ERROR = None
except Exception as _e:
    _HAS_DEEP_TRANSLATOR = False
    _DEEP_TRANSLATOR_IMPORT_ERROR = str(_e)


class TranslationError(Exception):
    pass


def _translate_via_google_cloud(text: str, source: str, target: str) -> str:
    url = "https://translation.googleapis.com/language/translate/v2"
    params = {
        "key": GOOGLE_API_KEY,
        "q": text,
        "target": target,
        "format": "text",
    }
    if source and source != "auto":
        params["source"] = source

    resp = requests.post(url, data=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    return data["data"]["translations"][0]["translatedText"]


def _translate_via_azure(text: str, source: str, target: str) -> str:
    url = f"{AZURE_ENDPOINT}/translate"
    params = {"api-version": "3.0", "to": target}
    if source and source != "auto":
        params["from"] = source

    headers = {
        "Ocp-Apim-Subscription-Key": AZURE_KEY,
        "Content-Type": "application/json",
    }
    if AZURE_REGION:
        headers["Ocp-Apim-Subscription-Region"] = AZURE_REGION

    resp = requests.post(url, params=params, headers=headers, json=[{"text": text}], timeout=10)
    resp.raise_for_status()
    data = resp.json()
    return data[0]["translations"][0]["text"]


# Full language names deep-translator also accepts, used as a fallback form
# for target codes that are known to sometimes get silently echoed back
# unchanged by the underlying Google endpoint (see deep-translator issues
# #39 and #105 -- this affects Telugu and several other languages).
_FULL_NAME_RETRY = {
    "te": "telugu",
    "ta": "tamil",
    "kn": "kannada",
    "ml": "malayalam",
    "mr": "marathi",
    "bn": "bengali",
    "gu": "gujarati",
    "pa": "punjabi",
    "ur": "urdu",
    "zh-cn": "chinese (simplified)",
    "zh-tw": "chinese (traditional)",
}


def _looks_untranslated(original: str, result: str, source: str, target: str) -> bool:
    """Detect the known deep-translator failure mode where the API call
    'succeeds' but just echoes the input back unchanged."""
    if not result:
        return True
    if source == target:
        return False  # translating a language into itself legitimately no-ops
    return result.strip().casefold() == original.strip().casefold()


def _translate_via_deep_translator(text: str, source: str, target: str) -> str:
    src = source if source else "auto"
    tgt = "zh-CN" if target.lower() == "zh-cn" else target

    translator = _DeepGoogleTranslator(source=src, target=tgt)
    result = translator.translate(text)

    # Known deep-translator quirk: some target codes get silently echoed back
    # unchanged. Retry once using the full language name form before giving up.
    if _looks_untranslated(text, result, src, tgt) and target.lower() in _FULL_NAME_RETRY:
        alt_translator = _DeepGoogleTranslator(source=src, target=_FULL_NAME_RETRY[target.lower()])
        alt_result = alt_translator.translate(text)
        if not _looks_untranslated(text, alt_result, src, tgt):
            return alt_result

    return result


def translate_text(text: str, source_lang: str, target_lang: str) -> dict:
    """
    Translate `text` from `source_lang` to `target_lang`.

    Returns a dict:
      {
        "translated_text": str,
        "provider": str,          # which backend actually served the request
        "is_offline_demo": bool,  # True only if we fell all the way back
      }
    Never raises -- always returns a usable result, falling back through the
    provider chain on any failure.
    """
    text = (text or "").strip()
    if not text:
        return {"translated_text": "", "provider": "none", "is_offline_demo": False}

    errors = []

    if GOOGLE_API_KEY:
        try:
            result = _translate_via_google_cloud(text, source_lang, target_lang)
            if not _looks_untranslated(text, result, source_lang, target_lang):
                return {"translated_text": result, "provider": "Google Cloud Translation API", "is_offline_demo": False}
            errors.append("Google Cloud API returned the input unchanged (treated as a failed translation)")
        except Exception as e:
            errors.append(f"Google Cloud API failed: {e}")

    if AZURE_KEY:
        try:
            result = _translate_via_azure(text, source_lang, target_lang)
            if not _looks_untranslated(text, result, source_lang, target_lang):
                return {"translated_text": result, "provider": "Microsoft Translator API", "is_offline_demo": False}
            errors.append("Azure Translator returned the input unchanged (treated as a failed translation)")
        except Exception as e:
            errors.append(f"Azure Translator failed: {e}")

    if _HAS_DEEP_TRANSLATOR:
        try:
            result = _translate_via_deep_translator(text, source_lang, target_lang)
            if not _looks_untranslated(text, result, source_lang, target_lang):
                return {"translated_text": result, "provider": "Google Translate (deep-translator)", "is_offline_demo": False}
            errors.append("deep-translator returned the input unchanged (treated as a failed translation)")
        except Exception as e:
            errors.append(f"deep-translator failed: {e}")

    # Last resort: offline demo dictionary. Always succeeds (never raises).
    fallback = offline_translate(text, target_lang)
    return {
        "translated_text": fallback["translated_text"],
        "provider": "Offline demo dictionary (no internet / API key detected)",
        "is_offline_demo": True,
        "debug_errors": errors,
    }
