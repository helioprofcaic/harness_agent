import os
import subprocess
import platform

def definir_ferramentas_filesystem():
    return [
        {
            "type": "function",
            "function": {
                "name": "ler_arquivo",
                "description": "Lê o conteúdo de um arquivo do disco e retorna como texto. Útil para ler código fonte ou logs.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "caminho": {"type": "string", "description": "Caminho absoluto ou relativo do arquivo"}
                    },
                    "required": ["caminho"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "listar_diretorio",
                "description": "Lista as pastas e arquivos contidos em um diretório. Muito útil para explorar o workspace ou achar arquivos perdidos.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "caminho": {"type": "string", "description": "Caminho da pasta a listar (ex: ./ ou src/)"}
                    },
                    "required": ["caminho"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "escrever_arquivo",
                "description": "Cria um novo arquivo ou sobrescreve um existente com o conteúdo informado.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "caminho": {"type": "string", "description": "Caminho onde será salvo o arquivo"},
                        "conteudo": {"type": "string", "description": "Código completo ou texto puro a ser escrito"}
                    },
                    "required": ["caminho", "conteudo"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "remover_arquivo",
                "description": "Apaga um arquivo do disco. Use com cautela.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "caminho": {"type": "string", "description": "Caminho do arquivo a ser deletado"}
                    },
                    "required": ["caminho"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "reproduzir_midia",
                "description": "Reproduz um arquivo de áudio ou vídeo usando o player padrão do sistema.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "caminho": {"type": "string", "description": "Caminho do arquivo de mídia (mp3, wav, mp4, avi, etc.)"}
                    },
                    "required": ["caminho"]
                }
            }
        }
    ]

def executar_filesystem(nome: str, args: dict, base_path: str = None) -> str:
    try:
        caminho_bruto = args.get("caminho", "")
        caminho = caminho_bruto
        if base_path and not os.path.isabs(caminho):
            caminho = os.path.join(base_path, caminho)

        if nome == "ler_arquivo":
            if not os.path.isfile(caminho):
                return f"Erro: Arquivo não encontrado em {caminho}"
            try:
                with open(caminho, 'r', encoding='utf-8') as f:
                    return f.read()
            except UnicodeDecodeError:
                return f"Erro: O arquivo em '{caminho}' parece ser binário e não pode ser lido como texto. Se for mídia, use 'reproduzir_midia'."
                
        elif nome == "listar_diretorio":
            if not os.path.isdir(caminho):
                return f"Erro: Diretório não encontrado em {caminho}"
            itens = os.listdir(caminho)
            return "Conteúdo:\n" + "\n".join(itens) if itens else "O diretório está vazio."

        elif nome == "escrever_arquivo":
            conteudo = args["conteudo"]
            # Garante que as pastas pai existam
            diretorio_pai = os.path.dirname(os.path.abspath(caminho))
            if diretorio_pai:
                os.makedirs(diretorio_pai, exist_ok=True)
            with open(caminho, 'w', encoding='utf-8') as f:
                f.write(conteudo)
            return f"Sucesso: Arquivo criado/atualizado em {caminho} com {len(conteudo)} caracteres."

        elif nome == "remover_arquivo":
            if not os.path.exists(caminho):
                return f"Erro: Arquivo não existe em {caminho}"
            os.remove(caminho)
            return f"Sucesso: Arquivo removido em {caminho}"

        elif nome == "reproduzir_midia":
            if not os.path.isfile(caminho):
                return f"Erro: Arquivo não encontrado em {caminho}"
            
            # Lógica inspirada no video_player.py para arquivos .strm
            if caminho.lower().endswith(".strm"):
                try:
                    with open(caminho, 'r', encoding='utf-8') as f:
                        link = f.read().strip()
                    if link.startswith("http"):
                        return f"Sucesso: Link de stream detectado ({os.path.basename(caminho)}). Para ouvir no seu dispositivo atual, clique no arquivo no Explorer da interface NiceGUI."
                    else:
                        caminho = link # Resolve caminho local dentro do strm se houver
                except Exception as e:
                    return f"Erro ao processar .strm: {str(e)}"

            sistema = platform.system()
            if sistema == "Windows":
                os.startfile(os.path.abspath(caminho))
            elif sistema == "Darwin": # macOS
                subprocess.run(["open", caminho])
            else: # Linux
                subprocess.run(["xdg-open", caminho])
            return f"Sucesso: Reproduzindo {os.path.basename(caminho)}"
            
    except Exception as e:
        return f"Erro na execução da skill {nome}: {str(e)}"
    
    return f"Erro: Ferramenta do filesystem não implementada '{nome}'."
