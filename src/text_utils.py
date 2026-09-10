import re
import statistics
from collections import Counter


def clean_text(text: str) -> str:
    """
    Basic text cleaning.
    """
    if not text:
        return ""

    text = text.replace("\x00", " ")
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Preserve paragraph breaks while cleaning spaces.
    paragraphs = []

    for paragraph in text.split("\n"):
        paragraph = re.sub(r"[ \t]+", " ", paragraph)
        paragraph = paragraph.strip()

        if paragraph:
            paragraphs.append(paragraph)

    return "\n\n".join(paragraphs)


def tokenize(text: str):
    """
    Extract alphabetic word tokens.
    """
    return re.findall(
        r"\b[a-zA-Z][a-zA-Z'-]*\b",
        text.lower()
    )


def split_sentences(text: str):
    """
    Simple sentence segmentation.
    """
    text = clean_text(text)

    if not text:
        return []

    sentences = re.split(
        r"(?<=[.!?])\s+",
        text.replace("\n", " ")
    )

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]


def split_paragraphs(text: str):
    text = clean_text(text)

    if not text:
        return []

    return [
        paragraph.strip()
        for paragraph in text.split("\n\n")
        if paragraph.strip()
    ]


def word_count(text: str) -> int:
    return len(tokenize(text))


def character_count(text: str) -> int:
    return len(text)


def sentence_count(text: str) -> int:
    return len(split_sentences(text))


def paragraph_count(text: str) -> int:
    return len(split_paragraphs(text))


def average_sentence_length(text: str) -> float:
    sentences = split_sentences(text)

    if not sentences:
        return 0.0

    lengths = [
        len(tokenize(sentence))
        for sentence in sentences
    ]

    return sum(lengths) / len(lengths)


def sentence_length_variation(text: str) -> float:
    sentences = split_sentences(text)

    if len(sentences) < 2:
        return 0.0

    lengths = [
        len(tokenize(sentence))
        for sentence in sentences
    ]

    return statistics.pstdev(lengths)


def lexical_diversity(text: str) -> float:
    tokens = tokenize(text)

    if not tokens:
        return 0.0

    return len(set(tokens)) / len(tokens)


def repetition_rate(text: str) -> float:
    tokens = tokenize(text)

    if not tokens:
        return 0.0

    counts = Counter(tokens)

    repeated_tokens = sum(
        count - 1
        for count in counts.values()
        if count > 1
    )

    return repeated_tokens / len(tokens)


def average_word_length(text: str) -> float:
    tokens = tokenize(text)

    if not tokens:
        return 0.0

    return sum(
        len(token)
        for token in tokens
    ) / len(tokens)


def punctuation_density(text: str) -> float:
    tokens = tokenize(text)

    if not tokens:
        return 0.0

    punctuation = len(
        re.findall(r"[,:;!?—–-]", text)
    )

    return punctuation / len(tokens)


def top_words(text: str, n=10):
    tokens = tokenize(text)

    stopwords = {
        "the", "a", "an", "and", "or", "but",
        "is", "are", "was", "were", "to", "of",
        "in", "on", "for", "with", "as", "by",
        "this", "that", "it", "from", "be",
        "has", "have", "had", "at", "which"
    }

    filtered = [
        token
        for token in tokens
        if token not in stopwords
    ]

    return Counter(filtered).most_common(n)
