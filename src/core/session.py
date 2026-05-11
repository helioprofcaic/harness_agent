import os
import json
import uuid
import datetime

class SessionManager:
    def __init__(self, storage_dir="chats"):
        # Garante que o caminho de armazenamento seja absoluto para não ser afetado por os.chdir
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.storage_dir = os.path.join(project_root, storage_dir)
        os.makedirs(self.storage_dir, exist_ok=True)
        
        self.session_id = None

    def start_new_session(self) -> str:
        self.session_id = f"chat_{datetime.datetime.now().strftime('%Y%md_%H%M%S')}_{str(uuid.uuid4())[:4]}"
        return self.session_id

    def set_session(self, session_id: str):
        self.session_id = session_id

    def get_all_sessions(self) -> list:
        sessions = []
        for f in os.listdir(self.storage_dir):
            if f.endswith(".json"):
                sessions.append(f.replace(".json", ""))
        return sorted(sessions, reverse=True)

    def save_memory(self, memory: list):
        if not self.session_id:
            self.start_new_session()
            
        path = os.path.join(self.storage_dir, f"{self.session_id}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(memory, f, indent=4, ensure_ascii=False)

    def load_memory(self) -> list:
        if not self.session_id:
            return None
            
        path = os.path.join(self.storage_dir, f"{self.session_id}.json")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return None
