from app.extractor import extract_facts
from app.validator import validate_percentage_claim
from app.evidence import check_evidence_boundary


def reconcile_claim_support(
    llm_support: str,
    numerical_status: str
) -> str:
    """
    Combine semantic evidence analysis with deterministic
    numerical validation.

    When Python detects a numerical contradiction,
    that result takes priority.
    """

    if numerical_status == "contradicted":
        return "contradicted"

    if numerical_status == "consistent":
        if llm_support == "contradicted":
            return "partially_supported"

        return llm_support

    return llm_support


def analyze_claim(claim: str, evidence: str) -> dict:
    """
    Complete RealityCheck analysis pipeline.

    1. Extract facts using the LLM.
    2. Independently validate numbers using Python.
    3. Analyze semantic evidence boundaries.
    4. Reconcile the results.
    """

    facts = extract_facts(
        claim,
        evidence
    )

    validation = validate_percentage_claim(
        claimed_percentage=facts["claimed_percentage"],
        original_value=facts["original_value"],
        new_value=facts["new_value"]
    )

    evidence_analysis = check_evidence_boundary(
        claim,
        evidence
    )

    final_support = reconcile_claim_support(
        llm_support=evidence_analysis.get(
            "claim_support",
            "not_enough_evidence"
        ),
        numerical_status=validation["status"]
    )

    evidence_analysis["claim_support"] = final_support

    # Make contradictory numerical claims explicit.
    if validation["status"] == "contradicted":
        evidence_analysis["unsupported_claims"] = [
            claim
        ]

        evidence_analysis["derived_facts"] = [
            item
            for item in evidence_analysis.get(
                "derived_facts",
                []
            )
            if "%"
            not in item
        ]

    return {
        "claim": claim,
        "evidence": evidence,
        "facts": facts,
        "validation": validation,
        "evidence_analysis": evidence_analysis
    }