import pytest
import os
from src.skills.file_manager import executar_filesystem
from src.skills.script_executor import executar_scripts

def test_escrever_e_ler_arquivo(tmp_path):
    # Usando caminhos temporários seguros
    test_file = str(tmp_path / "test_mission.md")
    content = "# Missao Teste\nStatus: OK"
    
    # Testa escrita
    res_write = executar_filesystem("escrever_arquivo", {"caminho": test_file, "conteudo": content})
    assert "Sucesso" in res_write
    assert os.path.exists(test_file)
    
    # Testa leitura
    res_read = executar_filesystem("ler_arquivo", {"caminho": test_file})
    assert content in res_read

def test_ler_arquivo_inexistente():
    res = executar_filesystem("ler_arquivo", {"caminho": "arquivo_que_nao_existe_12345.txt"})
    assert "Erro" in res

def test_listar_scripts_basics():
    # Verifica se a ferramenta de listar scripts ao menos retorna uma string
    res = executar_scripts("listar_scripts", {})
    assert isinstance(res, str)
    assert "Scripts disponíveis" in res or "está vazia" in res
