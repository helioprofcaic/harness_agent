import json
import os

KNOWLEDGE_FILE = os.path.join("Tasks", "knowledge_base.json")

def load_knowledge():
    if not os.path.exists(KNOWLEDGE_FILE):
        return {"termos": {}, "conceitos": {}, "guia_conversa": [], "preferencias": {}}
    try:
        with open(KNOWLEDGE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return {"termos": {}, "conceitos": {}, "guia_conversa": [], "preferencias": {}}

def save_knowledge(data):
    os.makedirs("Tasks", exist_ok=True)
    with open(KNOWLEDGE_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def registrar_aprendizado(categoria, chave, valor):
    """Registra um novo conhecimento (termos, conceitos, guia_conversa, preferencias)."""
    kb = load_knowledge()
    if categoria in ["termos", "conceitos", "preferencias"]:
        kb[categoria][chave] = valor
    elif categoria == "guia_conversa":
        kb[categoria].append(valor)
    save_knowledge(kb)
    return f"Aprendizado registrado em {categoria}: {chave}"

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 4:
        print("Uso: python knowledge_manager.py <categoria> <chave> <valor>")
        sys.exit(1)
    
    cat, key, val = sys.argv[1], sys.argv[2], sys.argv[3]
    print(registrar_aprendizado(cat, key, val))