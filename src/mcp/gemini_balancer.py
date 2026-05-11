import os
import json
import requests
from dotenv import load_dotenv

# Carrega variáveis do arquivo .env se existir
load_dotenv()

class GeminiBalancer:
    """Semiagente para balanceamento de carga e tarefas multimodais (Imagens, Música, Tokens longos)."""
    
    def __init__(self, api_key=None):
        # Tenta pegar a chave do argumento, depois do ambiente (.env ou sistema)
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.endpoint = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"

    def process_multimodal(self, prompt, task_type="text"):
        """Envia tarefas pesadas ou multimodais para o Gemini."""
        if not self.api_key:
            return "Erro: API Key do Gemini não configurada no arquivo .env ou variáveis de ambiente."

        # Ajuste de prompt baseado no tipo de tarefa
        if task_type == "image":
            full_prompt = f"Descreva detalhadamente uma imagem para um gerador DALL-E baseada neste tema: {prompt}"
        elif task_type == "music":
            full_prompt = f"Gere uma estrutura musical (estilo, BPM, acordes, letra) para: {prompt}"
        else:
            full_prompt = prompt

        payload = {
            "contents": [{"parts": [{"text": full_prompt}]}]
        }

        try:
            # Note: O Gemini usa a chave como query parameter
            response = requests.post(f"{self.endpoint}?key={self.api_key}", json=payload, timeout=30)
            data = response.json()
            
            if 'candidates' in data and len(data['candidates']) > 0:
                result = data['candidates'][0]['content']['parts'][0]['text']
                return result
            else:
                return f"Erro na resposta do Gemini: {json.dumps(data)}"
        except Exception as e:
            return f"Erro ao balancear com Gemini: {str(e)}"
