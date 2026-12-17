from pathlib import Path
from datetime import datetime
import importlib.util
import json
import math
import os


BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"

def load_module(filename):
    path = SRC_DIR / filename
    spec = importlib.util.spec_from_file_location(path.stem, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module from {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


performers = load_module("Performer Management.py")
stages = load_module("Stage Management.py")
vendors = load_module("Vendor Management.py")
tickets = load_module("Ticket Management.py")
integration = load_module("Integration.py")
seat_booking = load_module("Seat Booking.py")


def load_json(filename):
    path = BASE_DIR / "data" / filename
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8") as file:
            records = json.load(file)
        return records if isinstance(records, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def read_text(prompt):
    value = input(prompt).strip()
    return value


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    input("\nPress Enter to continue...")


def read_positive_int(prompt):
    while True:
        value = read_text(prompt)
        try:
            number = int(value)
            if number < 1:
                raise ValueError
            return number
        except ValueError:
            print("Please enter a positive whole number.")


def choose_number_or_cancel(prompt, maximum):
    while True:
        value = read_text(prompt)
        if value.casefold() in ("cancel", "0"):
            return None
        try:
            number = int(value)
            if 1 <= number <= maximum:
                return number
        except ValueError:
            pass
        print(f"Choose a number from 1 to {maximum}, or type cancel.")


def read_booking_text(prompt):
    while True:
        value = read_text(prompt)
        if value.casefold() == "cancel":
            return None
        if value:
            return value
        print("This field cannot be empty. Type cancel to stop.")


def cancel_current_booking():
    print("\nBooking cancelled. No seat or ticket was reserved.")
    pause()


def cancel_visitor_booking():
    active_bookings = [
        booking for booking in load_json("booking.json")
        if booking.get("status") == "Booked"
    ]
    if not active_bookings:
        print("There are no active bookings to cancel.")
        return

    active_show_ids = {
        str(booking["performance_id"]) for booking in active_bookings
    }
    performances = [
        performance for performance in seat_booking.get_schedule()
        if str(performance["id"]) in active_show_ids
    ]
    if not performances:
        print("No scheduled shows were found for the active bookings.")
        return

    print_performance_choices(performances)
    show_number = choose_number_or_cancel(
        "Choose the show (or type cancel): ", len(performances)
    )
    if show_number is None:
        print("Cancellation stopped.")
        return

    performance = performances[show_number - 1]
    bookings = [
        booking for booking in active_bookings
        if str(booking["performance_id"]) == str(performance["id"])
    ]
    print("\nBOOKED SEATS")
    for booking in bookings:
        print(f"{booking['seat']} - {booking.get('visitor_name', 'Visitor')}")

    booked_seats = {booking["seat"].upper() for booking in bookings}
    while True:
        seat_id = read_text(
            "Seat ID to cancel (e.g. A1, or type cancel): "
        ).upper()
        if seat_id == "CANCEL":
            print("Cancellation stopped.")
            return
        if seat_id in booked_seats:
            break
        print("Enter a seat ID from the booked seats above.")

    booking, message = seat_booking.cancel_booking(
        seat_id,
        performance_id=performance["id"],
    )
    print(message)
    if booking:
        print(f"Cancelled seat {booking['seat']}.")


def browse_food_vendors():
    vendor_records = vendors.get_vendors()
    if not vendor_records:
        print("No food vendors are registered yet.")
        return

    print("\nFOOD AND DRINK STALLS")
    for number, vendor in enumerate(vendor_records, start=1):
        print(f"\n{number}. {vendor['name']}")
        print(f"   Food: {vendor['food_type']}")
        print(f"   Pitch: {vendor['pitch_location']}")
        if vendor.get("service_description"):
            print(f"   Details: {vendor['service_description']}")


def read_id(prompt):
    while True:
        value = read_text(prompt)
        if value:
            return value
        print("Please enter an ID.")


def read_positive_float(prompt):
    while True:
        value = read_text(prompt)
        try:
            number = float(value)
            if number < 0 or not math.isfinite(number):
                raise ValueError
            return number
        except ValueError:
            print("Please enter a valid non-negative number.")


def require_text(prompt):
    while True:
        value = read_text(prompt)
        if value:
            return value
        print("This field cannot be empty.")


def print_records(records, label):
    if not records:
        print("No records found.")
        return
    print(f"\n{label}")
    for record in records:
        print(record)


def print_performance_choices(schedule):
    performer_names = {
        str(item["id"]): item["name"]
        for item in performers.get_performers()
    }
    stage_names = {
        str(item["id"]): item["name"]
        for item in stages.get_stages()
    }

    print("\nAVAILABLE SHOWS")
    for number, performance in enumerate(schedule, start=1):
        performer_name = performer_names.get(
            str(performance["performer_id"]), "Unknown performer"
        )
        stage_name = stage_names.get(
            str(performance["stage_id"]), "Unknown stage"
        )
        date = datetime.strptime(
            performance["date"], "%Y-%m-%d"
        ).strftime("%a, %d %b %Y")
        start = datetime.strptime(
            performance["start_time"], "%H:%M"
        ).strftime("%I:%M %p").lstrip("0")
        end = datetime.strptime(
            performance["end_time"], "%H:%M"
        ).strftime("%I:%M %p").lstrip("0")
        print(f"{number}. {performer_name} - {stage_name}")
        print(f"   {date} | {start} to {end}")


def print_seat_map(capacity, available_seats):
    all_seats = seat_booking.generate_seats(capacity)
    available = set(available_seats)
    print("\n                  SCREEN")
    print("        " + "-" * 40)
    for start in range(0, len(all_seats), 10):
        row = all_seats[start:start + 10]
        row_name = row[0][0]
        seats = [
            f"[{seat}]" if seat in available else "[ X ]"
            for seat in row
        ]
        print(f"{row_name}  " + " ".join(f"{seat:>5}" for seat in seats))
    print("\n[Seat] Available    [ X ] Booked")


def print_ticket_choices(ticket_records):
    print("\nTICKET TYPES")
    for number, ticket in enumerate(ticket_records, start=1):
        print(f"{number}. {ticket['name']}")
        print(
            f"   Price: {ticket['price']:.2f} | "
            f"Available: {ticket['quantity']}"
        )


def performer_menu():
    while True:
        clear_screen()
        print("\nPERFORMER MANAGEMENT")
        print("1. Add  2. View  3. Update  4. Delete  5. Back")
        choice = read_text("Choose: ")
        if choice == "1":
            performer = performers.add_performer(
                require_text("Name: "),
                require_text("Genre: "),
                require_text("Contact: "),
            )
            print("Added:", performer)
        elif choice == "2":
            print_records(performers.get_performers(), "Performers")
        elif choice == "3":
            performer_id = read_id("Performer ID: ")
            performer = performers.update_performer(
                performer_id,
                require_text("New name: "),
                require_text("New genre: "),
                require_text("New contact: "),
            )
            print("Updated:", performer) if performer else print("Performer not found.")
        elif choice == "4":
            performer_id = read_id("Performer ID: ")
            print("Deleted." if performers.delete_performer(performer_id)
                  else "Performer not found.")
        elif choice == "5":
            return
        else:
            print("Invalid choice.")
        pause()


def stage_menu():
    while True:
        clear_screen()
        print("\nSTAGE MANAGEMENT")
        print("1. Add  2. View  3. Update  4. Delete  5. Back")
        choice = read_text("Choose: ")
        if choice == "1":
            stage = stages.add_stage(
                require_text("Stage name: "),
                read_positive_int("Capacity: "),
                require_text("Location: "),
            )
            print("Added:", stage)
        elif choice == "2":
            print_records(stages.get_stages(), "Stages")
        elif choice == "3":
            stage_id = read_id("Stage ID: ")
            stage = stages.update_stage(
                stage_id,
                require_text("New name: "),
                read_positive_int("New capacity: "),
                require_text("New location: "),
            )
            print("Updated:", stage) if stage else print("Stage not found.")
        elif choice == "4":
            stage_id = read_id("Stage ID: ")
            print("Deleted." if stages.delete_stage(stage_id) else "Stage not found.")
        elif choice == "5":
            return
        else:
            print("Invalid choice.")
        pause()


def vendor_menu():
    while True:
        clear_screen()
        print("\nVENDOR MANAGEMENT")
        print("1. Add  2. View  3. Update  4. Delete  5. Back")
        choice = read_text("Choose: ")
        if choice == "1":
            vendor = vendors.add_vendor(
                require_text("Vendor name: "),
                require_text("Food type: "),
                require_text("Pitch location: "),
                contact=require_text("Contact: "),
                service_description=require_text("Service description: "),
            )
            print("Added:", vendor)
        elif choice == "2":
            print_records(vendors.get_vendors(), "Vendors")
        elif choice == "3":
            vendor_id = read_positive_int("Vendor ID: ")
            vendor = vendors.update_vendor(
                vendor_id,
                require_text("New name: "),
                require_text("New food type: "),
                require_text("New pitch location: "),
            )
            print("Updated:", vendor) if vendor else print("Vendor not found.")
        elif choice == "4":
            vendor_id = read_positive_int("Vendor ID: ")
            print("Deleted." if vendors.delete_vendor(vendor_id)
                  else "Vendor not found.")
        elif choice == "5":
            return
        else:
            print("Invalid choice.")
        pause()


def visitor_booking_menu():
    while True:
        clear_screen()
        print("\nVISITOR TICKET BOOKING")
        print("1. View performances")
        print("2. Book a ticket (type cancel to stop)")
        print("3. Cancel a booking")
        print("4. Browse food vendors")
        print("5. Back")
        choice = read_text("Choose: ")

        if choice == "1":
            schedule = seat_booking.get_schedule()
            if schedule:
                print_performance_choices(schedule)
            else:
                print("No performances are available.")
        elif choice == "2":
            schedule = seat_booking.get_schedule()
            if not schedule:
                print("No performances are available.")
                pause()
                continue
            print_performance_choices(schedule)
            show_number = choose_number_or_cancel(
                "Choose a show (or type cancel): ", len(schedule)
            )
            if show_number is None:
                cancel_current_booking()
                continue
            performance = schedule[show_number - 1]
            performance_id = performance["id"]

            available, message = seat_booking.get_available_seats(performance_id)
            if available is None:
                print(message)
                pause()
                continue
            if not available:
                print("This performance is fully booked.")
                pause()
                continue

            stage = next(
                item for item in stages.get_stages()
                if str(item["id"]) == str(performance["stage_id"])
            )
            print_seat_map(int(stage["capacity"]), available)

            ticket_records = [
                ticket for ticket in seat_booking.get_tickets()
                if ticket.get("quantity", 0) > 0
            ]
            if not ticket_records:
                print("\nNo tickets are currently available.")
                pause()
                continue
            print_ticket_choices(ticket_records)

            ticket_number = choose_number_or_cancel(
                "Choose a ticket type (or type cancel): ", len(ticket_records)
            )
            if ticket_number is None:
                cancel_current_booking()
                continue
            ticket = ticket_records[ticket_number - 1]

            seat = None
            while True:
                seat = read_text(
                    "Choose an open seat (e.g. A2, or type cancel): "
                ).upper()
                if seat == "CANCEL":
                    break
                if seat in available:
                    break
                if not seat:
                    print("Enter a seat code or type cancel.")
                    continue
                print("That seat is booked or not on this seating plan.")
            if seat == "CANCEL":
                cancel_current_booking()
                continue

            visitor_name = read_booking_text(
                "Visitor name (or type cancel): "
            )
            if visitor_name is None:
                cancel_current_booking()
                continue
            visitor_email = read_booking_text(
                "Visitor email (or type cancel): "
            )
            if visitor_email is None:
                cancel_current_booking()
                continue

            booking, result = seat_booking.reserve_seat(
                performance_id,
                ticket["id"],
                seat,
                visitor_name,
                visitor_email,
            )
            if booking:
                date = datetime.strptime(
                    performance["date"], "%Y-%m-%d"
                ).strftime("%a, %d %b %Y")
                start = datetime.strptime(
                    performance["start_time"], "%H:%M"
                ).strftime("%I:%M %p").lstrip("0")
                performer_name = next(
                    (
                        item["name"] for item in performers.get_performers()
                        if str(item["id"])
                        == str(performance["performer_id"])
                    ),
                    "Unknown performer",
                )
                print("\nBOOKING CONFIRMED")
                print(f"Booking number: {booking['id']}")
                print(f"Show: {performer_name}")
                print(f"Date: {date} at {start}")
                print(f"Stage: {stage['name']}")
                print(f"Seat: {seat}")
                print(
                    f"Ticket: {ticket['name']} | "
                    f"Price: {ticket['price']:.2f}"
                )
            else:
                print(result)
        elif choice == "3":
            cancel_visitor_booking()
        elif choice == "4":
            browse_food_vendors()
        elif choice == "5":
            return
        else:
            print("Invalid choice.")
        pause()


def ticket_menu():
    while True:
        clear_screen()
        print("\nTICKET MANAGEMENT")
        print("1. Add  2. View  3. Update  4. Delete  5. Sell  6. Back")
        choice = read_text("Choose: ")
        if choice == "1":
            ticket = tickets.add_ticket(
                require_text("Ticket name: "),
                read_positive_float("Price: "),
                read_positive_int("Available quantity: "),
            )
            print("Added:", ticket)
        elif choice == "2":
            print_records(tickets.get_tickets(), "Tickets")
        elif choice == "3":
            ticket_id = read_id("Ticket ID: ")
            ticket = tickets.update_ticket(
                ticket_id,
                require_text("New name: "),
                read_positive_float("New price: "),
                read_positive_int("New quantity: "),
            )
            print("Updated:", ticket) if ticket else print("Ticket not found.")
        elif choice == "4":
            ticket_id = read_id("Ticket ID: ")
            print("Deleted." if tickets.delete_ticket(ticket_id)
                  else "Ticket not found.")
        elif choice == "5":
            ticket_id = read_id("Ticket ID: ")
            quantity = read_positive_int("Quantity to sell: ")
            ticket, message = tickets.sell_tickets(ticket_id, quantity)
            print(message)
            if ticket:
                print("Remaining quantity:", ticket["quantity"])
        elif choice == "6":
            return
        else:
            print("Invalid choice.")
        pause()


def schedule_menu():
    while True:
        clear_screen()
        print("\nPERFORMANCE SCHEDULING")
        print("1. Schedule  2. View  3. Delete  4. Back")
        choice = read_text("Choose: ")
        if choice == "1":
            performance, message = integration.add_performance(
                read_id("Performer ID: "),
                read_id("Stage ID: "),
                require_text("Date (e.g. 20/06/2026): "),
                require_text("Start time (e.g. 6:30 PM): "),
                require_text("End time (e.g. 7:30 PM): "),
            )
            print(message)
            if performance:
                print("Scheduled:", performance)
        elif choice == "2":
            print_records(integration.get_schedule(), "Schedule")
        elif choice == "3":
            performance_id = read_id("Performance ID: ")
            print("Deleted." if integration.delete_performance(performance_id)
                  else "Performance not found.")
        elif choice == "4":
            return
        else:
            print("Invalid choice.")
        pause()


def vendor_allocation_menu():
    while True:
        clear_screen()
        print("\nVENDOR ALLOCATION")
        print("1. Allocate  2. View  3. Back")
        choice = read_text("Choose: ")
        if choice == "1":
            allocation, message = integration.allocate_vendor(
                read_id("Vendor ID: "),
                require_text("Pitch location: "),
                require_text("Date (e.g. 20/06/2026): "),
            )
            print(message)
            if allocation:
                print("Allocated:", allocation)
        elif choice == "2":
            print_records(integration.get_allocations(), "Vendor allocations")
        elif choice == "3":
            return
        else:
            print("Invalid choice.")
        pause()


def dashboard():
    clear_screen()
    performer_count = len(load_json("performer.json"))
    stage_count = len(load_json("stage.json"))
    vendor_count = len(load_json("vendor.json"))
    ticket_records = load_json("ticket.json")
    booking_records = load_json("booking.json")
    schedule_count = len(load_json("schedule.json"))
    allocation_count = len(load_json("allocation.json"))
    available_tickets = sum(record["quantity"] for record in ticket_records)
    ticket_types = len(ticket_records)
    active_bookings = sum(
        1 for booking in booking_records if booking["status"] == "Booked"
    )
    cancelled_bookings = sum(
        1 for booking in booking_records if booking["status"] == "Cancelled"
    )

    print("\nFESTIVAL DASHBOARD")
    print("Performers:", performer_count)
    print("Stages:", stage_count)
    print("Vendors:", vendor_count)
    print("Available tickets:", available_tickets)
    print("Ticket types:", ticket_types)
    print("Active seat bookings:", active_bookings)
    print("Cancelled bookings:", cancelled_bookings)
    print("Scheduled performances:", schedule_count)
    print("Vendor allocations:", allocation_count)
    pause()


def record_management_menu():
    while True:
        clear_screen()
        print("\nMANAGE RECORDS")
        print("1. Performers")
        print("2. Stages")
        print("3. Vendors")
        print("4. Tickets")
        print("5. Back")
        choice = read_text("Choose: ")

        if choice == "1":
            performer_menu()
            continue
        elif choice == "2":
            stage_menu()
            continue
        elif choice == "3":
            vendor_menu()
            continue
        elif choice == "4":
            ticket_menu()
            continue
        elif choice == "5":
            return
        else:
            print("Invalid choice.")
            pause()


def festival_setup_menu():
    while True:
        clear_screen()
        print("\nFESTIVAL SETUP")
        print("1. Schedule a performance")
        print("2. Allocate a vendor pitch")
        print("3. Back")
        choice = read_text("Choose: ")

        if choice == "1":
            schedule_menu()
            continue
        elif choice == "2":
            vendor_allocation_menu()
            continue
        elif choice == "3":
            return
        else:
            print("Invalid choice.")
            pause()


def register_manage_menu():
    while True:
        clear_screen()
        print("\nREGISTER AND MANAGE")
        print("1. Manage performers, stages, vendors, or tickets")
        print("2. Schedule performances or allocate vendor pitches")
        print("3. Dashboard")
        print("4. Back")
        choice = read_text("Choose: ")

        if choice == "1":
            record_management_menu()
        elif choice == "2":
            festival_setup_menu()
        elif choice == "3":
            dashboard()
            continue
        elif choice == "4":
            return
        else:
            print("Invalid choice.")
            pause()


def main():
    while True:
        clear_screen()
        print("Music Festival Management System")
        print("\nMAIN MENU")
        print("1. Visitor")
        print("2. Register and manage")
        print("3. Exit")

        choice = read_text("Choose: ")
        if choice == "1":
            visitor_booking_menu()
        elif choice == "2":
            register_manage_menu()
        elif choice == "3":
            print("Saiyonara.")
            return
        else:
            print("Invalid choice.")
            pause()


if __name__ == "__main__":
    main()