"""
test_translator.py
-------------------
Sanity tests for the translation engine. These pass in any environment
(with or without internet/API keys) since the engine always falls back
gracefully. Run with:  python3 test_translator.py
"""

from translator import translate_text


def run_tests():
    passed = 0
    failed = 0

    def check(name, condition):
        nonlocal passed, failed
        status = "PASS" if condition else "FAIL"
        print(f"[{status}] {name}")
        if condition:
            passed += 1
        else:
            failed += 1

    # Empty input should not crash and should return an empty result.
    r = translate_text("", "en", "es")
    check("Empty input handled without crash", r["translated_text"] == "")

    # A normal request should always return a non-empty result and a provider name.
    r = translate_text("Hello", "en", "es")
    check("Non-empty translation returned", bool(r["translated_text"]))
    check("Provider name is reported", bool(r.get("provider")))

    # Every response includes the is_offline_demo flag (bool)
    r = translate_text("Thank you", "en", "fr")
    check("is_offline_demo flag present", isinstance(r.get("is_offline_demo"), bool))

    # Whitespace-only input is treated as empty
    r = translate_text("   ", "en", "es")
    check("Whitespace-only input treated as empty", r["translated_text"] == "")

    # Unusual/unsupported target in fully-offline environments should not raise
    try:
        r = translate_text("Hello world", "en", "sw")
        ok = True
    except Exception:
        ok = False
    check("Unusual target language doesn't raise", ok)

    print(f"\n{passed} passed, {failed} failed out of {passed + failed}")
    return failed == 0


if __name__ == "__main__":
    success = run_tests()
    exit(0 if success else 1)
