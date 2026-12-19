#Incompletd: null;
#Completed: view, stage name, capacity, location, performer, add, update, delete;

from pathlib import Path
import json

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "stage.json"

empty_stage = []

def load_stages(file_path=DATA_FILE):
    path = Path(file_path)
    
    if not path.exists() or path.stat().st_size == 0:
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with path.open("w", encoding="utf-8") as f:
            json.dump(empty_stage, f, indent=4)
            
        return [stage.copy() for stage in empty_stage]

    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
            
        return data if isinstance(data, list) else []
    
    except (json.JSONDecodeError, OSError):
        print("Error loading stages. Returning empty list.")
        
        return []

def save_stages(stage_data, file_path=DATA_FILE):
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    
    with path.open("w", encoding="utf-8") as f:
        json.dump(stage_data, f, indent=4)

def check_stages(stage_data=None):
    
    return load_stages() if stage_data is None else stage_data

def generate_stage_id(stage_data):
    existing_ids = {str(stage.get("id", "")).strip() for stage in stage_data}
    num = len(stage_data) + 1
    while f"stage_{num}" in existing_ids:
        num += 1
    return f"stage_{num}"

def add_stage(name, capacity, location, performer=None, stage_data=None):
    fail = stage_data is None
    target_stage_data = load_stages() if fail else stage_data
    
    #fs means failsafe, ancronym is used for cleaner formating 
    fs_name = str(name).strip()
    fs_location = str(location).strip()
    fs_performer = str(performer).strip() if performer is not None else "none"
    
    if not fs_name or not fs_location:
        return None
    
    if not fs_performer:
        fs_performer = "none"
        
    if not isinstance(capacity, int) or capacity <= 0:
        return None
    
    new_stage = {
        "id": generate_stage_id(target_stage_data),
        "name": fs_name,
        "capacity": capacity,
        "location": fs_location,
        "performer": fs_performer,
    }

    target_stage_data.append(new_stage)
    if fail:
        save_stages(target_stage_data)
        
    return new_stage

#continue here 
def update_stage(stage_id, name=None, capacity=None, location=None, performer=None, stage_data=None):
    fail = stage_data is None
    target_stage_data = load_stages() if fail else stage_data
    
    for stage in target_stage_data:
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
    
    for stage in target_stage_data:
        if stage["id"] == stage_id:
            confirmation = input(f"Are you sure you want to delete the stage '{stage['name']}'? (yes/no): ").strip().lower()
            if confirmation == "yes":
                target_stage_data.remove(stage)
                save_stages()
                print(f"Stage '{stage['name']}' has been deleted.")
            elif confirmation == "no":
                print("Deletion cancelled.")
            else:
                print("Invalid input. Deletion cancelled.")
            return

def display_stages():
    if not target_stage_data:
        print("No stages available.")
        return
    
    print("\n--- Stage Names ---")
    for stage in target_stage_data:
        print(f"- {stage['name']} -")
        
    stage_view_prompt = input("\nEnter the name of a stage to view its details ('all' to view all, 'exit' to cancel): ").strip()

    if stage_view_prompt.lower() == 'exit':
        return
    
    if stage_view_prompt.lower() == 'all':
        for stage in target_stage_data:
            print(f"Stage Name: {stage['name']}, Capacity: {stage['capacity']}, Location: {stage['location']}, Performer: {stage['performer']}")
        return
    
    for stage in target_stage_data:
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