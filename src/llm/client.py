import os
import requests
import json
from openai import OpenAI
import tiktoken # Importa a biblioteca tiktoken

class LlmClient:
    """
    Cliente para interagir com uma LLM rodando localmente (ex: LM Studio).
    Utiliza a biblioteca oficial da OpenAI apontando para a porta local.
    """
    def __init__(self, base_url="http://localhost:1234/v1", api_key="lm-studio", max_context=4096):
        self.base_url = base_url
        self.api_key = api_key
        self.client = OpenAI(base_url=self.base_url, api_key=self.api_key)
        self.default_model = "local-model" # LM studio ignores model name usually, but it's required
        self.encoding = tiktoken.get_encoding("cl100k_base") # Codificação para modelos GPT-3.5/4
        self.max_context = max_context
        self.max_response_reserve = 800 # Reserva para a resposta da IA

    def num_tokens_from_messages(self, messages, model="gpt-4"):
        """Retorna o número de tokens usados por uma lista de mensagens."""
        # Adaptação da função de contagem de tokens da OpenAI
        # https://github.com/openai/openai-cookbook/blob/main/examples/How_to_count_tokens_with_tiktoken.ipynb
        
        if model in {
            "gpt-3.5-turbo-0613",
            "gpt-3.5-turbo-16k-0613",
            "gpt-4-0314",
            "gpt-4-32k-0314",
            "gpt-4-0613",
            "gpt-4-32k-0613",
        }:
            tokens_per_message = 3
            tokens_per_name = 1
        elif model == "gpt-3.5-turbo":
            # print("Warning: gpt-3.5-turbo may change over time. Returning num tokens assuming gpt-3.5-turbo-0613.")
            return self.num_tokens_from_messages(messages, model="gpt-3.5-turbo-0613")
        elif model == "gpt-4":
            # print("Warning: gpt-4 may change over time. Returning num tokens assuming gpt-4-0613.")
            return self.num_tokens_from_messages(messages, model="gpt-4-0613")
        else:
            tokens_per_message = 4  # every message follows <|start|>{role/name}\n{content}<|end|>\n
            tokens_per_name = -1  # no name is expected if role is not system
        
        num_tokens = 0
        for message in messages:
            num_tokens += tokens_per_message
            for key, value in message.items():
                if not value:
                    continue
                if isinstance(value, str):
                    num_tokens += len(self.encoding.encode(value))
                elif key == "tool_calls" and isinstance(value, list):
                    # Converte chamadas de ferramentas para JSON para estimar tokens e evitar erro de tipo
                    num_tokens += len(self.encoding.encode(json.dumps(value)))

                if key == "name":
                    num_tokens += tokens_per_name
        num_tokens += 3  # every reply is primed with <|start|>assistant<|end|>
        return num_tokens

    def check_connection(self):
        """Verifica se o LM Studio está online e com modelos carregados."""
        try:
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

    def trim_messages(self, messages: list) -> list:
        """
        Remove as mensagens mais antigas se o limite de tokens for excedido,
        preservando sempre a mensagem de sistema (se houver).
        """
        if not messages:
            return []
            
        # Adiciona uma margem de segurança de 10% para diferenças de tokenização entre tiktoken e o modelo local
        limit = int((self.max_context - self.max_response_reserve) * 0.9)
        
        # Identifica se a primeira mensagem é de sistema para protegê-la
        system_message = messages[0] if messages[0].get("role") == "system" else None
        
        current_messages = list(messages)
        
        while self.num_tokens_from_messages(current_messages) > limit:
            if len(current_messages) > (2 if system_message else 1):
                # Remove a mensagem mais antiga após a de sistema
                idx_to_remove = 1 if system_message else 0
                current_messages.pop(idx_to_remove)
            else:
                # Se só restou a de sistema ou uma única mensagem e ainda está grande
                break
                
        return current_messages

    def generate_response(self, messages: list, tools: list = None) -> dict:
        """ Envia mensagens com suporte opcional a ferramentas. Retorna um dict com content e tool_calls. """
        messages = self.trim_messages(messages)
        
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
            
            tool_calls_dict = None
            if message.tool_calls:
                tool_calls_dict = []
                for tool in message.tool_calls:
                    try:
                        tool_calls_dict.append(tool.model_dump())
                    except AttributeError:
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
