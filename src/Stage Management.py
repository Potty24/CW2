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
        
def get_stages(stage_data=None):
    
    if stage_data is None:
        return load_stages()
    
    return stage_data 

def check_stages(stage_data=None):
    
    return load_stages() if stage_data is None else stage_data

def generate_stage_id(stage_data):
    existing_ids = {str(stage.get("id", "")).strip() for stage in stage_data}
    num = len(stage_data) + 1
    while f"stage_{num}" in existing_ids:
        num += 1
    return f"stage_{num}"

def add_stage(name, capacity, location, performer=None, stage_data=None):
    acp_check = stage_data is None
    #acp_check means acceptance check, to check if a change is requested
    
    target_stage_data = load_stages() if acp_check else stage_data
    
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
    if acp_check:
        save_stages(target_stage_data)
        
    return new_stage

#continue here 
def update_stage(stage_id, name=None, capacity=None, location=None, performer=None, stage_data=None):
    acp_check = stage_data is None
    target_stage_data = load_stages() if acp_check else stage_data
    
    fs_id_find = str(stage_id).strip().lower()
    
    for stage in target_stage_data:
        
        if str(stage.get("id", "")).strip().lower() == fs_id_find:

            if name is not None:
                fs_name = str(name).strip()
                
                if not fs_name:
                    return None
                stage["name"] = fs_name
                
            if capacity is not None:
                if isinstance(capacity, int) or isinstance(capacity, bool) or capacity <= 0:
                    return None
                
                stage["capacity"] = capacity

            if location is not None:
                fs_location = str(location).strip()
                
                if not fs_location:
                    return None
                
                stage["location"] = fs_location
                
            if performer is not None:
                stage["performer"] = str(performer).strip()
            
            if acp_check:
                save_stages(target_stage_data)
                
            return stage
        
    return None
        
def delete_stage(stage_id, stage_data=None):
    acp_check = stage_data is None
    target_stage_data = load_stages() if acp_check else stage_data

    fs_id_find = str(stage_id).strip().lower()
    
    stage_update = []
    for stage in target_stage_data:
        
        if str(stage.get("id", "")).strip().lower() != fs_id_find:
            stage_update.append(stage)
    
    if len(stage_update) == len(target_stage_data):
        return False
    
    if acp_check:
        save_stages(stage_update)
    else:
        target_stage_data[:] = stage_update
    return True

def print_stage_details(stage):
    print(f"Stage Name: {stage['name']}, Capacity: {stage['capacity']}, Location: {stage['location']}, Performer: {stage['performer']}")

def display_stages(stage_data=None):
    target_stage_data = check_stages(stage_data)
    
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
            print_stage_details(stage)
        return
    
    for stage in target_stage_data:
        if stage['name'].lower() == stage_view_prompt.lower():
            print_stage_details(stage)
            return
        
    print("Stage not found. Please check the name and try again.")
        
def update_stage_menu():
    stage_id = input("Enter the ID of the stage you want to update (stage_n): ").strip()
    stage_data = load_stages()
    
    stage_check = None
    for n in stage_data:
        if str(n.get("id", "")).strip().lower() == stage_id.lower():
            stage_check = n
            break
        
    if stage_check is None:
        print("Stage not found. Please check the ID and try again.")
        return
    
    stage_update_prompt = input("Enter what you want to update (name, capacity, location, performer), or 'cancel' to exit: ").strip().lower()
    
    if stage_update_prompt == 'cancel':
        print("Update cancelled.")
        return 
    
    if stage_update_prompt not in ['name', 'capacity', 'location', 'performer']:
        print("Invalid option. Please choose from name, capacity, location, performer.")
        return
    
    update_input = input(f"Enter the new value for {stage_update_prompt}: ").strip()
    
    if not update_input:
        print("No input provided. Update cancelled.")
        return
    
    kwargs = {}
    if stage_update_prompt == 'capacity':
        try:
            kwargs['capacity'] = int(update_input)
        except ValueError:
            print("Invalid capacity. Update cancelled.")
            return
    else:
        kwargs[stage_update_prompt] = update_input
        
    updated_stage = update_stage(stage_id, **kwargs)
    if updated_stage is None:
        print("Invalid input. Update cancelled.")
        return
    
    print(f"Updated details: Name: {updated_stage['name']}, Capacity: {updated_stage['capacity']}, Location: {updated_stage['location']}, Performer: {updated_stage['performer']}")

def delete_stage_menu():
    stage_id = input("Enter the ID of the stage you want to delete (stage_n): ").strip()
    stage_data = load_stages()

    stage_check = None
    for n in stage_data:
        if str(n.get("id", "")).strip().lower() == stage_id.lower():
            stage_check = n
            break
        
    if stage_check is None:
        print("Stage not found. Please check the ID and try again.")
        return
    
    input_check = input(f"yes/no to confirm deletion of '{stage_check['name']}'. ").strip().lower()
    
    if input_check == 'yes':
        if delete_stage(stage_id):
            print(f"Stage '{stage_check['name']}' has been deleted.")
    elif input_check == 'no':
        print("Deletion cancelled.")
    else:
        print("Invalid input. Deletion cancelled.")    
        
def run_stage_management():
    while True:
        display_prompt = input("\nEnter 'display', 'add', 'update', 'delete', or 'exit': ").strip().lower()
        
        if display_prompt == "display":
            display_stages()
            
        elif display_prompt == "add":
            switch = False
            while True:
                name = input("Enter stage name (or 'cancel' to exit): ").strip()
                
                if name.lower() in {"cancel", "exit"}:
                    print("Add cancelled.")
                    switch = True
                    break
                
                if not name:
                    print("Stage name cannot be empty. PLease try again.")
                    continue
                break
            
            if switch:
                continue
            
            while True:
                capacity_check = input("Enter stage capacity (or 'cancel' to exit): ").strip()
                
                if capacity_check.lower() in {"cancel", "exit"}:
                    print("Add cancelled.")
                    switch = True
                    break
                
                try:
                    capacity = int(capacity_check)
                except ValueError:
                    print("Stage capacity must be an integer. Please try again.")
                    continue
                
                if capacity <= 0:
                    print("Stage capacity must be a positive integer. Please try again.")
                    continue
                break
            
            if switch:
                continue
                        
            while True:
                location = input("Enter stage location (or 'cancel' to exit): ").strip()
                
                if location.lower() in {"cancel", "exit"}:
                    print("Add cancelled.")
                    switch = True
                    break
                
                if not location:
                    print("Stage location cannot be empty. Please try again.")
                    continue
                break
            
            if switch:
                continue
            
            performer = input("Enter performer name: ").strip()
            
            added_stage = add_stage(name, capacity, location, performer)
            if added_stage:
                print(
                    f"Id: {added_stage['id']}, Stage Name: {added_stage['name']}, "
                    f"Capacity: {added_stage['capacity']}, Location: {added_stage['location']}, "
                    f"Performer: {added_stage['performer']}"
                )
                
        elif display_prompt == 'update':
            update_stage_menu()
            
        elif display_prompt == 'delete':
            delete_stage_menu()
            
        elif display_prompt == 'exit':
            break
        
        else:
            print("Invalid option. Please enter 'display', 'add', 'update', 'delete', or 'exit'.")
            
if __name__ == '__main__':
    run_stage_management()
    
# i'm genuinely tweaking, this took so long,each time i worked on it i had to spend an hour reading back what my variables do, i regret not writing comments.
