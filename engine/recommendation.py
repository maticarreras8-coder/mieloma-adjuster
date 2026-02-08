def generate_recommendation(final_action, drug, advice=None):
    rec = {
        "drug": drug.name,
        "recommendation": final_action.get("action", "continue"),
        "details": final_action
    }
    if advice:
        rec["advice"] = advice
    return rec

