def normalize_breach(raw):
    return {
        "has_breach": raw.get("year") is not None,
        "year": raw.get("year"),
        "data_sensitivity": raw.get("data_sensitivity", 0),  # 0–3
        "encryption_failed": raw.get("cause") == "Weak encryption",
        "data_exposed": raw.get("data_exposed", []),
        "summary": raw.get("summary", ""),
    }
