import os
import json
from src.skills import professor_manager, workspace_manager, path_manager, file_manager, session_log_manager, cmd_runner, script_executor
from src.mcp import web_expert
from scripts.skills import utils as skill_utils
from src.core.session import SessionManager

class Kernel:
    """
    O Kernel de I/O do Harness AI. 
    Atua como uma camada de abstração (System Calls) entre o Agente e os recursos do sistema.
    """
    def __init__(self):
        self.origin_path = os.getcwd()
        # Carrega o workspace persistido via workspace_manager
        self.workspace_path = workspace_manager._load_workspace_path() or self.origin_path
        self.session = SessionManager()
        
        # Endereçamento de System Calls (Registry)
        self._syscall_registry = {}
        self._initialize_registry()

    def _initialize_registry(self):
        """Mapeia todos os scripts e funções disponíveis como endereços de sistema."""
        # Integração com Professor Manager
        for tool in professor_manager.definir_ferramentas_professor():
            name = tool['function']['name']
            self._syscall_registry[name] = professor_manager.executar_professor

        # Integração com Workspace Manager
        for tool in workspace_manager.definir_ferramentas_workspace():
            name = tool['function']['name']
            self._syscall_registry[name] = workspace_manager.executar_workspace

        # Integração com Path Manager
        for tool in path_manager.definir_ferramentas_path():
            name = tool['function']['name']
            self._syscall_registry[name] = lambda n, a: path_manager.executar_path(n, a, self.origin_path)

        # Integração com File System
        for tool in file_manager.definir_ferramentas_filesystem():
            name = tool['function']['name']
            self._syscall_registry[name] = lambda n, a: file_manager.executar_filesystem(n, a, self.workspace_path)

        # Integração com Session Logs
        for tool in session_log_manager.definir_ferramentas_session_logs():
            name = tool['function']['name']
            self._syscall_registry[name] = session_log_manager.executar_session_log

        # Integração com CMD Runner
        for tool in cmd_runner.definir_ferramentas_cmd():
            name = tool['function']['name']
            self._syscall_registry[name] = cmd_runner.executar_cmd

        # Integração com Executor de Scripts (Habilidades dinâmicas)
        for tool in script_executor.definir_ferramentas_scripts():
            name = tool['function']['name']
            self._syscall_registry[name] = lambda n, a: script_executor.executar_scripts(n, a, self.origin_path)

        # Integração com Web Expert (MCP)
        for tool in web_expert.definir_ferramentas_web():
            name = tool['function']['name']
            self._syscall_registry[name] = web_expert.executar_web

    def get_workspace_signature(self):
        """Analisa o workspace para identificar o tipo de projeto e priorizar habilidades."""
        if not os.path.exists(self.workspace_path):
            return "General Purpose"
            
        try:
            files = os.listdir(self.workspace_path)
            exts = {os.path.splitext(f)[1].lower() for f in files if os.path.isfile(os.path.join(self.workspace_path, f))}
        except Exception:
            return "General Purpose"
            
        is_academic = any(os.path.exists(os.path.join(self.workspace_path, p)) for p in ["Turmas", "repo", "knowledge_base.json"])
        if is_academic or {'.pdf', '.docx'}.intersection(exts):
            return "Academic/Professor"
            
        dev_exts = {'.py', '.js', '.ts', '.html', '.css', '.json', '.c', '.cpp'}
        if dev_exts.intersection(exts) or os.path.exists(os.path.join(self.workspace_path, "src")):
            return "Software Development"
            
        return "General Purpose"

    def syscall(self, name: str, args: dict):
        """
        Interface única de execução de comandos (System Call).
        """
        if name not in self._syscall_registry:
            return f"Error: System call '{name}' not found in address bus."
        
        # Atualiza o workspace path caso tenha sido alterado por uma skill
        if name == "workspace_definir_diretorio":
            res = self._syscall_registry[name](name, args)
            self.workspace_path = workspace_manager._load_workspace_path()
            return res

        # Executa a chamada registrada
        try:
            return self._syscall_registry[name](name, args)
        except Exception as e:
            return f"Kernel Panic: Failure executing {name} -> {str(e)}"

    def get_system_state_ledger(self, persona_name: str):
        """Gera um relatório consolidado do estado do sistema para o Agente."""
        signature = self.get_workspace_signature()
        resources = skill_utils.get_system_resources()
        
        # Metadados do Workspace
        file_stats = "Vazio ou inacessível"
        folders_list = ""
        if os.path.exists(self.workspace_path):
            try:
                items = os.listdir(self.workspace_path)
                files = [f for f in items if os.path.isfile(os.path.join(self.workspace_path, f))]
                dirs = [d for d in items if os.path.isdir(os.path.join(self.workspace_path, d))]
                
                # Mapeia extensões para dar intuição à IA
                ext_map = {}
                for f in files:
                    ext = os.path.splitext(f)[1].lower() or 'sem_ext'
                    ext_map[ext] = ext_map.get(ext, 0) + 1
                
                file_stats = f"{len(files)} arquivos ({', '.join([f'{v}{k}' for k,v in ext_map.items()])})"
                folders_list = f"Pastas: {', '.join(dirs[:10])}"
            except: pass

        ledger = (
            "### [KERNEL SYSTEM LEDGER - ESTADO ATUAL]\n"
            f"- **PERSONA ATIVA:** {persona_name}\n"
            f"- **AMBIENTE:** {signature}\n"
            f"- **SISTEMA:** {resources}\n"
            f"- **WORKSPACE ATUAL:** {self.workspace_path}\n"
            f"- **ARQUIVOS:** {file_stats}\n"
            f"- **ESTRUTURA:** {folders_list}\n"
        )

        # Busca a última sessão se houver
        sessions = self.session.get_all_sessions()
        if sessions:
            ledger += f"- **ÚLTIMA SESSÃO DETECTADA:** {sessions[0]}\n"

        ledger += "-------------------------------------------\n"
        return ledger

    def get_all_tools(self, persona_name: str = None):
        """Retorna as definições de ferramentas para o LLM."""
        groups = {
            "professor": professor_manager.definir_ferramentas_professor(),
            "workspace": workspace_manager.definir_ferramentas_workspace(),
            "path": path_manager.definir_ferramentas_path(),
            "filesystem": file_manager.definir_ferramentas_filesystem(),
            "session": session_log_manager.definir_ferramentas_session_logs(),
            "cmd": cmd_runner.definir_ferramentas_cmd(),
            "scripts": script_executor.definir_ferramentas_scripts(),
            "web": web_expert.definir_ferramentas_web()
        }
        
        # 1. Filtra ferramentas permitidas com base na Persona
        allowed_groups = ["workspace", "filesystem", "path", "session"] # Núcleo comum
        if persona_name == "Professor":
            allowed_groups.extend(["professor", "web"])
        elif persona_name == "Agente Dev":
            allowed_groups.extend(["cmd", "scripts", "web"])
        # Outras personas herdam apenas o núcleo comum por enquanto

        # 2. Define a prioridade de ordenação baseada na assinatura do Workspace
        signature = self.get_workspace_signature()
        if "Academic" in signature:
            order = ["professor", "web", "workspace", "filesystem", "path", "session", "cmd", "scripts"]
        elif "Development" in signature:
            order = ["workspace", "filesystem", "web", "scripts", "cmd", "path", "professor", "session"]
        else:
            order = ["web", "workspace", "filesystem", "path", "cmd", "scripts", "professor", "session"]
            
        tools = []
        for key in order:
            if key in allowed_groups:
                tools.extend(groups[key])
        return tools

    def read_file_context(self, file_path):
        """Método de I/O otimizado para leitura de contexto."""
        if os.path.exists(file_path) and os.path.isfile(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    return f.read()
            except Exception as e:
                return f"[IO_ERROR: {e}]"
        return "[FILE_NOT_FOUND]"