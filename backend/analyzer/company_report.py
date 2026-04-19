def classify_trust(score):
    if score >= 80:
        return "LOW RISK"
    if score >= 50:
        return "MODERATE RISK"
    return "HIGH RISK"


def confidence_level(breach):
    return "HIGH" if breach.get("has_breach") else "MEDIUM"


def build_company_report(breach, years_since):
    """Build company-level trust assessment (for investors, regulators, enterprises)"""
    
    # Get scoring components
    base_score = breach.get("base_score", 60)
    breakdown = breach.get("score_breakdown", {})
    remediation = breach.get("remediation_score", 0)
    
    # Compute final score
    adjusted_base = base_score + remediation
    total_adjustment = sum(breakdown.values())
    trust_score = max(20, min(100, adjusted_base + total_adjustment))
    
    return {
        "base_score": base_score,
        "remediation_score": remediation,
        "trust_score": trust_score,
        "trust_level": classify_trust(trust_score),
        "score_breakdown": breakdown,
        "score_formula": f"{base_score} + {remediation} + ({total_adjustment}) = {trust_score}",
        "confidence": confidence_level(breach),
        "summary": breach.get("summary"),
        "year": breach.get("year"),
        "remediation_actions": breach.get("post_breach_actions", []),
        "what_went_wrong": breach.get("cause"),
    }
