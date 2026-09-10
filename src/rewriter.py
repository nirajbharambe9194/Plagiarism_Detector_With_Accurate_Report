import requests


OLLAMA_URL = "http://localhost:11434/api/generate"


def rewrite_with_ollama(
    text,
    style="Natural academic",
    model="llama3.1"
):

    if not text.strip():
        return ""

    style_instructions = {
        "Natural academic":
            "Use clear, natural academic prose with varied sentence structure.",

        "Professional":
            "Use polished professional language while remaining natural.",

        "Clear and concise":
            "Make the writing concise, direct, and easy to understand.",

        "Conversational":
            "Use natural conversational language while preserving accuracy.",

        "Simple English":
            "Use clear, accessible English and avoid unnecessarily complex wording.",
    }

    instruction = style_instructions.get(
        style,
        style_instructions["Natural academic"]
    )

    prompt = f"""
Rewrite the following text for clarity, naturalness,
readability, and original expression.

Style:
{instruction}

Preserve:
- factual meaning
- important numbers
- technical terminology
- citations
- references
- names
- important claims

Do not:
- invent information
- invent citations
- remove important evidence
- change the meaning
- claim that the resulting text was written by a human
- deliberately manipulate or evade AI detection systems

Return only the rewritten text.

TEXT:
{text}
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.7
            }
        },
        timeout=180
    )

    response.raise_for_status()

    data = response.json()

    return data.get(
        "response",
        ""
    ).strip()


def ollama_available():

    try:

        response = requests.get(
            "http://localhost:11434/api/tags",
            timeout=3
        )

        return response.ok

    except requests.RequestException:
        return False
