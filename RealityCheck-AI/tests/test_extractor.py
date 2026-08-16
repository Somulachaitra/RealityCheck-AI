from app.extractor import extract_facts


claim = "Students who use AI score 40% higher in exams."

evidence = """
A study of 84 university students compared students who used an AI
study assistant with students who did not. The AI group had an average
exam score of 78, while the non-AI group had an average score of 65.
The study lasted for 8 weeks and was conducted at one university.
"""


facts = extract_facts(claim, evidence)

print("\n========== EXTRACTOR TEST ==========")
print("Claimed percentage:", facts["claimed_percentage"])
print("Original value:", facts["original_value"])
print("New value:", facts["new_value"])
print("Sample size:", facts["sample_size"])
print("Duration:", facts["duration_weeks"], "weeks")