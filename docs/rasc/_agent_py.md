Susgestão de versão 2: 
````python

import os
import json
from src.llm.client import LlmClient
from src.skills import professor_manager
from scripts.skills import utils as skill_utils

class Agent:
    def __init__(self):
        self.llm_client = LlmClient()
        self.memory = []
        self.origin_path = os.getcwd()
        self.workspace_path = os.getcwd()
        self.cancel_requested = False
        self.persona_name = "Agente Dev"

        self.system_prompt = self._build_system_prompt()
        self.memory.append({"role": "system", "content": self.system_prompt})
        self.tools = self._load_tools()

    def _build_system_prompt(self, persona_description=""):
        base_instructions = (
            "Você é o Orquestrador Harness AI. Sua principal função é auxiliar o usuário de forma eficiente e concisa.\n"
            "NÍVEIS DE RESPOSTA:\n"
            "1. Se for uma saudação ou pergunta simples, responda diretamente.\n"
            "2. Se for uma dúvida sobre o chat, use sua memória interna.\n"
            "3. Use ferramentas APENAS se precisar interagir com arquivos, banco de dados ou ambiente de ensino.\n"
            "\nDiretrizes:\n"
            "- Responda sempre em Português Brasileiro.\n"
            "- Mantenha a organização: tarefas e logs vão para a pasta 'Tasks/'.\n"
        )
        
        if persona_description:
            base_instructions += f"\n- PERSONA ATUAL: {persona_description}\n"

        base_instructions += f"\n- WORKSPACE: {self.workspace_path}\n- CORE: {self.origin_path}\n"
        
        return base_instructions

    def _load_tools(self):
        """Reúne todas as ferramentas disponíveis no sistema."""
        tools = []
        # Ferramentas do Professor (Carregadas do manager)
        tools.extend(professor_manager.definir_ferramentas_professor())
        
        # Ferramentas de Sistema (Hardcoded aqui para garantir conexão)
        tools.extend([
            {
                "type": "function",
                "function": {
                    "name": "listar_diretorio",
                    "description": "Lista arquivos de um caminho.",
                    "parameters": {"type": "object", "properties": {"caminho": {"type": "string"}}, "required": ["caminho"]}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "ler_arquivo",
                    "description": "Lê conteúdo de um arquivo.",
                    "parameters": {"type": "object", "properties": {"caminho": {"type": "string"}}, "required": ["caminho"]}
                }
            }
        ])
        return tools

    def execute_tool(self, name, args):
        """O despachante que evita que as conexões fiquem órfãs."""
        try:
            # Roteamento para ferramentas de Professor
            if name.startswith("professor_"):
                return professor_manager.executar_professor(name, args)
            
            # Roteamento para utilitários de sistema
            elif name == "listar_diretorio":
                return skill_utils.list_path_contents(args.get('caminho', '.'))
            
            elif name == "ler_arquivo":
                # Usa a lógica do read_external ou similar
                caminho = args.get('caminho')
                if os.path.exists(caminho):
                    with open(caminho, 'r', encoding='utf-8', errors='ignore') as f:
                        return f.read()
                return f"Erro: Arquivo {caminho} não encontrado."
                
            return f"Ferramenta {name} não implementada no orquestrador."
        except Exception as e:
            return f"Erro ao executar {name}: {str(e)}"

    def set_persona(self, persona_description: str):
        self.system_prompt = self._build_system_prompt(persona_description)
        for i, msg in enumerate(self.memory):
            if msg.get("role") == "system":
                self.memory[i]["content"] = self.system_prompt
                break

    def process_task(self, user_input: str, callback=None):
        """Loop principal de processamento com suporte a múltiplas chamadas de ferramentas."""
        self.cancel_requested = False
        self.memory.append({"role": "user", "content": user_input})
        
        max_iterations = 5
        for _ in range(max_iterations):
            if self.cancel_requested:
                self.memory.append({"role": "assistant", "content": "Tarefa interrompida pelo usuário."})
                break

            response = self.llm_client.generate_response(self.memory, tools=self.tools)
            
            # Se a LLM respondeu com texto simples
            if response.get("content"):
                self.memory.append({"role": "assistant", "content": response["content"]})
            
            # Se a LLM solicitou uso de ferramentas
            tool_calls = response.get("tool_calls")
            if not tool_calls:
                break
                
            # Adiciona a chamada à memória (necessário para o protocolo da API)
            self.memory.append({
                "role": "assistant",
                "content": response.get("content") or "",
                "tool_calls": tool_calls
            })

            for tool in tool_calls:
                name = tool['function']['name']
                args = json.loads(tool['function']['arguments'])
                
                print(f"🛠️ Executando: {name}({args})")
                result = self.execute_tool(name, args)
                
                # Adiciona o resultado da ferramenta à memória
                self.memory.append({
                    "role": "tool",
                    "tool_call_id": tool['id'],
                    "name": name,
                    "content": str(result)
                })
            
            # Após executar as ferramentas, o loop continua para a LLM analisar o resultado

        if callback:
            callback()


```