import os
import customtkinter as ctk
from pygments import lexers, util
from pygments.lexers import get_lexer_for_filename
from src.ui.markdown_render import MarkdownRender
from pygments.styles import get_style_by_name

from src.ui.theme import Theme

class FileViewer(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Título do arquivo aberto (Estilo Aba)
        self.header = ctk.CTkFrame(self, fg_color=Theme.BG_HEADER, height=35)
        self.header.grid(row=0, column=0, sticky="ew")
        self.header.grid_propagate(False)

        self.title_label = ctk.CTkLabel(self.header, text="Nenhum arquivo aberto", 
                                        font=ctk.CTkFont(size=Theme.FONT_SIZE_SMALL, weight="bold"), 
                                        text_color=Theme.TEXT_BRIGHT)
        self.title_label.pack(side="left", padx=15, pady=5)

        # Text area inside a CTkTextbox
        self.current_font_size = 13
        self.textbox = ctk.CTkTextbox(self, wrap="none", font=ctk.CTkFont(family="Consolas", size=self.current_font_size), 
                                      fg_color=Theme.BG_DARK, border_width=0, text_color=Theme.TEXT_MAIN)
        self.textbox.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)
        self.textbox.bind("<Control-MouseWheel>", self._on_zoom)

        # Novo Renderizador de Markdown (Invisível por padrão)
        self.md_viewer = MarkdownRender(self, fg_color=Theme.BG_DARK)
        self.md_viewer.text_widget.bind("<Control-MouseWheel>", self._on_zoom)
        
        # Definição de cores para sintaxe (Estilo VS Code) via Theme
        self.syntax_colors = Theme.SYNTAX
        self._setup_syntax_tags()
        self.textbox.configure(state="disabled")

    def _setup_syntax_tags(self):
        for token_type, color in self.syntax_colors.items():
            # No CustomTkinter, só podemos configurar cores via tag_config 
            # para não quebrar o escalonamento automático de DPI.
            self.textbox.tag_config(str(token_type), foreground=color)

    def display_file(self, file_path, content):
        self.current_file = file_path
        self.title_label.configure(text=f"📄 {os.path.basename(file_path)}")
        
        # Seleciona o renderizador baseado na extensão
        if file_path.lower().endswith(".md"):
            self.textbox.grid_forget()
            self.md_viewer.grid(row=1, column=0, sticky="nsew")
            self.md_viewer.render(content)
        else:
            self.md_viewer.grid_forget()
            self.textbox.grid(row=1, column=0, sticky="nsew")
            self.textbox.configure(state="normal")
            self.textbox.delete("1.0", "end")
            
            # Tenta aplicar realce de sintaxe ou fallback para texto plano
            try:
                lexer = get_lexer_for_filename(file_path)
                self._apply_highlighting(content, lexer)
            except util.ClassNotFound:
                self.textbox.insert("1.0", content)
            
            self.textbox.configure(state="disabled")

    def _on_zoom(self, event):
        # No Windows, delta é 120 ou -120
        if event.delta > 0:
            self.current_font_size = min(40, self.current_font_size + 1)
        else:
            self.current_font_size = max(8, self.current_font_size - 1)
            
        # Atualiza a fonte base do textbox
        new_font = ctk.CTkFont(family="Consolas", size=self.current_font_size)
        self.textbox.configure(font=new_font)
        
        # Atualiza o zoom no renderizador MD
        self.md_viewer.set_zoom(self.current_font_size)
        if hasattr(self, "current_file") and self.current_file.endswith(".md"):
            # Re-renderiza para aplicar novos tamanhos de tag se necessário
            # (Opcional, set_zoom já atualiza as tags do widget)
            pass

        # Reconfigura as tags para escalar o zoom também nos tokens estilizados
        self._setup_syntax_tags()
        
        return "break" # Impede o scroll normal

    def _apply_highlighting(self, content, lexer):
        """Aplica o realce de sintaxe de alto desempenho."""
        self.textbox.configure(state="normal")
        self.textbox.delete("1.0", "end")
        
        tokens = lexer.get_tokens(content)
        
        for token_type, value in tokens:
            tag_name = str(token_type).replace("Token.", "")
            
            # Procura a melhor correspondência no tema (da mais específica para a mais genérica)
            found_tag = None
            parts = tag_name.split('.')
            for i in range(len(parts), 0, -1):
                attempt = ".".join(parts[:i])
                if attempt in self.syntax_colors:
                    found_tag = attempt
                    break
            
            if found_tag:
                self.textbox.insert("end", value, found_tag)
            else:
                self.textbox.insert("end", value)
