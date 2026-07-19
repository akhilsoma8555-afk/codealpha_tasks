"""
test_chatbot.py
----------------
Quick sanity tests for the FAQ matching engine. Run with:
    python3 test_chatbot.py
"""

from chatbot import FAQChatbot


def run_tests():
    bot = FAQChatbot()
    passed = 0
    failed = 0

    cases = [
        ("How long will shipping take?", "How long does shipping take?"),
        ("What's your return policy?", "What is your return policy?"),
        ("How do I reset my password?", "How do I reset my password?"),
        ("Can I track my package?", "How can I track my order?"),
        ("Do you ship internationally?", "Do you offer international shipping?"),
    ]

    for query, expected_question in cases:
        result = bot.get_response(query)
        ok = result["matched"] and result["matched_question"] == expected_question
        status = "PASS" if ok else "FAIL"
        if ok:
            passed += 1
        else:
            failed += 1
        print(f"[{status}] '{query}' -> matched: {result['matched_question']} (expected: {expected_question}), confidence={result['confidence']}")

    # Test that clearly unrelated input falls back gracefully
    fallback_result = bot.get_response("purple elephants dance sideways")
    fallback_ok = not fallback_result["matched"]
    print(f"[{'PASS' if fallback_ok else 'FAIL'}] Unrelated input correctly falls back: {fallback_ok}")
    if fallback_ok:
        passed += 1
    else:
        failed += 1

    # Test empty input doesn't crash
    empty_result = bot.get_response("")
    empty_ok = not empty_result["matched"]
    print(f"[{'PASS' if empty_ok else 'FAIL'}] Empty input handled without crash: {empty_ok}")
    if empty_ok:
        passed += 1
    else:
        failed += 1

    print(f"\n{passed} passed, {failed} failed out of {passed + failed}")
    return failed == 0


if __name__ == "__main__":
    success = run_tests()
    exit(0 if success else 1)
