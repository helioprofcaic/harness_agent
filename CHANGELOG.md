# Changelog - Harness Agent

## [Atualização de UX/UI & Sistema de Habilidades] - 18/04/2026

### 🎨 Interface (Visual & UX)
- **Layout de 3 Colunas**: Implementação de colunas fixas para Explorer, File Viewer e Chat.
- **Estética VS Code**: Tema escuro padronizado com cores `#1e1e1e` e `#252526`.
- **Ícones Neon Cyberpunk**: Substituição de emojis por ícones coloridos reais (Icons8) via `CTkImage`.
- **Realce de Sintaxe**: Visualizador de arquivos agora suporta Syntax Highlighting para dezenas de linguagens (Python, C, Java, etc.) usando Pygments.
- **Sistema de Temas Centralizado**: Novo arquivo `theme.py` que gere todas as cores e fontes do projeto (como um CSS).
- **Botões de Atalho**: Adicionado botões para esconder/mostrar as colunas laterais.

### 🧠 Cérebro & Autonomia
- **Scripts como Habilidades**: O agente agora pode listar e executar scripts localizados na pasta `/scripts` como ferramentas dinâmicas.
- **Diretriz de Organização**: O agente agora salva rascunhos, testes e arquivos temporários na pasta `/Tasks` por padrão.
- **Botão de Cópia (📋)**: Adicionado botão de copiar em cada balão de mensagem do chat.

### 📂 Explorer (Gestão de Arquivos)
- **Menu de Contexto**: Clique com o botão direito nos arquivos para:
  - **Abrir**: Visualizar no painel central.
  - **Mover para Tasks**: Facilitar a organização do fluxo de trabalho.
  - **Renomear**: Diálogo integrado para troca de nomes.
  - **Excluir**: Remoção direta com confirmação.

## [Correção de Path & Melhoria de Feedback] - 28/04/2026
### 🐛 Correções
- **Sanitização de Nomes**: Corrigido erro `OSError [Errno 22]` em `utilidades.py` que impedia a criação de logs de tarefas quando o nome continha aspas ou caracteres especiais.
### ✨ Interface & UX
- **Padronização Visual**: Implementação de diretrizes para respostas formatadas com emojis e blocos de destaque para mitigar a falta de feedback visual no chat.

---
*Documentado em docs/architecture.md e docs/features.md*
