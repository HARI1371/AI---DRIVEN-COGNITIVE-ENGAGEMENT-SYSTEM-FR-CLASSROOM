def detect_sentiment(text):

    negative_words = [
        "stress",
        "pressure",
        "fear",
        "nervous",
        "anxiety",
        "worried"
    ]

    text = text.lower()

    for word in negative_words:
        if word in text:
            return "negative"

    return "neutral"