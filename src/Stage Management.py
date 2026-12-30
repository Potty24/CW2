from pathlib import Path
from typing import Any
import os
import importlib.util
import json

Stage = dict[str, Any]

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "stage.json"
PERFORMER_FILES = ("Performer Management.py", "Performer_Management.py")


def load_stages(file_path: str | Path = DATA_FILE) -> list[Stage]:
    path = Path(file_path)

    if not path.exists() or path.stat().st_size == 0:
        save_stages([], path)
        return []

    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except (ValueError, OSError) as e:
        raise RuntimeError(f"Could not load {path}.") from e

    if not isinstance(data, list):
        raise RuntimeError(f"{path} should contain a list of stage data.")

    return data


def save_stages(stage_data: list[Stage], file_path: str | Path = DATA_FILE) -> None:
    path = Path(file_path)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            json.dump(stage_data, f, indent=4)
    except OSError as e:
        raise RuntimeError(f"Could not save {path}.") from e


def check_stages(stage_data: list[Stage] | None = None) -> list[Stage]:
    if stage_data is None:
        return load_stages()
    return stage_data


def generate_stage_id(stage_data: list[Stage]) -> int:
    numeric_ids: list[int] = []
    for stage in stage_data:
        try:
            numeric_ids.append(int(stage.get("id", 0)))
        except (TypeError, ValueError):
            pass
    return max(numeric_ids, default=0) + 1


def get_stages(records: list[Stage] | None = None) -> list[Stage]:
    return load_stages() if records is None else records


def parse_capacity(capacity: object) -> int | None:
    if isinstance(capacity, bool):
        return None
    try:
        number = int(capacity)
    except (TypeError, ValueError):
        return None
    return number if number > 0 else None


def add_stage(
    name: str,
    capacity: int | str,
    location: str,
    performer: str | list[Stage] | None = None,
    stage_data: list[Stage] | None = None,
    records: list[Stage] | None = None,
) -> Stage | None:

    if isinstance(performer, list) and stage_data is None and records is None:
        records = performer
        performer = None

    should_save = stage_data is None and records is None
    target = load_stages() if should_save else (
        records if records is not None else stage_data
    )

    clean_name = str(name).strip()
    clean_location = str(location).strip()
    clean_performer = str(performer).strip() if performer is not None else ""
    clean_capacity = parse_capacity(capacity)

    if not clean_name or not clean_location or clean_capacity is None:
        return None

    new_stage: Stage = {
        "id": generate_stage_id(target),
        "name": clean_name,
        "capacity": clean_capacity,
        "location": clean_location,
        "performer": clean_performer or "none",
    }

    target.append(new_stage)
    if should_save:
        save_stages(target)

    return new_stage


def find_stage(stage_id: int | str, stage_data: list[Stage]) -> Stage | None:
    wanted = str(stage_id).strip().lower()
    for stage in stage_data:
        if str(stage.get("id", "")).strip().lower() == wanted:
            return stage
    return None


def update_stage(
    stage_id: int | str,
    name: str | None = None,
    capacity: int | str | None = None,
    location: str | None = None,
    performer: str | None = None,
    stage_data: list[Stage] | None = None,
    records: list[Stage] | None = None,
) -> Stage | None:

    should_save = stage_data is None and records is None
    target = load_stages() if should_save else (
        records if records is not None else stage_data
    )

    stage = find_stage(stage_id, target)
    if stage is None:
        return None

    changes: Stage = {}
    if name is not None:
        changes["name"] = str(name).strip()
    if location is not None:
        changes["location"] = str(location).strip()
    if capacity is not None:
        changes["capacity"] = parse_capacity(capacity)

    if any(value in ("", None) for value in changes.values()):
        return None

    if performer is not None:
        changes["performer"] = str(performer).strip() or "none"

    stage.update(changes)
    if should_save:
        save_stages(target)

    return stage


def delete_stage(stage_id: int | str, stage_data: list[Stage] | None = None) -> bool:

    should_save = stage_data is None
    target = load_stages() if should_save else stage_data

    wanted = str(stage_id).strip().lower()
    remaining = [
        stage for stage in target
        if str(stage.get("id", "")).strip().lower() != wanted
    ]

    if len(remaining) == len(target):
        return False

    if should_save:
        save_stages(remaining)
    else:
        target[:] = remaining
    return True


def print_stage_details(stage: Stage) -> None:
    print(f"ID: {stage['id']}, Stage Name: {stage['name']}, Capacity: {stage['capacity']}, Location: {stage['location']}, Performer: {stage['performer']}")


def display_stages(stage_data: list[Stage] | None = None) -> None:
    target = check_stages(stage_data)

    if not target:
        print("No stages available.")
        return

    print("\n--- Stage Names ---")
    for stage in target:
        print(f"- {stage['name']} -")

    choice = input("\nEnter the name of a stage to view its details:\n or..\n 1. to view all\n 2. to cancel/exit\nChoosing: ").strip().lower()

    if choice == "2":
        return

    if choice == "1":
        matches = target
    else:
        matches = [s for s in target if s["name"].lower() == choice]

    for stage in matches:
        print_stage_details(stage)

    if not matches:
        print("Invalid input.")


def get_performer_names() -> list[str]:
    folder = Path(__file__).resolve().parent

    for filename in PERFORMER_FILES:
        module_path = folder / filename

        if not module_path.is_file():
            continue

        try:
            spec = importlib.util.spec_from_file_location("performer_management", module_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            return [
                p["name"].strip()
                for p in module.get_performers()
                if isinstance(p, dict) and isinstance(p.get("name"), str) and p["name"].strip()
            ]
        except Exception as e:
            print(f"Could not load performers: {e}")
            return []

    print("Performer file not found.")
    return []


def prompt_performer() -> str | None:
    names = get_performer_names()
    lookup = {name.lower(): name for name in names}

    if names:
        print("\n--- Performers ---")
        for name in names:
            print(f"- {name}")
    else:
        print("No performers available. You can only enter 'none'.")

    while True:
        choice = input(
            "Enter performer name ('none' for no performer, 'cancel' to exit): "
        ).strip().lower()

        if choice in {"cancel", "exit"}:
            return None
        if choice == "none":
            return "none"
        if choice in lookup:
            return lookup[choice]

        print("Performer not found. Enter a name from the list, 'none' or 'cancel'.")


def update_stage_menu() -> None:
    stages = load_stages()
    
    if not stages:
        print("NO stages available.")
        return
    
    print("\n--- Current STage IDs ---")
    for item in stages:
        print(f"ID: {item['id']} - {item["name"]}")
        
    stage_id = input("Enter the ID of the stage you want to update: ").strip()

    stage = find_stage(stage_id, load_stages())
    if stage is None:
        print("Stage not found. Please check the ID and try again.")
        return

    print("\nCurrent details:")
    print_stage_details(stage)

    option = input("Enter what you want to update.\n 1. name\n 2. capacity\n 3. location\n 4. performer\n 5. to cancel/exit\nChoosing: ").strip()

    if option == "5":
        print("Update cancelled.")
        return

    fields = {"1": "name", "2": "capacity", "3": "location", "4": "performer"}
    field = fields.get(option)

    if field is None:
        print("Invalid option. Update cancelled.")
        return

    if field == "performer":
        value = prompt_performer()
        if value is None:
            print("Update cancelled.")
            return
    else:
        value = input(f"Enter the new {field}: ").strip()
        if not value:
            print("No input provided. Update cancelled.")
            return

    updated = update_stage(stage_id, **{field: value})
    if updated is None:
        print("Invalid input. Update cancelled.")
        return

    print("Updated details:")
    print_stage_details(updated)

def delete_stage_menu() -> None:
    stage_id = input("Enter the ID of the stage you want to delete: ").strip()
    stage = find_stage(stage_id, load_stages())

    if stage is None:
        print("Stage not found. Please check the ID and try again.")
        return

    choice = input(f"Confirm the deletion of '{stage['name']}'.\n 1. yes\n 2. no\nChoosing: ").strip()

    if choice == "1":
        if delete_stage(stage_id):
            print(f"Stage '{stage['name']}' has been deleted.")
    elif choice == "2":
        print("Deletion cancelled.")
    else:
        print("Invalid input. Deletion cancelled.")


def prompt_text(prompt: str, error: str) -> str | None:
    while True:
        value = input(prompt).strip()
        if value.lower() in {"cancel", "exit"}:
            return None
        if value:
            return value
        print(error)


def prompt_capacity() -> int | None:
    while True:
        value = input("Enter stage capacity (or 'cancel' to exit): ").strip()
        if value.lower() in {"cancel", "exit"}:
            return None
        capacity = parse_capacity(value)
        if capacity is not None:
            return capacity
        print("Stage capacity must be a positive integer. Please try again.")


def add_stage_menu() -> None:
    name = prompt_text(
        "Enter stage name (or 'cancel' to exit): ",
        "Stage name cannot be empty. Please try again.",
    )
    if name is None:
        print("Add cancelled.")
        return

    capacity = prompt_capacity()
    if capacity is None:
        print("Add cancelled.")
        return

    location = prompt_text(
        "Enter stage location (or 'cancel' to exit): ",
        "Stage location cannot be empty. Please try again.",
    )
    if location is None:
        print("Add cancelled.")
        return

    performer = prompt_performer()
    if performer is None:
        print("Add cancelled.")
        return

    added = add_stage(name, capacity, location, performer)
    if added:
        print_stage_details(added)

def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")
    
def pause() -> None:
    input("\nPress Enter to continue...")

def run_stage_management() -> None:
    actions = {
        "1": display_stages,
        "2": add_stage_menu,
        "3": update_stage_menu,
        "4": delete_stage_menu,
    }

    while True:
        clear_screen()
        print("\nSTAGE MANAGEMENT")
        print("1. Display  \n2. Add  \n3. Update  \n4. Delete  \n5. Back")
        choice = input("Choose: ").strip()

        if choice == "5":
            return

        action = actions.get(choice)
        if action is None:
            print("Invalid choice")
        else:
            action()
        pause()


if __name__ == "__main__":
    try:
        run_stage_management()
    except RuntimeError as e:
        print(e)