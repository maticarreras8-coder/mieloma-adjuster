# Severidad: none < moderate < critical
SEVERITY_SCORE = {"none": 0, "moderate": 1, "critical": 2}

PRIORITY_ORDER = ["absolute", "special", "hepatic", "renal", "hematologic"]

def choose_action(results):
    """
    Choose ONE final action.
    Rule:
      1) Any override=True wins immediately.
      2) Otherwise, pick the highest severity.
      3) If tie, use PRIORITY_ORDER.
    """
    # 1) overrides
    for key in PRIORITY_ORDER:
        r = results.get(key)
        if r and r.get("override") is True:
            return r

    # 2) highest severity
    best = None
    best_score = -1
    best_priority = 999

    for i, key in enumerate(PRIORITY_ORDER):
        r = results.get(key)
        if not r:
            continue

        sev = r.get("severity", "none")
        score = SEVERITY_SCORE.get(sev, 0)

        if (score > best_score) or (score == best_score and i < best_priority):
            best = r
            best_score = score
            best_priority = i

    return best if best else {"action": "continue", "severity": "none"}


