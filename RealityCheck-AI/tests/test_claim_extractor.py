from app.claim_extractor import extract_claims


document_text = """
RealityCheck Test Document

Students who use AI score 40% higher in exams.

A study of 84 university students compared an AI study group
with a non-AI group. The AI group scored 78 on average and
the non-AI group scored 65 on average.

The study lasted for 8 weeks.
"""


try:
    claims = extract_claims(document_text)

    print("\n========== CLAIM EXTRACTION TEST ==========")

    if not claims:
        print("No claims were extracted.")
    else:
        for index, claim in enumerate(claims, start=1):
            print(f"{index}. {claim}")

except Exception as error:
    print("\n❌ Claim extraction failed:")
    print(error)