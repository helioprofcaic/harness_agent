import os
from src.skills.script_executor import executar_scripts

class OfflineExpert:
    """Semiagente especialista em executar e orquestrar habilidades locais (skills)."""
    
    def __init__(self, origin_path):
        self.origin_path = origin_path

    def solve(self, task_description):
        # Lógica para decidir qual skill usar baseada na descrição
        # Por enquanto, funciona como um dispatcher inteligente
        if "diagrama" in task_description.lower():
            return executar_scripts("executar_script_habilidade", {"nome_script": "diagram_maker.py"}, self.origin_path)
        
        if "voz" in task_description.lower() or "audio" in task_description.lower():
            return executar_scripts("executar_script_habilidade", {"nome_script": "voice_input.py"}, self.origin_path)
            
        return "Tarefa offline não mapeada para uma skill específica."
