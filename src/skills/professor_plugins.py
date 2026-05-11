import os
import json
from datetime import datetime

def get_harness_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def get_sysava_root():
    kb_path = os.path.join(get_harness_root(), "Tasks", "knowledge_base.json")
    if os.path.exists(kb_path):
        try:
            with open(kb_path, 'r', encoding='utf-8') as f:
                kb = json.load(f)
            return kb.get("sysava_root")
        except: pass
    return None

def read_json_plugin(filename):
    sysava_root = get_sysava_root()
    if not sysava_root: return None, "Erro: sysava_root não configurado em knowledge_base.json"
    
    # sysava_root já aponta para \SysAva\data
    path = os.path.join(sysava_root, "repo", "plugins", filename)
    if not os.path.exists(path):
        return None, f"Arquivo não encontrado: {path}"
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f), None
    except Exception as e:
        return None, str(e)

def write_json_plugin(filename, data):
    sysava_root = get_sysava_root()
    if not sysava_root: return False, "Erro: sysava_root não configurado em knowledge_base.json"
    
    path = os.path.join(sysava_root, "repo", "plugins", filename)
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        return True, ""
    except Exception as e:
        return False, str(e)

def consultar_grade(turma=None):
    data, err = read_json_plugin("grade_horaria.json")
    if err: return err
    if not data: return "Nenhuma grade encontrada."
    
    if turma:
        if turma in data:
            return json.dumps(data[turma], indent=2, ensure_ascii=False)
        else:
            return f"Turma '{turma}' não foi encontrada na grade. Turmas disponíveis: {list(data.keys())}"
    
    summary = {}
    for t, info in data.items():
        summary[t] = {"dias": list(info.keys() - {"config_horarios"}), "horarios": info.get("config_horarios")}
    
    return "Múltiplas turmas na grade. Especifique uma turma para o quadro completo. Resumo atual:\n" + json.dumps(summary, indent=2, ensure_ascii=False)

def consultar_agenda():
    data, err = read_json_plugin("agenda_status.json")
    if err: return err
    if not data: return "Nenhuma agenda encontrada."
    
    res = []
    if "kanban" in data:
        res.append("KANBAN DE TAREFAS:")
        for col, tasks in data["kanban"].items():
            res.append(f" - {col}: {len(tasks)} tarefas")
            for t in tasks:
                res.append(f"   * {t}")
    return "\n".join(res) if res else "Agenda lida, mas sem dados de kanban legíveis."

def adicionar_tarefa_agenda(descricao, coluna="Pendente"):
    data, err = read_json_plugin("agenda_status.json")
    if err: 
        data = {"kanban": {"Pendente": [], "Em Andamento": [], "Finalizado": []}, "aulas": {}}
    
    if "kanban" not in data:
        data["kanban"] = {"Pendente": [], "Em Andamento": [], "Finalizado": []}
        
    if coluna not in data["kanban"]:
        coluna = "Pendente"
        
    data["kanban"][coluna].append(descricao)
    success, err = write_json_plugin("agenda_status.json", data)
    if success:
        return f"Sucesso! Tarefa '{descricao}' adicionada na coluna '{coluna}' da agenda."
    else:
        return f"Erro ao salvar na agenda: {err}"

def consultar_frequencia(turma_id):
    # O student_attendance.json agrupa por class_id
    data, err = read_json_plugin("student_attendance.json")
    if err: return err
    if not data: return "Arquivo student_attendance.json vazio ou inexistente."
    
    turma_str = str(turma_id)
    if turma_str not in data:
        # Se for string com nome, lista IDs
        return f"Nenhuma frequência encontrada para o ID da turma '{turma_id}'. Classes com presença: {list(data.keys())}"
        
    class_data = data[turma_str]
    count = len(class_data.keys())
    
    res = []
    # Resumo rápido das faltas globais
    faltas_totais = {}
    for d_key, chamadas in class_data.items():
        for username, st in chamadas.items():
            if st == "Falta":
                faltas_totais[username] = faltas_totais.get(username, 0) + 1
                
    if faltas_totais:
        # Pega o top faltantes
        sorted_faltas = sorted(faltas_totais.items(), key=lambda x: x[1], reverse=True)[:5]
        res.append(f"Top 5 Alunos com mais Faltas acumuladas (Histórico da Classe {turma_id}):")
        for u, f_count in sorted_faltas:
            res.append(f" - {u}: {f_count} faltas")
            
    res.insert(0, f"A turma ID {turma_id} possui registros de chamada para {count} dias diferentes.")
    return "\n".join(res)

def registrar_chamada(turma_id, data_iso, list_alunos_dict):
    """
    Registra status para múltiplos alunos em um dia.
    list_alunos_dict deve ser {'mario_souza': 'Falta', 'carlos_silva': 'Presente'}
    """
    data, err = read_json_plugin("student_attendance.json")
    if err: data = {}
    
    turma_str = str(turma_id)
    if turma_str not in data: data[turma_str] = {}
    if data_iso not in data[turma_str]: data[turma_str][data_iso] = {}
    
    # Atualiza o dicionário
    for username, st in list_alunos_dict.items():
        # Validar st (Presente, Falta, Atraso)
        if st not in ["Presente", "Falta", "Atraso"]:
            st = "Presente"
        data[turma_str][data_iso][username] = st
        
    success, err = write_json_plugin("student_attendance.json", data)
    if success:
        return f"Chamada registrada na turma '{turma_id}' para a data {data_iso}. Total modificado: {len(list_alunos_dict)} aluno(s)."
    else:
        return f"Erro ao atualizar chamada: {err}"
