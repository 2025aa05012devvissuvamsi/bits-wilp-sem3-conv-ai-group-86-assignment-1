"""Group details shown at the top of the app. Names are as on the course page."""
GROUP = "86"

# BITS ID -> (name, one-line contribution, percentage of contribution)
MEMBERS = {
    "2025aa05012": ("P Vamsi Krishna", "Data, safety checks, evidence, tests", 100),
    "2025aa05798": ("Sahini Murali Krishna", "Intents, slots, dialogue manager, UI", 100),
    "2025aa05622": ("Kameswara Rao K.", "Pandas tools, validators, tool router", 100),
    "2025ab05046": ("Aishwarya Singh", "SQLite memory, context, follow-ups", 100),
}


def member_rows():
    return [{"member": name, "BITS ID": sid, "contribution": what, "%": percent}
            for sid, (name, what, percent) in MEMBERS.items()]
