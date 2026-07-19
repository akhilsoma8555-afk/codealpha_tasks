"""
cli.py
------
Simple command-line interface for the FAQ chatbot (no Flask/browser needed).

Run with:  python3 cli.py
"""

from chatbot import FAQChatbot
from nlp_utils import using_nltk


def main():
    bot = FAQChatbot()
    print("=" * 60)
    print(" FAQ Chatbot (CLI mode)")
    print(f" Preprocessing backend: {'NLTK' if using_nltk() else 'built-in fallback tokenizer'}")
    print(f" Loaded {len(bot.faqs)} FAQs")
    print(" Type your question, or 'quit' / 'exit' to stop.")
    print("=" * 60)

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if user_input.lower() in {"quit", "exit"}:
            print("Goodbye!")
            break
        if not user_input:
            continue

        result = bot.get_response(user_input)
        print(f"Bot: {result['answer']}")
        if result["matched"]:
            print(f"     (matched: \"{result['matched_question']}\", confidence: {result['confidence']})")
        else:
            print(f"     (best confidence was only {result['confidence']}, below threshold)")


if __name__ == "__main__":
    main()
