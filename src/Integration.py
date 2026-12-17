import json
from datetime import datetime
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SCHEDULE_FILE = DATA_DIR / "schedule.json"
ALLOCATION_FILE = DATA_DIR / "allocation.json"


def load_records(path):
    if not path.exists() or path.stat().st_size == 0:
        return []
    try:
        with path.open("r", encoding="utf-8") as file:
            records = json.load(file)
        return records if isinstance(records, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_records(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=4)


def make_id(records):
    return max((record["id"] for record in records), default=0) + 1


def times_overlap(start, end, other_start, other_end):
    return start < other_end and other_start < end


def parse_date(value):
    for date_format in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(value.strip(), date_format)
        except ValueError:
            pass
    raise ValueError("Invalid date")


def parse_time(value):
    for time_format in ("%I:%M %p", "%I %p", "%I:%M%p", "%I%p", "%H:%M"):
        try:
            return datetime.strptime(value.strip().upper(), time_format)
        except ValueError:
            pass
    raise ValueError("Invalid time")


def add_performance(performer_id, stage_id, date, start_time, end_time,
                    records=None):
    persist = records is None
    if persist:
        records = load_records(SCHEDULE_FILE)

    try:
        date = parse_date(date).strftime("%Y-%m-%d")
        start = parse_time(start_time)
        end = parse_time(end_time)
    except ValueError:
        return None, (
            "Use a date like 20/06/2026 and times like 6:30 PM."
        )
    if end <= start:
        return None, "The end time must be after the start time."
    start_time = start.strftime("%H:%M")
    end_time = end.strftime("%H:%M")

    for existing in records:
        if existing["date"] != date:
            continue
        overlaps = times_overlap(
            start,
            end,
            parse_time(existing["start_time"]),
            parse_time(existing["end_time"]),
        )
        if not overlaps:
            continue
        if str(existing["stage_id"]) == str(stage_id):
            return None, "This stage is already booked at that time."
        if str(existing["performer_id"]) == str(performer_id):
            return None, "This performer is already scheduled at that time."

    if persist:
        performers = load_records(DATA_DIR / "performer.json")
        stages = load_records(DATA_DIR / "stage.json")
        if not any(str(item.get("id")) == str(performer_id) for item in performers):
            return None, "Performer not found."
        if not any(str(item.get("id")) == str(stage_id) for item in stages):
            return None, "Stage not found."

    performance = {
        "id": make_id(records),
        "performer_id": performer_id,
        "stage_id": stage_id,
        "date": date,
        "start_time": start_time,
        "end_time": end_time,
    }
    records.append(performance)
    if persist:
        save_records(SCHEDULE_FILE, records)
    return performance, "Performance scheduled."


def get_schedule(records=None):
    return load_records(SCHEDULE_FILE) if records is None else records


def delete_performance(performance_id, records=None):
    persist = records is None
    if persist:
        records = load_records(SCHEDULE_FILE)
    updated = [
        item for item in records
        if str(item.get("id")) != str(performance_id)
    ]
    if len(updated) == len(records):
        return False
    if persist:
        save_records(SCHEDULE_FILE, updated)
    return True


def allocate_vendor(vendor_id, pitch_location, date, records=None):
    persist = records is None
    if persist:
        records = load_records(ALLOCATION_FILE)
    try:
        date = parse_date(date).strftime("%Y-%m-%d")
    except ValueError:
        return None, "Use a date like 20/06/2026."

    for existing in records:
        if (existing["date"] == date
                and existing["pitch_location"].casefold()
                == pitch_location.strip().casefold()):
            return None, "This pitch is already allocated on that date."

    if persist:
        vendors = load_records(DATA_DIR / "vendor.json")
        if not any(str(item.get("id")) == str(vendor_id) for item in vendors):
            return None, "Vendor not found."

    allocation = {
        "id": make_id(records),
        "vendor_id": vendor_id,
        "pitch_location": pitch_location.strip(),
        "date": date,
    }
    records.append(allocation)
    if persist:
        save_records(ALLOCATION_FILE, records)
    return allocation, "Vendor allocated."


def get_allocations(records=None):
    return load_records(ALLOCATION_FILE) if records is None else records
