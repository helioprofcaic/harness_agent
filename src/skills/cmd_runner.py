import subprocess

def definir_ferramentas_cmd():
    return [
        {
            "type": "function",
            "function": {
                "name": "executar_comando",
                "description": "Executa um comando no terminal do sistema (Windows cmd/powershell). Útil para instalar pacotes, criar pastas ou rodar scripts.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "comando": {"type": "string", "description": "O comando a ser executado no terminal (ex: dir, pip install xyz)"}
                    },
                    "required": ["comando"]
                }
            }
        }
    ]

def executar_cmd(nome: str, args: dict) -> str:
    try:
        if nome == "executar_comando":
            comando = args["comando"]
            # Excecuta o comando e captura a saída
            result = subprocess.run(
                comando, 
                shell=True, 
                capture_output=True, 
                text=True,
                encoding='cp850', # Encoding comum no cmd do windows
                errors='replace'
            )
            
            output = result.stdout.strip()
            error = result.stderr.strip()
            
            if result.returncode == 0:
                return f"Comando executado com sucesso.\nSaída:\n{output}" if output else "Comando executado com sucesso (sem saída)."
            else:
                return f"Erro ao executar comando (Código {result.returncode}).\nSaída:\n{output}\nErro:\n{error}"
                
    except Exception as e:
        return f"Falha na execução do terminal: {str(e)}"
    
    return f"Erro: Ferramenta de terminal não implementada '{nome}'."
