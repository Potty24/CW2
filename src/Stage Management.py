#Incompletd: Add, update, delete;
#Completed: view, stage name, capacity, location, performer;

stage_1 = {
    
    "name": "placeholder1",
    "capacity": 9,
    "location": "place1",
    "performer": "none1",
}
stage_2 = {
    
    "name": "placeholder2",
    "capacity": 99,
    "location": "place2",
    "performer": "none2",
}
stage_3 = {
    
    "name": "placeholder3",
    "capacity": 999,
    "location": "place3",
    "performer": "none3",
}

all_stages = [stage_1, stage_2, stage_3]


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
        
while True:
    display_prompt = input("\nEnter 'display' to show all stage names or 'exit' to quit: ")
    if display_prompt.lower() == 'display':
        display_stages()
    elif display_prompt.lower() == 'exit':
        break