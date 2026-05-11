import os
import json

WORKSPACE_CONFIG_FILE = os.path.join("Tasks", "workspace_config.json")

def _load_workspace_path():
    """Carrega o caminho do workspace persistido."""
    if os.path.exists(WORKSPACE_CONFIG_FILE):
        try:
            with open(WORKSPACE_CONFIG_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)
                return config.get("path")
        except json.JSONDecodeError:
            pass # Arquivo corrompido, retorna None
    return None

def _save_workspace_path(path):
    """Salva o caminho do workspace para persistência."""
    os.makedirs(os.path.dirname(WORKSPACE_CONFIG_FILE), exist_ok=True)
    with open(WORKSPACE_CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump({"path": path}, f, indent=2, ensure_ascii=False)

def definir_ferramentas_workspace():
    return [
        {
            "type": "function",
            "function": {
                "name": "workspace_definir_diretorio",
                "description": "Define o diretório de trabalho principal (workspace) para o agente operar. Este caminho será persistido entre as sessões.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "caminho": {"type": "string", "description": "Caminho absoluto do diretório a ser definido como workspace."}
                    },
                    "required": ["caminho"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "workspace_obter_caminho_atual",
                "description": "Retorna o caminho absoluto do diretório de trabalho (workspace) atualmente configurado para o agente.",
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
                "name": "workspace_listar_conteudo",
                "description": "Lista o conteúdo (arquivos e diretórios) de um caminho dentro do workspace configurado. Útil para explorar o projeto ativo.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "caminho_relativo": {"type": "string", "description": "Caminho relativo ao workspace configurado (ex: '.', 'src/', 'docs/')."}
                    },
                    "required": ["caminho_relativo"]
                }
            }
        }
    ]

def executar_workspace(nome: str, args: dict) -> str:
    try:
        current_workspace = _load_workspace_path()
        
        if nome == "workspace_definir_diretorio":
            caminho = args["caminho"]
            abs_caminho = os.path.abspath(caminho)
            if not os.path.isdir(abs_caminho):
                return f"Erro: O caminho '{caminho}' não é um diretório válido."
            _save_workspace_path(abs_caminho)
            return f"Sucesso: Workspace definido para '{abs_caminho}'."

        elif nome == "workspace_obter_caminho_atual":
            if current_workspace:
                return f"Workspace atual: '{current_workspace}'."
            return "Nenhum workspace configurado. Use 'workspace_definir_diretorio' para configurar um."

        elif nome == "workspace_listar_conteudo":
            if not current_workspace or not os.path.isdir(current_workspace):
                return "Erro: Nenhum workspace configurado ou o caminho configurado não é válido. Configure um workspace primeiro."
            
            caminho_relativo = args.get("caminho_relativo", ".")
            full_path = os.path.join(current_workspace, caminho_relativo)
            
            if not os.path.isdir(full_path):
                return f"Erro: O caminho '{caminho_relativo}' não é um diretório válido dentro do workspace."
            
            itens = os.listdir(full_path)
            return f"Conteúdo de '{caminho_relativo}' no workspace:\n" + "\n".join(itens) if itens else "O diretório está vazio."

    except Exception as e:
        return f"Erro na execução da skill de workspace: {str(e)}"
