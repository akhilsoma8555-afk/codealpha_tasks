# FAQ Chatbot

An end-to-end FAQ chatbot: it stores question/answer pairs, cleans and
tokenizes text with NLP, matches a user's question to the closest FAQ using
TF-IDF + cosine similarity, and serves the answer through both a CLI and a
simple web chat UI.

## How it maps to the task

| Requirement | Where it's implemented |
|---|---|
| Collect FAQs | `data/faqs.json` — 15 sample Q&A pairs (edit or extend freely) |
| Preprocess text (NLTK/spaCy) | `nlp_utils.py` — tokenizes, lowercases, strips punctuation, removes stopwords, lemmatizes using **NLTK** when its data is available, and automatically falls back to a built-in lightweight tokenizer/stemmer if NLTK or its data isn't available (e.g. no internet access), so the app never crashes |
| Match user questions (cosine similarity) | `chatbot.py` — `TfidfVectorizer` + `sklearn.metrics.pairwise.cosine_similarity` |
| Display best matching answer | `chatbot.py: get_response()` returns the best answer, or a graceful fallback message if nothing scores above the confidence threshold |
| Optional chat UI | `app.py` (Flask) + `templates/index.html` — a styled, single-page chat widget with suggestion chips |

## Project structure

```
faq_chatbot/
├── app.py               # Flask web server (chat UI + JSON API)
├── chatbot.py            # Core matching engine (TF-IDF + cosine similarity)
├── nlp_utils.py           # Preprocessing (NLTK with automatic fallback)
├── cli.py                 # Command-line chat interface (no browser needed)
├── test_chatbot.py         # Simple automated sanity tests
├── requirements.txt
├── data/
│   └── faqs.json          # FAQ dataset (edit this to add your own FAQs)
├── templates/
│   └── index.html          # Chat UI
└── static/                 # (reserved for any extra assets)
```

## Setup

```bash
cd faq_chatbot
pip install -r requirements.txt
```

The first time it runs with internet access, `nlp_utils.py` will try to
auto-download the small NLTK data packages it needs (`punkt`, `stopwords`,
`wordnet`). If there's no internet access, or NLTK isn't installed at all,
the app automatically uses its own built-in tokenizer/stopword list instead
— no setup required, and no crash either way.

## Run it

**Command line:**
```bash
python3 cli.py
```

**Web chat UI:**
```bash
python3 app.py
```
Then open **http://localhost:5000** in your browser.

**Run the tests:**
```bash
python3 test_chatbot.py
```

## API reference (used by the web UI, also usable directly)

- `POST /api/chat` — body `{"message": "your question"}` → returns:
  ```json
  {
    "answer": "...",
    "matched_question": "...",
    "confidence": 0.87,
    "matched": true
  }
  ```
- `GET /api/faqs` — full list of loaded FAQs.
- `GET /api/health` — status check, reports FAQ count and whether NLTK is active.

## Customizing

- **Add/edit FAQs:** just edit `data/faqs.json` (question/answer pairs) and
  restart the app — no code changes needed.
- **Adjust match strictness:** change `CONFIDENCE_THRESHOLD` in `chatbot.py`
  (default `0.20`). Lower it to match more loosely-worded questions; raise it
  to require closer wording before answering.
- **Swap in spaCy instead of NLTK:** replace the preprocessing logic in
  `nlp_utils.py`'s NLTK branch with an `nlp = spacy.load(...)` pipeline; the
  rest of the app (vectorizing, matching, UI) doesn't need to change.

## Notes on matching quality

TF-IDF + cosine similarity is a **lexical** matching technique: it matches
questions that share meaningful words (after cleaning/stemming), not
questions that are merely *semantically* similar with completely different
wording (e.g. "can I get my money back" vs. "return policy"). For stronger
semantic matching you'd swap in sentence embeddings (e.g.
`sentence-transformers`) and compare embedding vectors instead of TF-IDF
vectors — the rest of the pipeline (load FAQs → vectorize → cosine
similarity → return best match) stays the same.
