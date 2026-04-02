from src.sentiment import infer_sentiment


def test_positive_sentiment_english():
    assert infer_sentiment("Great, this is very helpful, thank you!") == "positive"


def test_negative_sentiment_english():
    assert infer_sentiment("This is bad and not helpful at all.") == "negative"


def test_neutral_sentiment():
    assert infer_sentiment("Please explain product features.") == "neutral"


def test_positive_sentiment_hindi():
    assert infer_sentiment("बहुत अच्छा, धन्यवाद") == "positive"

