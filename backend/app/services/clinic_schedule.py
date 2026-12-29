"""Synthetic appointment availability for a fictional clinic. Contains no patient data."""

OPEN_SLOTS = {
    "cardiology": {"monday": ["09:00", "14:30"], "wednesday": ["11:00"], "friday": []},
    "dermatology": {"tuesday": ["10:15", "15:45"], "thursday": ["08:30"]},
    "primary care": {"monday": ["08:00", "13:00"], "tuesday": ["09:30"], "thursday": ["16:00"]},
}


def find_open_slots(specialty: str, day: str | None = None) -> dict:
    schedule = OPEN_SLOTS.get(specialty.lower().strip())
    if schedule is None:
        return {"error": f"Unknown specialty '{specialty}'", "available_specialties": sorted(OPEN_SLOTS)}
    if day:
        day = day.lower().strip()
        return {"specialty": specialty.lower(), "open_slots": {day: schedule.get(day, [])}}
    return {"specialty": specialty.lower(), "open_slots": schedule}
