import os
import re
import sys
import psutil
import platform
from datetime import datetime

def get_system_resources():
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent
    return f"CPU: {cpu}% | RAM: {ram}% | Disk: {disk}% | OS: {platform.system()} {platform.release()}"

def format_visual_feedback(status, message):
    """Gera uma string formatada com elementos visuais para o chat do agente."""
    icons = {
        "sucesso": "✅",
        "erro": "❌",
        "info": "🔹",
        "alerta": "⚠️",
        "executando": "⚙️"
    }
    icon = icons.get(status.lower(), "📌")
    return f"\n{icon} **{status.upper()}**\n{'> ' if message else ''}{message}\n"

def create_task_template(name):
    # Limpeza profunda: remove aspas e espaços extras das extremidades
    name = name.strip().strip("'\"")

    # Formato de timestamp para exibição no conteúdo do arquivo
    display_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # Formato de timestamp seguro para nomes de arquivo (sem ':' ou espaços)
    file_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Sanitização por Whitelist: Mantém apenas alfanuméricos, espaços, hifens e underscores
    # Isso elimina aspas (") e outros caracteres que causam OSError 22
    safe_name = re.sub(r'[^a-zA-Z0-9\s\-_]', '', name)
    safe_name = safe_name.strip().replace(' ', '_').lower()
    
    if not safe_name:
        safe_name = "nova_tarefa"

    content = f"""# 🚀 Tarefa: {name}
---
**📌 Data:** {display_timestamp}  
**📊 Status:** [ ] 🆕 Planejado | [ ] 🚧 Em Execução | [ ] ✅ Finalizado

## 🎯 Objetivo
[Descreva o que será feito]

## 📝 Plano de Ação
1. [ ] **Etapa 1:** Analisar o problema técnico/visual.
2. [ ] **Etapa 2:** Implementar melhorias de formatação.

## 🛠️ Ferramentas & Scripts
> Detalhe aqui as ferramentas do diretório `/scripts` utilizadas.

## 📓 Logs de Execução
- ✅ `{display_timestamp}`: Arquivo de log gerado com sucesso.

---
### ✅ Conclusão Final
🟢 Documentação verificada e salva em: `Tasks/tarefa_{safe_name}_{file_timestamp}.md`

---
*📌 Resposta gerada automaticamente pelo Harness AI Agent*
"""
    tasks_dir = os.path.join(os.getcwd(), "Tasks")
    os.makedirs(tasks_dir, exist_ok=True)
    filename = f"tarefa_{safe_name}_{file_timestamp}.md"
    file_path = os.path.join(tasks_dir, filename)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    return f"Template criado com sucesso em: {file_path}"

def open_explorer():
    path = os.getcwd()
    os.startfile(path)
    return f"Abrindo Explorer em: {path}"

# Nova função: list_path_contents
def list_path_contents(target_path):
    """Lista o conteúdo (arquivos e diretórios) de um caminho."""
    try:
        if not os.path.exists(target_path):
            return f"Erro: O caminho '{target_path}' não existe."
        
        if not os.path.isdir(target_path):
            return f"Erro: '{target_path}' não é um diretório."

        contents = os.listdir(target_path)
        output = f"Conteúdo de '{target_path}':\n"
        for item in sorted(contents):
            full_path = os.path.join(target_path, item)
            if os.path.isdir(full_path):
                output += f"  📁 {item}/\n"
            else:
                output += f"  📄 {item}\n"
        return output
    except Exception as e:
        return f"Erro ao listar conteúdo de '{target_path}': {e}"

# Nova função: find_path
def find_path(root_dir, item_name):
    """Procura por um arquivo ou diretório com um nome específico a partir de um diretório raiz."""
    found_paths = []
    try:
        if not os.path.exists(root_dir):
            return f"Erro: O diretório raiz '{root_dir}' não existe."
        
        for dirpath, dirnames, filenames in os.walk(root_dir):
            if item_name in dirnames:
                found_paths.append(os.path.join(dirpath, item_name))
            if item_name in filenames:
                found_paths.append(os.path.join(dirpath, item_name))
        
        if found_paths:
            return "Item(s) encontrado(s):\n" + "\n".join(found_paths)
        else:
            return f"Item '{item_name}' não encontrado em '{root_dir}'."
    except Exception as e:
        return f"Erro ao procurar por '{item_name}' em '{root_dir}': {e}"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python utilidades.py [recursos | template <nome> | explorer | list_contents <caminho> | find <diretorio_raiz> <nome_item> | feedback <status> <mensagem>]")
        sys.exit(1)
        
    cmd = sys.argv[1].lower()
    if cmd == "recursos":
        print(get_system_resources())
    elif cmd == "template":
        name = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else "Nova Tarefa" # Corrigido para pegar o nome completo
        print(create_task_template(name))
    elif cmd == "explorer":
        print(open_explorer())
    elif cmd == "list_contents":
        if len(sys.argv) < 3:
            print("Uso: python utilidades.py list_contents <caminho>")
            sys.exit(1)
        path_to_list = sys.argv[2]
        print(list_path_contents(path_to_list))
    elif cmd == "find":
        if len(sys.argv) < 4:
            print("Uso: python utilidades.py find <diretorio_raiz> <nome_item>")
            sys.exit(1)
        root_to_search = sys.argv[2]
        item_to_find = sys.argv[3]
        print(find_path(root_to_search, item_to_find))
    elif cmd == "feedback":
        if len(sys.argv) < 4:
            print("Uso: python utilidades.py feedback <status> <mensagem>")
            sys.exit(1)
        status = sys.argv[2]
        message = " ".join(sys.argv[3:])
        print(format_visual_feedback(status, message))
    else:
        print(f"Comando desconhecido: {cmd}")
