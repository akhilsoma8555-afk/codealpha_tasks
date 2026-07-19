"""
nlp_utils.py
------------
Text preprocessing utilities for the FAQ chatbot.

Tries to use NLTK (tokenizing, stopword removal, lemmatization) for the best
quality preprocessing. If NLTK (or its data packages) is not available in
the current environment -- e.g. no internet access to download NLTK data --
this module automatically falls back to a lightweight, dependency-free
regex-based tokenizer + a built-in English stopword list, so the chatbot
NEVER crashes because of a missing NLTK resource.
"""

import re
import string

# ---------------------------------------------------------------------------
# Built-in fallback stopword list (used if NLTK / its corpora aren't available)
# ---------------------------------------------------------------------------
_FALLBACK_STOPWORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an",
    "and", "any", "are", "aren't", "as", "at", "be", "because", "been",
    "before", "being", "below", "between", "both", "but", "by", "can",
    "could", "did", "do", "does", "doing", "down", "during", "each", "few",
    "for", "from", "further", "had", "has", "have", "having", "he", "her",
    "here", "hers", "herself", "him", "himself", "his", "how", "i", "if",
    "in", "into", "is", "it", "its", "itself", "just", "me", "more", "most",
    "my", "myself", "no", "nor", "not", "now", "of", "off", "on", "once",
    "only", "or", "other", "our", "ours", "ourselves", "out", "over", "own",
    "same", "she", "should", "so", "some", "such", "than", "that", "the",
    "their", "theirs", "them", "themselves", "then", "there", "these",
    "they", "this", "those", "through", "to", "too", "under", "until",
    "up", "very", "was", "we", "were", "what", "when", "where", "which",
    "while", "who", "whom", "why", "will", "with", "you", "your", "yours",
    "yourself", "yourselves", "'s", "'d", "'ll", "'re", "'ve", "n't",
}

# ---------------------------------------------------------------------------
# Try to set up NLTK. If anything goes wrong (not installed, no internet to
# fetch data files, etc.) we silently fall back to the built-in tokenizer.
# ---------------------------------------------------------------------------
_USE_NLTK = False
_lemmatizer = None
_stopwords = _FALLBACK_STOPWORDS

try:
    import nltk
    from nltk.tokenize import word_tokenize
    from nltk.corpus import stopwords as nltk_stopwords
    from nltk.stem import WordNetLemmatizer

    def _ensure_nltk_data():
        """Make sure the NLTK data packages we need are present, downloading
        them if necessary. Returns True only if everything succeeds."""
        packages = [
            ("tokenizers/punkt", "punkt"),
            ("tokenizers/punkt_tab", "punkt_tab"),
            ("corpora/stopwords", "stopwords"),
            ("corpora/wordnet", "wordnet"),
            ("corpora/omw-1.4", "omw-1.4"),
        ]
        ok = True
        for path, pkg_id in packages:
            try:
                nltk.data.find(path)
            except LookupError:
                try:
                    nltk.download(pkg_id, quiet=True)
                    nltk.data.find(path)
                except Exception:
                    ok = False
        return ok

    if _ensure_nltk_data():
        _lemmatizer = WordNetLemmatizer()
        _stopwords = set(nltk_stopwords.words("english"))
        _USE_NLTK = True
except Exception:
    _USE_NLTK = False


def using_nltk() -> bool:
    """Lets other modules / the UI report which preprocessing backend is active."""
    return _USE_NLTK


def _simple_tokenize(text: str):
    """Dependency-free tokenizer: lowercases, strips punctuation, splits on
    whitespace. Used automatically whenever NLTK isn't available."""
    text = text.lower()
    text = re.sub(r"[{}]".format(re.escape(string.punctuation)), " ", text)
    text = re.sub(r"\d+", " ", text)
    tokens = text.split()
    return tokens


def _simple_lemmatize(word: str) -> str:
    """Very small suffix-stripping stemmer used only in fallback mode, to
    loosely mimic lemmatization without any external data files."""
    for suffix in ("ing", "edly", "ed", "ies", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            stem = word[: -len(suffix)]
            # Undo doubled consonants introduced by the gerund/past-tense
            # form, e.g. "shipping" -> "shipp" -> "ship", "running" -> "run".
            if len(stem) >= 3 and stem[-1] == stem[-2] and stem[-1] not in "aeiou":
                stem = stem[:-1]
            return stem
    return word


def preprocess(text: str) -> str:
    """
    Clean + tokenize + (lemmatize) + remove stopwords from a piece of text,
    returning a single normalized string ready for vectorization.

    Uses NLTK when available; otherwise falls back to the built-in
    tokenizer/stemmer above. Either path is guaranteed to run without
    raising, so callers never need to worry about missing NLTK resources.
    """
    if not text:
        return ""

    if _USE_NLTK:
        try:
            from nltk.tokenize import word_tokenize
            text_clean = text.lower()
            text_clean = re.sub(r"[{}]".format(re.escape(string.punctuation)), " ", text_clean)
            tokens = word_tokenize(text_clean)
            tokens = [t for t in tokens if t.isalpha()]
            tokens = [t for t in tokens if t not in _stopwords]
            tokens = [_lemmatizer.lemmatize(t) for t in tokens]
            return " ".join(tokens)
        except Exception:
            # If NLTK misbehaves at runtime for any reason, fall back safely.
            pass

    tokens = _simple_tokenize(text)
    tokens = [t for t in tokens if t not in _stopwords]
    tokens = [_simple_lemmatize(t) for t in tokens]
    return " ".join(tokens)
