# Language Translation Tool

An end-to-end translation web app: type text, pick a source and target
language, get a translated result from a real translation API, with a copy
button and text-to-speech built in.

## How it maps to the task

| Requirement | Where it's implemented |
|---|---|
| User interface with text entry + language selection | `templates/index.html` — textarea, source/target dropdowns, swap button |
| Use a translation API (Google Translate / Microsoft Translator) | `translator.py` — real integrations for **Google Cloud Translation API**, **Microsoft (Azure) Translator API**, and the free **Google Translate wrapper via `deep-translator`** (no API key needed) |
| Send text to the API, get translated response | `translator.py: translate_text()` |
| Display translated text clearly | Right-hand panel in the UI |
| Optional: copy button / text-to-speech | Both included — "⧉ Copy" (clipboard) and "🔊 Listen" (browser text-to-speech) |

## Why there's a 4-way provider chain

Real translation APIs need either an API key (Google Cloud, Azure) or
internet access (the free `deep-translator` wrapper). So the engine tries,
in order:

1. **Google Cloud Translation API** — if `GOOGLE_TRANSLATE_API_KEY` is set
2. **Microsoft (Azure) Translator API** — if `AZURE_TRANSLATOR_KEY` (and
   optionally `AZURE_TRANSLATOR_REGION`) is set
3. **`deep-translator`'s free Google Translate wrapper** — no key needed,
   just internet and the pip package (this is what most people should use)
4. **Built-in offline demo dictionary** — a small hand-written phrase/word
   list (~15 common words/phrases across Spanish, French, German, Hindi,
   Telugu) used only if nothing above is available, so the app **always**
   returns a result and never crashes, even fully offline

Every response tells you which provider actually served it, and the UI
shows a small "Engine: …" note so you always know whether you're seeing a
real translation or the limited offline demo.

## Project structure

```
translator_app/
├── app.py                # Flask web server (UI + JSON API)
├── translator.py          # Provider chain: Google Cloud / Azure / deep-translator / offline
├── offline_fallback.py     # Small no-internet-required demo dictionary
├── languages.py             # Shared list of languages for the dropdowns
├── test_translator.py        # Automated sanity tests
├── requirements.txt
└── templates/
    └── index.html            # Chat-style translator UI
```

## Setup

```bash
cd translator_app
pip install -r requirements.txt
```

### Option A — no API key (easiest)
Just installing `requirements.txt` is enough: `deep-translator` calls
Google Translate's public web endpoint directly, no key or billing account
required. This is the recommended default.

### Option B — Google Cloud Translation API
```bash
export GOOGLE_TRANSLATE_API_KEY="your-api-key-here"
```
Get a key from the Google Cloud Console (enable the "Cloud Translation
API" on a project with billing enabled).

### Option C — Microsoft (Azure) Translator API
```bash
export AZURE_TRANSLATOR_KEY="your-key-here"
export AZURE_TRANSLATOR_REGION="your-region"   # e.g. "eastus"
```
Get a key by creating a "Translator" resource in the Azure portal.

If none of the above are configured (and `deep-translator` isn't
installed/reachable), the app automatically uses the offline demo
dictionary instead of failing.

## Run it

```bash
python3 app.py
```
Then open **http://localhost:5001** in your browser.

## Run the tests

```bash
python3 test_translator.py
```

## API reference

- `POST /api/translate` — body `{"text": "...", "source": "en", "target": "es"}` → returns:
  ```json
  {
    "translated_text": "...",
    "provider": "Google Translate (deep-translator)",
    "is_offline_demo": false
  }
  ```
  `source` can be `"auto"` to auto-detect the source language.
- `GET /api/languages` — supported source/target language lists.
- `GET /api/health` — status check, reports which provider is currently active.

## Notes

- The **text-to-speech** ("🔊 Listen") button uses the browser's built-in
  `speechSynthesis` API — it needs no server-side integration and works in
  any modern browser with voices installed for the target language.
- The **copy** button uses `navigator.clipboard` and requires the page to
  be served over `localhost` or HTTPS (both satisfied by default here).
