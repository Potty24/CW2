import json
from pathlib import Path


DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "vendor.json"


def load_records():
    if not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            records = json.load(file)
        return records if isinstance(records, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_records(records):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=4)


def add_vendor(name, food_type, pitch_location, records=None, contact="", service_description=""):
    persist = records is None
    records = load_records() if persist else records
    vendor_id = max((record["id"] for record in records), default=0) + 1
    vendor = {
        "id": vendor_id,
        "name": name.strip(),
        "food_type": food_type.strip(),
        "pitch_location": pitch_location.strip(),
        "contact": contact.strip(),
        "service_description": service_description.strip(),
    }
    records.append(vendor)
    if persist:
        save_records(records)
    return vendor


def get_vendors(records=None):
    return load_records() if records is None else records


def update_vendor(vendor_id, name=None, food_type=None, pitch_location=None,
                  contact=None, service_description=None, records=None):
    persist = records is None
    records = load_records() if persist else records
    for vendor in records:
        if vendor["id"] == vendor_id:
            if name is not None:
                vendor["name"] = name.strip()
            if food_type is not None:
                vendor["food_type"] = food_type.strip()
            if pitch_location is not None:
                vendor["pitch_location"] = pitch_location.strip()
            if contact is not None:
                vendor["contact"] = contact.strip()
            if service_description is not None:
                vendor["service_description"] = service_description.strip()
            if persist:
                save_records(records)
            return vendor
    return None


def delete_vendor(vendor_id, records=None):
    persist = records is None
    records = load_records() if persist else records
    updated = [record for record in records if record["id"] != vendor_id]
    if len(updated) == len(records):
        return False
    if persist:
        save_records(updated)
    return True