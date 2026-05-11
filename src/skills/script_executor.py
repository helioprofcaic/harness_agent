import os
import subprocess

def definir_ferramentas_scripts():
    return [
        {
            "type": "function",
            "function": {
                "name": "listar_scripts",
                "description": "Lista todos os scripts disponíveis na pasta 'scripts/' que podem ser usados como habilidades extras.",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "executar_script_habilidade",
                "description": "Executa um script específico da pasta 'scripts/'. Use isso para tarefas complexas que já possuem automatização.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "nome_script": {
                            "type": "string",
                            "description": "O nome do arquivo (ex: 'backup_db.py' ou 'limpar_cache.bat')."
                        },
                        "argumentos": {
                            "type": "string",
                            "description": "Argumentos opcionais para passar ao script."
                        }
                    },
                    "required": ["nome_script"]
                }
            }
        }
    ]

def executar_scripts(nome_acao, args, origin_path=None):
    # Garante que scripts sejam buscados na origem do Harness, não no workspace atual
    base_path = origin_path if origin_path else os.getcwd()
    scripts_dir = os.path.join(base_path, "scripts")
    if not os.path.exists(scripts_dir):
        os.makedirs(scripts_dir)

    if nome_acao == "listar_scripts":
        try:
            files = os.listdir(scripts_dir)
            if not files:
                return "A pasta 'scripts/' está vazia. Nenhuma habilidade extra encontrada."
            return f"Scripts disponíveis em 'scripts/': {', '.join(files)}"
        except Exception as e:
            return f"Erro ao listar scripts: {e}"

    if nome_acao == "executar_script_habilidade":
        nome_script = args.get("nome_script")
        argumentos = args.get("argumentos", "")
        
        # Limpeza de prefixo redundante: se a LLM passar 'scripts/skills/test.py', 
        # removemos o 'scripts/' pois scripts_dir já o inclui.
        if nome_script.startswith("scripts/") or nome_script.startswith("scripts\\"):
            nome_script = nome_script[8:]

        script_path = os.path.join(scripts_dir, nome_script)

        if not os.path.exists(script_path):
            return f"Erro: O script '{nome_script}' não foi encontrado na pasta 'scripts/'."

        try:
            # Determina o comando com base na extensão
            cmd = []
            if nome_script.endswith(".py"):
                cmd = ["python", script_path]
            elif nome_script.endswith((".bat", ".cmd")):
                cmd = [script_path]
            else:
                # Tenta executar diretamente
                cmd = [script_path]
            
            if argumentos:
                cmd.extend(argumentos.split())

            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            output = f"Saída:\n{result.stdout}\n"
            if result.stderr:
                output += f"Erros:\n{result.stderr}"
            return output
        except Exception as e:
            return f"Erro ao executar script: {e}"
