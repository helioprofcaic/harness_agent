# Tutorial: Automação de Cadastro de Aulas (Portal Acadêmico)

Este guia explica o funcionamento técnico e o fluxo operacional do sistema de automação para cadastro de aulas no portal acadêmico integrado ao Harness AI.

## 1. Visão Geral do Fluxo

O processo foi desenhado para ser ágil e seguro, permitindo a validação dos dados antes da execução da automação.

1.  **Leitura de Dados**: O sistema localiza o arquivo `.md` da aula em `data/Turmas/<Turma>/<Disciplina>/S<Semana>/`.
2.  **Extração (Parsing)**: O script utiliza Expressões Regulares (Regex) para converter o conteúdo Markdown em um objeto estruturado (Título, Objetivos, Conteúdo, Materiais, etc).
3.  **Emulação e Validação**: O terminal exibe um resumo dos dados extraídos e solicita a confirmação do usuário (`y/n`).
4.  **Execução Automatizada**: O Playwright assume o controle do navegador, realiza o login (se necessário) e navega pelas abas do portal preenchendo os campos.

## 2. Estrutura Técnica

### Extração de Dados (`portal_automation.py`)
A função `parse_lesson_markdown` é o coração da extração. Ela separa o cabeçalho técnico das seções de conteúdo.
*   **Campos capturados**: Título, Escola, Professor, Turma, Componente, Objetivos, Conteúdo, Glossário, Atividade e Links.
*   **Lógica de Links**: O script busca automaticamente por URLs dentro das seções de "Recursos" e "Atividade Prática" para preencher os campos de links no portal.

### Automação de Navegação (Playwright)
A automação utiliza seletores baseados em texto e atributos para maior resiliência:
*   **Persistência**: O estado da sessão (cookies e local storage) é salvo em `tasks/portal_downloads/session_<dominio>.json`.
*   **Navegação por Abas**: Utiliza `page.click("text=Frequência")` e similares para transitar entre as etapas de cadastro.
*   **Preenchimento Inteligente**: Tenta localizar campos `input` e `textarea` por nomes parciais (ex: `name*='titulo'`).

## 3. Como Utilizar

### Via Menu MCP (Recomendado para validação manual)
1.  Abra o `harness.bat` e escolha a **Opção [6]** (Ferramentas MCP).
2.  Escolha a **Opção [2]** (Cadastrar Novas Aulas).
3.  Insira o nome da sessão ou URL.
4.  Informe os parâmetros: Turma, Disciplina, Semana e Nome do Arquivo (sem `.md`).
5.  Revise o JSON gerado no terminal e digite `y` para iniciar.

### Via Agente (Nível Orquestrador)
Você pode solicitar diretamente ao chat:
> "Cadastre a aula de 'Introdução à Lógica' para a Turma A na disciplina de Programação, semana 1."

O Agente usará o `WebExpert` para carregar o contexto da aula e disparar as `syscalls` necessárias.

## 4. Requisitos de Pasta

Para que a automação funcione, os arquivos devem estar organizados da seguinte forma:
```text
harness_agent/
└── data/
    └── Turmas/
        └── Turma A/
            └── Programação/
                └── S01/
                    └── introducao_a_logica.md
```

## 5. Dicas de Segurança
*   **Modo Visível**: O script `portal_automation.py` roda com `headless=False`. Isso permite que você veja o que está sendo preenchido e intervenha manualmente se houver um erro de seletor ou CAPTCHA.
*   **Confirmação**: Nunca desative o `input` de confirmação sem testar exaustivamente o fluxo de upload, pois erros de rede podem duplicar registros.

---
*Documentação criada para o módulo MCP Portal Automation v1.0*