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
       
            return records if isinsctance(records, list) else []

        except (json.JSONDecodeError, OSError):
            return []


        


    
    


