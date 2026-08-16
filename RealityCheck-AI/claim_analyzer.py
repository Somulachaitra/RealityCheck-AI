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
You are an evidence-based claim analysis system.

Your task is to determine whether the provided evidence supports the claim.

CLAIM:
{claim}

EVIDENCE:
{evidence}

Analyze the relationship between the claim and the evidence.

Use exactly one status:
- supported
- weakly_supported
- unsupported
- contradicted
- uncertain

Important rules:
1. Do not invent information.
2. Use only the provided evidence.
3. Check whether the numbers and wording in the claim actually match the evidence.
4. Be careful about confusing correlation with causation.
5. If the evidence is insufficient, use "uncertain".

Return ONLY valid JSON:

{{
  "status": "supported | weakly_supported | unsupported | contradicted | uncertain",
  "confidence": 0,
  "reason": "short explanation",
  "evidence_used": "specific part of the evidence used"
}}

confidence must be an integer from 0 to 100.
Do not use markdown.
Do not use ```json.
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

print("RAW AI RESPONSE:")
print(result_text)

# Remove markdown code fences if the model adds them
result_text = re.sub(r"^```json\s*", "", result_text)
result_text = re.sub(r"^```\s*", "", result_text)
result_text = re.sub(r"\s*```$", "", result_text)

print("\nCLEANED RESPONSE:")
print(result_text)

try:
    result = json.loads(result_text)

    print("\nPARSED RESULT:")
    print("Status:", result["status"])
    print("Confidence:", result["confidence"])
    print("Reason:", result["reason"])
    print("Evidence used:", result["evidence_used"])

except json.JSONDecodeError as error:
    print("\nJSON parsing failed:", error)