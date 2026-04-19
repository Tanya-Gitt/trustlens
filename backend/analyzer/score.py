from datetime import datetime

BASE_SCORE = 93

def compute_base_score(breach):
    score = 100

    # Breach history
    if breach.get("year"):
        score -= 20

    # Credential exposure
    credential_keywords = ["password", "hash", "credential", "password hints"]
    if any(k.lower() in " ".join(breach.get("data_exposed", [])).lower() for k in credential_keywords):
        score -= 20

    # Weak encryption
    if "weak encryption" in breach.get("cause", "").lower():
        score -= 15

    # Sensitive data
    sensitive_keywords = ["email", "phone", "dob", "address"]
    if any(k.lower() in " ".join(breach.get("data_exposed", [])).lower() for k in sensitive_keywords):
        score -= 15

    # Multiple incidents
    if breach.get("multiple_incidents"):
        score -= 10

    return max(score, 30)

def compute_years_since(year):
    if not year:
        return 0
    return max(0, datetime.now().year - year)

def build_score_breakdown(breach, years_since):
    breakdown = {}

    if breach.get("has_breach"):
        breakdown["breach_history"] = -25

    if breach.get("encryption_failed"):
        breakdown["encryption_failure"] = -15

    if breach.get("data_sensitivity", 0) >= 2:
        breakdown["data_sensitivity"] = -15

    if years_since >= 10:
        breakdown["time_since_incident"] = +10

    return breakdown

def compute_trust_score(base, breakdown):
    total_adjustment = sum(breakdown.values())
    final = max(0, min(100, base + total_adjustment))
    return final, total_adjustment
