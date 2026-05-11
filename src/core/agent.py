import json
import os
from src.llm.client import LlmClient
from src.skills.file_manager import definir_ferramentas_filesystem, executar_filesystem
from src.skills.cmd_runner import definir_ferramentas_cmd, executar_cmd
from src.skills.script_executor import definir_ferramentas_scripts, executar_scripts
from src.skills.professor_manager import definir_ferramentas_professor, executar_professor
from src.skills.path_manager import definir_ferramentas_path, executar_path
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
        
        # Instanciação dos Especialistas MCP
        self.offline_expert = OfflineExpert(self.origin_path)
        self.research_expert = ResearchExpert()
        self.tester_expert = TesterExpert(os.getcwd())
        self.gemini_balancer = GeminiBalancer()
        # TTS Expert salva na pasta de áudios da origem para o player encontrar
        self.tts_expert = TTSExpert(os.path.join(self.origin_path, "scripts", "downloads"))
        
        self.current_system_prompt = (
            "Você é o Orquestrador Harness AI. Gerencie tarefas delegando-as para especialistas.\n"
            "DELEGAÇÃO:\n"
            "- Scripts locais: 'executar_script_habilidade'.\n"
            "- Pesquisa: 'mcp_buscar_referencias'.\n"
            "- Testes: 'mcp_executar_teste'.\n"
            "- Multimodal: 'mcp_gemini_balancear'.\n"
            "- Texto para Fala: 'mcp_gerar_audio_mp3' (converte texto em MP3)."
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
        return f"\n[MAPA ATUAL]:\n- HARNESS CORE: {self.origin_path}\n- WORKSPACE: {os.getcwd()}\n"

    def set_persona(self, system_prompt: str):
        self.current_system_prompt = system_prompt + self._load_dynamic_context()
        self.start_new_chat()

    def start_new_chat(self):
        self.session.start_new_session()
        self.memory = [{"role": "system", "content": self.current_system_prompt}]

    def _execute_tool(self, name: str, args: dict) -> str:
        if name in ["ler_arquivo", "listar_diretorio", "escrever_arquivo"]: return executar_filesystem(name, args)
        if name in ["executar_comando"]: return executar_cmd(name, args)
        if name in ["listar_scripts", "executar_script_habilidade"]: return executar_scripts(name, args, self.origin_path)
        if name.startswith("professor_"): return executar_professor(name, args)
        if name.startswith("path_"): return executar_path(name, args, self.origin_path)
        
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
        
        current_tools = definir_ferramentas_filesystem() + definir_ferramentas_scripts() + definir_ferramentas_professor() + definir_ferramentas_path()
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
