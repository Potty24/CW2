import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "performer.json"

DEFAULT_PERFORMERS = [
    {
        "id": 1,
        "name": "G-Dragon",
        "genre": "K-Pop / Hip-Hop",
        "contact": "gdragon@yg.com",
    },
    {
        "id": 2,
        "name": "Charlie Puth",
        "genre": "Pop",
        "contact": "charlieputh@atlantic.com",
    },
    {
        "id": 3,
        "name": "Ariana Grande",
        "genre": "Pop / R&B",
        "contact": "arianagrande@republic.com",
    },
]


def load_record(file_path=DATA_FILE):
    path = Path(file_path)
    if not path.exists():
        save_record(DEFAULT_PERFORMERS, path)
        return [dict(item) for item in DEFAULT_PERFORMERS]
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_record(record, file_path=DATA_FILE):
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(record, f, indent=2, ensure_ascii=False)


def _next_id(records):
    numeric_ids = []
    for item in records:
        try:
            numeric_ids.append(int(item.get("id", 0)))
        except (TypeError, ValueError):
            pass
    return (max(numeric_ids) + 1) if numeric_ids else 1


def get_performers(records=None):
    if records is not None:
        return records
    return load_record()


def add_performer(name, genre, contact, records=None):
    use_external_list = records is not None
    target_records = records if use_external_list else load_record()

    new_performer = {
        "id": _next_id(target_records),
        "name": str(name).strip(),
        "genre": str(genre).strip(),
        "contact": str(contact).strip(),
    }
    target_records.append(new_performer)

    if not use_external_list:
        save_record(target_records)
    return new_performer


def update_performer(
    performer_id,
    name=None,
    genre=None,
    contact=None,
    records=None,
):
    use_external_list = records is not None
    target_records = records if use_external_list else load_record()

    for item in target_records:
        if str(item.get("id")) == str(performer_id).strip():
            if name is not None:
                item["name"] = str(name).strip()
            if genre is not None:
                item["genre"] = str(genre).strip()
            if contact is not None:
                item["contact"] = str(contact).strip()

            if not use_external_list:
                save_record(target_records)
            return item
    return None


def delete_performer(performer_id, records=None):
    use_external_list = records is not None
    target_records = records if use_external_list else load_record()

    for index, item in enumerate(target_records):
        if str(item.get("id")) == str(performer_id).strip():
            target_records.pop(index)
            if not use_external_list:
                save_record(target_records)
            return True
    return False