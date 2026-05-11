import os
import platform

def definir_ferramentas_path():
    return [
        {
            "type": "function",
            "function": {
                "name": "path_mapear_ambiente",
                "description": "Retorna os caminhos absolutos do Harness Core e do diretório de trabalho atual para orientação do modelo.",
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
                "name": "path_validar_externo",
                "description": "Verifica se um caminho externo existe e se o agente tem permissão de leitura/escrita.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "caminho": {"type": "string", "description": "Caminho absoluto para validar"}
                    },
                    "required": ["caminho"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "path_converter_relativo",
                "description": "Converte um caminho absoluto em relativo ao Core ou ao Workspace para facilitar o uso em scripts.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "caminho_absoluto": {"type": "string", "description": "O caminho completo"},
                        "base": {"type": "string", "enum": ["core", "workspace"], "description": "A base de comparação"}
                    },
                    "required": ["caminho_absoluto", "base"]
                }
            }
        }
    ]

def executar_path(nome, args, origin_path):
    try:
        workspace_path = os.getcwd()

        if nome == "path_mapear_ambiente":
            return (
                f"### MAPA DE ORIENTAÇÃO ###\n"
                f"- **HARNESS CORE (Minha Origem):** {origin_path}\n"
                f"- **WORKING WORKSPACE (Onde estou):** {workspace_path}\n"
                f"- **SISTEMA OPERACIONAL:** {platform.system()}\n"
                f"- **USUÁRIO ATUAL:** {os.getlogin() if hasattr(os, 'getlogin') else 'unknown'}"
            )

        elif nome == "path_validar_externo":
            target = args['caminho']
            if not os.path.exists(target):
                return f"Erro: O caminho '{target}' não existe no sistema."
            
            perms = []
            if os.access(target, os.R_OK): perms.append("Leitura")
            if os.access(target, os.W_OK): perms.append("Escrita")
            
            tipo = "Diretório" if os.path.isdir(target) else "Arquivo"
            return f"Sucesso: {tipo} validado. Permissões: {', '.join(perms)}."

        elif nome == "path_converter_relativo":
            target = args['caminho_absoluto']
            base_dir = origin_path if args['base'] == 'core' else workspace_path
            try:
                rel = os.path.relpath(target, base_dir)
                return f"Caminho relativo: {rel}"
            except ValueError:
                return f"Erro: O caminho está em uma unidade de disco diferente da base."

    except Exception as e:
        return f"Erro na execução da skill de path: {str(e)}"
