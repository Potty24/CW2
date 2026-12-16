from pathlib import Path
import importlib.util
import sys
import json


BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"
sys.path.insert(0, str(SRC_DIR))

def load_module(filename):
    path = SRC_DIR / filename
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


performers = load_module("Performer Management.py")
stages = load_module("Stage Management.py")
vendors = load_module("Vendor Management.py")
tickets = load_module("Ticket Management.py")
integration = load_module("Integration.py")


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


def read_positive_float(prompt):
    while True:
        value = read_text(prompt)
        try:
            number = float(value)
            if number < 0:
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


def performer_menu():
    while True:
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
            performer_id = read_positive_int("Performer ID: ")
            performer = performers.update_performer(
                performer_id,
                require_text("New name: "),
                require_text("New genre: "),
                require_text("New contact: "),
            )
            print("Updated:", performer) if performer else print("Performer not found.")
        elif choice == "4":
            performer_id = read_positive_int("Performer ID: ")
            print("Deleted." if performers.delete_performer(performer_id)
                  else "Performer not found.")
        elif choice == "5":
            return
        else:
            print("Invalid choice.")


def stage_menu():
    while True:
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
            stage_id = read_positive_int("Stage ID: ")
            stage = stages.update_stage(
                stage_id,
                require_text("New name: "),
                read_positive_int("New capacity: "),
                require_text("New location: "),
            )
            print("Updated:", stage) if stage else print("Stage not found.")
        elif choice == "4":
            stage_id = read_positive_int("Stage ID: ")
            print("Deleted." if stages.delete_stage(stage_id) else "Stage not found.")
        elif choice == "5":
            return
        else:
            print("Invalid choice.")


def vendor_menu():
    while True:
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


def visitor_booking_menu():
    while True:
        print("\nVISITOR TICKET BOOKING")
        print("1. View performances")
        print("2. Choose performance and seat")
        print("3. Cancel a booking")
        print("4. Back")
        choice = read_text("Choose: ")

        if choice == "1":
            print_records(seat_booking.get_schedule(), "Performances")
        elif choice == "2":
            schedule = seat_booking.get_schedule()
            if not schedule:
                print("No performances are available.")
                continue
            print_records(schedule, "Performances")
            performance_id = read_positive_int("Performance ID: ")

            available, message = seat_booking.get_available_seats(performance_id)
            if available is None:
                print(message)
                continue
            if not available:
                print("This performance is fully booked.")
                continue

            print("Available seats:")
            for index in range(0, len(available), 10):
                print(" ".join(available[index:index + 10]))

            ticket_records = seat_booking.get_tickets()
            if not ticket_records:
                print("No ticket types are available.")
                continue
            print_records(ticket_records, "Ticket types")

            ticket_id = read_positive_int("Ticket type ID: ")
            seat = require_text("Seat (for example A1): ").upper()
            visitor_name = require_text("Visitor name: ")
            visitor_email = require_text("Visitor email: ")

            booking, result = seat_booking.reserve_seat(
                performance_id,
                ticket_id,
                seat,
                visitor_name,
                visitor_email,
            )
            print(result)
            if booking:
                print("Booking confirmation:", booking)
        elif choice == "3":
            booking_id = read_positive_int("Booking ID: ")
            booking, message = seat_booking.cancel_booking(booking_id)
            print(message)
            if booking:
                print("Cancelled booking:", booking)
        elif choice == "4":
            return
        else:
            print("Invalid choice.")


def vendor_registration_menu():
    while True:
        print("\nVENDOR REGISTRATION")
        print("1. Register service")
        print("2. View registered vendors")
        print("3. Back")
        choice = read_text("Choose: ")

        if choice == "1":
            vendor = vendors.add_vendor(
                require_text("Business name: "),
                require_text("Service type: "),
                require_text("Preferred pitch location: "),
                contact=require_text("Contact email or phone: "),
                service_description=require_text("Describe your service: "),
            )
            print("Registration submitted.")
            print("Registration:", vendor)
        elif choice == "2":
            print_records(vendors.get_vendors(), "Registered vendors")
        elif choice == "3":
            return
        else:
            print("Invalid choice.")


def ticket_menu():
    while True:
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
            ticket_id = read_positive_int("Ticket ID: ")
            ticket = tickets.update_ticket(
                ticket_id,
                require_text("New name: "),
                read_positive_float("New price: "),
                read_positive_int("New quantity: "),
            )
            print("Updated:", ticket) if ticket else print("Ticket not found.")
        elif choice == "4":
            ticket_id = read_positive_int("Ticket ID: ")
            print("Deleted." if tickets.delete_ticket(ticket_id)
                  else "Ticket not found.")
        elif choice == "5":
            ticket_id = read_positive_int("Ticket ID: ")
            quantity = read_positive_int("Quantity to sell: ")
            ticket, message = tickets.sell_tickets(ticket_id, quantity)
            print(message)
            if ticket:
                print("Remaining quantity:", ticket["quantity"])
        elif choice == "6":
            return
        else:
            print("Invalid choice.")


def schedule_menu():
    while True:
        print("\nPERFORMANCE SCHEDULING")
        print("1. Schedule  2. View  3. Delete  4. Back")
        choice = read_text("Choose: ")
        if choice == "1":
            performance, message = integration.add_performance(
                read_positive_int("Performer ID: "),
                read_positive_int("Stage ID: "),
                require_text("Date (YYYY-MM-DD): "),
                require_text("Start time (HH:MM): "),
                require_text("End time (HH:MM): "),
            )
            print(message)
            if performance:
                print("Scheduled:", performance)
        elif choice == "2":
            print_records(integration.get_schedule(), "Schedule")
        elif choice == "3":
            performance_id = read_positive_int("Performance ID: ")
            print("Deleted." if integration.delete_performance(performance_id)
                  else "Performance not found.")
        elif choice == "4":
            return
        else:
            print("Invalid choice.")


def vendor_allocation_menu():
    while True:
        print("\nVENDOR ALLOCATION")
        print("1. Allocate  2. View  3. Back")
        choice = read_text("Choose: ")
        if choice == "1":
            allocation, message = integration.allocate_vendor(
                read_positive_int("Vendor ID: "),
                require_text("Pitch location: "),
                require_text("Date (YYYY-MM-DD): "),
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


def dashboard():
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


def main():
    print("Lightsaber Festival Booking System")
    while True:
        print("\nMAIN MENU")
        print("1. Visitor ticket booking")
        print("2. Vendor registration")
        print("3. Performer management")
        print("4. Stage management")
        print("5. Vendor management")
        print("6. Ticket management")
        print("7. Schedule performances")
        print("8. Allocate vendors")
        print("9. Dashboard")
        print("10. Exit")

        choice = read_text("Choose: ")
        if choice == "1":
            visitor_booking_menu()
        elif choice == "2":
            vendor_registration_menu()
        elif choice == "3":
            performer_menu()
        elif choice == "4":
            stage_menu()
        elif choice == "5":
            vendor_menu()
        elif choice == "6":
            ticket_menu()
        elif choice == "7":
            schedule_menu()
        elif choice == "8":
            vendor_allocation_menu()
        elif choice == "9":
            dashboard()
        elif choice == "10":
            print("Goodbye.")
            return
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()