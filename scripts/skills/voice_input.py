import speech_recognition as sr
import os
import sys
from datetime import datetime

def listen_and_save(filename=None):
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print(" [OUVINDO...] Fale agora para transcrever para o chat.")
        r.adjust_for_ambient_noise(source)
        audio = r.listen(source)

    try:
        text = r.recognize_google(audio, language='pt-BR')
        print(f" [TRANSCRITO]: {text}")
        
        prompts_dir = os.path.join(os.getcwd(), "prompts_chat")
        os.makedirs(prompts_dir, exist_ok=True)
        
        if not filename:
            filename = f"prompt_voz_{datetime.now().strftime('%H%M%S')}.txt"
        
        path = os.path.join(prompts_dir, filename)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
            
        return f"Sucesso! Texto salvo em prompts_chat/{filename}"
    except Exception as e:
        return f"Erro na transcrição: {e}"

if __name__ == "__main__":
    # Argumento opcional para nome do arquivo
    fname = sys.argv[1] if len(sys.argv) > 1 else None
    print(listen_and_save(fname))