import os

def orientar_agente():
    """
    Script para orientar o agente sobre sua própria arquitetura UI.
    """
    print("=== HARNESS AGENT: SELF-AWARENESS SYSTEM ===")
    print(f"Diretório Atual: {os.getcwd()}")
    
    docs_path = os.path.join("docs", "architecture.md")
    features_path = os.path.join("docs", "features.md")
    
    print("\n[RESUMO DA ARQUITETURA UI PARA O AGENTE]")
    print("1. Você interage através de uma interface CustomTkinter (Python).")
    print("2. Seu Chat (src/ui/app.py) usa um parser manual para Markdown.")
    print("   - Suporta: **negrito**, *itálico*, `código` e ```blocos de código```.")
    print("   - Não suporta: HTML bruto ou tabelas complexas no chat.")
    print("3. Seu Viewer (src/ui/file_viewer.py) alterna entre:")
    print("   - Pygments para arquivos de código (.py, .js, .c, etc).")
    print("   - MarkdownRender para arquivos .md (mais rico que o chat).")
    print("4. Seu Terminal (src/ui/terminal.py) é uma sessão PowerShell persistente.")
    
    print("\n[DICA DE DESEMPENHO]")
    print("- Quando você escreve em arquivos na pasta 'Tasks/', o usuário vê a atualização no Explorer.")
    print("- Se você notar que o chat está 'cortando' texto, lembre-se que o app.py calcula a altura")
    print("  baseado em 'displaylines' (linhas visuais).")
    
    if os.path.exists(docs_path):
        print(f"\n[LEITURA RECOMENDADA]: Leia {docs_path} para detalhes de implementação.")
    
    print("\n[STATUS]: Agente orientado. Você agora entende como suas mensagens são renderizadas.")
    print("============================================")

if __name__ == "__main__":
    try:
        orientar_agente()
    except Exception as e:
        print(f"Erro ao ler orientações: {e}")