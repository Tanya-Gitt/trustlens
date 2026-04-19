def generate_recommendations(trust_score, exposure_profile, score_breakdown):
    actions = []

    # Overall risk
    if trust_score < 40:
        actions.append("Avoid using this service for sensitive or financial data.")
    elif trust_score < 70:
        actions.append("Limit personal data shared with this service.")
    else:
        actions.append("Service appears relatively safe, maintain standard precautions.")

    # Exposure-based actions
    if exposure_profile["phishing_risk"]["level"] in ["MEDIUM", "HIGH"]:
        actions.append("Be alert for phishing emails and suspicious links.")

    if exposure_profile["credential_longevity_risk"]["level"] == "HIGH":
        actions.append("Change passwords associated with this service immediately.")

    if exposure_profile["identity_correlation_risk"]["level"] == "MEDIUM":
        actions.append("Avoid using the same email across multiple platforms.")

    # Score breakdown-driven advice
    if score_breakdown.get("encryption_failure", 0) < 0:
        actions.append("Do not store passwords or private data on this platform.")

    return list(dict.fromkeys(actions))  # remove duplicates
