import os
import asyncio
import socket
import json
import logging
from nicegui import ui, app

from src.core.agent import Agent
from src.ui_nice.components.explorer import FileExplorer
from src.ui_nice.components.viewer import FileViewer
from src.ui_nice.components.player import MediaPlayer
from src.ui_nice.theme import Theme

# Mapeamento de arquivos estáticos
app.add_static_files('/local_files', os.getcwd()) 
if os.path.exists("D:/Florestan/Apps/SysAva/data"):
    app.add_static_files('/sysava', "D:/Florestan/Apps/SysAva/data")

def get_local_ips():
    ips = ['127.0.0.1']
    try:
        hostname = socket.gethostname()
        addr_infos = socket.getaddrinfo(hostname, None)
        for info in addr_infos:
            ip = info[4][0]
            if "." in ip and not ip.startswith("127.") and ip not in ips:
                ips.append(ip)
    except: pass
    return ips

def print_banner(model_name):
    os.system('cls' if os.name == 'nt' else 'clear')
    ips = get_local_ips()
    port = 8080
    protocol = "https" if os.path.exists('certs/cert.pem') else "http"
    print("\033[94m" + "="*60)
    print("✨ HARNESS AI v2.0 - AMBIENTE DE AUTOMAÇÃO E ENSINO")
    print("="*60 + "\033[0m")
    print(f"🤖 MODELO LLM:  \033[93m{model_name or 'Ollama / Local'}\033[0m")
    print(f"📁 CORE PATH:   {os.getcwd()}")
    print(f"🛡️ SEGURANÇA:   \033[92m{protocol.upper()}\033[0m")
    print("-" * 60)
    print("🚀 ACESSO DISPONÍVEL EM:")
    for ip in ips: print(f"   👉 {protocol}://{ip}:{port}")
    print("-" * 60)
    print("\033[90mPressione Ctrl+C para encerrar o servidor\033[0m\n")

class NiceGuiApp:
    def __init__(self, llm_model_name=None):
        self.agent = Agent()
        self.theme = Theme()
        self.current_path = os.getcwd()
        self.view_mode = 'tabs'
        self.selected_file_path = None
        self.selected_files_for_context = set()
        
        # Componentes
        self.explorer = FileExplorer(self)
        self.viewer = FileViewer(self)
        self.player = MediaPlayer(self)
        
        self.llm_model_name = llm_model_name
        # Novos estilos padrão mais modernos
        self.avatar_style_user = 'personas'
        self.avatar_style_agent = 'pixel-art'
        self.avatar_style_system = 'icons'
        
        self.personas = {
            "Agente Dev": "Você é um Agente de Programação autônomo e direto.",
            "Professor": "Você é um assistente acadêmico para geração de conteúdo de aulas.",
            "Tutor Inglês": "You é um tutor de inglês amigável e rigoroso."
        }
        
        # Dados da Escola
        self.lista_turmas = []
        self.lista_disciplinas = []
        self.carregar_dados_sysava()
        
        self.build_ui()

    def carregar_dados_sysava(self):
        try:
            path_escola = "D:/Florestan/Apps/SysAva/data/Turmas/Escola.txt"
            if os.path.exists(path_escola):
                with open(path_escola, 'r', encoding='utf-8') as f:
                    linhas = f.readlines()
                    for linha in linhas:
                        if linha.startswith("TURMA:"):
                            self.lista_turmas.append(linha.replace("TURMA:", "").strip())
                        elif linha.startswith("DISCIPLINA:"):
                            self.lista_disciplinas.append(linha.replace("DISCIPLINA:", "").strip())
            if not self.lista_turmas: self.lista_turmas = ["2ª SÉRIE - Turma I-A", "2ª SÉRIE - Turma I-B"]
            if not self.lista_disciplinas: self.lista_disciplinas = ["INTELIGÊNCIA ARTIFICIAL", "PROGRAMAÇÃO WEB", "POO"]
        except Exception as e:
            print(f"Erro ao carregar dados SysAva: {e}")

    def view_file(self, path):
        ext = os.path.splitext(path)[1].lower()
        if ext in {'.mp3', '.wav', '.ogg'}:
            self.player.play_specific(path)
        else:
            self.selected_file_path = os.path.abspath(path)
            self.viewer.update(self.selected_file_path, self.player)
            if self.view_mode == 'tabs': self.tabs.set_value('Views')
        self.redraw_memory()

    def toggle_file_context(self, is_selected, path):
        if is_selected: self.selected_files_for_context.add(path)
        else: self.selected_files_for_context.discard(path)

    def change_persona(self, e):
        self.agent.set_persona(persona_name=e.value, persona_description=self.personas.get(e.value, ""))
        self.redraw_memory()
        ui.notify(f"Perfil: {e.value}", type="positive")

    async def delete_current_file(self):
        """Exclui o arquivo atualmente visualizado via Kernel."""
        if not self.selected_file_path:
            ui.notify("Selecione um arquivo no Explorer primeiro", type='warning')
            return
        
        with ui.dialog() as dialog, ui.card().classes('p-6'):
            ui.label(f'Excluir permanentemente {os.path.basename(self.selected_file_path)}?').classes('text-lg')
            with ui.row().classes('w-full justify-end mt-4'):
                ui.button('Cancelar', on_click=dialog.close).props('flat')
                async def confirm():
                    res = self.agent.kernel.syscall("remover_arquivo", {"caminho": self.selected_file_path})
                    ui.notify(res, type='positive' if 'Sucesso' in res else 'negative')
                    self.selected_file_path = None
                    self.refresh_explorer()
                    dialog.close()
                ui.button('Excluir', on_click=confirm).classes('bg-red-600 text-white')
        dialog.open()

    async def rename_current_file(self):
        """Abre diálogo para renomear o arquivo atual."""
        if not self.selected_file_path:
            ui.notify("Selecione um arquivo no Explorer primeiro", type='warning')
            return

        with ui.dialog() as dialog, ui.card().classes('p-6 w-80'):
            ui.label('Renomear Arquivo').classes('text-lg font-bold')
            new_name = ui.input('Novo nome', value=os.path.basename(self.selected_file_path)).classes('w-full')
            with ui.row().classes('w-full justify-end mt-4'):
                ui.button('Cancelar', on_click=dialog.close).props('flat')
                async def confirm():
                    old_path = self.selected_file_path
                    new_path = os.path.join(os.path.dirname(old_path), new_name.value)
                    os.rename(old_path, new_path)
                    ui.notify("Arquivo renomeado com sucesso")
                    self.view_file(new_path)
                    self.refresh_explorer()
                    dialog.close()
                ui.button('Salvar', on_click=confirm).classes('bg-primary text-white')
        dialog.open()

    def refresh_explorer(self):
        """Reconstrói o explorer e sincroniza o estado do System Ledger no Kernel."""
        self.explorer_container.clear()
        self.explorer.build(self.explorer_container)
        self.agent.update_system_prompt()
        ui.notify("Explorer e System Ledger sincronizados", type='info', position='bottom-left')


    def open_config_dialog(self):
        # Lista de estilos de avatar mais modernos e variados
        styles = [
            'personas', 'pixel-art', 'icons', 'initials', 'bottts', 
            'avataaars', 'identicon', 'gridy', 'micah'
        ]
        with ui.dialog() as dialog, ui.card().classes('w-96 text-white border'):
            ui.label('Configurações de Avatares').classes('text-lg font-bold mb-4')
            ui.select(styles, value=self.avatar_style_user, label='Usuário', on_change=lambda e: setattr(self, 'avatar_style_user', e.value)).props('dark outlined dense').classes('w-full mb-2')
            ui.select(styles, value=self.avatar_style_agent, label='Agente', on_change=lambda e: setattr(self, 'avatar_style_agent', e.value)).props('dark outlined dense').classes('w-full mb-2')
            ui.select(styles, value=self.avatar_style_system, label='Avatar Sistema', on_change=lambda e: setattr(self, 'avatar_style_system', e.value)).props('dark outlined dense').classes('w-full mb-4')
            ui.button('Fechar', on_click=lambda: [dialog.close(), self.redraw_memory()]).classes('bg-primary w-full')
        dialog.open()

    def show_qr_dialog(self):
        protocol = "https" if os.path.exists('certs/cert.pem') else "http"
        url = f"{protocol}://{get_local_ips()[0]}:8080"
        with ui.dialog() as dialog, ui.card().classes('items-center p-6 text-white border'):
            ui.label('Acesso Remoto').classes('text-xl font-bold mb-2')
            ui.image(f'https://api.qrserver.com/v1/create-qr-code/?size=250x250&data={url}').classes('w-64 h-64 border-4 border-white rounded-lg')
            ui.label(url).classes('text-lg mt-4 text-blue-400 font-mono')
            ui.button('Fechar', on_click=dialog.close).classes('mt-4 w-full')
        dialog.open()

    def open_lesson_context_dialog(self):
        with ui.dialog() as dialog, ui.card().classes('w-96 text-white border'):
            ui.label('Contexto de Aula').classes('text-lg font-bold mb-2')
            turma = ui.select(self.lista_turmas, label='Turma', value=self.lista_turmas[0]).props('dark outlined dense').classes('w-full')
            disciplina = ui.select(self.lista_disciplinas, label='Disciplina', value=self.lista_disciplinas[0]).props('dark outlined dense').classes('w-full')
            with ui.row().classes('w-full no-wrap gap-2'):
                semana = ui.number('Semana', value=1).props('dark outlined dense').classes('w-1/2')
                aula = ui.number('Aula', value=1).props('dark outlined dense').classes('w-1/2')
            async def aplicar():
                task = f"professor_definir_contexto_aula(turma='{turma.value}', disciplina='{disciplina.value}', semana={int(semana.value)}, numero_aula={int(aula.value)})"
                dialog.close()
                await asyncio.get_event_loop().run_in_executor(None, lambda: self.agent.process_task(task))
                self.redraw_memory()
                ui.notify(f'Contexto: {disciplina.value}', type='positive')
            ui.button('Salvar Contexto', on_click=aplicar).classes('w-full mt-4 bg-primary')
        dialog.open()

    async def start_mic(self):
        ui.notify("🎙️ Gravando...", type="info")
        js = 'return new Promise((resolve) => { const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition; if (!SpeechRecognition) { resolve("ERRO"); return; } const rec = new SpeechRecognition(); rec.lang = "pt-BR"; rec.onresult = (e) => resolve(e.results[0][0].transcript); rec.onerror = () => resolve("ERRO"); rec.start(); });'
        result = await ui.run_javascript(js, timeout=20.0)
        if result and not str(result).startswith("ERRO"):
            self.msg_input.value = (self.msg_input.value or "") + " " + result
            ui.notify("Voz capturada!", type="positive")

    def cancel_agent(self):
        """Solicita a interrupção da tarefa atual do agente."""
        self.agent.cancel_requested = True
        ui.notify("Interrupção solicitada. O agente irá parar na próxima oportunidade.", type="warning", position="top")
        self.btn_send.classes(remove='hidden')
        self.btn_stop.classes(add='hidden')

    def build_ui(self):
        ui.add_head_html('<script>document.documentElement.lang = "pt-BR";</script>')
        self.theme.apply()
        with ui.header(elevated=True).classes('items-center justify-between px-4 py-1'):
            with ui.row().classes('items-center'):
                ui.button(icon='menu', on_click=lambda: self.left_drawer.toggle()).props('flat color=white')
                ui.label('✨ Harness AI').classes('text-lg font-bold')
            with ui.row().classes('items-center gap-2'):
                ui.label(self.llm_model_name or 'LLM Offline').classes('text-[10px] font-mono mr-2 opacity-50 uppercase')
                ui.select(options=list(self.personas.keys()), value='Agente Dev', on_change=self.change_persona).props('dark outlined dense').classes('w-32 text-xs')
                with ui.button(icon='palette').props('flat color=white dense'):
                    with ui.menu().props('dark'):
                        for key, info in self.theme.themes.items(): ui.menu_item(info['name'], on_click=lambda k=key: self.theme.set_theme(k))
                ui.button(icon='school', on_click=self.open_lesson_context_dialog).props('flat text-color=white dense')
                ui.button(icon='qr_code', on_click=self.show_qr_dialog).props('flat text-color=white dense')
                ui.button(icon='settings', on_click=self.open_config_dialog).props('flat text-color=white dense')
                ui.button(icon='dashboard', on_click=self.toggle_view_mode).props('flat text-color=white dense')

        with ui.left_drawer(value=True, fixed=False).props('bordered width=300 breakpoint=500') as self.left_drawer:
            with ui.column().classes('w-full h-full no-wrap'):
                with ui.row().classes('w-full items-center justify-between px-4 mt-4'):
                    ui.label('EXPLORER').classes('text-[10px] font-bold text-gray-500 tracking-widest')
                    ui.button(icon='refresh', on_click=self.refresh_explorer).props('flat dense size=sm').classes('text-gray-500')
                
                self.explorer_scroll = ui.scroll_area().classes('flex-grow w-full px-2')
                with self.explorer_scroll:
                    self.explorer_container = ui.column().classes('w-full gap-1')
                    self.explorer.build(self.explorer_container)
                self.player_container = ui.column().classes('w-full mt-auto')
                self.player.build_mini_player(self.player_container)

        self.main_container = ui.column().classes('w-full max-w-6xl mx-auto h-[calc(100vh-80px)] mt-2 px-2')
        with self.main_container: self.render_layout()

    def toggle_view_mode(self):
        self.view_mode = 'flex' if self.view_mode == 'tabs' else 'tabs'
        self.main_container.clear()
        with self.main_container: self.render_layout()

    def render_layout(self):
        if self.view_mode == 'tabs':
            with ui.tabs().classes('w-full rounded-t-lg') as self.tabs:
                self.chat_tab, self.view_tab = ui.tab('Chat', icon='chat'), ui.tab('Views', icon='visibility')
            with ui.tab_panels(self.tabs, value=self.chat_tab).classes('w-full flex-grow bg-transparent border-x border-b rounded-b-lg overflow-hidden'):
                with ui.tab_panel(self.chat_tab).classes('p-0 h-full flex flex-col'): self.setup_chat_ui()
                with ui.tab_panel(self.view_tab).classes('p-0 h-full'): self.setup_view_ui()
        else:
            with ui.column().classes('w-full h-full gap-4 no-wrap overflow-y-auto'):
                with ui.column().classes('w-full h-[400px] flex-shrink-0'): self.setup_chat_ui()
                with ui.column().classes('w-full flex-grow border-t pt-4 min-h-[500px]'): self.setup_view_ui()
        self.redraw_memory()

    def setup_chat_ui(self):
        self.chat_area = ui.scroll_area().classes('w-full flex-grow p-4 bg-[#0b0e14] border rounded-lg shadow-inner')
        with self.chat_area: self.messages_container = ui.column().classes('w-full gap-4')
        with ui.row().classes('w-full items-center p-2 mt-2 bg-[#161b22] border rounded-xl flex-nowrap'):
            # Placeholder dinâmico para orientar o usuário sobre o Workspace
            ws_path = self.agent.kernel.workspace_path
            is_default = ws_path == self.agent.kernel.origin_path
            ph = 'Mensagem... (⚠️ Selecione o workspace no Explorer para usar contexto)' if is_default else f'Mensagem... (📁 Workspace: {os.path.basename(ws_path)})'
            
            self.msg_input = ui.textarea(placeholder=ph).classes('flex-grow px-2').props('borderless auto-grow dense')
            self.msg_input.on('keydown.enter.prevent', self.send_message)
            ui.button(icon='mic', on_click=self.start_mic).classes('rounded-full w-8 h-8').props('flat color=white')
            
            # Botão de Enviar
            self.btn_send = ui.button(icon='send', on_click=self.send_message).classes('rounded-full bg-primary w-8 h-8').props('flat color=white')
            # Botão de Stop (inicialmente oculto)
            self.btn_stop = ui.button(icon='stop', on_click=self.cancel_agent).classes('rounded-full bg-red-600 w-8 h-8 hidden').props('flat color=white')

    def setup_view_ui(self):
        container = ui.column().classes('w-full h-full bg-[#161b22] p-4 border rounded-lg overflow-hidden')
        with container:
            # Barra de Ferramentas do Arquivo
            with ui.row().classes('w-full items-center justify-between mb-2 pb-2 border-b border-gray-700'):
                ui.label('VISUALIZADOR').classes('text-[10px] font-bold text-gray-500 tracking-widest')
                with ui.row().classes('gap-1'):
                    ui.button(icon='edit', on_click=self.rename_current_file).props('flat dense size=sm').tooltip('Renomear')
                    ui.button(icon='delete', on_click=self.delete_current_file).props('flat dense size=sm color=red').tooltip('Excluir')
            self.viewer.build(ui.column().classes('w-full flex-grow'))

    async def send_message(self):
        text = self.msg_input.value
        if not text: return
        self.msg_input.value = ''
        self.add_message('Você', text)
        spinner = self.add_message('Sistema', 'Agente raciocinando...', is_spinner=True) # Mensagem de raciocínio
        
        # Esconde o botão de enviar e mostra o de stop
        self.btn_send.classes(add='hidden')
        self.btn_stop.classes(remove='hidden')

        selected_files = list(self.selected_files_for_context)

        try:
            await asyncio.get_event_loop().run_in_executor(None, lambda: self.agent.process_task(text, selected_files=selected_files))
        finally:
            try:
                # Garante que o spinner seja removido e os botões restaurados.
                # O bloco try/except protege contra falhas caso o cliente NiceGUI tenha desconectado.
                spinner.delete()
                self.btn_send.classes(remove='hidden')
                self.btn_stop.classes(add='hidden')
                self.redraw_memory()
            except Exception:
                # Silencia erros de UI se o cliente/página não estiver mais ativo
                pass

    def add_message(self, name, text, is_spinner=False):
        with self.messages_container:
            sent = (name == 'Você')
            style = self.avatar_style_user if sent else (self.avatar_style_agent if name == 'Agente' else self.avatar_style_system)
            avatar = f'https://api.dicebear.com/7.x/{style}/svg?seed={name}'
            msg = ui.chat_message(sent=sent, avatar=avatar) 
            with msg:
                with ui.row().classes('items-start no-wrap gap-2'):
                    ui.markdown(text).classes('text-sm flex-grow')
                    if not is_spinner:
                        # Botão de cópia usando Javascript nativo do navegador
                        ui.button(icon='content_copy', on_click=lambda: ui.run_javascript(f'navigator.clipboard.writeText({json.dumps(text)})')) \
                            .props('flat dense size=sm color=white').classes('opacity-50 hover:opacity-100')
                
                # Cor do spinner ajustada para a cor do texto do tema atual
                spinner_color = self.theme.themes[self.theme.current_theme]['text']
                if is_spinner: ui.spinner('dots', size='sm', color=spinner_color)
            self.chat_area.scroll_to(percent=1)
            return msg

    def redraw_memory(self):
        self.messages_container.clear()
        for msg in self.agent.memory:
            role, content = msg.get("role"), msg.get("content")
            if role == "user":
                display_text = content or ""
                # Limpa o relatório técnico e o contexto de arquivos da visão do usuário
                if "USUÁRIO: " in display_text:
                    display_text = display_text.split("USUÁRIO: ")[-1]
                self.add_message("Você", display_text)
            elif role == "assistant": self.add_message("Agente", content or "...")
            elif role == "tool" and content: self.add_message("Sistema", f"> **Tool Done**\n{content[:100]}...")

def run_ui():
    model_name = None
    try:
        with open("Tasks/llm_status.json", "r") as f: model_name = json.load(f).get("model")
    except: pass
    print_banner(model_name)
    app_instance = NiceGuiApp(llm_model_name=model_name)
    cert, key = 'certs/cert.pem', 'certs/key.pem'
    logging.getLogger('uvicorn.error').setLevel(logging.WARNING)
    logging.getLogger('uvicorn.access').setLevel(logging.WARNING)
    
    # Configurações para janela nativa (limpa e com menos consumo de RAM)
    native_args = {
        'title': 'Harness AI',
        'dark': True,
        'port': 8080,
        'show': True,      # Abre a janela automaticamente
        'reload': False,   # Desativa reload para maior estabilidade no modo nativo
        'native': True,    # ATIVA O MODO NATIVO (utiliza EdgeWebView2/WebKit)
        'window_size': (1280, 800)
    }

    if os.path.exists(cert) and os.path.exists(key):
        ui.run(**native_args, ssl_certfile=cert, ssl_keyfile=key)
    else:
        ui.run(**native_args)

if __name__ in {"__main__", "__mp_main__"}: run_ui()
