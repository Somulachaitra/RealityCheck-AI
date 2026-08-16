import json
import re
import ollama


# -----------------------------------------
# 1. Get input from the user
# -----------------------------------------

claim = input("\nEnter the claim:\n> ").strip()

print("\nEnter the evidence.")
print("Type END on a new line when finished:")

evidence_lines = []

while True:
    line = input()

    if line.strip().upper() == "END":
        break

    evidence_lines.append(line)

evidence = "\n".join(evidence_lines)


# -----------------------------------------
# 2. Extract numerical facts using AI
# -----------------------------------------

prompt = f"""
You are a numerical fact extraction system.

CLAIM:
{claim}

EVIDENCE:
{evidence}

Extract only numerical facts needed to verify the claim.

Return ONLY valid JSON:

{{
    "claimed_percentage": null,
    "evidence_values": [],
    "sample_size": null,
    "duration_weeks": null
}}

Rules:
- claimed_percentage = percentage explicitly stated in the claim.
- evidence_values = relevant numerical values from the evidence.
- sample_size = sample size if present.
- duration_weeks = study duration if present.
- Do not invent numbers.
- Use null when information is missing.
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

# Remove markdown code fences
result_text = re.sub(r"^```json\s*", "", result_text)
result_text = re.sub(r"^```\s*", "", result_text)
result_text = re.sub(r"\s*```$", "", result_text)


# -----------------------------------------
# 3. Parse AI result
# -----------------------------------------

try:
    facts = json.loads(result_text)

except json.JSONDecodeError:
    print("\n❌ The AI returned invalid JSON.")
    print(result_text)
    raise SystemExit


# -----------------------------------------
# 4. Display extracted facts
# -----------------------------------------

print("\n========== EXTRACTED FACTS ==========")

claimed_percentage = facts["claimed_percentage"]
evidence_values = facts["evidence_values"]
sample_size = facts["sample_size"]
duration_weeks = facts["duration_weeks"]

print("Claimed percentage:", claimed_percentage)
print("Evidence values:", evidence_values)
print("Sample size:", sample_size)
print("Duration:", duration_weeks, "weeks")


# -----------------------------------------
# 5. Validate numerical claim
# -----------------------------------------

print("\n========== NUMERICAL VALIDATION ==========")

final_status = "uncertain"

if (
    claimed_percentage is not None
    and isinstance(evidence_values, list)
    and len(evidence_values) >= 2
):

    new_value = evidence_values[0]
    original_value = evidence_values[1]

    if original_value != 0:

        actual_percentage = (
            (new_value - original_value)
            / original_value
        ) * 100

        actual_percentage = round(actual_percentage, 2)

        print("Claimed increase:", claimed_percentage, "%")
        print("Calculated increase:", actual_percentage, "%")

        difference = abs(
            claimed_percentage - actual_percentage
        )

        if difference > 5:
            print("⚠️ Numerical mismatch detected.")
            final_status = "contradicted"
        else:
            print("✅ Numerical claim is approximately consistent.")
            final_status = "numerically_consistent"

    else:
        print("⚠️ Cannot calculate percentage from zero.")

else:
    print("⚠️ Not enough numerical information.")


# -----------------------------------------
# 6. Final result
# -----------------------------------------

print("\n========== REALITYCHECK RESULT ==========")

print("Status:", final_status)

if "actual_percentage" in locals():
    print("Claimed:", claimed_percentage, "%")
    print("Actual:", actual_percentage, "%")

if sample_size is not None:
    print("Sample size:", sample_size)

if duration_weeks is not None:
    print("Duration:", duration_weeks, "weeks")