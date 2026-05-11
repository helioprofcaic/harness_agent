import os

def definir_ferramentas_session_logs():
    return [
        {
            "type": "function",
            "function": {
                "name": "session_consultar_log",
                "description": "Lê o conteúdo de um arquivo de log de sessão anterior (ex: session_chat_2023-10-26.txt) da pasta Tasks/logs/ para relembrar conversas passadas.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "nome_arquivo": {"type": "string", "description": "Nome completo do arquivo de log (ex: session_chat_2023-10-26.txt)"}
                    },
                    "required": ["nome_arquivo"]
                }
            }
        }
    ]

def executar_session_log(nome: str, args: dict) -> str:
    if nome == "session_consultar_log":
        log_dir = os.path.join(os.getcwd(), "Tasks", "logs")
        file_name = args.get("nome_arquivo")
        file_path = os.path.join(log_dir, file_name)

        if not os.path.exists(file_path):
            return f"Erro: Arquivo de log '{file_name}' não encontrado em {log_dir}."
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return f"Conteúdo do log '{file_name}':\n```\n{content}\n```"
        except Exception as e:
            return f"Erro ao ler o log '{file_name}': {str(e)}"
    
    return f"Erro: Ferramenta de log de sessão desconhecida '{nome}'."
