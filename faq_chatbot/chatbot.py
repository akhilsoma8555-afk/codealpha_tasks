"""
chatbot.py
----------
Core FAQ-matching engine.

Pipeline:
  1. Load FAQs (question/answer pairs) from a JSON file.
  2. Preprocess every FAQ question with nlp_utils.preprocess (tokenize,
     clean, remove stopwords, lemmatize/stem).
  3. Vectorize all preprocessed questions with TF-IDF.
  4. For a new user question: preprocess it the same way, vectorize it,
     and compute cosine similarity against every FAQ question.
  5. Return the best-matching FAQ's answer if similarity clears a
     confidence threshold, otherwise return a friendly fallback message.
"""

import json
import os
from typing import List, Dict, Tuple, Optional

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from nlp_utils import preprocess, using_nltk

DEFAULT_FAQ_PATH = os.path.join(os.path.dirname(__file__), "data", "faqs.json")

# Below this cosine-similarity score we consider "no good match found".
CONFIDENCE_THRESHOLD = 0.20

FALLBACK_ANSWER = (
    "I'm not fully sure I understand that yet. Could you rephrase your "
    "question, or contact our support team at support@example.com for help?"
)


class FAQChatbot:
    def __init__(self, faq_path: str = DEFAULT_FAQ_PATH, threshold: float = CONFIDENCE_THRESHOLD):
        self.faq_path = faq_path
        self.threshold = threshold
        self.faqs: List[Dict[str, str]] = []
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.faq_matrix = None
        self._load_and_fit()

    # ------------------------------------------------------------------
    def _load_and_fit(self):
        """Load FAQ data from disk and fit the TF-IDF vectorizer."""
        with open(self.faq_path, "r", encoding="utf-8") as f:
            self.faqs = json.load(f)

        if not self.faqs:
            raise ValueError("FAQ dataset is empty. Please add at least one FAQ entry.")

        processed_questions = [preprocess(item["question"]) for item in self.faqs]

        # Guard against an entirely empty vocabulary (e.g. all stopwords).
        if not any(q.strip() for q in processed_questions):
            processed_questions = [item["question"].lower() for item in self.faqs]

        self.vectorizer = TfidfVectorizer()
        self.faq_matrix = self.vectorizer.fit_transform(processed_questions)

    # ------------------------------------------------------------------
    def reload(self):
        """Reload the FAQ file and re-fit the vectorizer (e.g. after edits)."""
        self._load_and_fit()

    # ------------------------------------------------------------------
    def get_best_match(self, user_question: str) -> Tuple[Optional[Dict[str, str]], float]:
        """
        Return (best_matching_faq_dict_or_None, similarity_score).
        """
        if not user_question or not user_question.strip():
            return None, 0.0

        processed = preprocess(user_question)
        if not processed.strip():
            processed = user_question.lower()

        user_vec = self.vectorizer.transform([processed])
        similarities = cosine_similarity(user_vec, self.faq_matrix).flatten()

        best_idx = similarities.argmax()
        best_score = float(similarities[best_idx])

        if best_score < self.threshold:
            return None, best_score

        return self.faqs[best_idx], best_score

    # ------------------------------------------------------------------
    def get_response(self, user_question: str) -> Dict:
        """
        Public API used by the CLI / Flask app. Always returns a dict with:
          - answer: the chatbot's reply text
          - matched_question: the FAQ question that was matched (or None)
          - confidence: cosine similarity score (0..1)
          - matched: bool, whether a confident match was found
        """
        match, score = self.get_best_match(user_question)
        if match is None:
            return {
                "answer": FALLBACK_ANSWER,
                "matched_question": None,
                "confidence": round(score, 4),
                "matched": False,
            }
        return {
            "answer": match["answer"],
            "matched_question": match["question"],
            "confidence": round(score, 4),
            "matched": True,
        }

    # ------------------------------------------------------------------
    def top_matches(self, user_question: str, k: int = 3) -> List[Dict]:
        """Return the top-k FAQ matches with their similarity scores (useful for debugging/UI)."""
        processed = preprocess(user_question)
        if not processed.strip():
            processed = user_question.lower()

        user_vec = self.vectorizer.transform([processed])
        similarities = cosine_similarity(user_vec, self.faq_matrix).flatten()
        ranked_idx = similarities.argsort()[::-1][:k]

        return [
            {
                "question": self.faqs[i]["question"],
                "answer": self.faqs[i]["answer"],
                "score": round(float(similarities[i]), 4),
            }
            for i in ranked_idx
        ]


if __name__ == "__main__":
    bot = FAQChatbot()
    print(f"NLTK preprocessing active: {using_nltk()}")
    print("FAQ Chatbot ready. Type 'quit' to exit.\n")
    while True:
        try:
            q = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        if q.lower() in {"quit", "exit"}:
            print("Goodbye!")
            break
        result = bot.get_response(q)
        print(f"Bot: {result['answer']}  (confidence: {result['confidence']})\n")
