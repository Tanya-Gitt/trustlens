def build_exposure_profile(breach):
    exposures = {}

    if "passwords" in breach.get("data_exposed", []) or "password hints" in breach.get("data_exposed", []):
        exposures["password_reuse_risk"] = {
            "level": "HIGH",
            "reason": "Credential-related data was exposed in a past incident."
        }
    else:
        exposures["password_reuse_risk"] = {
            "level": "LOW",
            "reason": "No credential-related data exposure found."
        }

    if "Emails" in breach.get("data_exposed", []) or "emails" in breach.get("data_exposed", []):
        exposures["identity_correlation_risk"] = {
            "level": "MEDIUM",
            "reason": "Email addresses can be linked across multiple services."
        }
        exposures["phishing_risk"] = {
            "level": "MEDIUM",
            "reason": "Exposed emails increase likelihood of targeted phishing."
        }
    else:
        exposures["identity_correlation_risk"] = {
            "level": "LOW",
            "reason": "No direct identity linkage signals found."
        }
        exposures["phishing_risk"] = {
            "level": "LOW",
            "reason": "No email exposure detected."
        }

    if breach.get("cause") == "Weak encryption":
        exposures["credential_longevity_risk"] = {
            "level": "HIGH",
            "reason": "Weak encryption increases long-term credential viability."
        }
    else:
        exposures["credential_longevity_risk"] = {
            "level": "LOW",
            "reason": "No evidence of encryption failure."
        }

    if "financial data" in breach.get("data_exposed", []):
        exposures["financial_data_risk"] = {
            "level": "HIGH",
            "reason": "Financial information was exposed."
        }
    else:
        exposures["financial_data_risk"] = {
            "level": "LOW",
            "reason": "No financial data exposure reported."
        }

    return exposures


def build_score_breakdown(breach, years_since):
    breakdown = {}

    # Breach history
    if breach.get("breach_count", 0) > 0:
        breakdown["breach_history"] = -25
    else:
        breakdown["breach_history"] = +10

    # Data sensitivity
    sensitivity = breach.get("data_sensitivity", 1)
    breakdown["data_sensitivity"] = -5 * sensitivity

    # Encryption failure
    if breach.get("cause") == "Weak encryption":
        breakdown["encryption_failure"] = -15
    else:
        breakdown["encryption_failure"] = 0

    # Time since incident
    if years_since >= 10:
        breakdown["time_since_incident"] = +10
    elif years_since >= 5:
        breakdown["time_since_incident"] = +5
    else:
        breakdown["time_since_incident"] = -5

    return breakdown
