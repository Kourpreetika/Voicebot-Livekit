from src.language_detector import detect_language


def test_detect_hindi_devanagari():
    assert detect_language("नमस्ते, मुझे जानकारी चाहिए") == "hi"


def test_detect_english():
    assert detect_language("Hello, please explain features.") == "en"
