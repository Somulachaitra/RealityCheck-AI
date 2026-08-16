import json
import re
import ollama


MODEL_NAME = "gemma4:31b-cloud"


def check_evidence_boundary(claim: str, evidence: str) -> dict:
    """
    Determine what the evidence supports about the claim.

    The LLM handles semantic interpretation.
    Python handles numerical calculations separately.
    """

    prompt = f"""
You are an evidence boundary checker.

CLAIM:
{claim}

EVIDENCE:
{evidence}

Your task is to determine whether the evidence actually supports
the claim.

Important distinction:

1. A statement may APPEAR in the document.
2. That does NOT automatically mean the evidence SUPPORTS it.

Classify the relationship between the claim and evidence as:

- supported
- partially_supported
- contradicted
- not_enough_evidence

Classify evidence statements as:

1. explicit
   Directly stated in the evidence.

2. derived
   A logical relationship that can be inferred without inventing
   information.

3. unsupported
   A part of the claim that the evidence does not establish.

IMPORTANT RULES:

- Do NOT perform percentage calculations.
- Do NOT calculate numerical differences.
- Do NOT calculate ratios.
- Python handles arithmetic separately.
- Do not invent statistics.
- Do not invent p-values.
- Do not invent experiments.
- Do not claim statistical significance unless explicitly stated.
- Do not claim causation unless explicitly established.
- A claim appearing inside a document is NOT automatically supported.
- Evaluate whether the surrounding evidence actually supports the claim.
- Be conservative.

Return ONLY valid JSON:

{{
    "claim_support": "supported | partially_supported | contradicted | not_enough_evidence",
    "explicit_facts": [],
    "derived_facts": [],
    "unsupported_claims": [],
    "causal_claim_supported": false,
    "evidence_quality": "low | medium | high"
}}

Do not use markdown.
Do not use ```json.
Do not add explanations outside the JSON.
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
        result = json.loads(result_text)

    except json.JSONDecodeError as error:
        raise ValueError(
            "Evidence checker returned invalid JSON.\n"
            f"Raw response:\n{result_text}"
        ) from error

    result.setdefault(
        "claim_support",
        "not_enough_evidence"
    )

    result.setdefault(
        "explicit_facts",
        []
    )

    result.setdefault(
        "derived_facts",
        []
    )

    result.setdefault(
        "unsupported_claims",
        []
    )

    result.setdefault(
        "causal_claim_supported",
        False
    )

    result.setdefault(
        "evidence_quality",
        "low"
    )

    return result