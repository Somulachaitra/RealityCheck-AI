from app.engine import analyze_claim


def get_evidence():
    print("\nEnter the evidence.")
    print("Type END on a new line when finished:")

    lines = []

    while True:
        line = input()

        if line.strip().upper() == "END":
            break

        lines.append(line)

    return "\n".join(lines)


def main():
    print("\n==============================")
    print("       REALITYCHECK AI")
    print("==============================")

    claim = input("\nEnter the claim:\n> ").strip()

    if not claim:
        print("❌ Claim cannot be empty.")
        return

    evidence = get_evidence()

    if not evidence.strip():
        print("❌ Evidence cannot be empty.")
        return

    try:
        result = analyze_claim(
            claim,
            evidence
        )

        facts = result["facts"]
        validation = result["validation"]

        print("\n========== EXTRACTED FACTS ==========")

        print(
            "Claimed percentage:",
            facts["claimed_percentage"]
        )

        print(
            "Original value:",
            facts["original_value"]
        )

        print(
            "New value:",
            facts["new_value"]
        )

        print(
            "Sample size:",
            facts["sample_size"]
        )

        print(
            "Duration:",
            facts["duration_weeks"],
            "weeks"
        )

        print("\n========== REALITYCHECK RESULT ==========")

        print(
            "Status:",
            validation["status"]
        )

        print(
            "Claimed:",
            validation["claimed_percentage"],
            "%"
        )

        print(
            "Actual:",
            validation["actual_percentage"],
            "%"
        )

        print(
            "Difference:",
            validation["difference"],
            "percentage points"
        )

        print(
            "Message:",
            validation["message"]
        )

    except Exception as error:
        print("\n❌ Something went wrong:")
        print(error)


if __name__ == "__main__":
    main()