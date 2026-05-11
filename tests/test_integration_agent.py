import pytest
import os
from src.core.agent import Agent

@pytest.fixture
def agent():
    return Agent()

def test_agent_integration_path_and_files(agent, tmp_path):
    """Verifica se o agente consegue usar as ferramentas de path e arquivo em conjunto."""
    # Define um arquivo de teste
    test_file = tmp_path / "integracao.txt"
    conteudo = "Teste de Integração Harness AI"
    
    # Simula a execução da ferramenta via Agent (sem chamar a LLM, testando a rota interna)
    res_escrita = agent._execute_tool("escrever_arquivo", {"caminho": str(test_file), "conteudo": conteudo})
    assert "Sucesso" in res_escrita
    
    res_leitura = agent._execute_tool("ler_arquivo", {"caminho": str(test_file)})
    assert res_leitura == conteudo

def test_agent_mcp_routing(agent):
    """Verifica se o agente rota corretamente para os novos especialistas MCP."""
    # Testa rota para o Research Expert
    res = agent._execute_tool("mcp_buscar_referencias", {"tema": "IA"})
    assert "tema" in res
    assert "IA" in res

    # Testa rota para o Tester Expert (comando dummy)
    res_test = agent._execute_tool("mcp_executar_teste", {"comando": "echo 'Harness Test'"})
    assert "SUCESSO" in res_test or "Harness Test" in res_test
