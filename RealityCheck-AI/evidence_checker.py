import json
import re
import ollama

claim = "Students who use AI score 40% higher in exams."

evidence = """
A study of 84 university students compared students who used an AI
study assistant with students who did not. The AI group had an average
exam score of 78, while the non-AI group had an average score of 65.
The study lasted for 8 weeks and was conducted at one university.
"""

prompt = f"""
You are an evidence boundary checker.

CLAIM:
{claim}

EVIDENCE:
{evidence}

Your job is NOT to decide whether the claim is true.

Instead, determine exactly what the evidence supports.

For every important statement, classify it as one of:

- EXPLICIT: directly stated in the evidence
- DERIVED: can be calculated directly from the evidence
- INFERRED: requires interpretation that is not explicitly stated
- UNSUPPORTED: not present in the evidence

Important rules:
- Never invent a p-value.
- Never invent statistical significance.
- Never claim causation unless the evidence explicitly establishes it.
- Do not treat an inference as a fact.
- Do not calculate numbers incorrectly.

Return ONLY valid JSON:

{{
  "explicit_facts": [],
  "derived_facts": [],
  "unsupported_claims": [],
  "causal_claim_supported": false,
  "overall_evidence_quality": "low | medium | high"
}}
"""

response = ollama.chat(
    model="gemma4:31b-cloud",
    messages=[
        {
            "role": "user",
            "content": prompt
        }
    ]
)

result_text = response["message"]["content"].strip()

# Remove markdown code fences if the model adds them
result_text = re.sub(r"^```json\s*", "", result_text)
result_text = re.sub(r"^```\s*", "", result_text)
result_text = re.sub(r"\s*```$", "", result_text)

try:
    result = json.loads(result_text)

    print("\n========== EVIDENCE BOUNDARY CHECK ==========")

    print("\nExplicit facts:")
    for item in result["explicit_facts"]:
        print("-", item)

    print("\nDerived facts:")
    for item in result["derived_facts"]:
        print("-", item)

    print("\nUnsupported claims:")
    for item in result["unsupported_claims"]:
        print("-", item)

    print(
        "\nCausal claim supported:",
        result["causal_claim_supported"]
    )

    print(
        "Overall evidence quality:",
        result["overall_evidence_quality"]
    )

except json.JSONDecodeError:
    print("❌ Invalid JSON returned by the model.")
    print(result_text)