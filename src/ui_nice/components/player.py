import os
import platform
import asyncio
import subprocess
import random
from nicegui import ui

class MediaPlayer:
    def __init__(self, app_instance):
        self.app = app_instance
        self.playlist = []
        self.current_index = -1
        self.audio_player = None
        self.container = None
        self.playlist_label = None
        self.is_shuffle = False

    def toggle_shuffle(self):
        self.is_shuffle = not self.is_shuffle
        color = 'orange' if self.is_shuffle else 'grey-5'
        ui.notify(f"Modo Aleatório: {'Ativado' if self.is_shuffle else 'Desativado'}", color='orange')
        self.shuffle_btn.props(f'color={color}')

    def update_playlist_from_folder(self, paths):
        """Atualiza a playlist e começa a tocar a primeira se nada estiver tocando."""
        was_empty = len(self.playlist) == 0
        new_items = [p for p in paths if p not in self.playlist]
        self.playlist.extend(new_items)
        
        if was_empty and self.playlist:
            self.current_index = 0
            ui.timer(1.0, self.play_current, once=True)
        
        if self.playlist_label and not was_empty:
            self.playlist_label.set_text(f"{len(self.playlist)} músicas na fila")

    def play_specific(self, path):
        """Força a reprodução de uma música específica vinda do explorer."""
        if path not in self.playlist:
            self.playlist.insert(self.current_index + 1 if self.playlist else 0, path)
        self.current_index = self.playlist.index(path)
        self.play_current()

    def play_current(self):
        if 0 <= self.current_index < len(self.playlist):
            path = self.playlist[self.current_index]
            if self.audio_player:
                self.audio_player.set_source(path)
                ui.run_javascript('const a = document.querySelector("audio"); if(a) { a.load(); a.play().catch(e=>console.log("Autoplay blocked")); }')
                if self.playlist_label:
                    self.playlist_label.set_text(os.path.basename(path))
            ui.notify(f"Tocando: {os.path.basename(path)}", color='orange', icon='music_note')

    def build_mini_player(self, container):
        self.container = container
        with self.container:
            ui.separator().classes('bg-[#30363d] my-2')
            with ui.column().classes('w-full p-2 bg-[#161b22] rounded-lg border border-[#30363d]'):
                ui.label('🎵 AGORA TOCANDO').classes('text-[10px] font-bold text-gray-500 mb-1 tracking-tighter')
                
                self.audio_player = ui.audio('').classes('w-full h-8')
                self.audio_player.on('ended', self.next)
                
                with ui.row().classes('w-full justify-between items-center mt-1'):
                    ui.button(icon='skip_previous', on_click=self.prev).props('flat dense size=sm')
                    ui.button(icon='play_arrow', on_click=lambda: ui.run_javascript('document.querySelector("audio").play()')).props('flat dense size=md')
                    ui.button(icon='skip_next', on_click=self.next).props('flat dense size=sm')
                    self.shuffle_btn = ui.button(icon='shuffle', on_click=self.toggle_shuffle).props('flat dense size=sm color=grey-5').tooltip('Modo Aleatório')
                
                self.playlist_label = ui.label('Nenhuma música').classes('text-[11px] truncate text-blue-400 mt-1 w-full text-center')

    def next(self):
        if self.playlist:
            if self.is_shuffle:
                self.current_index = random.randint(0, len(self.playlist) - 1)
            else:
                self.current_index = (self.current_index + 1) % len(self.playlist)
            self.play_current()

    def prev(self):
        if self.playlist:
            self.current_index = (self.current_index - 1) % len(self.playlist)
            self.play_current()

    def render_media(self, path, ext):
        if ext in {'.mp4', '.mkv', '.webm'}:
            ui.label(f"Vídeo: {os.path.basename(path)}").classes('text-xs text-gray-500 mb-2')
            ui.video(path).classes('w-full mt-4')
        else:
            self.play_specific(path)

    def render_strm(self, path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            if content:
                if any(x in content.lower() for x in ['.mp4', '.mkv', '.webm', 'youtube']):
                    ui.video(content).classes('w-full mt-2')
                else:
                    self.play_specific(content)
        except: pass
