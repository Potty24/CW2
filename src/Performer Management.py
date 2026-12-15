#Incompletd: Add, update, delete;
#Completed: view, stage name, capacity, location, performer;

all_performers = [
    {
        "id": "performer_1",
        "name": "placeholder1",
        "genre": "Pop",
        "stage": "stage1",
        "performance_time": "20:00",
    },
    {
        "id": "performer_2",
        "name": "placeholder2",
        "genre": "Rock",
        "stage": "stage2",
        "performance_time": "25:00",
    },
    {
        "id": "performer_3",
        "name": "placeholder3",
        "genre": "Jazz",
        "stage": "stage3",
        "performance_time": "30:00",
    },   
]

def display_performer():
    print("\n--- Performers Names ---")
    for performer in all_performers:
        print(f"- {performer['name']} -")
        
    performer_view_prompt = input("\nEnter the name of a performer to view its details ('all' to view all, 'exit' to cancel): ").strip()

    if performer_view_prompt.lower() == 'exit':
        return
    
    if performer_view_prompt.lower() == 'all':
        for performer in all_performers:
            print(f"Performer Name: {performer['name']}, Genre: {performer['genre']}, Performance Time: {performer['performance_time']}")
        return
    
    for performer in all_performers:
        if performer['name'].lower() == performer_view_prompt.lower():
            print(f"Performer Name: {performer['name']}, Genre: {performer['genre']}, Performance Time: {performer['performance_time']}")
            return
        
    print("Performer not found. Please check the name and try again.")
        
while True:
    display_prompt = input("\nEnter 'display' to show all performer names or 'exit' to quit: ")
    if display_prompt.lower() == 'display':
        display_performer()
    elif display_prompt.lower() == 'exit':
        break