import os
import platform
import asyncio
from nicegui import ui
from src.skills.workspace_manager import _load_workspace_path # Importa a função de carga do workspace

class FileExplorer:
    def __init__(self, app_instance):
        self.app = app_instance
        self.current_path = os.getcwd() # Começa no diretório atual do Python
        self.container = None

    def get_file_icon(self, filename):
        ext = os.path.splitext(filename)[1].lower()
        if ext in ['.py']: return 'img:https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/python/python-original.svg', ''
        if ext in ['.js', '.jsx']: return 'img:https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/javascript/javascript-original.svg', ''
        if ext in ['.ts', '.tsx']: return 'img:https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/typescript/typescript-original.svg', ''
        if ext in ['.html', '.htm']: return 'html', '#f97316'
        if ext in ['.css']: return 'css', '#60a5fa'
        if ext in ['.json']: return 'img:https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/json/json-original.svg', ''
        if ext in ['.md']: return 'img:https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/markdown/markdown-original.svg', ''
        if ext in ['.txt']: return 'description', '#d1d5db'
        if ext in ['.png', '.jpg', '.jpeg', '.gif', '.svg']: return 'image', '#c084fc'
        if ext in ['.mp3', '.wav', '.ogg']: return 'audio_file', '#93c5fd'
        if ext in ['.mp4', '.mkv', '.avi', '.webm']: return 'movie', '#f87171'
        if ext == '.pdf': return 'picture_as_pdf', '#ef4444' # Ícone para PDF
        return 'insert_drive_file', '#6b7280'

    def build(self, container):
        self.container = container
        self.refresh()

    def refresh(self):
        if self.container is None: return
        self.container.clear()
        try:
            with self.container:
                # Cabeçalho com o caminho atual
                with ui.row().classes('w-full items-center no-wrap bg-[#161b22] px-2 py-0 rounded-md mb-2 border border-[#30363d]'):
                    with ui.button(icon='folder', color='primary').props('flat dense'):
                        with ui.menu().props('dark'):
                            ui.menu_item('🏠 Home', on_click=lambda: self.change_dir(os.path.expanduser('~')))
                            # Adiciona atalho para o Workspace configurado
                            workspace_path = _load_workspace_path()
                            if workspace_path and os.path.exists(workspace_path):
                                ui.menu_item(f'🗂️ Workspace: {os.path.basename(workspace_path)}', on_click=lambda: self.change_dir(workspace_path))
                            
                            if platform.system() == "Windows":
                                import string
                                for d in [f"{d}:\\" for d in string.ascii_uppercase if os.path.exists(f"{d}:\\")]:
                                    ui.menu_item(f'💾 {d}', on_click=lambda drive=d: self.change_dir(drive))
                    
                    path_input = ui.input(value=self.current_path).classes('flex-grow text-[11px] font-mono mx-1').props('dark dense borderless')
                    path_input.on('keydown.enter.prevent', lambda: self.change_dir(path_input.value))

                # Botão para definir o diretório atual como Workspace
                ui.button('Definir como Workspace', icon='work', on_click=self.set_current_as_workspace).props('flat dense align=left color=orange-6').classes('w-full text-xs capitalize mb-1')

                # Listagem
                items = os.listdir(self.current_path)
                folders = sorted([i for i in items if not i.startswith('.') and os.path.isdir(os.path.join(self.current_path, i))])
                files = sorted([i for i in items if not i.startswith('.') and not os.path.isdir(os.path.join(self.current_path, i))])

                # AUTO-PLAYLIST: Detecta áudios na pasta atual e atualiza o player silenciosamente
                audio_files = [os.path.join(self.current_path, f) for f in files if os.path.splitext(f)[1].lower() in {'.mp3', '.wav', '.ogg'}]
                if audio_files:
                    self.app.player.update_playlist_from_folder(audio_files)

                # Renderizar Pastas
                parent = os.path.dirname(self.current_path)
                if parent != self.current_path:
                    ui.button('.. (Voltar)', icon='arrow_upward', on_click=lambda: self.change_dir(parent)).props('flat dense align=left color=grey-7').classes('w-full text-xs mb-1')

                for folder in folders:
                    full_p = os.path.join(self.current_path, folder)
                    with ui.row().classes('w-full items-center no-wrap p-0 m-0 gap-1'):
                        ui.icon('folder', color='primary').style('font-size: 16px; margin-left: 28px;')
                        ui.button(folder, on_click=lambda p=full_p: self.change_dir(p)).props('flat dense align=left color=primary').classes('w-full text-xs lowercase py-0 min-h-0 pl-1')

                # Renderizar Arquivos
                for file in files:
                    full_p = os.path.join(self.current_path, file)
                    icon_name, icon_color_hex = self.get_file_icon(file)
                    with ui.row().classes('w-full items-center no-wrap p-0 m-0 gap-1'):
                        cb = ui.checkbox(value=full_p in self.app.selected_files_for_context).props('dark dense').classes('m-0 p-0 transform scale-75')
                        cb.on_value_change(lambda e, fp=full_p: self.app.toggle_file_context(e.value, fp))
                        ui.icon(icon_name).style(f'color: {icon_color_hex}; font-size: 16px;')
                        ui.button(file, on_click=lambda p=full_p: self.app.view_file(p)).props('flat dense align=left color=grey-5').classes('w-full text-xs lowercase py-0 min-h-0 pl-1 opacity-80')

        except Exception as e:
            with self.container: ui.label(f'Erro: {e}').classes('text-red-500 text-xs')

    async def change_dir(self, new_path):
        if os.path.exists(new_path) and os.path.isdir(new_path):
            self.current_path = os.path.abspath(new_path)
            os.chdir(self.current_path)
            self.app.current_path = self.current_path
            self.refresh()
        else:
            ui.notify('Caminho inválido', type='negative')

    async def set_current_as_workspace(self):
        """Define o diretório atual do explorer como o workspace do agente."""
        task = f"workspace_definir_diretorio(caminho='{self.current_path}')"
        ui.notify(f"Definindo workspace para: {self.current_path}", type="info")
        
        # Executa a ferramenta do agente
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, lambda: self.app.agent.process_task(task))
        
        # Atualiza o contexto do agente e a UI
        self.app.agent.workspace_path = self.current_path # Atualiza o atributo do agente
        self.app.agent.set_persona(self.app.agent.current_system_prompt) # Recarrega o prompt com o novo workspace
        self.refresh() # Atualiza o explorer para mostrar o atalho do workspace
        ui.notify(f"Workspace atualizado: {self.current_path}", type="positive")
