from app.engine import analyze_claim


claim = "Students who use AI score 40% higher in exams."

evidence = """
A study of 84 university students compared students who used an AI
study assistant with students who did not. The AI group had an average
exam score of 78, while the non-AI group had an average score of 65.
The study lasted for 8 weeks and was conducted at one university.
"""


result = analyze_claim(
    claim,
    evidence
)

print("\n========== ENGINE TEST ==========")

print("\nExtracted facts:")
print(result["facts"])

print("\nValidation:")
print(result["validation"])

print("\nEvidence analysis:")
print(
    "Claim support:",
    result["evidence_analysis"]["claim_support"]
)

print("\nExplicit facts:")
for item in result["evidence_analysis"]["explicit_facts"]:
    print("-", item)

print("\nDerived facts:")
for item in result["evidence_analysis"]["derived_facts"]:
    print("-", item)

print("\nUnsupported claims:")
for item in result["evidence_analysis"]["unsupported_claims"]:
    print("-", item)

print(
    "\nCausal claim supported:",
    result["evidence_analysis"]["causal_claim_supported"]
)

print(
    "Evidence quality:",
    result["evidence_analysis"]["evidence_quality"]
)