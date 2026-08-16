import json
import re
import ollama


MODEL_NAME = "gemma4:31b-cloud"


def extract_facts(claim: str, evidence: str) -> dict:
    prompt = f"""
You are a numerical fact extraction system.

CLAIM:
{claim}

EVIDENCE:
{evidence}

Extract the numerical facts needed to verify the claim.

Return ONLY valid JSON in exactly this structure:

{{
    "claimed_percentage": null,
    "original_value": null,
    "new_value": null,
    "sample_size": null,
    "duration_weeks": null
}}

Rules:
- claimed_percentage = percentage explicitly stated in the claim.
- original_value = original/baseline value from the evidence.
- new_value = new/current value from the evidence.
- sample_size = number of participants/students if present.
- duration_weeks = study duration if present.
- Do not invent numbers.
- Use null when information is missing.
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

    # Remove markdown code fences if the model adds them.
    result_text = re.sub(r"^```json\s*", "", result_text)
    result_text = re.sub(r"^```\s*", "", result_text)
    result_text = re.sub(r"\s*```$", "", result_text)

    try:
        return json.loads(result_text)

    except json.JSONDecodeError:
        raise ValueError(
            "The LLM returned invalid JSON:\n"
            + result_text
        )
