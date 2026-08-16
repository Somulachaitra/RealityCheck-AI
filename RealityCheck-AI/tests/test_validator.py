from app.validator import validate_percentage_claim


result = validate_percentage_claim(
    claimed_percentage=40,
    original_value=65,
    new_value=78
)

print("\n========== VALIDATOR TEST ==========")
print("Status:", result["status"])
print("Claimed:", result["claimed_percentage"], "%")
print("Actual:", result["actual_percentage"], "%")
print("Difference:", result["difference"], "percentage points")
print("Message:", result["message"])