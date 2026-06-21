def to_title_case(sentence: str) -> str:
    """Return sentence with the first letter of every space-separated word capitalized."""
    return " ".join(
        word[:1].upper() + word[1:].lower()
        for word in sentence.split(" ")
    )
