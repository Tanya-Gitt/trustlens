BASE_TRUST_SCORE = 93

from analyzer.schema import normalize_breach

def get_breach_info(domain):
    if "adobe" in domain:
        breach = {
            "has_breach": True,
            "encryption_failed": True,
            "data_sensitivity": 3,
            "year": 2013,
            "cause": "Weak encryption",
            "summary": "This company has a history of serious data exposure.",
            "data_exposed": [
                "Emails",
                "Password hints"
            ],
            "post_breach_actions": [
                "fast_disclosure",
                "password_reset",
                "encryption_upgrade",
                "security_audit"
            ],
            "advice": [
                "Avoid reusing passwords",
                "Enable two-factor authentication",
                "Be cautious with sensitive data"
            ]
        }
        return breach

    # DEFAULT — ALWAYS COMPLETE
    breach = {
        "has_breach": False,
        "encryption_failed": False,
        "data_sensitivity": 1,
        "year": 2025,
        "cause": "No public breach found",
        "summary": "No known public data breaches.",
        "data_exposed": [],
        "post_breach_actions": [],
        "advice": [
            "Use strong unique passwords",
            "Enable two-factor authentication"
        ]
    }
    return breach
