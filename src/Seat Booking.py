import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_json(filename):
    path = Path(filename)
    if not path.is_absolute():
        path = DATA_DIR / path
    if not path.exists() or path.stat().st_size == 0:
        return []
    try:
        with path.open("r", encoding="utf-8") as file:
            records = json.load(file)
        return records if isinstance(records, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_json(filename, records):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with (DATA_DIR / filename).open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=4)


def generate_seats(capacity):
    return [
        f"{chr(ord('A') + row)}{number}"
        for row in range((capacity + 9) // 10)
        for number in range(1, min(10, capacity - row * 10) + 1)
    ]


def get_schedule():
    return load_json(DATA_DIR / "schedule.json")


def get_tickets():
    return load_json(DATA_DIR / "ticket.json")


def get_available_seats(performance_id):
    performance = next(
        (item for item in get_schedule()
         if str(item.get("id")) == str(performance_id)),
        None,
    )
    if performance is None:
        return None, "Performance not found."
    stage = next(
        (item for item in load_json(DATA_DIR / "stage.json")
         if str(item.get("id")) == str(performance["stage_id"])),
        None,
    )
    if stage is None:
        return None, "Stage not found."

    all_seats = generate_seats(int(stage["capacity"]))
    booked = {
        item["seat"].upper()
        for item in load_json(DATA_DIR / "booking.json")
        if (str(item.get("performance_id")) == str(performance_id)
            and item.get("status") == "Booked")
    }
    return [seat for seat in all_seats if seat not in booked], "Available seats."


def reserve_seat(performance_id, ticket_id, seat, visitor_name, visitor_email,
                 records=None):
    persist = records is None
    if persist:
        records = load_json(DATA_DIR / "booking.json")
    seat = seat.strip().upper()
    visitor_name = visitor_name.strip()
    visitor_email = visitor_email.strip()

    if "@" not in visitor_email or "." not in visitor_email.rsplit("@", 1)[-1]:
        return None, "Enter a valid visitor email address."
    if not visitor_name:
        return None, "Visitor name cannot be empty."
    if any(
        str(item.get("performance_id")) == str(performance_id)
        and item.get("seat", "").upper() == seat
        and item.get("status") == "Booked"
        for item in records
    ):
        return None, "That seat is already booked."

    seats, message = get_available_seats(performance_id)
    if seats is None:
        return None, message
    if seat not in seats:
        return None, "That seat is not available."

    tickets = get_tickets()
    ticket = next(
        (item for item in tickets if str(item.get("id")) == str(ticket_id)),
        None,
    )
    if ticket is None:
        return None, "Ticket type not found."
    if ticket.get("quantity", 0) < 1:
        return None, "No tickets of this type are available."

    booking = {
        "id": max((item["id"] for item in records), default=0) + 1,
        "performance_id": performance_id,
        "ticket_id": ticket_id,
        "seat": seat,
        "visitor_name": visitor_name,
        "visitor_email": visitor_email,
        "status": "Booked",
    }
    records.append(booking)
    if persist:
        save_json("booking.json", records)
        ticket["quantity"] -= 1
        save_json("ticket.json", tickets)
    return booking, "Seat booked successfully."


def cancel_booking(seat_id, records=None, performance_id=None):
    persist = records is None
    if persist:
        records = load_json(DATA_DIR / "booking.json")
    matches = [
        booking for booking in records
        if (booking.get("status") == "Booked"
            and booking.get("seat", "").upper() == seat_id.strip().upper()
            and (performance_id is None
                 or str(booking.get("performance_id")) == str(performance_id)))
    ]
    if not matches:
        return None, "Active booking for this seat was not found."
    if len(matches) > 1:
        return None, "This seat is used for more than one show."

    booking = matches[0]
    booking["status"] = "Cancelled"
    if persist:
        save_json("booking.json", records)
        tickets = load_json(DATA_DIR / "ticket.json")
        for ticket in tickets:
            if str(ticket.get("id")) == str(booking.get("ticket_id")):
                ticket["quantity"] += 1
                save_json("ticket.json", tickets)
                break
    return booking, "Booking cancelled."
