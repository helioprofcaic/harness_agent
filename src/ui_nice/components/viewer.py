import os
from nicegui import ui, app

class FileViewer:
    def __init__(self, app_instance):
        self.app = app_instance
        self.content = ''
        self.filename = 'Nenhum arquivo selecionado'
        self.markdown_container = None

    def build(self, container):
        with container:
            with ui.row().classes('w-full items-center justify-between mb-2'):
                self.label_filename = ui.label(self.filename).classes('text-blue-400 font-mono text-sm truncate')
                ui.button(icon='content_copy', on_click=lambda: ui.run_javascript(f'navigator.clipboard.writeText(`{self.content.replace("`", "\\`")}`)')) \
                    .props('flat dense color=grey-5')
            
            self.display_area = ui.scroll_area().classes('w-full flex-grow bg-[#0d1117] p-2 rounded border border-[#30363d]')
            with self.display_area:
                self.markdown_container = ui.column().classes('w-full h-full')
                with self.markdown_container:
                    self.markdown_view = ui.markdown('*Selecione um arquivo no Explorer para visualizar*')

    def update(self, path, player):
        try:
            self.filename = os.path.basename(path)
            self.label_filename.set_text(self.filename)
            ext = os.path.splitext(path)[1].lower()
            
            self.markdown_container.clear()
            with self.markdown_container:
                # Caso seja PDF
                if ext == '.pdf':
                    ui.label(f"Visualizando PDF: {self.filename}").classes('text-xs text-gray-500 mb-2')
                    # Tenta converter o caminho absoluto para a rota estática configurada no app.py
                    # Se estiver no SysAva: /sysava/... senão /local_files/...
                    url_path = ""
                    abs_path = os.path.abspath(path).replace('\\', '/')
                    
                    if "SysAva/data" in abs_path:
                        parts = abs_path.split("SysAva/data")
                        url_path = f"/sysava{parts[1]}"
                    else:
                        # Para arquivos dentro do projeto (ou via /local_files)
                        cwd = os.getcwd().replace('\\', '/')
                        if cwd in abs_path:
                            url_path = f"/local_files{abs_path.replace(cwd, '')}"
                        else:
                            # Caso extremo, tenta usar o caminho absoluto direto (pode ser bloqueado pelo browser)
                            url_path = f"file:///{abs_path}"

                    # Renderiza o PDF em um iframe que ocupa todo o espaço disponível
                    ui.html(f'<iframe src="{url_path}" width="100%" height="800px" style="border: none;"></iframe>').classes('w-full h-full')
                    self.content = "[Arquivo PDF]"

                elif ext in {'.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp'}:
                    ui.image(path).classes('max-w-full rounded-lg shadow-md')
                    self.content = "[Arquivo de Imagem]"
                
                elif ext in {'.mp3', '.wav', '.ogg', '.mp4', '.webm'}:
                    player.render_media(path, ext)
                    self.content = f"[Mídia: {self.filename}]"

                elif ext == '.strm':
                    player.render_strm(path)
                    self.content = f"[Stream: {self.filename}]"

                else:
                    try:
                        with open(path, 'r', encoding='utf-8') as f:
                            self.content = f.read()
                        lang = {'.py': 'python', '.js': 'javascript', '.html': 'html', '.css': 'css', '.json': 'json', '.md': 'markdown'}.get(ext, 'text')
                        ui.markdown(f'### {self.filename}\n```{lang}\n{self.content}\n```').classes('w-full')
                    except UnicodeDecodeError:
                        ui.markdown(f'### {self.filename}\n\n> ⚠️ **Arquivo Binário**')
                        self.content = "[Binário não suportado]"
            
            return self.content
        except Exception as e:
            ui.notify(f"Erro ao visualizar: {e}", type='negative')
            return ""
