import pytest
from unittest.mock import MagicMock
from src.llm.client import LlmClient

def test_generate_response_direct_messages(mocker):
    # Mock do OpenAI client
    mock_openai = mocker.patch('src.llm.client.OpenAI')
    mock_instance = mock_openai.return_value
    
    mock_choice = MagicMock()
    mock_choice.message.content = "Resposta Mockada"
    mock_choice.message.tool_calls = None
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]
    
    mock_instance.chat.completions.create.return_value = mock_response
    
    # Teste
    client = LlmClient()
    msgs = [
        {"role": "system", "content": "You are a bot"},
        {"role": "user", "content": "Hello"}
    ]
    response = client.generate_response(msgs)
    
    # Validação
    assert response["content"] == "Resposta Mockada"
    call_kwargs = mock_instance.chat.completions.create.call_args.kwargs
    
    # Agora o teste reflete o que foi enviado de verdade
    assert call_kwargs['messages'][0]['role'] == 'system'
    assert call_kwargs['messages'][1]['role'] == 'user'
