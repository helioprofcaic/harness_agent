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

    display_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    file_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Sanitização por Whitelist: Mantém apenas alfanuméricos e caracteres seguros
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
2. [ ] **Etapa 2:** Implementar melhorias.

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
    file_path = os.path.join(tasks_dir, f"tarefa_{safe_name}_{file_timestamp}.md")
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    return f"Template criado em: {file_path}"

def open_explorer():
    path = os.getcwd()
    os.startfile(path)
    return f"Abrindo Explorer em: {path}"

def list_path_contents(target_path):
    """Lista o conteúdo de um caminho com ícones visuais."""
    try:
        if not os.path.exists(target_path):
            return f"Erro: O caminho '{target_path}' não existe."
        contents = os.listdir(target_path)
        output = f"Conteúdo de '{target_path}':\n"
        for item in sorted(contents):
            full_path = os.path.join(target_path, item)
            icon = "📁" if os.path.isdir(full_path) else "📄"
            output += f"  {icon} {item}\n"
        return output
    except Exception as e:
        return f"Erro ao listar conteúdo: {e}"

def find_path(root_dir, item_name):
    """Procura por um arquivo ou diretório recursivamente."""
    found_paths = []
    try:
        for dirpath, dirnames, filenames in os.walk(root_dir):
            if item_name in dirnames or item_name in filenames:
                found_paths.append(os.path.join(dirpath, item_name))
        if found_paths:
            return "Item(s) encontrado(s):\n" + "\n".join(found_paths)
        return f"Item '{item_name}' não encontrado em '{root_dir}'."
    except Exception as e:
        return f"Erro na busca: {e}"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python utils.py [recursos | template <nome> | explorer | list_contents <caminho> | find <raiz> <nome> | feedback <status> <msg>]")
        sys.exit(1)
        
    cmd = sys.argv[1].lower()
    if cmd == "recursos":
        print(get_system_resources())
    elif cmd == "template":
        name = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else "Nova Tarefa"
        print(create_task_template(name))
    elif cmd == "explorer":
        print(open_explorer())
    elif cmd == "list_contents":
        if len(sys.argv) < 3:
            print("Caminho não especificado.")
        else:
            print(list_path_contents(sys.argv[2]))
    elif cmd == "find":
        if len(sys.argv) < 4:
            print("Uso: find <raiz> <nome>")
        else:
            print(find_path(sys.argv[2], sys.argv[3]))
    elif cmd == "feedback":
        if len(sys.argv) < 4:
            print("Uso: feedback <status> <mensagem>")
        else:
            print(format_visual_feedback(sys.argv[2], " ".join(sys.argv[3:])))
    else:
        print(f"Comando desconhecido: {cmd}")