# ✨ Harness AI (v2.0)

[![CI Harness AI](https://github.com/helioprofcaic/harness_agent/actions/workflows/ci.yml/badge.svg)](https://github.com/helioprofcaic/harness_agent/actions/workflows/ci.yml)

Harness AI é um Agente de Programação Autônomo e Assistente Acadêmico construído com **Python** e **NiceGUI**. Ele combina a potência de LLMs com uma interface de IDE moderna, permitindo automação de código, gestão de arquivos e geração de conteúdo pedagógico.

![Banner](docs/screenshots/harness.png)

## 🚀 Funcionalidades

- **🧠 Agente Autônomo**: Capaz de ler, editar e criar arquivos, além de executar comandos no terminal.
- **🖥️ Modo Desktop Nativo**: Interface limpa e leve rodando via motor WebView2, otimizando o uso de memória.
- **🎨 UI Customizável**: Temas modernos (Night Orange, GitHub Dark) com suporte a layouts Flexbox e Tabs.
- **� Explorer Inteligente**: Navegação de arquivos com seleção de contexto múltiplo para alimentar o agente.
- **🎵 Work Mode**: Mini player integrado na sidebar com playlist automática e modo aleatório (Shuffle).
- **📱 Responsividade**: Layout alternável entre Abas e Flexbox (IDE Style), otimizado para Desktop e Mobile.
- **🎙️ Comandos de Voz**: Integração nativa com reconhecimento de fala para interações rápidas.
- **🎓 Foco Acadêmico**: Ferramentas específicas para professores (Geração de aulas, consulta de grade e frequência via SysAva).

## 🛠️ Tecnologias

- **Linguagem**: Python 3.10+
- **Interface**: NiceGUI (FastAPI + Vue + Quasar)
- **Agente**: Engine autônoma com suporte a Function Calling e Arquitetura MCP.
- **Kernel**: Sistema centralizado de System Calls e gestão de I/O.

## 📦 Instalação

1. Clone o repositório:
   ```bash
   git clone https://github.com/helioprofcaic/harness_agent.git
   cd harness-ai
   ```

2. Crie e ative o ambiente virtual:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/Mac
   .venv\Scripts\activate     # Windows
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure sua API Key do Gemini em um arquivo `.env` na raiz:
   ```
   GEMINI_API_KEY=sua_chave_aqui
   ```

5. Execute a aplicação:
   ```bash
   python -m src.ui_nice.app
   ```

## 🧪 Testes

Este projeto utiliza **Pytest** para garantir a qualidade do código.
- **Unitários**: Testam componentes isolados.
- **Integração**: Validam a comunicação entre Agente e Especialistas MCP.

Para rodar os testes:
```bash
pytest
```

## 🔐 Configuração de Segurança (Microfone)

Para utilizar o microfone em dispositivos remotos, o navegador exige HTTPS.
1. Gere certificados de teste:
   ```bash
   python scripts/gerar_ssl.py
   ```
2. O sistema detectará automaticamente os certificados na pasta `certs/` e iniciará em modo HTTPS.

## 📄 Licença

Distribuído sob a licença MIT. Veja `LICENSE` para mais informações.
