import json
import re

import ollama


MODEL_NAME = "gemma4:31b-cloud"


def extract_claims(document_text: str) -> list[str]:
    """
    Extract important factual or testable claims from a document.

    The LLM identifies claims from the supplied document.
    It must not invent information.
    """

    if not document_text or not document_text.strip():
        return []

    prompt = f"""
You are a claim extraction system.

DOCUMENT:
{document_text}

Find the most important factual or testable claims in the document.

A good claim:
- Makes a factual assertion.
- Could potentially be supported or contradicted by evidence.
- Is specific enough to verify.
- Is not just a question.
- Is not an opinion.
- Is not a heading.
- Is not merely background information.

Return ONLY valid JSON in exactly this format:

{{
    "claims": [
        "claim 1",
        "claim 2"
    ]
}}

Rules:
- Extract at most 10 important claims.
- Do not invent claims.
- Keep the wording close to the document.
- Remove duplicate claims.
- Do not add explanations.
- Do not use Markdown.
"""

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    result_text = response["message"]["content"].strip()

    # Remove Markdown code fences if the model adds them.
    result_text = re.sub(
        r"^```json\s*",
        "",
        result_text,
        flags=re.IGNORECASE
    )

    result_text = re.sub(
        r"^```\s*",
        "",
        result_text
    )

    result_text = re.sub(
        r"\s*```$",
        "",
        result_text
    )

    try:
        data = json.loads(result_text)

    except json.JSONDecodeError as error:
        raise ValueError(
            "Claim extractor returned invalid JSON.\n"
            f"Raw response:\n{result_text}"
        ) from error

    claims = data.get("claims", [])

    if not isinstance(claims, list):
        raise ValueError(
            "The extracted claims field is not a list."
        )

    cleaned_claims = []

    for claim in claims:
        if isinstance(claim, str):
            claim = claim.strip()

            if claim and claim not in cleaned_claims:
                cleaned_claims.append(claim)

    return cleaned_claims[:10]