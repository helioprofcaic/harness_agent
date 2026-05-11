import json
import os
from src.llm.client import LlmClient
from src.skills.file_manager import definir_ferramentas_filesystem, executar_filesystem
from src.skills.cmd_runner import definir_ferramentas_cmd, executar_cmd
from src.skills.script_executor import definir_ferramentas_scripts, executar_scripts
from src.skills.professor_manager import definir_ferramentas_professor, executar_professor
from src.skills.path_manager import definir_ferramentas_path, executar_path
from src.skills.session_log_manager import definir_ferramentas_session_logs, executar_session_log
from src.skills.workspace_manager import definir_ferramentas_workspace, executar_workspace, _load_workspace_path # Importar nova skill e função de carga
from src.core.session import SessionManager

# Semiagentes MCP
from src.mcp.offline_expert import OfflineExpert
from src.mcp.research_expert import ResearchExpert
from src.mcp.tester_expert import TesterExpert
from src.mcp.gemini_balancer import GeminiBalancer
from src.mcp.tts_expert import TTSExpert

class Agent:
    def __init__(self):
        self.llm = LlmClient()
        self.session = SessionManager()
        self.cancel_requested = False
        self.origin_path = os.getcwd()
        self.scripts_cache = self._refresh_scripts_cache()
        
        # Carrega o workspace configurado (se houver)
        self.workspace_path = _load_workspace_path() or self.origin_path
        os.chdir(self.workspace_path) # Define o diretório de trabalho inicial
        
        # Instanciação dos Especialistas MCP
        self.offline_expert = OfflineExpert(self.origin_path)
        self.research_expert = ResearchExpert()
        self.tester_expert = TesterExpert(self.workspace_path) # Tester Expert opera no workspace
        self.gemini_balancer = GeminiBalancer()
        self.tts_expert = TTSExpert(os.path.join(self.origin_path, "scripts", "downloads"))
        
        self.current_system_prompt = (
            "Você é o Orquestrador Harness AI. Gerencie tarefas delegando-as para especialistas.\n"
            "ORIENTAÇÃO ESPACIAL:\n"
            "1. Use 'path_mapear_ambiente' para se orientar sobre o Harness Core e o Workspace atual.\n"
            "2. Para mudar o diretório de trabalho, use 'workspace_definir_diretorio'.\n"
            "3. Para listar o conteúdo do workspace, use 'workspace_listar_conteudo'.\n"
            "DELEGAÇÃO:\n"
            "- Scripts locais: 'executar_script_habilidade'.\n"
            "- Pesquisa: 'mcp_buscar_referencias'.\n"
            "- Testes: 'mcp_executar_teste'.\n"
            "- Multimodal: 'mcp_gemini_balancear'.\n"
            "- Texto para Fala: 'mcp_gerar_audio_mp3'.\n"
            "- Memória de Longo Prazo: 'session_consultar_log'."
        )
        self.set_persona(self.current_system_prompt)

    def _refresh_scripts_cache(self):
        scripts_dir = os.path.join(self.origin_path, "scripts")
        cache = []
        if os.path.exists(scripts_dir):
            for root, _, files in os.walk(scripts_dir):
                for file in files:
                    if file.endswith(('.py', '.bat')):
                        cache.append(os.path.relpath(os.path.join(root, file), scripts_dir))
        return cache

    def _load_dynamic_context(self):
        context = f"\n[MAPA ATUAL]:\n- HARNESS CORE: {self.origin_path}\n- WORKSPACE ATUAL: {self.workspace_path}\n"
        
        log_dir = os.path.join(self.origin_path, "Tasks", "logs")
        if os.path.exists(log_dir):
            log_files = [f for f in os.listdir(log_dir) if f.startswith("session_") and f.endswith(".txt")]
            if log_files:
                context += f"- LOGS DE SESSÃO DISPONÍVEIS (Tasks/logs/): {', '.join(log_files)}\n"
        
        return context

    def set_persona(self, system_prompt: str):
        self.current_system_prompt = system_prompt + self._load_dynamic_context()
        self.start_new_chat()

    def start_new_chat(self):
        self.session.start_new_session()
        self.memory = [{"role": "system", "content": self.current_system_prompt}]

    def _execute_tool(self, name: str, args: dict) -> str:
        # Ferramentas de Sistema de Arquivos (operam no workspace atual)
        if name in ["ler_arquivo", "listar_diretorio", "escrever_arquivo"]:
            # Ajusta o caminho para ser relativo ao workspace
            if "caminho" in args:
                args["caminho"] = os.path.join(self.workspace_path, args["caminho"])
            return executar_filesystem(name, args)
        
        if name in ["executar_comando"]: return executar_cmd(name, args)
        if name in ["listar_scripts", "executar_script_habilidade"]: return executar_scripts(name, args, self.origin_path)
        if name.startswith("professor_"): return executar_professor(name, args)
        if name.startswith("path_"): return executar_path(name, args, self.origin_path)
        if name.startswith("session_"): return executar_session_log(name, args)
        if name.startswith("workspace_"): 
            res = executar_workspace(name, args)
            # Se o workspace for alterado, atualiza o agente e o diretório de trabalho
            if name == "workspace_definir_diretorio" and "Sucesso" in res:
                new_path = args["caminho"]
                self.workspace_path = os.path.abspath(new_path)
                os.chdir(self.workspace_path)
                self.set_persona(self.current_system_prompt) # Recarrega o prompt com o novo workspace
            return res
        
        # Rotas MCP
        if name == "mcp_buscar_referencias": return json.dumps(self.research_expert.find_references(args.get("tema", "")), indent=2, ensure_ascii=False)
        if name == "mcp_executar_teste": return self.tester_expert.run_test(args.get("comando", ""))
        if name == "mcp_gemini_balancear": return self.gemini_balancer.process_multimodal(args.get("prompt", ""), args.get("tipo", "text"))
        if name == "mcp_gerar_audio_mp3":
            res = self.tts_expert.generate_audio(args.get("texto", ""), args.get("nome_arquivo", ""), args.get("idioma", "pt-br"))
            return json.dumps(res, indent=2, ensure_ascii=False)
            
        return f"Ferramenta desconhecida: {name}"

    def process_task(self, task_description: str, callback=None) -> str:
        self.cancel_requested = False
        if not self.memory or self.memory[-1].get("content") != task_description:
            self.memory.append({"role": "user", "content": task_description})
        
        current_tools = (
            definir_ferramentas_filesystem() + 
            definir_ferramentas_scripts() + 
            definir_ferramentas_professor() +
            definir_ferramentas_path() +
            definir_ferramentas_session_logs() +
            definir_ferramentas_workspace() # Adiciona a nova skill
        )
        # Add MCP Tools (Manualmente por enquanto)
        current_tools.extend([
            {"type": "function", "function": {"name": "mcp_buscar_referencias", "parameters": {"type": "object", "properties": {"tema": {"type": "string"}}}}},
            {"type": "function", "function": {"name": "mcp_executar_teste", "parameters": {"type": "object", "properties": {"comando": {"type": "string"}}}}},
            {"type": "function", "function": {"name": "mcp_gemini_balancear", "parameters": {"type": "object", "properties": {"prompt": {"type": "string"}, "tipo": {"type": "string"}}}}},
            {
                "type": "function", 
                "function": {
                    "name": "mcp_gerar_audio_mp3", 
                    "description": "Converte um texto informado em um arquivo de áudio MP3.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "texto": {"type": "string", "description": "O conteúdo a ser falado"},
                            "nome_arquivo": {"type": "string", "description": "Nome opcional do arquivo MP3"},
                            "idioma": {"type": "string", "description": "Sigla do idioma, ex: pt-br, en-us"}
                        },
                        "required": ["texto"]
                    }
                }
            }
        ])

        for _ in range(5):
            if self.cancel_requested: return "Interrompido."
            response = self.llm.generate_response(self.memory, tools=current_tools)
            content, tool_calls = response.get("content"), response.get("tool_calls")
            
            if content: self.memory.append({"role": "assistant", "content": content})
            if tool_calls:
                self.memory.append({"role": "assistant", "content": None, "tool_calls": tool_calls})
                for tool in tool_calls:
                    t_name, t_id = tool["function"]["name"], tool["id"]
                    t_args = json.loads(tool["function"]["arguments"]) if isinstance(tool["function"]["arguments"], str) else tool["function"]["arguments"]
                    result = self._execute_tool(t_name, t_args)
                    self.memory.append({"role": "tool", "tool_call_id": t_id, "content": result})
            else: return content or "Concluído."
        return "Fim do loop."
