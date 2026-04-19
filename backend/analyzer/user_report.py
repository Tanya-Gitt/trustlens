def user_tone(breach):
    """Determine emotional tone for user guidance"""
    if breach.get("has_breach"):
        return "Caution advised. Follow the recommendations carefully to protect your account."
    return "No immediate action required. Standard security practices are sufficient."


def build_user_report(breach, exposure_profile):
    """Build user-level impact assessment (for affected individuals)"""
    
    risks = []

    # Phishing risk
    if exposure_profile.get("phishing_risk", {}).get("level") != "LOW":
        risks.append({
            "risk": "Phishing",
            "severity": exposure_profile["phishing_risk"]["level"],
            "action": "Be alert for emails pretending to be from this company. Verify sender addresses carefully."
        })

    # Credential takeover risk
    if exposure_profile.get("credential_longevity_risk", {}).get("level") == "HIGH":
        risks.append({
            "risk": "Account Takeover",
            "severity": "HIGH",
            "action": "Change your password for this service immediately if you haven't already."
        })

    # Identity correlation risk
    if exposure_profile.get("identity_correlation_risk", {}).get("level") != "LOW":
        risks.append({
            "risk": "Identity Correlation",
            "severity": exposure_profile["identity_correlation_risk"]["level"],
            "action": "Your email may be linked across multiple services. Consider using separate emails for different platforms."
        })

    # Financial data risk
    if exposure_profile.get("financial_data_risk", {}).get("level") == "HIGH":
        risks.append({
            "risk": "Financial Fraud",
            "severity": "HIGH",
            "action": "Monitor your financial accounts and credit reports for suspicious activity."
        })

    return {
        "data_exposed": breach.get("data_exposed", []),
        "personal_risks": risks,
        "recommendations": breach.get("advice", []),
        "guidance": user_tone(breach),
    }
