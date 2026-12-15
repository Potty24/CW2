import jason #file gốc đọc và ghi dữ liệu
from pathlip import Path #xử lí đường dẫn và tìm vị trí file dễ dàng hơn

DATA_FILE = Path(__file__).resolve().parent / "data" / "tickets.json"

def load_records():
    if not DATA_FILE.exists():
        return []
    


