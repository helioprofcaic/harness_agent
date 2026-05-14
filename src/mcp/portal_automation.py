import os
import json
import argparse
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
import re
import time

def gerenciar_registro_portal(domain, url=None):
    """Mapeia o domínio/nome da sessão para a URL completa para permitir atalhos."""
    reg_path = os.path.join("tasks", "portal_downloads", "portal_registry.json")
    registry = {}
    if os.path.exists(reg_path):
        try:
            with open(reg_path, "r", encoding="utf-8") as f:
                registry = json.load(f)
        except: pass
    
    if url:
        registry[domain] = url
        os.makedirs(os.path.dirname(reg_path), exist_ok=True)
        with open(reg_path, "w", encoding="utf-8") as f:
            json.dump(registry, f, indent=4)
    
    # Tenta retornar a URL exata ou busca por uma chave que contenha o termo
    if domain in registry: return registry[domain]
    for k, v in registry.items():
        if domain.lower() in k.lower(): return v
    return None

def salvar_resultado(nome_arquivo, conteudo):
    """Salva os dados coletados na pasta de tarefas do projeto."""
    output_dir = os.path.join(os.getcwd(), "tasks", "portal_downloads")
    os.makedirs(output_dir, exist_ok=True)
    
    path = os.path.join(output_dir, nome_arquivo)
    with open(path, "w", encoding="utf-8") as f:
        f.write(conteudo)
    print(f"[+] Dados salvos com sucesso em: {path}")

def parse_lesson_markdown(md_content):
    """Analisa o conteúdo Markdown de uma aula e extrai os campos relevantes."""
    parsed_data = {
        "titulo": "N/A", "escola": "N/A", "professor": "N/A", "turma": "N/A", "componente": "N/A",
        "objetivos": "N/A", "conteudo_aula": "N/A", "glossario": "N/A", "atividade_pratica": "N/A",
        "recursos_links": "N/A", "quiz_perguntas": "N/A", "quiz_gabarito": "N/A",
    }

    # Extrai metadados do cabeçalho
    header_match = re.search(r"# Aula \d+: (.+?)\n\*\*🏫 Escola:\*\* (.+?)\n\*\*👨‍🏫 Professor:\*\* (.+?)\n\*\*🎓 Turma:\*\* (.+?)\n\*\*📚 Componente:\*\* (.+?)\n---", md_content, re.DOTALL)
    if header_match:
        parsed_data["titulo"] = header_match.group(1).strip()
        parsed_data["escola"] = header_match.group(2).strip()
        parsed_data["professor"] = header_match.group(3).strip()
        parsed_data["turma"] = header_match.group(4).strip()
        parsed_data["componente"] = header_match.group(5).strip()

    # Extrai seções usando regex para cabeçalhos
    sections = {
        "🎯 Objetivos de Aprendizagem": r"## 🎯 Objetivos de Aprendizagem\n(.+?)(?=\n##|\Z)",
        "💡 Conteúdo": r"## 💡 Conteúdo\n(.+?)(?=\n##|\Z)", "📖 Glossário": r"## 📖 Glossário\n(.+?)(?=\n##|\Z)",
        "🛠️ Atividade Prática": r"## 🛠️ Atividade Prática\n(.+?)(?=\n##|\Z)",
        "🧰 Recursos e Links Reais": r"## 🧰 Recursos e Links Reais\n(.+?)(?=\n##|\Z)",
        "📝 Quiz": r"## 📝 Quiz:.*?\n(.+?)(?=\n---###|\Z)", "✅ Gabarito": r"### ✅ Gabarito\n(.+?)(?=\n---|\Z)"
    }

    for key, pattern in sections.items():
        match = re.search(pattern, md_content, re.DOTALL)
        if match:
            parsed_data[key.replace("🎯 Objetivos de Aprendizagem", "objetivos").replace("💡 Conteúdo", "conteudo_aula").replace("📖 Glossário", "glossario").replace("🛠️ Atividade Prática", "atividade_pratica").replace("🧰 Recursos e Links Reais", "recursos_links").replace("📝 Quiz", "quiz_perguntas").replace("✅ Gabarito", "quiz_gabarito").replace(": ", "_").lower()] = match.group(1).strip()

    return parsed_data

def run_automation(action, url, user, password, turma=None, disciplina=None, semana=None, nome_aula=None):
    """
    Script independente para automação de portais acadêmicos.
    """
    # Tenta resolver a URL a partir do registro se o usuário digitou apenas um nome/atalho
    if not url.startswith("http"):
        search_term = url.replace(".json", "").replace("session_", "")
        resolved = gerenciar_registro_portal(search_term)
        if resolved:
            print(f"[*] Atalho detectado: '{url}' -> '{resolved}'")
            url = resolved
        else:
            print(f"[!] Erro: '{url}' nao e uma URL valida e nao foi encontrada no registro de sessoes.")
            return

    print(f"\n[*] Iniciando automação MCP: {action.upper()}")
    print(f"[*] Alvo: {url}")
    
    # Gera um nome de arquivo baseado no domínio da URL
    domain = urlparse(url).netloc.replace('.', '_') or "default"
    gerenciar_registro_portal(domain, url) # Salva/Atualiza o mapeamento
    
    state_file = os.path.join("tasks", "portal_downloads", f"session_{domain}.json")
    os.makedirs("tasks/portal_downloads", exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        # Tenta carregar sessão anterior para evitar re-login
        context_args = {"storage_state": state_file} if os.path.exists(state_file) else {}
        context = browser.new_context(**context_args)
        page = context.new_page()

        try:
            print("[*] Acessando portal...")
            page.goto(url, wait_until="networkidle")

            # Lógica de Login Automática (Ajuste os seletores conforme seu portal)
            if not os.path.exists(state_file):
                if not user or not password:
                    print("[!] Erro: Sessao nao encontrada. Login e Senha sao obrigatorios para o primeiro acesso.")
                    return

                print(f"[*] Tentando login para: {user}")
                
                # Exemplo de preenchimento genérico
                fields = page.query_selector_all("input")
                for field in fields:
                    type_attr = field.get_attribute("type")
                    if type_attr == "text" or type_attr == "email":
                        field.fill(user)
                    elif type_attr == "password":
                        field.fill(password)
                
                page.keyboard.press("Enter")
                page.wait_for_load_state("networkidle")
                # Salva a sessão para o próximo uso
                context.storage_state(path=state_file)
                print("[+] Login realizado e sessão salva.")
            
            if action == "download":
                print("[!] Modo Download: Extraindo conteúdo da página atual...")
                time.sleep(2) # Aguarda renderização final
                
                # Salva o HTML completo
                html_content = page.content()
                filename = f"portal_data_{int(time.time())}.html"
                salvar_resultado(filename, html_content)
            
            elif action == "upload":
                print("[!] Iniciando Fluxo de Cadastro de Aula (Multi-Abas)")
                
                if not (turma and disciplina and semana and nome_aula):
                    print("[!] Erro: Para a acao 'upload', 'turma', 'disciplina', 'semana' e 'nome_aula' sao obrigatorios.")
                    return

                # Constrói o caminho para o arquivo Markdown da aula
                data_dir = os.path.join(os.getcwd(), "data") # Assumindo 'data' na raiz do projeto
                lesson_dir = os.path.join(data_dir, "Turmas", turma, disciplina, f"S{int(semana):02d}")
                md_file_path = os.path.join(lesson_dir, f"{nome_aula}.md")

                if not os.path.exists(md_file_path):
                    print(f"[!] Erro: Arquivo Markdown da aula nao encontrado em: {md_file_path}")
                    return

                with open(md_file_path, 'r', encoding='utf-8') as f:
                    md_content = f.read()

                parsed_lesson_data = parse_lesson_markdown(md_content)

                print("\n--- DADOS DA AULA EXTRAIDOS DO MARKDOWN ---")
                print(json.dumps(parsed_lesson_data, indent=2, ensure_ascii=False))
                print("-------------------------------------------\n")

                confirm = input("Revisar os dados acima. Deseja prosseguir com o upload para o portal? (y/n): ").lower()
                if confirm != 'y':
                    print("[!] Upload cancelado pelo usuario.")
                    return
                
                # 1. Início do Cadastro
                print("[*] Clicando em 'Adicionar Aula'...")
                page.click("text=Adicionar Aula", timeout=15000)
                page.wait_for_load_state("networkidle")

                # 2. Configurações Básicas (Data/Hora e Dados Iniciais)
                print("[*] Preenchendo Data, Hora e Configurações...")
                # Aqui o script tenta localizar campos genéricos ou você pode ajustar os IDs
                page.fill("input[type='date']", time.strftime("%Y-%m-%d"))
                page.fill("input[type='time']", "08:00") # Pode ser parametrizado
                
                # Preenche o título da aula
                page.fill("input[name*='titulo']", parsed_lesson_data.get("titulo", "Aula Sem Titulo"))
                # Preenche o conteúdo principal da aula (assumindo um textarea)
                page.fill("textarea[name*='conteudo']", parsed_lesson_data.get("conteudo_aula", "Conteúdo da aula não encontrado."))

                # 3. Navegação entre Abas (Ex: Frequência)
                print("[*] Navegando para aba 'Frequência'...")
                page.click("text=Frequência", timeout=5000)
                
                # Registrar Frequência (Ex: Marcar todos como presente)
                try:
                    page.click("text=Marcar Todos", timeout=3000)
                    print("[+] Frequência registrada.")
                except:
                    print("[!] Botão 'Marcar Todos' não encontrado, prossiga manualmente se necessário.")

                page.click("text=Avançar", timeout=5000)
                page.wait_for_load_state("networkidle")

                # 4. Aba de Materiais
                print("[*] Registrando Materiais de Apoio...")
                material_name = "Material de Apoio"
                material_link = ""
                material_summary = "Resumo gerado automaticamente pelo Agente Harness."
                
                if parsed_lesson_data.get("recursos_links") and "http" in parsed_lesson_data["recursos_links"]:
                    link_match = re.search(r"(https?://[^\s]+)", parsed_lesson_data["recursos_links"])
                    if link_match:
                        material_link = link_match.group(1)
                        material_name = f"Recurso: {link_match.group(1).split('/')[-1].split('?')[0]}"

                try:
                    page.fill("input[name*='material_nome']", material_name)
                    page.fill("input[name*='material_link']", material_link)
                    page.fill("textarea[name*='material_resumo']", material_summary)
                except:
                    print("[!] Campos de material não identificados automaticamente. Use o modo visível para intervir.")

                page.click("text=Avançar", timeout=5000)
                page.wait_for_load_state("networkidle")

                # 5. Aba de Atividade
                print("[*] Registrando Atividade...")
                activity_name = "Atividade Prática"
                activity_link = ""
                if parsed_lesson_data.get("atividade_pratica") and "http" in parsed_lesson_data["atividade_pratica"]:
                    link_match = re.search(r"(https?://[^\s]+)", parsed_lesson_data["atividade_pratica"])
                    if link_match:
                        activity_link = link_match.group(1)
                        activity_name = f"Atividade: {link_match.group(1).split('/')[-1].split('?')[0]}"
                    else:
                        activity_name = parsed_lesson_data["atividade_pratica"].split('\n')[0][:50]
                try:
                    page.fill("input[name*='atividade_nome']", activity_name)
                    page.fill("input[name*='atividade_link']", activity_link)
                except:
                    pass

                # 6. Finalização
                print("[*] Finalizando cadastro...")
                # page.click("text=Finalizar") # Descomente para produção
                print("[✔] Fluxo complexo concluído até a etapa final.")

            elif action == "crawler":
                print("[!] Iniciando Crawler Hierárquico: URL > Professor > Escola > Disciplinas")
                
                # 1. Tenta encontrar botões pelo texto (mais resiliente)
                for label in ["Professor", "Escola", "Disciplinas"]:
                    print(f"[*] Navegando para {label}...")
                    try:
                        page.click(f"text={label}", timeout=10000)
                        page.wait_for_load_state("networkidle")
                    except:
                        print(f"[!] Aviso: Nao foi possivel clicar em {label} via texto. Verifique manualmente.")

                # 2. Coleta lista de Disciplinas
                # Aqui assumimos que disciplinas sao links ou itens em lista
                time.sleep(2)
                disciplinas = page.query_selector_all("a") # Busca links genericos
                links_disciplinas = []
                for d in disciplinas:
                    texto = d.inner_text().strip()
                    href = d.get_attribute("href")
                    if texto and href and len(texto) > 3: # Filtro basico
                        links_disciplinas.append({"nome": texto, "url": page.evaluate("a => a.href", d)})

                print(f"[+] Encontradas {len(links_disciplinas)} potenciais disciplinas.")

                # 3. Loop de Coleta
                for disc in links_disciplinas[:5]: # Limite de seguranca
                    print(f"[*] Entrando em: {disc['nome']}")
                    page.goto(disc['url'], wait_until="networkidle")
                    
                    # Coleta aulas
                    aulas_html = page.content()
                    filename = f"aulas_{disc['nome'].replace(' ', '_')}.html"
                    salvar_resultado(filename, aulas_html)
                    
                    # Volta (pode ser via URL original ou botao voltar)
                    print(f"[*] Voltando para lista...")
                    page.go_back()
                    page.wait_for_load_state("networkidle")

            print("\n[✔] Operação finalizada no terminal.")
            print("[?] O navegador ficará aberto para sua conferência final.")
            input("Pressione ENTER no terminal para fechar o navegador e voltar ao menu...")

        except Exception as e:
            print(f"[!] Erro Crítico na Automação: {e}")
        finally:
            browser.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--action", choices=["download", "upload", "crawler"])
    parser.add_argument("--url")
    parser.add_argument("--user")
    parser.add_argument("--pass", dest="password")
    # Novos argumentos para a ação 'upload'
    parser.add_argument("--turma", help="Nome da turma para a aula")
    parser.add_argument("--disciplina", help="Nome da disciplina para a aula")
    parser.add_argument("--semana", help="Número da semana da aula")
    parser.add_argument("--nome_aula", help="Nome do arquivo Markdown da aula (sem .md)")
    args = parser.parse_args()
    run_automation(args.action, args.url, args.user, args.password, args.turma, args.disciplina, args.semana, args.nome_aula)