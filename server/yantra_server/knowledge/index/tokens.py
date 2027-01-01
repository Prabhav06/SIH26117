"""Industrial tag tokenisation shared by both search backends."""

import re

TAG_RE = re.compile(r"[A-Za-z]{1,4}-?\d{2,5}[A-Za-z]?|\d+\"|[A-Za-z0-9]+")


def tokenize(text: str) -> list[str]:
    """Lowercased tokens that keep tag-like runs whole and also split around hyphens."""
    tokens: list[str] = []
    for match in TAG_RE.findall(text):
        low = match.lower()
        tokens.append(low)
        if "-" in low:
            tokens.extend(part for part in low.split("-") if part)
    return tokens
