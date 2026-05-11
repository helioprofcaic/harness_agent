import os
import re
from datetime import datetime

# Diretório base para os materiais acadêmicos (seguindo o modelo do gerador_aulas.py)
DATA_DIR = os.path.join(os.getcwd(), "data")

def listar_materiais_aula(turma, disciplina, semana):
    """Lista arquivos na estrutura: Turmas/Turma/Disciplina/S01/seductec"""
    semana_str = f"S{int(semana):02d}"
    path = os.path.join(DATA_DIR, "Turmas", turma, disciplina, semana_str, "seductec")
    
    if not os.path.exists(path):
        return {"erro": f"Caminho não encontrado: {path}"}
    
    arquivos = []
    for root, _, files in os.walk(path):
        for file in files:
            if file.lower().endswith(('.pdf', '.txt', '.md', '.docx')):
                arquivos.append(os.path.join(root, file))
    
    return {"arquivos": arquivos}

def extrair_texto_materiais(caminhos):
    """Lê o conteúdo dos arquivos selecionados (simplificado para texto/md)."""
    contexto = ""
    for path in caminhos:
        if os.path.exists(path) and path.lower().endswith(('.txt', '.md')):
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    contexto += f"\n--- Conteúdo de {os.path.basename(path)} ---\n"
                    contexto += f.read()
            except Exception as e:
                contexto += f"\n[Erro ao ler {path}: {e}]\n"
    return contexto

def separar_aula_e_quiz(conteudo):
    """Divide o conteúdo em aula e quiz usando regex (modelo do quiz_parser)."""
    # Procura por divisores comuns como # Quiz, # Exercícios, etc.
    padrao = r'(?m)^#+\s*(Quiz|Exercícios|Atividades|Avaliação).*'
    partes = re.split(padrao, conteudo, flags=re.IGNORECASE)
    
    aula = partes[0].strip()
    quiz = ""
    
    if len(partes) > 2:
        # O split com grupo de captura retorna o que foi capturado no índice 1
        quiz = partes[2].strip()
    
    return aula, quiz

if __name__ == "__main__":
    # Script pode ser usado via linha de comando se necessário
    pass