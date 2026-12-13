def make_recommendation(lead, prediction):
    """Transparent rule-based follow-up suggestions for the demo."""
    notes = []
    if lead["requested_callback"]:
        notes.append("They requested a callback, so respond promptly.")
    if lead["days_since_contact"] >= 7:
        notes.append("There has been a gap since the last contact; send a polite follow-up.")
    if lead["interactions"] >= 5:
        notes.append("Engagement is strong; offer a relevant consultation or product demo.")
    elif lead["interactions"] <= 1:
        notes.append("Engagement is limited; use a helpful, low-pressure introductory message.")
    if lead["budget"] >= 75000:
        notes.append("The stated budget is relatively high; tailor the proposal to their requirements.")
    if prediction["category"] == "High":
        action = "Prioritize this lead for personal follow-up."
    elif prediction["category"] == "Medium":
        action = "Add this lead to a short nurturing sequence and reassess after engagement."
    else:
        action = "Keep this lead in a low-priority nurturing group; avoid repeated messages."
    return action + " " + " ".join(notes)
