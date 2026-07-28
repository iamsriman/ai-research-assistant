import re


def clean_text(text: str) -> str:
    if not text:
        return ""

    # Replace repeated whitespace with single spaces
    text = re.sub(r"\s+", " ", text)

    return text.strip()