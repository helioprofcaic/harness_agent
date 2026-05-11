import os
import sys

# Adiciona o diretório base ao sys.path para suportar imports "from src..."
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

def check_llm_server():
    """Verifica se o servidor LLM (LM Studio) está ativo antes de iniciar a UI."""
    """Retorna o nome do modelo se ativo, ou None se inativo."""
    try:
        from src.llm.client import LlmClient
        llm = LlmClient()
        status, model = llm.check_connection()
        if status:
            return model
        else:
            print(f"\nAviso LLM: {model}")
            return None
    except Exception as e:
        print("\n--- ERRO DE CONEXÃO ---")
        print("Não foi possível conectar-se ao servidor LLM (LM Studio).")
        print("Verifique se o servidor está em execução na porta correta (ex: 1234).")
        print(f"Detalhe do erro: {e}")
        return None

def main():
    print("Verificando status do servidor LLM...")
    llm_model_name = check_llm_server()
    
    # Salvar o status para uso global
    status_info = {
        "active": bool(llm_model_name),
        "model": llm_model_name if llm_model_name else None
    }
    
    if llm_model_name:
        print(f"Servidor LLM ativo. Modelo: {llm_model_name}")
        os.environ['LLM_MODEL_NAME'] = llm_model_name
        os.environ['LLM_SERVER_ACTIVE'] = 'true'
    else:
        print("Servidor LLM inativo. A interface será iniciada, mas o chat não funcionará.")
        os.environ['LLM_SERVER_ACTIVE'] = 'false'
        
    try:
        import json
        os.makedirs("Tasks", exist_ok=True)
        with open(os.path.join("Tasks", "llm_status.json"), "w", encoding="utf-8") as f:
            json.dump(status_info, f, indent=4)
    except Exception as e:
        print(f"Aviso: Não foi possível salvar o status do LLM: {e}")
        
    print("Iniciando Interface Gráfica do Harness Agent...")
    from src.ui.app import HarnessApp
    app = HarnessApp(llm_model_name=llm_model_name)
    app.mainloop()

if __name__ == '__main__':
    main()
