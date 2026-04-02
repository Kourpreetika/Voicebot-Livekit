from src.language_detector import detect_language


def test_detect_english():
    assert detect_language("Hello, how are you?") == "en"


def test_detect_hindi_devanagari():
    # Devanagari script should strongly map to Hindi.
    assert detect_language("नमस्ते, आपका स्वागत है") == "hi"


def test_detect_und_for_too_short():
    assert detect_language("hi") in {"und", "en"}

