#Incompletd:  update, delete;
#Completed: view, stage name, capacity, location, performer, add,;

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

def display_stages():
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
    display_prompt = input("\nEnter 'display' to show all stage names or 'exit' to quit: ")
    if display_prompt.lower() == 'display':
        display_stages()
    elif display_prompt.lower() == 'exit':
        break
    elif display_prompt.lower() == 'add':
        name = input("Enter stage name: ")
        capacity = int(input("Enter stage capacity: "))
        location = input("Enter stage location: ")
        performer = input("Enter performer name: ")
        add_stage(name, capacity, location, performer)
        