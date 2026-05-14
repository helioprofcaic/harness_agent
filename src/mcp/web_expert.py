import json
import os
import asyncio
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

class WebExpert:
    """
    Especialista MCP para navegação web, automação e coleta de dados.
    Integra-se ao Harness AI para fornecer capacidades de 'Web Browsing' em tempo real.
    """

    def __init__(self):
        self.browser_args = ["--headless=new"] # Roda em background por padrão
        self.recipes_dir = os.path.join("tasks", "portal_downloads", "recipes")
        self.current_state_file = None # Será definido dinamicamente

    def _get_context_params(self, url):
        params = {}
        domain = urlparse(url).netloc.replace('.', '_') or "default"
        self.current_state_file = os.path.join("tasks", "portal_downloads", f"session_{domain}.json")
        if os.path.exists(self.current_state_file):
            params["storage_state"] = self.current_state_file
        return params

    def mcp_salvar_receita_fluxo(self, nome_fluxo, passos):
        """
        Salva um modelo de passo a passo para automação complexa.
        'passos' deve ser uma lista de dicionários com as ações.
        """
        try:
            os.makedirs(self.recipes_dir, exist_ok=True)
            path = os.path.join(self.recipes_dir, f"{nome_fluxo}.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(passos, f, indent=4, ensure_ascii=False)
            return f"Sucesso: Fluxo '{nome_fluxo}' salvo como modelo em {path}"
        except Exception as e:
            return f"Erro ao salvar fluxo: {str(e)}"

    def mcp_carregar_receita_fluxo(self, nome_fluxo):
        """Carrega um modelo de passo a passo salvo."""
        path = os.path.join(self.recipes_dir, f"{nome_fluxo}.json")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return None

    def mcp_coletar_dados(self, url, seletor_espera=None, extrair_texto=True, interacoes=None):
        """
        Navega até uma URL, aguarda um elemento opcional e extrai o conteúdo.
        'interacoes' pode ser uma lista de comandos: [{"acao": "click", "seletor": "..."}, {"acao": "fill", "seletor": "...", "valor": "..."}]
        """
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True) # Mantém headless para chamadas do agente
                context = browser.new_context(**self._get_context_params(url))
                page = context.new_page()
                
                # Define um User-Agent comum para evitar bloqueios básicos
                page.set_extra_http_headers({
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
                })

                response = page.goto(url, wait_until="networkidle", timeout=30000)
                
                # Executa interações sequenciais se fornecidas
                if interacoes:
                    for step in interacoes:
                        acao = step.get("acao")
                        sel = step.get("seletor")
                        if acao == "click":
                            page.click(sel, timeout=10000)
                        elif acao == "fill":
                            page.fill(sel, step.get("valor", ""), timeout=10000)
                        page.wait_for_load_state("networkidle")
                        page.wait_for_timeout(1000) # Pausa dramática para estabilidade
                
                if seletor_espera:
                    page.wait_for_selector(seletor_espera, timeout=10000)

                html = page.content()
                status = response.status
                
                # Sempre salva o estado para persistir o login após navegação/interação
                os.makedirs(os.path.dirname(self.current_state_file), exist_ok=True)
                context.storage_state(path=self.current_state_file)

                browser.close()

                if extrair_texto:
                    soup = BeautifulSoup(html, 'html.parser')
                    # Remove scripts e estilos para limpar o texto
                    for script_or_style in soup(["script", "style"]):
                        script_or_style.decompose()
                    return {
                        "status": status,
                        "conteudo": soup.get_text(separator=' ', strip=True)[:5000], # Limite de tokens
                        "url": url
                    }
                
                return {"status": status, "html": html, "url": url}

        except Exception as e:
            return {"erro": f"Falha ao acessar {url}: {str(e)}"}

    def mcp_analisar_estrutura(self, html):
        """
        Analisa o HTML para identificar links, tabelas ou metadados.
        """
        try:
            soup = BeautifulSoup(html, 'html.parser')
            analise = {
                "titulo": soup.title.string if soup.title else "N/A",
                "links_contagem": len(soup.find_all('a')),
                "tabelas_contagem": len(soup.find_all('table')),
            }
            return analise
        except Exception as e:
            return {"erro": f"Erro na análise: {str(e)}"}

def definir_ferramentas_web():
    """Retorna a definição das ferramentas para a LLM."""
    return [
        {
            "type": "function",
            "function": {
                "name": "web_coletar_dados",
                "description": "Navega até uma URL e extrai o conteúdo. Útil para pesquisa em tempo real e coleta de documentação.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url": {"type": "string", "description": "URL completa do site (ex: https://docs.python.org)"},
                        "seletor_espera": {"type": "string", "description": "Seletor CSS para aguardar um elemento específico carregar (opcional)"},
                        "extrair_texto": {"type": "boolean", "description": "Se deve limpar o HTML e retornar apenas o texto (padrão: True)"}
                    },
                    "required": ["url"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "web_registrar_fluxo_passo_a_passo",
                "description": "Salva uma sequência de interações (cliques, preenchimentos) para reuso futuro.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "nome_fluxo": {"type": "string", "description": "Ex: cadastro_aula_sysava"},
                        "passos": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "acao": {"type": "string", "enum": ["click", "fill", "wait"]},
                                    "seletor": {"type": "string"},
                                    "valor": {"type": "string"}
                                }
                            }
                        }
                    },
                    "required": ["nome_fluxo", "passos"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "web_analisar_estrutura",
                "description": "Analisa um conteúdo HTML bruto para identificar tabelas, links e metadados.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "html": {"type": "string", "description": "Código HTML bruto para análise"}
                    },
                    "required": ["html"]
                }
            }
        }
    ]

_expert_instance = WebExpert()

def executar_web(nome, args):
    """Dispatcher para as funções do especialista web."""
    if nome == "web_coletar_dados":
        res = _expert_instance.mcp_coletar_dados(args['url'], args.get('seletor_espera'), args.get('extrair_texto', True), args.get('interacoes'))
        return json.dumps(res, indent=2, ensure_ascii=False)
    elif nome == "web_registrar_fluxo_passo_a_passo":
        res = _expert_instance.mcp_salvar_receita_fluxo(args['nome_fluxo'], args['passos'])
        return res
    elif nome == "web_analisar_estrutura":
        res = _expert_instance.mcp_analisar_estrutura(args['html'])
        return json.dumps(res, indent=2, ensure_ascii=False)
    return f"Erro: Ferramenta web '{nome}' não reconhecida."