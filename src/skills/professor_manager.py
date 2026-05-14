import os
import json
from datetime import datetime
from scripts.skills import professor_helper
from src.skills import professor_plugins

def definir_ferramentas_professor():
    return [
        {
            "type": "function",
            "function": {
                "name": "professor_buscar_contexto_aula",
                "description": "Busca e extrai texto de materiais (PDF/TXT) na estrutura de pastas acadêmicas para servir de base para o plano de aula.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "turma": {"type": "string", "description": "Nome da turma"},
                        "disciplina": {"type": "string", "description": "Nome da disciplina"},
                        "semana": {"type": "integer", "description": "Número da semana (ex: 1, 2)"}
                    },
                    "required": ["turma", "disciplina", "semana"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "professor_salvar_plano_aula",
                "description": "Salva o plano de aula gerado, separando automaticamente o conteúdo teórico do Quiz em arquivos distintos na pasta Tasks.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "titulo": {"type": "string", "description": "Título da aula"},
                        "conteudo": {"type": "string", "description": "Conteúdo completo em Markdown (incluindo o quiz)"}
                    },
                    "required": ["titulo", "conteudo"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "professor_carregar_configuracao_escola",
                "description": "Lê as configurações da escola (nome, turmas, disciplinas e professor oficial) a partir do arquivo Escola.txt no diretório de dados do SysAva.",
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
                "name": "professor_definir_contexto_aula",
                "description": "Registra e fixa o contexto atual da aula (turma, disciplina, semana e aula) para que o agente o utilize automaticamente em todas as interações.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "turma": {"type": "string", "description": "Nome da turma selecionada"},
                        "disciplina": {"type": "string", "description": "Nome da disciplina selecionada"},
                        "semana": {"type": "integer", "description": "Número da semana"},
                        "numero_aula": {"type": "integer", "description": "Número da aula"}
                    },
                    "required": ["turma", "disciplina", "semana", "numero_aula"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "professor_obter_guia_pedagogico",
                "description": "Retorna as competências curriculares e o template Markdown obrigatório para a criação de planos de aula de alta qualidade.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "disciplina": {"type": "string", "description": "Nome da disciplina para buscar no currículo"}
                    },
                    "required": ["disciplina"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "professor_consultar_grade",
                "description": "Consulta a grade horária da semana para todas as turmas (ou uma turma específica).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "turma": {"type": "string", "description": "Opcional. Nome da turma para ver grade completa. Ex: 'Turma A'"}
                    },
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "professor_consultar_agenda",
                "description": "Consulta as tarefas no Kanban da agenda do professor.",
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
                "name": "professor_adicionar_tarefa_agenda",
                "description": "Adiciona uma nova tarefa ao Kanban da agenda do professor.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "descricao": {"type": "string", "description": "Descrição da tarefa"},
                        "coluna": {"type": "string", "description": "Opcional. Em qual coluna adicionar (Pendente, Em Andamento, Finalizado)"}
                    },
                    "required": ["descricao"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "professor_consultar_frequencia",
                "description": "Exibe um sumário com o número de faltas e dias de chamadas de uma turma específica enviando seu id.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "turma_id": {"type": "integer", "description": "ID numérico da Turma no banco (usado para gravar)"}
                    },
                    "required": ["turma_id"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "professor_registrar_chamada",
                "description": "Módulo de IA que edita a frequência de alunos num determinado dia.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "turma_id": {"type": "integer", "description": "ID numérico da Turma no banco"},
                        "data_iso": {"type": "string", "description": "Data no formato AAAA-MM-DD (ISO)"},
                        "list_alunos_dict": {
                            "type": "object", 
                            "description": "Dicionário no formato {\"username_do_aluno\": \"Status\"}. Status pode ser 'Presente', 'Falta', 'Atraso'."
                        }
                    },
                    "required": ["turma_id", "data_iso", "list_alunos_dict"]
                }
            }
        }
    ]

def executar_professor(nome, args):
    try:
        if nome == "professor_buscar_contexto_aula":
            res = professor_helper.listar_materiais_aula(args['turma'], args['disciplina'], args['semana'])
            if "erro" in res:
                return res["erro"]
            
            texto = professor_helper.extrair_texto_materiais(res["arquivos"])
            return f"Contexto extraído de {len(res['arquivos'])} arquivos:\n\n{texto[:2000]}..." if texto else "Nenhum material de texto encontrado."

        elif nome == "professor_salvar_plano_aula":
            aula, quiz = professor_helper.separar_aula_e_quiz(args['conteudo'])
            
            # Tenta obter o contexto da aula para salvar no caminho estruturado
            context_path = os.path.join(os.getcwd(), "Tasks", "current_lesson_context.json")
            path_aula = None

            if os.path.exists(context_path):
                with open(context_path, 'r', encoding='utf-8') as f:
                    lesson_context = json.load(f)
                    turma = lesson_context.get("turma")
                    disciplina = lesson_context.get("disciplina")
                    semana = lesson_context.get("semana")

                    if turma and disciplina and semana is not None:
                        data_dir = os.path.join(os.getcwd(), "data") # Assumindo 'data' na raiz do projeto
                        lesson_dir = os.path.join(data_dir, "Turmas", turma, disciplina, f"S{semana:02d}")
                        os.makedirs(lesson_dir, exist_ok=True)
                        base_name = args['titulo'].replace(" ", "_").lower()
                        path_aula = os.path.join(lesson_dir, f"{base_name}.md")

            if not path_aula: # Fallback se o contexto não estiver completo ou não existir
                tasks_dir = os.path.join(os.getcwd(), "Tasks", "Aulas")
                os.makedirs(tasks_dir, exist_ok=True)
                base_name = args['titulo'].replace(" ", "_").lower()
                path_aula = os.path.join(tasks_dir, f"{base_name}.md")

            with open(path_aula, 'w', encoding='utf-8') as f:
                f.write(aula)
            
            feedback = f"Sucesso: Aula salva em {path_aula}."
            if quiz: feedback += f" Nota: O quiz foi detectado e separado internamente."
            return feedback
        elif nome == "professor_carregar_configuracao_escola":
            # Localiza a base de conhecimento para obter o caminho raiz do SysAva
            kb_path = os.path.join(os.getcwd(), "Tasks", "knowledge_base.json")
            if not os.path.exists(kb_path):
                return "Erro: Base de conhecimento (knowledge_base.json) não encontrada em Tasks/."

            with open(kb_path, 'r', encoding='utf-8') as f:
                kb = json.load(f)

            sysava_root = kb.get("sysava_root")
            if not sysava_root:
                return "Erro: 'sysava_root' não configurado no knowledge_base.json."

            # O arquivo solicitado está em data/Turmas/Escola.txt
            config_path = os.path.join(sysava_root, "Turmas", "Escola.txt")

            if not os.path.exists(config_path):
                return f"Erro: O arquivo de configuração não foi encontrado em: {config_path}"

            with open(config_path, 'r', encoding='utf-8') as f:
                conteudo = f.read()
            return f"Configurações Acadêmicas (Escola.txt) carregadas:\n\n{conteudo}"

        elif nome == "professor_definir_contexto_aula":
            context_data = {
                "turma": args['turma'],
                "disciplina": args['disciplina'],
                "semana": args['semana'],
                "numero_aula": args['numero_aula'],
                "data_selecao": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            }
            
            context_path = os.path.join(os.getcwd(), "Tasks", "current_lesson_context.json")
            with open(context_path, 'w', encoding='utf-8') as f:
                json.dump(context_data, f, indent=4, ensure_ascii=False)
            
            return f"Contexto fixado com sucesso! Agora estou focado na Turma {args['turma']}, Disciplina {args['disciplina']}, Semana {args['semana']}, Aula {args['numero_aula']}."

        elif nome == "professor_obter_guia_pedagogico":
            disciplina = args['disciplina'].upper()
            kb_path = os.path.join(os.getcwd(), "Tasks", "knowledge_base.json")
            
            competencias_info = ""
            sysava_root = ""
            
            if os.path.exists(kb_path):
                with open(kb_path, 'r', encoding='utf-8') as f:
                    kb = json.load(f)
                sysava_root = kb.get("sysava_root", "")

            # 1. Busca Competências no curriculo_db.json (Portado do generate_lessons_gemini.py)
            if sysava_root:
                curriculo_path = os.path.join(sysava_root, "repo", "ementas_cronogramas", "curriculo_db.json")
                if os.path.exists(curriculo_path):
                    try:
                        with open(curriculo_path, 'r', encoding='utf-8') as f:
                            db_curr = json.load(f)
                            for segmento in db_curr.values():
                                if disciplina in segmento:
                                    info = segmento[disciplina]
                                    habilidades = ", ".join(info.get('habilidades', []))
                                    competencias_info = (
                                        f"\n[REFERÊNCIA CURRICULAR OFICIAL]\n"
                                        f"Competência: {info.get('competencia', '')}\n"
                                        f"Habilidades: {habilidades}\n"
                                    )
                                    break
                    except: pass

            # 2. Template e Instruções de Estilo
            template_guia = f"""
{competencias_info}

[DIRETRIZES DE ESTILO E RIQUEZA VISUAL]
1. Emojis: Use abundantemente para tornar a leitura amigável.
2. Ilustrações: Sempre que um conceito for complexo, inclua uma imagem usando: `!Descrição`.
3. Links Reais: Localize links (YouTube, sites) no material de apoio e copie-os exatamente para a seção de Recursos.

[ESTRUTURA OBRIGATÓRIA DO MARKDOWN]
# Aula [Número]: [Título]
**🏫 Escola:** [Nome da Escola]
**👨‍🏫 Professor:** [Nome do Professor]
**🎓 Turma:** [Turma]
**📚 Componente:** {disciplina}

---
## 🎯 Objetivos de Aprendizagem
(3 objetivos claros)

## 💡 Conteúdo
(Explicação com pelo menos 2 ilustrações Unsplash)

## 📖 Glossário
(Definições técnicas)

## 🛠️ Atividade Prática
(Desafio baseado no conteúdo)

## 🧰 Recursos e Links Reais
(Links extraídos do material ou termos de busca para YouTube)

## 📝 Quiz: [Tema]
(3 perguntas de múltipla escolha. Marque a correta com [ ])

---
### ✅ Gabarito
1. A, 2. B, 3. C
"""
            return f"Guia Pedagógico carregado para {disciplina}:\n{template_guia}"

        elif nome == "professor_consultar_grade":
            return professor_plugins.consultar_grade(args.get('turma'))
            
        elif nome == "professor_consultar_agenda":
            return professor_plugins.consultar_agenda()
            
        elif nome == "professor_adicionar_tarefa_agenda":
            return professor_plugins.adicionar_tarefa_agenda(args['descricao'], args.get('coluna', 'Pendente'))
            
        elif nome == "professor_consultar_frequencia":
            return professor_plugins.consultar_frequencia(args['turma_id'])
            
        elif nome == "professor_registrar_chamada":
            return professor_plugins.registrar_chamada(args['turma_id'], args['data_iso'], args['list_alunos_dict'])

    except Exception as e:
        return f"Erro na skill de professor: {str(e)}"