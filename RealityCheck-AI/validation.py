def percentage_difference(original, new):
    return ((new - original) / original) * 100


ai_score = 78
non_ai_score = 65
claimed_percentage = 40

calculated_percentage = percentage_difference(
    non_ai_score,
    ai_score
)

print("Claimed increase:", claimed_percentage, "%")
print("Actual increase:", round(calculated_percentage, 2), "%")

difference = abs(claimed_percentage - calculated_percentage)

if difference > 5:
    print("⚠️ Numerical mismatch detected!")
else:
    print("✅ Numerical claim is approximately consistent.")