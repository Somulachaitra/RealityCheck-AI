import json
import re
import ollama


# -----------------------------
# 1. Input
# -----------------------------

claim = "Students who use AI score 40% higher in exams."

evidence = """
A study of 84 university students compared students who used an AI
study assistant with students who did not. The AI group had an average
exam score of 78, while the non-AI group had an average score of 65.
The study lasted for 8 weeks and was conducted at one university.
"""


# -----------------------------
# 2. Ask the LLM
# -----------------------------

prompt = f"""
You are an evidence-based claim analysis system.

CLAIM:
{claim}

EVIDENCE:
{evidence}

Analyze whether the evidence supports the claim.

Return ONLY valid JSON:

{{
    "status": "supported | weakly_supported | unsupported | contradicted | uncertain",
    "confidence": 0,
    "reason": "short explanation"
}}

Rules:
- Do not invent evidence.
- Do not assume information that is not provided.
- Be careful with numerical claims.
- Be careful about correlation versus causation.
- confidence must be an integer from 0 to 100.
"""

response = ollama.chat(
    model="qwen2.5-coder:1.5b",
    messages=[
        {
            "role": "user",
            "content": prompt
        }
    ]
)

result_text = response["message"]["content"].strip()


# -----------------------------
# 3. Clean LLM response
# -----------------------------

result_text = re.sub(r"^```json\s*", "", result_text)
result_text = re.sub(r"^```\s*", "", result_text)
result_text = re.sub(r"\s*```$", "", result_text)


# -----------------------------
# 4. Parse LLM result
# -----------------------------

try:
    ai_result = json.loads(result_text)

except json.JSONDecodeError:
    print("❌ AI response was not valid JSON.")
    print(result_text)
    raise SystemExit


print("\n========== AI ANALYSIS ==========")
print("Status:", ai_result["status"])
print("Confidence:", ai_result["confidence"])
print("Reason:", ai_result["reason"])


# -----------------------------
# 5. Independent Python validation
# -----------------------------

ai_score = 78
non_ai_score = 65
claimed_percentage = 40

actual_percentage = (
    (ai_score - non_ai_score) / non_ai_score
) * 100

actual_percentage = round(actual_percentage, 2)

print("\n======= PYTHON VALIDATION =======")
print("Claimed increase:", claimed_percentage, "%")
print("Calculated increase:", actual_percentage, "%")


# -----------------------------
# 6. Compare claim vs evidence
# -----------------------------

difference = abs(
    claimed_percentage - actual_percentage
)

if difference > 5:

    print("⚠️ Numerical mismatch detected!")

    final_status = "contradicted"

    final_confidence = 90

    final_reason = (
        f"The evidence shows an increase of approximately "
        f"{actual_percentage}%, while the claim states "
        f"{claimed_percentage}%. The numerical value in the "
        f"claim does not match the evidence."
    )
else:

    print("✅ Numerical claim is approximately consistent.")

    final_status = ai_result["status"]
    final_confidence = ai_result["confidence"]
    final_reason = ai_result["reason"]


# -----------------------------
# 7. Final RealityCheck result
# -----------------------------

print("\n========== FINAL RESULT ==========")

print("Status:", final_status)
print("Confidence:", final_confidence)
print("Reason:", final_reason)