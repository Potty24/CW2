import json
from pathlib import Path


DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "ticket.json"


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


def add_ticket(name, price, available_quantity, records=None):
    persist = records is None
    records = load_records() if persist else records

    if not isinstance(name, str) or not name.strip():
        return None
    if not isinstance(price, (int, float)) or price <= 0:
        return None
    if not isinstance(available_quantity, int) or isinstance(available_quantity, bool) or available_quantity < 0:
        return None

    ticket_id = max((record["id"] for record in records), default=0) + 1

    ticket = {
        "id": ticket_id,
        "name": name.strip(),
        "price": price,
        "available_quantity": available_quantity
    }

    records.append(ticket)
    if persist:
        save_records(records)
    return ticket


def get_tickets(records=None):
    return load_records() if records is None else records


def update_ticket(ticket_id, name=None, price=None,
                  available_quantity=None, records=None):
    persist = records is None
    records = load_records() if persist else records

    for ticket in records:
        if ticket["id"] == ticket_id:
            if name is not None:
                if not isinstance(name, str) or not name.strip():
                    return None
                ticket["name"] = name.strip()

            if price is not None:
                if not isinstance(price, (int, float)) or price <= 0:
                    return None
                ticket["price"] = price

            if available_quantity is not None:
                if not isinstance(available_quantity, int) or isinstance(available_quantity, bool) or available_quantity < 0:
                    return None
                ticket["available_quantity"] = available_quantity

            if persist:
                save_records(records)
            return ticket
    return None


def delete_ticket(ticket_id, records=None):
    persist = records is None
    records = load_records() if persist else records

    updated = [record for record in records if record["id"] != ticket_id]
    if len(updated) == len(records):
        return False

    if persist:
        save_records(updated)
    else:
        records[:] = updated
    return True


def sell_ticket(ticket_id, quantity, records=None):
    persist = records is None
    records = load_records() if persist else records

    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity < 1:
        return None, "Please enter a valid quantity."

    for ticket in records:
        if ticket["id"] == ticket_id:
            if ticket["available_quantity"] < quantity:
                return None, "Not enough tickets available."

            ticket["available_quantity"] -= quantity

            if persist:
                save_records(records)

            return ticket, "Tickets sold successfully."

    return None, "Ticket not found."


# Singular aliases
load_record = load_records
save_record = save_records

# Compatibility alias for main.py
sell_tickets = sell_ticket
