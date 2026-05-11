import tkinter as tk
import customtkinter as ctk
import os
import re
from PIL import Image

class MarkdownRender(ctk.CTkFrame):
    """
    Um componente encapsulado para renderizar Markdown de forma rica.
    Usa o widget de texto base do Tkinter para permitir estilos proibidos no CTkTextbox.
    """
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        # Widget de texto padrão do Tkinter (onde tags de fonte funcionam!)
        self.text_widget = tk.Text(self, wrap="word", padx=10, pady=10, 
                                   bg=kwargs.get("fg_color", "#1e1e1e"),
                                   fg="#dcdcdc", insertbackground="white",
                                   font=("Consolas", 12), borderwidth=0, highlightthickness=0)
        
        # Scrollbar do CustomTkinter integrada
        self.scrollbar = ctk.CTkScrollbar(self, command=self.text_widget.yview)
        self.text_widget.configure(yscrollcommand=self.scrollbar.set)
        
        self.scrollbar.pack(side="right", fill="y")
        self.text_widget.pack(side="left", fill="both", expand=True)
        
        # Carrega ícones básicos para o renderizador
        assets_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "ui", "assets")
        self.icons = {
            "✅": tk.PhotoImage(file=os.path.join(assets_path, "check.png")).subsample(2, 2),
            "🛠️": tk.PhotoImage(file=os.path.join(assets_path, "tool.png")).subsample(2, 2)
        }
        
        self.current_font_size = 12
        self._setup_tags()

    def _setup_tags(self):
        """Configura os estilos visuais."""
        base_family = "Consolas"
        sz = self.current_font_size
        
        # Atualiza a ESPESSURA e TAMANHO da fonte base (para parágrafos)
        self.text_widget.configure(font=(base_family, sz))
        
        self.text_widget.tag_configure("bold", font=(base_family, sz, "bold"))
        self.text_widget.tag_configure("italic", font=(base_family, sz, "italic"))
        self.text_widget.tag_configure("h1", font=(base_family, int(sz*1.5), "bold"), foreground="#00ffff")
        self.text_widget.tag_configure("h2", font=(base_family, int(sz*1.3), "bold"), foreground="#00dada")
        self.text_widget.tag_configure("code", font=(base_family, sz), background="#2a2a2a", foreground="#ce9178")
        self.text_widget.tag_configure("link", foreground="#569cd6", underline=True)

    def render(self, md_text):
        """Renderiza o texto markdown usando regex (versão Lite e Performática)."""
        self.text_widget.configure(state="normal")
        self.text_widget.delete("1.0", "end")
        
        # Limpeza simples de espaços
        lines = md_text.split("\n")
        in_code_block = False
        
        for line in lines:
            # Suporte a blocos de código no visualizador
            if line.strip().startswith("```"):
                in_code_block = not in_code_block
                continue

            if in_code_block:
                self.text_widget.insert("end", line + "\n", "code")
            # Títulos
            elif line.startswith("# "):
                self.text_widget.insert("end", line[2:] + "\n", "h1")
            elif line.startswith("## "):
                self.text_widget.insert("end", line[3:] + "\n", "h2")
            else:
                # Processamento de linha (Negrito, Itálico, Código)
                self._insert_formatted_line(line + "\n")
        
        self.text_widget.configure(state="disabled")

    def _insert_formatted_line(self, line):
        """Processa negrito e itálico na mesma linha."""
        # Regex para achar **bold**, *italic*, `code`
        parts = re.split(r'(\*\*.*?\*\*|\*.*?\*|`.*?`)', line)
        for part in parts:
            if part.startswith("**") and part.endswith("**"):
                self.text_widget.insert("end", part[2:-2], "bold")
            elif part.startswith("*") and part.endswith("*"):
                self.text_widget.insert("end", part[1:-1], "italic")
            elif part.startswith("`") and part.endswith("`"):
                self.text_widget.insert("end", part[1:-1], "code")
            else:
                # Processa emojis coloridos
                curr_p = part
                for char, img in self.icons.items():
                    if char in curr_p:
                        sub_parts = curr_p.split(char)
                        for i, sp in enumerate(sub_parts):
                            self.text_widget.insert("end", sp)
                            if i < len(sub_parts) - 1:
                                self.text_widget.image_create("end", image=img)
                        curr_p = ""
                if curr_p:
                    self.text_widget.insert("end", curr_p)

    def set_zoom(self, size):
        self.current_font_size = size
        self._setup_tags()
