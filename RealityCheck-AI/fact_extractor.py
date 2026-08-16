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
Extract only the numerical facts needed to check the claim.

CLAIM:
{claim}

EVIDENCE:
{evidence}

Return ONLY valid JSON in this exact structure:

{{
    "claimed_percentage": null,
    "evidence_values": [],
    "sample_size": null,
    "duration_weeks": null
}}

Rules:
- claimed_percentage should contain the percentage mentioned in the claim.
- evidence_values should contain the relevant numerical values from the evidence.
- sample_size should contain the number of students if present.
- duration_weeks should contain the study duration if present.
- Do not invent numbers.
- Use null when information is missing.
- Do not include any explanation.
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

    print("\n========== EXTRACTED FACTS ==========")
    print("Claimed percentage:", result["claimed_percentage"])
    print("Evidence values:", result["evidence_values"])
    print("Sample size:", result["sample_size"])
    print("Duration:", result["duration_weeks"], "weeks")

except json.JSONDecodeError:
    print("❌ Invalid JSON")
    print(result_text)