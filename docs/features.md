# Novos Recursos e Habilidades do Harness Agent

Esta documentação detalha as transformações realizadas na interface e as capacidades de automação do agente.

## Interface Gráfica (UX/UI) - Vscode Style

- **Layout de 3 Colunas**:
  - **Explorer**: Navegador de arquivos à esquerda (retrátil).
  - **Viewer**: Centralizador de visualização de arquivos aberto (retrátil).
  - **Chat**: Área de interação com o agente à direita.

- **Sistema de Temas Centralizado (`src/ui/theme.py`)**:
  - Todas as cores, fontes e estilos são gerenciados em um único arquivo, semelhante ao CSS.
  - Interface padronizada com a estética **VS Code Dark**.

- **Realce de Sintaxe (Syntax Highlighting)**:
  - O visualizador central agora possui realce colorido dinâmico via `Pygments`.
  - Suporta `.py`, `.js`, `.c`, `.java`, `.md`, e dezenas de outras linguagens.

- **Ações Rápidas & Gestão de Arquivos**:
  - **Menu de Contexto (Botão Direito)**: Clique com o botão direito em qualquer arquivo no Explorer para **Abrir**, **Excluir**, **Renomear** ou **Mover para Tasks**.
  - **Botão de Cópia (📋)**: Presente em todas as mensagens do chat.
  - **Toggle de Painéis**: Botões no cabeçalho (Pasta e Arquivo) para esconder/mostrar colunas.

- **Chat Multilinhas e Atalhos**:
  - Entrada de texto com `Ctrl+Enter`.
  - Feedback visual neon para ferramentas (🛠️) e sucesso (✅).

## Habilidades do Agente (Skills)

O agente possui autonomia total no sistema de arquivos e agora conta com **Habilidades Dinâmicas**:

- **Execução de Scripts (`scripts/`)**: O agente pode listar e executar scripts personalizados localizados na pasta `scripts/`. Isso permite adicionar novas capacidades ao agente sem alterar o código principal.
- **Pasta de Tarefas (`Tasks/`)**: O agente prioriza a pasta `Tasks/` para salvar arquivos temporários, testes e resultados, mantendo a organização do projeto.
- **Gestão de Arquivos**: `ler_arquivo`, `listar_diretorio`, `escrever_arquivo`, `remover_arquivo`.
- **Terminal**: `executar_comando` para rodar comandos no CMD ou Powershell.

## Idioma e Estabilidade

- O agente foi treinado (via system prompt) para responder sempre em **Português Brasileiro**.
- A serialização de dados agora é 100% blindada contra erros de JSON, mesmo com chamadas de ferramentas complexas.
