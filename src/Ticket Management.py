from importlib.metadata import files
import json #file gốc đọc và ghi dữ liệu
from pathlip import Path 

DATA_FILE = Path(__file__).resolve().parent / "data" / "tickets.json"

def load_records():
        if not DATA_FILE.exists():
            return []
        try:
            with DATA_FILE .open('r', encoding='uf-8') as file:
                records = json.load (files) 
       
            return records if isinstance(records, list) else []

        except (json.JSONDecodeError, OSError):
            return []

def save_records(records):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    with DATA_FILE.open('w', encoding='utf-8') as file:
        json.dump(records, file, indent=4)
        

def add_ticket(ticket_name, price, available_quantity, records=None):
    persist = records is None
    records = load_records() if persist else records

    if not ticket_name.strip():
        return None

    if price <= 0 or available_quantity < 0:
        return None


    ticket_id = max(
        (record["id"] for record in records),
        default=0
    ) + 1

    ticket = {
        "id": ticket_id,
        "ticket_name": ticket_name.strip(),
        "price": price,
        "available_quantity": available_quantity
    }

    records.append(ticket)

    if persist:
        save_records(records)

    return ticket


def get_tickets(records=None):
    return load_records() if records is None else records


def update_ticket(ticket_id, ticket_name=None, price=None,
                  available_quantity=None, records=None):

    persist = records is None
    records = load_records() if persist else records

    found = False

    for ticket in records:
        if ticket["id"] == ticket_id:
            found = True

            if ticket_name is not None:
                ticket["name"] = ticket_name

            if price is not None:
                ticket["price"] = price

            if available_quantity is not None:
                ticket["available_quantity"] = available_quantity

            break

    if not found:
        print("Ticket not found.")
        return False

    if persist:
        save_records(records)

    print("Ticket updated successfully.")
    return True
       
            

    
        
    
    

     
     


        


    
    


