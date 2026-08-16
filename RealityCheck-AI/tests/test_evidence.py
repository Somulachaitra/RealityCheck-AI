from app.evidence import check_evidence_boundary


claim = "Students who use AI score 40% higher in exams."

evidence = """
A study of 84 university students compared students who used an AI
study assistant with students who did not. The AI group had an average
exam score of 78, while the non-AI group had an average score of 65.
The study lasted for 8 weeks and was conducted at one university.
"""


result = check_evidence_boundary(
    claim,
    evidence
)

print("\n========== EVIDENCE BOUNDARY TEST ==========")

print(
    "\nClaim support:",
    result["claim_support"]
)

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
    "Evidence quality:",
    result["evidence_quality"]
)