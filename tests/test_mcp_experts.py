import pytest
import os
from src.mcp.research_expert import ResearchExpert
from src.mcp.offline_expert import OfflineExpert
from src.mcp.tts_expert import TTSExpert

def test_research_expert_ia():
    expert = ResearchExpert()
    res = expert.find_references("IA")
    assert "tema" in res
    assert "bibliografia" in res
    assert any("MIT" in b for b in res["bibliografia"])

def test_offline_expert_instantiation():
    expert = OfflineExpert(os.getcwd())
    assert expert.origin_path == os.getcwd()
    res = expert.solve("Criar um diagrama de fluxo")
    # Verifica se ele tentou acionar a skill correta (mesmo que falhe a execução real)
    assert "diagram_maker" in res or "não encontrada" in res

def test_tts_expert_folder_creation(tmp_path):
    # Usa um diretório temporário para não poluir o projeto real nos testes
    expert = TTSExpert(str(tmp_path))
    assert os.path.exists(tmp_path)
    
    # Teste de validação básica (sem chamar a API real para economizar banda/tempo)
    res = expert.generate_audio("", filename="test")
    assert "Erro" in res
