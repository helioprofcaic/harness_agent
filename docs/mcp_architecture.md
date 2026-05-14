# Arquitetura de Semiagentes MCP (Model Context Protocol)

O Harness AI utiliza uma arquitetura baseada em **MCP (Model Context Protocol)** para desacoplar tarefas especializadas do núcleo do Agente Orquestrador. Isso permite que o sistema seja extensível, permitindo a criação de "Semiagentes" focados em domínios específicos que atuam como "braços" do cérebro central.

## Estrutura de Diretórios

```text
src/mcp/
├── __init__.py
├── offline_expert.py    # Especialista em habilidades locais e scripts
├── research_expert.py   # Especialista em curadoria, bibliografia e vídeos
├── tester_expert.py     # Especialista em testes de software (Unit, UI, RPA)
├── gemini_balancer.py   # Especialista em tarefas multimodais e tokens longos
├── tts_expert.py        # Especialista em Texto para Fala (Geração de áudio MP3)
├── web_expert.py        # Especialista em navegação e coleta de dados (Playwright)
└── portal_automation.py # Script autônomo para automação de login e portais
```

## Semiagentes e suas Especialidades

### 1. Offline Expert (`offline_expert.py`)
Gerencia a execução de inteligência em scripts locais.
- **Função**: `executar_script_habilidade`.
- **Uso**: Automação de tarefas de sistema, manipulação de arquivos complexos e execução de ferramentas em `scripts/skills/`.

### 2. Research Expert (`research_expert.py`)
Atua como o bibliotecário e pesquisador do sistema.
- **Função**: `mcp_buscar_referencias`.
- **Uso**: Encontrar links de vídeos no YouTube, referências bibliográficas e bases acadêmicas para enriquecer planos de aula.

### 3. Tester Expert (`tester_expert.py`)
Garante a integridade e qualidade das aplicações desenvolvidas.
- **Função**: `mcp_executar_teste`.
- **Uso**: Executar suítes de testes (Pytest, Cypress, Vitest) e comandos de automação de interface (RPA) para validar se o código gerado pelo Agente funciona conforme o esperado.

### 4. Gemini Balancer (`gemini_balancer.py`)
Gerencia o balanceamento de carga de tokens e tarefas multimodais.
- **Função**: `mcp_gemini_balancear`.
- **Uso**: 
    - **Imagens**: Geração de prompts ricos para DALL-E/Midjourney.
    - **Música**: Estruturação de letras, acordes e ritmos para o Work Mode.
    - **Tokens**: Processamento de contextos muito longos que excedem a capacidade do modelo LLM local.

### 5. TTS Expert (`tts_expert.py`)
Especialista em conversão de texto para fala.
- **Função**: `mcp_gerar_audio_mp3`.
- **Uso**: Transformar conteúdos teóricos, planos de aula ou respostas do chat em arquivos de áudio MP3. Os arquivos são salvos em `scripts/downloads/` e podem ser reproduzidos imediatamente no Work Mode.

## Fluxo de Execução Multimodal

Quando o usuário solicita uma tarefa complexa como *"Gere um resumo sobre Solid e salve um áudio MP3 disso"*:

1. **Orquestrador**: Processa o resumo usando o LLM principal.
2. **Delegação**: Aciona o `TTSExpert` passando o texto gerado.
3. **Persistência**: O áudio é salvo no disco.
4. **Interface**: O Agente informa o link do arquivo, que aparece no Explorer para ser tocado no player lateral.

## Evolução Futura
- **Playwright MCP**: Integração com navegação web real.
- **Self-Healing**: Correção automática de erros via Tester Expert.
- **Voice Cloner**: Adição de vozes customizadas no módulo TTS.
