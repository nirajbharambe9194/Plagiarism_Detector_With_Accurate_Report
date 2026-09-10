import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def normalize_text(text):
    text = text.lower()
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def split_into_chunks(
    text,
    chunk_size=60,
    minimum_words=10
):
    """
    Break text into overlapping word chunks.
    """

    words = normalize_text(text).split()

    if not words:
        return []

    chunks = []

    step = max(
        1,
        chunk_size // 2
    )

    for start in range(
        0,
        len(words),
        step
    ):

        chunk = words[
            start:start + chunk_size
        ]

        if len(chunk) >= minimum_words:
            chunks.append(
                " ".join(chunk)
            )

    return chunks


def compare_documents(
    submitted_text,
    reference_documents
):
    """
    Calculate document-level TF-IDF cosine similarity.
    """

    if not submitted_text.strip():
        return []

    results = []

    for source_name, reference_text in reference_documents.items():

        if not reference_text.strip():
            continue

        documents = [
            submitted_text,
            reference_text
        ]

        try:

            vectorizer = TfidfVectorizer(
                ngram_range=(1, 3),
                stop_words="english"
            )

            matrix = vectorizer.fit_transform(
                documents
            )

            similarity = cosine_similarity(
                matrix[0:1],
                matrix[1:2]
            )[0][0]

            results.append({
                "source": source_name,
                "similarity": round(
                    float(similarity * 100),
                    2
                )
            })

        except ValueError:

            results.append({
                "source": source_name,
                "similarity": 0.0
            })

    results.sort(
        key=lambda x: x["similarity"],
        reverse=True
    )

    return results


def find_matching_passages(
    submitted_text,
    reference_documents,
    threshold=0.70,
    chunk_size=60
):
    """
    Find passages that are highly similar to
    passages in reference documents.
    """

    submitted_chunks = split_into_chunks(
        submitted_text,
        chunk_size=chunk_size
    )

    if not submitted_chunks:
        return []

    matches = []

    for source_name, reference_text in reference_documents.items():

        reference_chunks = split_into_chunks(
            reference_text,
            chunk_size=chunk_size
        )

        if not reference_chunks:
            continue

        corpus = (
            submitted_chunks +
            reference_chunks
        )

        try:

            vectorizer = TfidfVectorizer(
                ngram_range=(1, 3),
                stop_words="english"
            )

            matrix = vectorizer.fit_transform(
                corpus
            )

        except ValueError:
            continue

        submitted_matrix = matrix[
            :len(submitted_chunks)
        ]

        reference_matrix = matrix[
            len(submitted_chunks):
        ]

        similarities = cosine_similarity(
            submitted_matrix,
            reference_matrix
        )

        for index, row in enumerate(similarities):

            best_index = row.argmax()
            best_score = row[best_index]

            if best_score >= threshold:

                matches.append({
                    "source": source_name,
                    "similarity": round(
                        float(best_score * 100),
                        2
                    ),
                    "submitted_passage":
                        submitted_chunks[index],

                    "matched_passage":
                        reference_chunks[best_index]
                })

    matches.sort(
        key=lambda x: x["similarity"],
        reverse=True
    )

    return matches[:50]
