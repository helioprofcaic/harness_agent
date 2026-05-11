import pytest
import os
import shutil
from src.core.session import SessionManager

@pytest.fixture
def temp_session_manager(tmp_path):
    # Cria um diretório temporário para não sujar os chats reais
    storage = tmp_path / "test_chats"
    storage.mkdir()
    return SessionManager(storage_dir=str(storage))

def test_start_new_session(temp_session_manager):
    session_id = temp_session_manager.start_new_session()
    assert session_id.startswith("chat_")
    assert temp_session_manager.session_id == session_id

def test_save_and_load_memory(temp_session_manager):
    temp_session_manager.start_new_session()
    memory_data = [{"role": "user", "content": "Teste de Memória"}]
    
    # Salva
    temp_session_manager.save_memory(memory_data)
    
    # Verifica se arquivo existe
    path = os.path.join(temp_session_manager.storage_dir, f"{temp_session_manager.session_id}.json")
    assert os.path.exists(path)
    
    # Carrega
    loaded = temp_session_manager.load_memory()
    assert loaded == memory_data

def test_get_all_sessions(temp_session_manager):
    temp_session_manager.start_new_session()
    temp_session_manager.save_memory([])
    
    sessions = temp_session_manager.get_all_sessions()
    assert len(sessions) == 1
    assert sessions[0] == temp_session_manager.session_id
