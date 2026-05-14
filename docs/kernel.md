# 🧠 Harness AI Kernel (Core I/O)

O **Kernel** é o coração operacional do Harness AI. Ele atua como uma camada intermediária entre o **Agent** (Raciocínio LLM) e as **Skills** (Execução de Código). 

## 🏗️ Arquitetura de "System Calls"
Inspirado em kernels de sistemas operacionais, o Harness Kernel utiliza um registro de endereços. O Agente não chama funções Python diretamente; ele emite uma `syscall`.

1. **Registry**: No momento da inicialização, o Kernel mapeia nomes de ferramentas (ex: `professor_registrar_chamada`) para ponteiros de funções nos gerenciadores de habilidades.
2. **Isolation**: O Agente possui apenas a interface `syscall(name, args)`. Isso impede que falhas em scripts externos derrubem o loop principal de raciocínio da IA.
3. **Context Awareness**: O Kernel mantém o estado global do `workspace_path` e `origin_path`, garantindo que todas as ferramentas operem na mesma consciência espacial.
4. **Persona Filtering**: O Kernel agora filtra quais ferramentas são expostas à LLM com base na Persona ativa (ex: Agente Dev não visualiza ferramentas de Professor), otimizando o consumo de tokens e a assertividade.

## 🚀 Fluxo de Execução
1. **Discovery**: `get_all_tools(persona_name)` exporta os esquemas JSON filtrados para a LLM.
2. **Situational Ledger**: Antes de cada processamento, o Kernel gera um `System Ledger` (relatório de estado) contendo recursos de hardware, estrutura de pastas e tipos de arquivos.
3. **Request**: A LLM decide usar uma ferramenta e envia o nome e argumentos via barramento de sistema.
4. **Dispatch**: O Kernel localiza o endereço no `_syscall_registry`.
5. **Execution**: A Skill é executada e o retorno é enviado de volta ao barramento de memória da LLM.

## 📊 System Ledger
O Ledger é injetado no início de cada interação do usuário, fornecendo à IA "conhecimento prévio" do ambiente (CPU, RAM, contagem de arquivos por extensão). Isso elimina chamadas redundantes de `ls` ou `pwd`.

## 🛠️ Como Adicionar Novas Skills
Para que uma nova funcionalidade seja reconhecida pelo Kernel:
1. Crie o gerenciador em `src/skills/`.
2. Defina o esquema da ferramenta (JSON Schema).
3. Adicione o mapeamento no método `_initialize_registry` do `kernel.py`.

## 🛡️ Segurança e Validação
O Kernel realiza validações de caminhos através do `path_manager` antes de permitir operações de escrita ou leitura em arquivos fora do workspace permitido.

---
*Documentação gerada para a v2.0 do Harness AI*