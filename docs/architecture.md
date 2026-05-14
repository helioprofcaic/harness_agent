# Arquitetura do Sistema Harness AI

O Harness AI é estruturado como um **Orquestrador de Agentes Inteligentes** que utiliza uma interface moderna para gerenciar fluxos de trabalho locais e remotos.

## Camadas da Arquitetura

### 1. Núcleo (Core)
O cérebro do sistema, localizado em `src/core/agent.py`.
- **Orquestrador**: Gerencia a memória de curto prazo, o contexto dinâmico e a delegação de tarefas.
- **Gerenciamento de Contexto (Token-Aware)**: Utiliza `tiktoken` para monitorar o uso de tokens no histórico de conversas. Mensagens antigas e saídas de ferramentas longas são automaticamente resumidas ou removidas para evitar estouros de limite de tokens do LLM, mantendo o foco na conversa atual.
- **Consciência Espacial**: Utiliza o `Path Manager` para distinguir entre o diretório raiz do sistema (**Harness Core**) e o diretório de trabalho do usuário (**Workspace**). O Agente sempre opera dentro do **Workspace** configurado, garantindo foco e segurança.

### 2. Interface (UI Nice)
Uma interface rica e responsiva baseada em **NiceGUI**, localizada em `src/ui_nice/`.
- **Componentes Modularizados**: Explorer, Viewer, Player e Theme.
- **Layout Adaptável**: Alternância entre modo Abas e modo Flexbox responsivo.
- **Work Mode**: Player de áudio com playlist automática e shuffle na sidebar.

### 3. Habilidades (Skills)
Conjunto de ferramentas atômicas que permitem ao Agente interagir com o mundo real, localizadas em `src/skills/`.
- **File System**: Leitura, escrita e gerenciamento de arquivos **dentro do Workspace**.
- **Path Manager**: Orientação precisa em caminhos absolutos e relativos.
- **Workspace Manager**: Define, persiste e gerencia o diretório de trabalho ativo do Agente.
- **Professor Manager**: Gestão acadêmica integrada ao SysAva.
- **CMD Runner**: Execução de comandos de terminal.
- **Session Log Manager**: Leitura de logs de sessões passadas para memória de longo prazo.

### 4. Semiagentes (MCP)
Especialistas de domínio que seguem o **Model Context Protocol**, localizados em `src/mcp/`.
- **Research Expert**: Curadoria de referências e vídeos.
- **Tester Expert**: Validação de aplicações e suítes de teste.
- **Gemini Balancer**: Processamento multimodal e balanceamento de tokens longos.
- **TTS Expert**: Conversão de texto para fala (MP3).

## Fluxo de Orientação de Caminhos
Para garantir que o Agente nunca se perca em ambientes complexos:
1. O sistema captura o `origin_path` (caminho absoluto do Harness) no boot.
2. O **Workspace** é carregado na inicialização (ou definido pelo usuário via UI).
3. Todas as operações de arquivo são realizadas **dentro do Workspace** configurado.
4. Cada mensagem do usuário é enriquecida com o **Mapa Atual** (Core vs Workspace).
5. O Agente utiliza `path_mapear_ambiente` antes de realizar operações críticas de sistema em diretórios externos.

---

## Estrutura de Diretórios Completa

```text
harness_agent/
├── src/
│   ├── core/           # Raciocínio e Sessão
│   ├── ui_nice/        # Interface e Temas
│   ├── skills/         # Ferramentas do sistema
│   └── mcp/            # Especialistas delegados
├── scripts/            # Scripts utilitários e protótipos
├── docs/               # Documentação técnica
└── Tasks/              # Logs, Contextos e Planos de Aula
```
