def build_response(domain, breach, trust_score):
    if trust_score < 50:
        level = "Low Trust"
    elif trust_score < 75:
        level = "Moderate Trust"
    else:
        level = "High Trust"

    return {
        "domain": domain,
        "trust_score": trust_score,
        "trust_level": level,
        "summary": breach["summary"],
        "what_went_wrong": breach["cause"],
        "data_exposed": breach["data_exposed"],
        "user_advice": breach["advice"],
        "year": breach["year"]
    }
