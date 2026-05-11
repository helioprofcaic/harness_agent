import os
import requests
from openai import OpenAI

class LlmClient:
    """
    Cliente para interagir com uma LLM rodando localmente (ex: LM Studio).
    Utiliza a biblioteca oficial da OpenAI apontando para a porta local.
    """
    def __init__(self, base_url="http://localhost:1234/v1", api_key="lm-studio"):
        self.base_url = base_url
        self.api_key = api_key
        self.client = OpenAI(base_url=self.base_url, api_key=self.api_key)
        self.default_model = "local-model" # LM studio ignores model name usually, but it's required
    
    def check_connection(self):
        """Verifica se o LM Studio está online e com modelos carregados."""
        try:
            # Remove /v1 para acessar o endpoint de modelos corretamente se base_url incluir /v1
            base_url_clean = self.base_url.replace("/v1", "")
            response = requests.get(f"{base_url_clean}/v1/models", timeout=2)
            if response.status_code == 200:
                data = response.json()
                if "data" in data and len(data["data"]) > 0:
                    model_name = data["data"][0]["id"]
                    return True, model_name
                return False, "Nenhum modelo carregado no LM Studio"
            return False, f"Erro na API: {response.status_code}"
        except Exception:
            return False, "LM Studio Offline"

    def generate_response(self, messages: list, tools: list = None) -> dict:
        """ Envia mensagens com suporte opcional a ferramentas. Retorna um dict com content e tool_calls. """
        kwargs = {
            "model": self.default_model,
            "messages": messages,
            "temperature": 0.7
        }
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"
            
        try:
            response = self.client.chat.completions.create(**kwargs)
            message = response.choices[0].message
            
            # Converte tool_calls para lista de dicts para evitar erro de serialização JSON
            tool_calls_dict = None
            if message.tool_calls:
                tool_calls_dict = []
                for tool in message.tool_calls:
                    # Nas versões recentes do OpenAI SDK, os objetos tem model_dump()
                    try:
                        tool_calls_dict.append(tool.model_dump())
                    except AttributeError:
                        # Fallback para versões mais antigas ou outros objetos
                        tool_calls_dict.append({
                            "id": tool.id,
                            "type": tool.type,
                            "function": {
                                "name": tool.function.name,
                                "arguments": tool.function.arguments
                            }
                        })

            return {
                "content": message.content,
    "tool_calls": tool_calls_dict
}
        except Exception as e:
            print(f"\n[Erro do LLM]: Não foi possível gerar a resposta. {e}")
            return {"content": "Erro ao se comunicar com a LLM.", "tool_calls": None}

