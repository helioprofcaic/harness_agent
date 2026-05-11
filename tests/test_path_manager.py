import pytest
import os
from src.skills.path_manager import executar_path

def test_path_mapear_ambiente():
    origin = os.getcwd()
    res = executar_path("path_mapear_ambiente", {}, origin)
    assert "HARNESS CORE" in res
    assert "WORKING WORKSPACE" in res
    assert origin in res

def test_path_validar_externo_existente():
    # Testa o próprio arquivo atual
    path = os.path.abspath(__file__)
    res = executar_path("path_validar_externo", {"caminho": path}, os.getcwd())
    assert "Sucesso" in res
    assert "Leitura" in res

def test_path_validar_externo_inexistente():
    res = executar_path("path_validar_externo", {"caminho": "/caminho/fantasma/123"}, os.getcwd())
    assert "Erro" in res
