# Performer Management system
# Incomplete: Add, update, delete;
# Completed: view, name, genre, contact details;

import json
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "performers.json")


all_performers = [
    {
        "id": "perf_1",
        "song_name": "TOO BAD",
        "name": "G-Dragon",
        "genre": "K-Pop / Hip-Hop",
        "release_year": 2025,
        "song_duration": "2:40",
        "contact_details": "gdragon@yg.com",
        "view": "69 million",
    },
    {
        "id": "perf_2",
        "song_name": "We don't talk anymore",
        "name": "Charlie Puth",
        "genre": "Pop",
        "release_year": 2016,
        "song_duration": "3:50",
        "contact_details": "charlieputh@atlantic.com",
        "view": "3.6 billion",
    },
    {
        "id": "perf_3",
        "song_name": "thank u, next",
        "name": "Ariana Grande",
        "genre": "Pop / R&B",
        "release_year": 2018,
        "song_duration": "5:31",
        "contact_details": "arianagrande@republic.com",
        "view": "904 billion",
    }
]

def load_performers(file_path=DATA_FILE):
    global all_performers
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                all_performers = data
    return all_performers

def save_performers(file_path=DATA_FILE):
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(all_performers, f, indent=4, ensure_ascii=False)

def _format_performer(p):
    return (
        "ID: " + str(p.get("id", ""))
        + " | Name: " + str(p.get("name", ""))
        + " | Genre: " + str(p.get("genre", ""))
        + " | Song Name: " + str(p.get("song_name", ""))
        + " | Release Year: " + str(p.get("release_year", ""))
        + " | Song Duration: " + str(p.get("song_duration", ""))
        + " | Contact Details: " + str(p.get("contact_details", ""))
        + " | View Count: " + str(p.get("view", ""))

    )

def view_performers():
    if not all_performers:
        print("No performers available.")
        return []
    print("\n--- Performer List ---")
    for p in all_performers:
        print(_format_performer(p))
    return all_performers

def display_performer():
    while True:
        print("\n--- Performer Names ---")
        for performer in all_performers:
            print(f"- {performer['name']} -")

        performer_view_prompt = input("\nEnter the name of a performer to view its details ('all' to view all, 'exit' to return): "
        ).strip()

        if performer_view_prompt.lower() == "exit":
           return
        
        if performer_view_prompt.lower() == "all":
            view_performers()
            continue

        found = False
        for performer in all_performers:
            if performer["name"].lower() == performer_view_prompt.lower():
                print("\n--- Performer Details ---")
                print(_format_performer(performer))
                found = True
                break
        if not found:
            print("Performer not found. Please check the name and try again.")

def add_performer(
    name=None,
    genre=None,
    contact_details=None,
    song_name="",
    release_year=None,
    song_duration="",
    view="",
    performer_id=None,
):
    if name is None:
        name = input("Enter performer name: ").strip()
    if genre is None:
        genre = input("Enter genre: ").strip()
    if contact_details is None:
        contact_details = input("Enter contact details (optional): ").strip()
    if song_name == "":
        song_name = input("Enter song name (optional): ").strip()
    if release_year is None:
        year_input = input("Enter release year (optional): ").strip()
        release_year = int(year_input) if year_input.isdigit() else year_input
    if song_duration == "":
        song_duration = input("Enter song duration (optional): ").strip()
    if view == "":
        view_input = input("Enter view count (e.g. 100 million, optional): ").strip()
        view = int(view_input) if view_input.isdigit() else view_input

    if not name or not genre or not contact_details:
        print("Name, genre, and contact details are required.")
        return None
    if performer_id is None:
        performer_id = f"perf_{len(all_performers) + 1}"

    new_performer = {
        "id": performer_id,
        "song_name": song_name,
        "name": name,
        "genre": genre,
        "release_year": release_year,
        "song_duration": song_duration,
        "contact_details": contact_details,
        "view": view,
    }
    all_performers.append(new_performer)
    save_performers()
    print(f"Added performer '{name}' successfully.")
    return new_performer

def update_performer(target_name=None, updated_fields=None):
    if target_name is None:
        target_name = input("Enter the name of the performer to update: ").strip()

    for performer in all_performers:
        if performer["name"].lower() == target_name.lower():
            if updated_fields is None:
                updated_fields = {}
                new_name = input(f"New name ({performer['name']}): ").strip()
                new_song = input(f"New song name ({performer['song_name']}): ").strip()
                new_genre = input(f"New genre ({performer['genre']}): ").strip()
                new_year = input(f"New release year ({performer['release_year']}): ").strip()
                new_duration = input(f"New song duration ({performer['song_duration']}): ").strip()
                new_contact = input(f"New contact details ({performer['contact_details']}): ").strip()
                new_view = input(f"New view ({performer['view']}): ").strip()

                updated_fields = {}
                if new_name:
                    updated_fields["name"] = new_name
                if new_genre:
                    updated_fields["genre"] = new_genre
                if new_contact:
                    updated_fields["contact_details"] = new_contact
                if new_view:
                    updated_fields["view"] = new_view
                if new_song:
                    updated_fields["song_name"] = new_song
                if new_year:
                    updated_fields["release_year"] = int(new_year) if new_year.isdigit() else new_year
                if new_duration:
                    updated_fields["song_duration"] = new_duration

        performer.update(updated_fields)
        save_performers()
        print(f"Updated performer '{performer['name']}' successfully.")
        return performer

    print("Performer not found.")
    return None

def performer_menu():
    load_performers()
    while True:
        print("\n--- Performer Management Menu ---")
        print("1. View Performers")
        print("2. Add Performer")
        print("3. Update Performer")
        print("4. Delete Performer")
        print("5. Exit")

        choice = input("Choose an option (1-5): ").strip()
        if choice == "1":
            display_performer()
        elif choice == "2":
            add_performer()
        elif choice == "3":
            update_performer()
        elif choice == "4":
            delete_performer()
        elif choice == "5" or choice.lower() == "exit":
            break
        else:
            print("Invalid option. Please try again.")

if __name__ == "__main__":
    performer_menu()