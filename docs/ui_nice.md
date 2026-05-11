# Módulo UI Nice (Interface Gráfica)

A interface do Harness AI é construída utilizando o framework **NiceGUI**, focando em uma experiência de "IDE no Navegador" para gestão acadêmica e automação de código.

## Estrutura de Arquivos

```text
src/ui_nice/
├── app.py                 # Orquestrador principal e lógica do Chat
└── components/
    ├── explorer.py        # Gerenciamento de arquivos e navegação
    ├── viewer.py          # Renderização de conteúdo (Markdown, Código, Imagens)
    └── player.py          # Reprodução de mídias e streams (.strm)
```

## Componentes Principais

### 1. App Orquestrador (`app.py`)
- **Estado Global**: Gerencia a memória do agente, o contexto de aula selecionado e o modo de visualização (Abas ou Grade).
- **Chat Engine**: Interface de chat com suporte a avatares customizáveis (via DiceBear API) e renderização de Markdown.
- **Integração com Agente**: Envia comandos para o `src.core.agent.Agent` e processa o feedback em tempo real.
- **Comandos de Voz**: Integração com a Web Speech API para entrada de texto via microfone.

### 2. Explorer (`components/explorer.py`)
- **Navegação Dinâmica**: Permite navegar em qualquer diretório do sistema (Windows/Linux).
- **Seleção de Contexto**: Checkboxes que permitem selecionar múltiplos arquivos para serem enviados como contexto adicional para o LLM.
- **Mapeamento de Ícones**: Identifica extensões de arquivo e atribui ícones do DevIcon ou Material Icons.

### 3. Viewer (`components/viewer.py`)
- **Multi-renderizador**:
    - **Código/Texto**: Renderiza blocos de código com syntax highlighting via Markdown.
    - **Imagens**: Visualização direta de `.png`, `.jpg`, `.svg`, etc.
    - **Binários**: Detecta e avisa sobre arquivos não legíveis.
- **Clipboard**: Atalho rápido para copiar o conteúdo do arquivo visualizado para a área de transferência.

### 4. Player (`components/player.py`)
- **Mídia Nativa**: Renderiza tags `<video>` e `<audio>` do HTML5 no navegador.
- **Suporte .strm**: Lê arquivos de link de stream e decide o melhor player (vídeo ou áudio).
- **Execução Local**: Permite abrir o arquivo de mídia usando o player padrão do Sistema Operacional do servidor (ex: VLC, Windows Media Player) para evitar limitações de codec do navegador.

## Modos de Visualização

A interface suporta dois modos alternáveis via botão no Header:
1. **Modo Abas (Padrão)**: Foco individual no Chat ou na Visualização. Ideal para telas menores ou foco em leitura.
2. **Modo Grade (IDE)**: Exibe o Chat e o Viewer simultaneamente. Útil para desenvolvimento e análise de código onde o feedback visual imediato é necessário.

## Personalização (Personas)
O sistema permite trocar o comportamento do agente através de perfis pré-definidos:
- **Agente Dev**: Foco em automação direta.
- **Dev Senior**: Foco em arquitetura e qualidade de código.
- **Professor**: Foco em geração de planos de aula e didática.
- **Tutor Inglês**: Foco em correções gramaticais.

## Acesso Remoto
A UI inclui um gerador de **QR Code** que exibe o IP local da máquina, facilitando o acesso via dispositivos móveis na mesma rede Wi-Fi.
