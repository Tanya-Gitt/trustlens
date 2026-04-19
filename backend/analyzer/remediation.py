def remediation_score(breach):
    score = 0

    actions = breach.get("post_breach_actions", [])

    if "fast_disclosure" in actions:
        score += 5
    if "password_reset" in actions:
        score += 5
    if "encryption_upgrade" in actions:
        score += 7
    if "bug_bounty" in actions:
        score += 5
    if "security_audit" in actions:
        score += 5
    if "clean_record_5y" in actions:
        score += 3

    return min(score, 30)
