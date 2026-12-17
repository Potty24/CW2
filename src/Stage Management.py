#Incompletd: null;
#Completed: view, stage name, capacity, location, performer, add, update, delete;

from pathlib import Path
import json

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "stage.json"

default_stages = []

def save_stages():
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(all_stages, f, indent=4)
        
def load_stages():
    if not DATA_FILE.exists():
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(default_stages, f, indent=4)
        return [stage.copy() for stage in default_stages]

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)
    
all_stages = load_stages()

def generate_stage_id():
    existing_ids = {stage["id"] for stage in all_stages}
    num = len(all_stages) + 1
    while f"stage_{num}" in existing_ids:
        num += 1
    return f"stage_{num}"

def add_stage(name, capacity, location, performer):
    new_stage = {
        "id": generate_stage_id(),
        "name": name,
        "capacity": capacity,
        "location": location,
        "performer": performer,
    }
    all_stages.append(new_stage)
    save_stages()
    print(f"Id: {new_stage['id']}, Stage Name: {new_stage['name']}, Capacity: {new_stage['capacity']}, Location: {new_stage['location']}, Performer: {new_stage['performer']}")

def update_stage():
    stage_id = input("Enter the ID of the stage you want to update (stage_n): ")
    
    for stage in all_stages:
        if stage["id"] == stage_id:
            update_prompt = input("What would you like to update? (name/capacity/location/performer/cancel): ").strip().lower()

            if update_prompt == "cancel":
                print("Update cancelled.")
                return
            
            if update_prompt not in ["name", "capacity", "location", "performer"]:
                print("Invalid option. Please choose from name, capacity, location, performer, or cancel.")
                return
            
            update_value = input(f"Enter the new value for {update_prompt}: ")
            if not update_value:
                print("No value entered. Update cancelled.")
                return
            
            if update_prompt == "capacity":
                try:
                    update_value = int(update_value)
                except ValueError:
                    print("Capacity must be an integer. Update cancelled.")
                    return
            
            stage[update_prompt] = update_value
            save_stages()
            print(f"Updated details: Name: {stage['name']}, Capacity: {stage['capacity']}, Location: {stage['location']}, Performer: {stage['performer']}")
            return

    print("Stage ID not found. Please check the ID and try again.")

def delete_stage():
    stage_id = input("Enter the ID of the stage you want to delete (stage_n): ")
    
    for stage in all_stages:
        if stage["id"] == stage_id:
            confirmation = input(f"Are you sure you want to delete the stage '{stage['name']}'? (yes/no): ").strip().lower()
            if confirmation == "yes":
                all_stages.remove(stage)
                save_stages()
                print(f"Stage '{stage['name']}' has been deleted.")
            elif confirmation == "no":
                print("Deletion cancelled.")
            else:
                print("Invalid input. Deletion cancelled.")
            return

def display_stages():
    if not all_stages:
        print("No stages available.")
        return
    
    print("\n--- Stage Names ---")
    for stage in all_stages:
        print(f"- {stage['name']} -")
        
    stage_view_prompt = input("\nEnter the name of a stage to view its details ('all' to view all, 'exit' to cancel): ").strip()

    if stage_view_prompt.lower() == 'exit':
        return
    
    if stage_view_prompt.lower() == 'all':
        for stage in all_stages:
            print(f"Stage Name: {stage['name']}, Capacity: {stage['capacity']}, Location: {stage['location']}, Performer: {stage['performer']}")
        return
    
    for stage in all_stages:
        if stage['name'].lower() == stage_view_prompt.lower():
            print(f"Stage Name: {stage['name']}, Capacity: {stage['capacity']}, Location: {stage['location']}, Performer: {stage['performer']}")
            return
        
    print("Stage not found. Please check the name and try again.")
        
while True:
    display_prompt = input("\nEnter 'display', 'add', 'update', 'delete', or 'exit': ")
    
    if display_prompt.lower() == 'display':
        display_stages()

    elif display_prompt.lower() == 'add':
    #add a way to exit while adding
        while True:
            name = input("Enter stage name: ").strip()
            if not name:
                print("Stage name cannot be empty. Please try again.")
                continue
            break

        while True:
            capacity_check = input("Enter stage capacity: ").strip()
            try:
                capacity = int(capacity_check)
            except ValueError:
                print("Stage capacity must be an integer. Please try again.")
                continue
        
            if capacity <= 0:
                print("Stage capacity must be a positive integer. Please try again.")
                continue
            
            break
    
        while True:
            location = input("Enter stage location: ").strip()
            if not location:
                print("Stage location cannot be empty. Please try again.")
                continue
            
            break

        performer = input("Enter performer name: ")
        #no fail safe, update in accordance with performer functions 
        
        add_stage(name, capacity, location, performer)
        
    elif display_prompt.lower() == 'update':
        update_stage()

    elif display_prompt.lower() == 'delete':
        delete_stage()

    elif display_prompt.lower() == 'exit':
        break

    else:
        print("Invalid option. Please enter 'display', 'add', 'update', 'delete', or 'exit'.")