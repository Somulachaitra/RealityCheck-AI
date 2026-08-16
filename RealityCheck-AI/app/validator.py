def to_float(value):
    """
    Convert an LLM-provided value into a float.

    Handles:
    - int
    - float
    - numeric strings such as "40"
    - strings such as "40%"
    """

    if value is None:
        return None

    if isinstance(value, (int, float)):
        return float(value)

    if isinstance(value, str):
        cleaned = value.strip().replace("%", "")

        try:
            return float(cleaned)
        except ValueError:
            return None

    return None


def calculate_percentage_change(
    original_value,
    new_value
):
    """
    Calculate percentage change from original to new value.
    """

    original_value = to_float(original_value)
    new_value = to_float(new_value)

    if original_value is None or new_value is None:
        raise ValueError(
            "Original and new values must be numeric."
        )

    if original_value == 0:
        raise ValueError(
            "Original value cannot be zero."
        )

    return round(
        ((new_value - original_value) / original_value) * 100,
        2
    )


def validate_percentage_claim(
    claimed_percentage,
    original_value,
    new_value
):
    """
    Compare the claimed percentage with the percentage
    calculated independently by Python.
    """

    claimed_percentage = to_float(
        claimed_percentage
    )

    original_value = to_float(
        original_value
    )

    new_value = to_float(
        new_value
    )

    # Not enough numerical information.
    if (
        claimed_percentage is None
        or original_value is None
        or new_value is None
    ):
        return {
            "status": "uncertain",
            "claimed_percentage": claimed_percentage,
            "actual_percentage": None,
            "difference": None,
            "message": (
                "Not enough numerical information "
                "was available to validate the claim."
            )
        }

    actual_percentage = calculate_percentage_change(
        original_value,
        new_value
    )

    difference = round(
        abs(
            claimed_percentage -
            actual_percentage
        ),
        2
    )

    # Allow a small rounding tolerance.
    tolerance = 5.0

    if difference > tolerance:
        status = "contradicted"

        message = (
            f"The claim states "
            f"{claimed_percentage:g}%, "
            f"but the evidence indicates "
            f"{actual_percentage:g}%."
        )

    else:
        status = "consistent"

        message = (
            f"The claim states "
            f"{claimed_percentage:g}%, "
            f"and the evidence indicates "
            f"approximately "
            f"{actual_percentage:g}%."
        )

    return {
        "status": status,
        "claimed_percentage": claimed_percentage,
        "actual_percentage": actual_percentage,
        "difference": difference,
        "message": message
    }