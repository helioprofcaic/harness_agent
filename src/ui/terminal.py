import os
import subprocess
import threading
import queue
import customtkinter as ctk
from src.ui.theme import Theme

class IntegratedTerminal(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        self.configure(fg_color="#000000")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Header
        self.header = ctk.CTkFrame(self, fg_color="#1a1a1a", height=30)
        self.header.grid(row=0, column=0, sticky="ew")
        self.title = ctk.CTkLabel(self.header, text="TERMINAL >_ powershell", 
                                  font=ctk.CTkFont(size=11, weight="bold", family="Consolas"),
                                  text_color="#00ff00")
        self.title.pack(side="left", padx=10)
        
        # Ações
        self.actions_frame = ctk.CTkFrame(self.header, fg_color="transparent")
        self.actions_frame.pack(side="right", padx=5)
        
        self.btn_copy = ctk.CTkButton(self.actions_frame, text="Copiar", width=60, height=20, 
                                      font=ctk.CTkFont(size=10),
                                      fg_color="transparent", border_width=1,
                                      command=self.copy_log)
        self.btn_copy.pack(side="left", padx=2)
        
        ctk.CTkButton(self.actions_frame, text="Limpar", width=60, height=20, 
                      font=ctk.CTkFont(size=10),
                      fg_color="transparent", border_width=1,
                      command=self.clear).pack(side="left", padx=2)

        # Output
        self.current_font_size = 12
        self.output_text = ctk.CTkTextbox(self, fg_color="#000000", text_color="#00ff00",
                                          font=ctk.CTkFont(family="Consolas", size=self.current_font_size),
                                          wrap="word")
        self.output_text.grid(row=1, column=0, sticky="nsew", padx=5, pady=2)
        self.output_text.bind("<Control-MouseWheel>", self._on_zoom)
        
        # Configurar Tags de Cores ANSI
        self._setup_ansi_tags()
        
        # Input
        self.input_frame = ctk.CTkFrame(self, fg_color="#000000", height=35)
        self.input_frame.grid(row=2, column=0, sticky="ew")
        self.prompt_label = ctk.CTkLabel(self.input_frame, text="PS >", text_color="#00ff00", font=("Consolas", 12, "bold"))
        self.prompt_label.pack(side="left", padx=(5, 2))
        self.input_entry = ctk.CTkEntry(self.input_frame, fg_color="#000000", text_color="#ffffff", font=("Consolas", 12), border_width=0)
        self.input_entry.pack(side="left", fill="x", expand=True)
        self.input_entry.bind("<Return>", lambda e: self.run_command())

        # Iniciar Processo Persistente
        self._start_persistent_shell()

    def _start_persistent_shell(self):
        """Inicia uma única sessão do PowerShell que permanece aberta."""
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        
        self.process = subprocess.Popen(
            ["powershell.exe", "-NoLogo", "-NoExit"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            stdin=subprocess.PIPE,
            text=True, 
            encoding='utf-8',
            cwd=os.getcwd(),
            startupinfo=startupinfo
        )
        
        # Thread para ler a saída
        threading.Thread(target=self._read_output, daemon=True).start()
        
        # Injetar Atalhos (Harness Profile) com Elevação Automática e Caminhos Absolutos
        base_dir = os.getcwd().replace("\\", "/")
        script_path = f"{base_dir}/scripts/iniciar_patches_apps.bat"
        
        self._send_to_shell(f"function sysava {{ Start-Process cmd.exe -ArgumentList '/k \"{script_path}\" sysava' -Verb RunAs }}")
        self._send_to_shell(f"function ceti {{ Start-Process cmd.exe -ArgumentList '/k \"{script_path}\" ceti' -Verb RunAs }}")
        self._send_to_shell(f"function media {{ Start-Process cmd.exe -ArgumentList '/k \"{script_path}\" media' -Verb RunAs }}")
        self._send_to_shell(f"function all {{ Start-Process cmd.exe -ArgumentList '/k \"{script_path}\" all' -Verb RunAs }}")
        self._send_to_shell("function go-sysava { cd 'B:/Dev/SysAva' }")
        self._send_to_shell("function go-ceti { cd 'B:/Dev/Planejador-CETI' }")
        self._send_to_shell("function go-media { cd 'B:/Dev/media_hl' }")
        self._send_to_shell("Clear-Host")
        self._send_to_shell("Write-Host '--- Harness Terminal v1.1 ---' -ForegroundColor Cyan")
        self._send_to_shell("Write-Host 'Atalhos ativos: sysava, ceti, media, go-[nome]' -ForegroundColor Gray")

    def _read_output(self):
        import re
        ansi_escape = re.compile(r'\x1b\[([0-9;]*)m')
        
        if self.process.stdout is None:
            return
            
        while True:
            line = self.process.stdout.readline()
            if not line:
                break
                
            # Processar cores ANSI na linha
            self.after(0, lambda l=line: self._insert_ansi_text(l, ansi_escape))

    def _setup_ansi_tags(self):
        """Mapeia códigos ANSI para cores vibrantes do Harness."""
        colors = {
            "30": "#000000", "31": "#ff5555", "32": "#50fa7b", "33": "#f1fa8c",
            "34": "#8be9fd", "35": "#ff79c6", "36": "#8be9fd", "37": "#f8f8f2",
            "90": "#6272a4", "91": "#ff6e6e", "92": "#69ff94", "93": "#ffffa5",
            "94": "#d6acff", "95": "#ff92df", "96": "#a4ffff", "97": "#ffffff"
        }
        for code, color in colors.items():
            self.output_text.tag_config(f"ansi_{code}", foreground=color)
        self.output_text.tag_config("ansi_0", foreground="#00ff00") # Reset para o verde padrão

    def _insert_ansi_text(self, text, regex):
        """Analisa o texto e insere com as tags de cor corretas."""
        self.output_text.configure(state="normal")
        last_end = 0
        current_tag = "ansi_0"
        
        for match in regex.finditer(text):
            # Insere o texto anterior com a tag atual
            content = text[last_end:match.start()]
            if content:
                self.output_text.insert("end", content, current_tag)
            
            # Atualiza para a nova cor
            code = match.group(1)
            if code == "0" or not code:
                current_tag = "ansi_0"
            elif code in ["30", "31", "32", "33", "34", "35", "36", "37", 
                          "90", "91", "92", "93", "94", "95", "96", "97"]:
                current_tag = f"ansi_{code}"
            
            last_end = match.end()
            
        # Insere o restante do texto
        remainder = text[last_end:]
        if remainder:
            self.output_text.insert("end", remainder, current_tag)
            
        self.output_text.see("end")
        self.output_text.configure(state="disabled")

    def _send_to_shell(self, cmd):
        if self.process.poll() is None and self.process.stdin is not None:
            self.process.stdin.write(cmd + "\n")
            self.process.stdin.flush()

    def write_line(self, text):
        self.output_text.configure(state="normal")
        self.output_text.insert("end", text)
        self.output_text.see("end")
        self.output_text.configure(state="disabled")

    def set_dir(self, new_dir):
        """Altera o diretório de trabalho no shell persistente."""
        self._send_to_shell(f"Set-Location '{new_dir}'")

    def run_command(self):
        cmd = self.input_entry.get().strip()
        if not cmd: return
        self.input_entry.delete(0, 'end')
        self._send_to_shell(cmd)

    def clear(self):
        self._send_to_shell("Clear-Host")

    def copy_log(self):
        log_content = self.output_text.get("1.0", "end-1c")
        self.master.clipboard_clear()
        self.master.clipboard_append(log_content)
        self.write_line("\n[SISTEMA] Log copiado para a área de transferência.\n")

    def _on_zoom(self, event):
        if event.delta > 0: self.current_font_size = min(40, self.current_font_size + 1)
        else: self.current_font_size = max(8, self.current_font_size - 1)
        new_font = ctk.CTkFont(family="Consolas", size=self.current_font_size)
        self.output_text.configure(font=new_font)
        return "break"
