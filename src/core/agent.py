import os
import json
from src.llm.client import LlmClient
from src.core.kernel import Kernel

class Agent:
    def __init__(self):
        self.kernel = Kernel()
        self.llm_client = LlmClient()
        self.memory = []
        self.cancel_requested = False
        self.persona_name = "Agente Dev"
        self.persona_description = ""

        self.update_system_prompt()

    @property
    def current_system_prompt(self):
        """Retorna o nome da persona atual para compatibilidade com chamadas do Explorer."""
        return self.persona_name

    def _build_system_prompt(self):
        base_instructions = (
            f"Você é o {self.persona_name} do ecossistema Harness AI. Sua principal função é auxiliar o usuário de forma eficiente e concisa.\n"
            "NÍVEIS DE RESPOSTA:\n"
            "1. Se for uma saudação ou pergunta simples, responda diretamente.\n"
            "2. Se for uma dúvida sobre o chat, use sua memória interna.\n"
            "3. Use ferramentas APENAS se precisar interagir com arquivos ou recursos do sistema vinculados à sua função.\n"
            "\nDiretrizes:\n"
            "- CONSCIÊNCIA SITUACIONAL: Você recebe um 'KERNEL SYSTEM LEDGER' no início de cada mensagem. Use esses dados para saber onde está e o que existe no workspace sem precisar listar diretórios desnecessariamente.\n"
            "- Responda sempre em Português Brasileiro.\n"
            "- Mantenha a organização: tarefas e logs vão para a pasta 'Tasks/'.\n"
        )
        
        if self.persona_description:
            base_instructions += f"\n- DESCRIÇÃO DO SEU PERFIL: {self.persona_description}\n"

        signature = self.kernel.get_workspace_signature()
        base_instructions += f"\n- AMBIENTE DETECTADO: {signature}"
        base_instructions += f"\n- WORKSPACE: {self.kernel.workspace_path}\n- CORE: {self.kernel.origin_path}\n"
        
        return base_instructions

    def update_system_prompt(self, persona_name=None, persona_description=None):
        if persona_name:
            self.persona_name = persona_name
        if persona_description is not None:
            self.persona_description = persona_description

        self.system_prompt = self._build_system_prompt()
        if not self.memory:
            self.memory.append({"role": "system", "content": self.system_prompt})
        else:
            for msg in self.memory:
                if msg["role"] == "system":
                    msg["content"] = self.system_prompt
                    break
        self.tools = self.kernel.get_all_tools(persona_name=self.persona_name)

    def set_persona(self, persona_name: str = None, persona_description: str = None):
        self.update_system_prompt(persona_name, persona_description)

    def process_task(self, user_input: str, selected_files: list = None, callback=None):
        """Loop principal de processamento com suporte a múltiplas chamadas de ferramentas."""
        self.cancel_requested = False
        
        # Geração do Dataset de Estado (Ledger)
        state_ledger = self.kernel.get_system_state_ledger(self.persona_name)
        
        # Injeção de contexto de arquivos selecionados
        file_context = ""
        if selected_files:
            context_header = "### [CONTEXTO DE ARQUIVOS SELECIONADOS]\n"
            file_contents = ""
            for file_path in selected_files:
                content = self.kernel.read_file_context(file_path)
                if not content.startswith("["):
                    file_contents += f"\n--- ARQUIVO: {os.path.basename(file_path)} ---\n{content}\n"
                else:
                    file_contents += f"\n{content} para {file_path}\n"
            
            if file_contents:
                file_context = f"{context_header}{file_contents}\n"

        # Consolidação do prompt único (Dataset)
        final_prompt = f"{state_ledger}\n{file_context}\nUSUÁRIO: {user_input}"
        self.memory.append({"role": "user", "content": final_prompt})
        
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
                
                print(f"🛠️ [SYSCALL]: {name}({args})")
                result = self.kernel.syscall(name, args)
                
                # Adiciona o resultado da ferramenta à memória
                self.memory.append({
                    "role": "tool",
                    "tool_call_id": tool['id'],
                    "name": name,
                    "content": str(result)
                })
            
            # Após executar as ferramentas, o loop continua para a LLM analisar o resultado

        # Persiste a conversa automaticamente em JSON e Markdown
        self.kernel.session.save_memory(self.memory)
        self.kernel.session.save_markdown(self.memory)

        if callback:
            callback()