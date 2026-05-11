import os
import asyncio
from gtts import gTTS

class TTSExpert:
    """Semiagente especialista em conversão de Texto para Fala (TTS)."""
    
    def __init__(self, output_dir):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_audio(self, text, filename=None, lang='pt-br'):
        """Converte texto em MP3 e salva no diretório de downloads/mídia."""
        if not text:
            return "Erro: Nenhum texto fornecido para conversão."
            
        if not filename:
            # Gera um nome baseado no timestamp ou resumo do texto
            import time
            filename = f"tts_audio_{int(time.time())}.mp3"
        
        if not filename.endswith(".mp3"):
            filename += ".mp3"
            
        file_path = os.path.join(self.output_dir, filename)
        
        try:
            tts = gTTS(text=text, lang=lang)
            tts.save(file_path)
            
            # Retorna o caminho absoluto para que o Orquestrador possa informar ao Player
            return {
                "status": "sucesso",
                "caminho": os.path.abspath(file_path),
                "mensagem": f"Áudio gerado com sucesso: {filename}"
            }
        except Exception as e:
            return {"status": "erro", "mensagem": f"Falha ao gerar áudio: {str(e)}"}
