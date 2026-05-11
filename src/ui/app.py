import os
import customtkinter as ctk
import threading
import tkinter.font as tkFont 
from PIL import Image, ImageTk
import re
from src.core.agent import Agent
from src.ui.file_browser import FileBrowser
from src.ui.file_viewer import FileViewer
from src.ui.terminal import IntegratedTerminal
from src.ui.theme import Theme

class HarnessApp(ctk.CTk):
    def __init__(self, llm_model_name: str | None = None):
        super().__init__()
        
        self.title("Harness AI Agent")
        self.geometry("1100x700")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.agent = Agent()
        self.sidebar_visible = True
        self.viewer_visible = True
        self.terminal_visible = True
        
        self._load_icons()
        self._set_vscode_theme()
        self._build_ui()
        
        # Define o status inicial do LLM com base na verificação feita no main.py
        self._update_llm_status_display(llm_model_name)

    def _update_llm_status_display(self, model_name: str | None):
        """Atualiza a barra de status com a informação de conexão do LLM."""
        if model_name:
            # Verde Neon para sucesso
            self._set_status(f"🟢 LLM Pronto: {model_name}", is_busy=False)
            self.status_label.configure(text_color="#00ff00")
        else:
            # Amarelo/Laranja para alerta
            self._set_status("⚠️ LLM Inativo: Verifique o servidor (LM Studio).", is_busy=False)
            self.status_label.configure(text_color="#ffcc00")

    def _load_icons(self):
        assets_path = os.path.join(os.path.dirname(__file__), "assets")
        
        self.icon_folder = ctk.CTkImage(light_image=Image.open(os.path.join(assets_path, "folder.png")),
                                        dark_image=Image.open(os.path.join(assets_path, "folder.png")),
                                        size=(20, 20))
        self.icon_file = ctk.CTkImage(light_image=Image.open(os.path.join(assets_path, "file.png")),
                                      dark_image=Image.open(os.path.join(assets_path, "file.png")),
                                      size=(20, 20))
        self.icon_copy = ctk.CTkImage(light_image=Image.open(os.path.join(assets_path, "copy.png")),
                                      dark_image=Image.open(os.path.join(assets_path, "copy.png")),
                                      size=(16, 16))
        self.icon_send = ctk.CTkImage(light_image=Image.open(os.path.join(assets_path, "send.png")),
                                      dark_image=Image.open(os.path.join(assets_path, "send.png")),
                                      size=(24, 24))
        self.icon_tool = ctk.CTkImage(light_image=Image.open(os.path.join(assets_path, "tool.png")),
                                      dark_image=Image.open(os.path.join(assets_path, "tool.png")),
                                      size=(18, 18))
        self.icon_check = ctk.CTkImage(light_image=Image.open(os.path.join(assets_path, "check.png")),
                                       dark_image=Image.open(os.path.join(assets_path, "check.png")),
                                       size=(18, 18))
        self.icon_plus = ctk.CTkImage(light_image=Image.open(os.path.join(assets_path, "plus.png")),
                                      dark_image=Image.open(os.path.join(assets_path, "plus.png")),
                                      size=(16, 16))
        
        # Dicionário de mapeamento Emoji -> Ícone (Para renderização colorida)
        self.emoji_map = {
            "🛠️": self.icon_tool,
            "✅": self.icon_check,
            "🚀": self.icon_send, # Exemplo: reutilizando send para foguete
        }
        
        # Versões compatíveis com o widget Text do Tkinter (ImageTk.PhotoImage)
        self.tk_emojis = {}
        for char, ctk_img in self.emoji_map.items():
            self.tk_emojis[char] = ImageTk.PhotoImage(ctk_img._dark_image.resize(ctk_img._size))

    def _set_vscode_theme(self):
        self.bg_color = Theme.BG_DARK
        self.sidebar_color = Theme.BG_SIDEBAR
        self.accent_color = Theme.ACCENT
        self.text_color = Theme.TEXT_MAIN
        self.border_color = Theme.BORDER
        self.system_text_color = Theme.TEXT_DIM

        self.ui_scaling = 1.0
        self.bind("<Control-MouseWheel>", self._on_global_zoom)
        self.user_text_color = Theme.TEXT_USER
        self.border_color = Theme.BORDER
        
        self.configure(fg_color=self.bg_color)
        ctk.set_appearance_mode("dark")
        # Customizing theme colors via config
        
    def _build_ui(self):
        # Configuração de Grid Principal: 3 Colunas
        self.grid_columnconfigure(0, weight=0) # Explorer
        self.grid_columnconfigure(1, weight=1) # View
        self.grid_columnconfigure(2, weight=1) # Chat
        self.grid_rowconfigure(0, weight=1)
        
        # --- 1. Sidebar (Explorer) ---
        self.sidebar = FileBrowser(self, width=220, 
                                   fg_color=self.sidebar_color,
                                   on_open_file=self._on_open_file,
                                   on_change_dir=self._on_change_dir)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=(0, 0), pady=0)
        
        # --- 2. Viewer Container (Middle Column) ---
        self.viewer_container = ctk.CTkFrame(self, fg_color="transparent")
        self.viewer_container.grid(row=0, column=1, sticky="nsew", padx=2, pady=0)
        self.viewer_container.grid_columnconfigure(0, weight=1)
        self.viewer_container.grid_rowconfigure(0, weight=3) # Editor
        self.viewer_container.grid_rowconfigure(1, weight=1) # Terminal
        
        self.viewer = FileViewer(self.viewer_container, fg_color=self.bg_color, border_width=1, border_color=self.border_color)
        self.viewer.grid(row=0, column=0, sticky="nsew", pady=(0, 2))
        
        self.terminal = IntegratedTerminal(self.viewer_container)
        self.terminal.grid(row=1, column=0, sticky="nsew")
        
        # --- 3. Chat Area ---
        self.main_frame = ctk.CTkFrame(self, fg_color=self.bg_color)
        self.main_frame.grid(row=0, column=2, sticky="nsew")
        
        # Frame do Topo
        self.top_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.top_frame.pack(fill="x", padx=15, pady=(15, 0))
        
        # Controles de Visualização
        self.view_controls = ctk.CTkFrame(self.top_frame, fg_color="transparent")
        self.view_controls.pack(side="left", padx=(0, 10))
        
        self.btn_toggle_sidebar = ctk.CTkButton(self.view_controls, text="", image=self.icon_folder,
                                                width=35, height=35, 
                                                fg_color=self.border_color, hover_color=self.accent_color,
                                                command=self._toggle_sidebar)
        self.btn_toggle_sidebar.pack(side="left", padx=2)
        
        self.btn_toggle_viewer = ctk.CTkButton(self.view_controls, text="", image=self.icon_file,
                                               width=35, height=35, 
                                               fg_color=self.border_color, hover_color=self.accent_color,
                                               command=self._toggle_viewer)
        self.btn_toggle_viewer.pack(side="left", padx=2)
        
        self.btn_toggle_terminal = ctk.CTkButton(self.view_controls, text=">_", width=35, height=35, 
                                                 fg_color=self.border_color, hover_color=self.accent_color,
                                                 command=self._toggle_terminal)
        self.btn_toggle_terminal.pack(side="left", padx=2)

        # --- Personas ---
        self.personas = {
            "Agente Dev": "Você é um Agente de Programação autônomo e direto. Responda sempre em português brasileiro.",
            "Dev Senior": "Você é um Desenvolvedor Senior. Suas respostas devem focar em arquitetura limpa, escalabilidade, SOLID e design patterns. Responda sempre em português brasileiro e aponte refatorações.",
            "Professor": "Você é um assistente acadêmico para geração de conteúdo de aulas. Estruture suas respostas com teoria simples, analogias e um projeto de exemplo. Responda sempre em português brasileiro.",
            "Tutor de Inglês": "You are a friendly and strict English tutor. Mantenha as explicações gramaticais em português, mas force o usuário a aprender inglês nos termos técnicos e corrija os erros de gramática que ele cometer."
        }
        
        self.option_persona = ctk.CTkOptionMenu(
            self.top_frame, 
            values=list(self.personas.keys()),
            command=self._change_persona,
            width=120,
            fg_color=self.border_color,
            button_color=self.border_color,
            button_hover_color=self.accent_color
        )
        self.option_persona.pack(side="left", padx=(10, 5))

        # --- Sessões ---
        self.option_session = ctk.CTkOptionMenu(
            self.top_frame,
            values=["Nenhuma"],
            command=self._on_select_session_ui,
            width=150,
            fg_color=self.border_color,
            button_color=self.border_color,
            button_hover_color=self.accent_color
        )
        self.option_session.pack(side="left", padx=5)
        
        self.btn_new_chat = ctk.CTkButton(self.top_frame, text="", image=self.icon_plus, width=30, 
                                          fg_color=self.border_color, hover_color=self.accent_color,
                                          command=self._on_new_chat)
        self.btn_new_chat.pack(side="left", padx=5)

        # Chat History
        self.history_frame = ctk.CTkScrollableFrame(self.main_frame, fg_color="transparent")
        self.history_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        # Input Area
        self.input_parent = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.input_parent.pack(fill="x", padx=15, pady=(0, 15))
        
        self.entry = ctk.CTkTextbox(self.input_parent, height=80, 
                                    font=ctk.CTkFont(size=13),
                                    border_width=1, border_color=self.border_color)
        self.entry.pack(fill="x", side="left", expand=True, padx=(0, 10))
        
        # Placeholder Flutuante (Label sobreposto)
        self.placeholder_label = ctk.CTkLabel(self.entry, 
                                              text="Experimente: 'Liste os arquivos', 'Analise o script X' ou peça ajuda...",
                                              font=ctk.CTkFont(size=13, slant="italic"),
                                              text_color=self.system_text_color,
                                              cursor="ibeam")
        self.placeholder_label.place(x=10, y=5)
        
        # Binds para o comportamento do placeholder
        self.placeholder_label.bind("<Button-1>", lambda e: self.entry.focus())
        self.entry.bind("<FocusIn>", self._on_focus_in)
        self.entry.bind("<FocusOut>", self._on_focus_out)
        self.entry.bind("<KeyRelease>", self._check_placeholder)
        
        self.entry.bind("<Control-Return>", lambda event: self._on_send())
        
        self.btn_send = ctk.CTkButton(self.input_parent, text="", image=self.icon_send,
                                      width=60, height=80,
                                      fg_color=self.accent_color, hover_color=Theme.ACCENT_HOVER,
                                      command=self._on_send)
        self.btn_send.pack(side="right")

        # --- Status Bar ---
        self.status_bar = ctk.CTkFrame(self, height=25, fg_color=Theme.BG_SIDEBAR, 
                                        corner_radius=0, border_width=1, border_color=Theme.BORDER)
        self.status_bar.grid(row=1, column=0, columnspan=3, sticky="ew")
        
        self.status_label = ctk.CTkLabel(self.status_bar, text="Pronto", 
                                          font=ctk.CTkFont(size=11),
                                          text_color=Theme.TEXT_DIM)
        self.status_label.pack(side="left", padx=10)
        
        self.path_label = ctk.CTkLabel(self.status_bar, text=os.getcwd(), 
                                        font=ctk.CTkFont(size=11),
                                        text_color=Theme.TEXT_DIM)
        self.path_label.pack(side="right", padx=10)

        self._refresh_sessions_dropdown()

    def _set_status(self, text, is_busy=False):
        color = Theme.ACCENT if is_busy else Theme.TEXT_DIM
        self.status_label.configure(text=text, text_color=color)
        if is_busy:
            self.status_label.configure(text=f"• {text}") # Simula um 'led'
        self.update_idletasks()

    def _on_focus_in(self, event):
        self.placeholder_label.place_forget()

    def _on_focus_out(self, event):
        self._check_placeholder()

    def _check_placeholder(self, event=None):
        if not self.entry.get("1.0", "end-1c").strip():
            self.placeholder_label.place(x=10, y=5)
        else:
            self.placeholder_label.place_forget()

    def _on_open_file(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            self.viewer.display_file(file_path, content)
            if not self.viewer_visible:
                self._toggle_viewer()
        except Exception as e:
            self._add_message("Sistema", f"Não foi possível abrir o arquivo: {e}")

    def _on_change_dir(self, new_dir):
        try:
            os.chdir(new_dir)
            self._add_message("Sistema", f"📂 Contexto alterado para: {new_dir}")
            self.terminal.set_dir(new_dir)
            self.path_label.configure(text=new_dir)
            # Informa o agente na memória sobre a mudança de contexto
            self.agent.memory.append({
                "role": "system", 
                "content": f"⚠️ MUDANÇA DE WORKSPACE: O usuário alterou o diretório para: {new_dir}. "
                           f"O diretório atual de trabalho (CWD) agora é '{new_dir}'. "
                           f"Suas ferramentas de filesystem (leitura/escrita) operam EXCLUSIVAMENTE neste novo caminho. "
                           f"Suas habilidades de sistema (scripts) continuam residindo em '{os.path.join(self.agent.origin_path, 'scripts')}'. "
                           "Sempre use caminhos absolutos para suas habilidades se estiver fora da origem."
            })
        except Exception as e:
            self._add_message("Sistema", f"Erro ao acessar diretório: {e}")

    def _toggle_sidebar(self):
        if self.sidebar_visible:
            self.sidebar.grid_forget()
            self.sidebar_visible = False
        else:
            self.sidebar.grid(row=0, column=0, sticky="nsew")
            self.sidebar_visible = True

    def _toggle_viewer(self):
        if self.viewer_visible:
            self.viewer_container.grid_forget()
            self.viewer_visible = False
        else:
            self.viewer_container.grid(row=0, column=1, sticky="nsew")
            self.viewer_visible = True

    def _toggle_terminal(self):
        if self.terminal_visible:
            self.terminal.grid_forget()
            self.viewer_container.grid_rowconfigure(1, weight=0)
            self.terminal_visible = False
        else:
            self.terminal.grid(row=1, column=0, sticky="nsew")
            self.viewer_container.grid_rowconfigure(1, weight=1)
            self.terminal_visible = True

    def _change_persona(self, choice: str):
        prompt = self.personas[choice]
        self.agent.set_persona(prompt)
        
        # Limpar o histórico da tela e cria nova sessão
        self._clear_ui_history()
        self._add_message("Sistema", f"Papel alterado para: {choice}. Nova sessão iniciada.\n")
        self._refresh_sessions_dropdown()

    def _refresh_sessions_dropdown(self):
        sessions = self.agent.session.get_all_sessions()
        if sessions:
            self.option_session.configure(values=sessions)
            if self.agent.session.session_id and self.agent.session.session_id in sessions:
                self.option_session.set(self.agent.session.session_id)
            else:
                self.option_session.set(sessions[0])

    def _on_select_session_ui(self, session_id: str):
        self.agent.load_chat(session_id)
        self._redraw_memory()

    def _on_new_chat(self):
        self.agent.start_new_chat()
        self._clear_ui_history()
        self._add_message("Sistema", "Nova conversa iniciada.\n")
        self._refresh_sessions_dropdown()

    def _clear_ui_history(self):
        for widget in self.history_frame.winfo_children():
            widget.destroy()

    def _redraw_memory(self):
        self._clear_ui_history()
        # self._add_message("Sistema", f"Sessão carregada: {self.agent.session.session_id}\n")
        
        for msg in self.agent.memory:
            role = msg.get("role")
            content = msg.get("content")
            tool_calls = msg.get("tool_calls")
            
            if role == "user":
                self._add_message("Você", content or "")
            elif role == "assistant": # Always add the assistant's message, even if content is empty (e.g., when only tool_calls are present)
                assistant_message_content = content if content is not None else ""
                
                # Se o conteúdo do assistente estiver vazio, mas houver chamadas de ferramentas,
                # forneça uma mensagem padrão para indicar atividade.
                if not assistant_message_content and tool_calls:
                    assistant_message_content = "Estou executando uma ferramenta para te ajudar..."
                # Se o conteúdo ainda estiver vazio e não houver tool_calls,
                # não adicionamos uma mensagem genérica, pois pode ser um estado intermediário
                # ou um bug na geração do conteúdo pelo agente.
                self._add_message("Agente", assistant_message_content)
                
                if tool_calls:
                    for tool in tool_calls:
                        t_name = tool["function"]["name"]
                        self._add_message("Sistema", f"🛠️ Executando ferramenta: {t_name}...")
            elif role == "tool" and content:
                # Omitir logs extensos ou mostrar como sistema
                short_content = content[:150] + "..." if len(content) > 150 else content
                self._add_message("Sistema", f"✅ Resultado: {short_content}")

    def _update_ui_state(self):
        """Atualiza apenas o histórico do chat durante o processamento."""
        self._redraw_memory()

    def _add_message(self, sender: str, text: str):
        # Cores para o nome do remetente
        name_color = self.text_color
        if sender == "Você":
            name_color = self.user_text_color
        if sender == "Sistema":
            name_color = self.system_text_color
            
        # Garante que o texto comece limpo
        text = text.strip()
        
        # Frame container para a mensagem e o botão de copiar
        msg_container = ctk.CTkFrame(self.history_frame, fg_color="transparent")
        msg_container.pack(fill="x", pady=5, padx=10)
        
        msg_textbox = ctk.CTkTextbox(
            msg_container, 
            font=ctk.CTkFont(size=13),
            wrap="word", 
            height=1, 
            activate_scrollbars=False, 
            fg_color="transparent",
            text_color=self.text_color
        )
        msg_textbox.pack(side="left", fill="x", expand=True)
        
        # Configura tags para diferentes cores
        msg_textbox.tag_config("sender_tag", foreground=name_color)
        msg_textbox.tag_config("content_tag", foreground=self.text_color)

        # Tags para Renderização Visual (Markdown Lite)
        # Usamos ._textbox para ignorar a restrição de 'font' do CustomTkinter
        tk_internal = msg_textbox._textbox
        tk_internal.tag_config("bold", font=ctk.CTkFont(size=13, weight="bold"))
        tk_internal.tag_config("italic", font=ctk.CTkFont(size=13, slant="italic"))
        tk_internal.tag_config("code", foreground="#ce9178", background="#2d2d2d", font=ctk.CTkFont(family="Consolas", size=12))
        tk_internal.tag_config("header", foreground="#569cd6", font=ctk.CTkFont(size=14, weight="bold"))
        tk_internal.tag_config("quote", foreground=Theme.TEXT_DIM)

        # Insere o nome do remetente
        tk_internal.insert("1.0", f"{sender}:", "sender_tag")
        tk_internal.insert("end", "\n")

        # Renderização por Blocos com suporte a Emojis Coloridos
        lines = text.split("\n")
        in_code_block = False
        
        for line in lines:
            # Detecta blocos de código multi-linha (```)
            if line.strip().startswith("```"):
                in_code_block = not in_code_block
                continue
            
            if in_code_block:
                tk_internal.insert("end", line + "\n", ("content_tag", "code"))
            elif line.startswith("#"):
                tk_internal.insert("end", line.lstrip("# ").strip() + "\n", "header")
            elif line.startswith(">"):
                tk_internal.insert("end", line.lstrip("> ").strip() + "\n", "quote")
            else:
                parts = re.split(r'(\*\*.*?\*\*|\*.*?\*|`.*?`)', line) if line else [line]
                for part in parts:
                    if part.startswith("**") and part.endswith("**"):
                        tk_internal.insert("end", part[2:-2], ("content_tag", "bold"))
                    elif part.startswith("*") and part.endswith("*"):
                        tk_internal.insert("end", part[1:-1], ("content_tag", "italic"))
                    elif part.startswith("`") and part.endswith("`"):
                        tk_internal.insert("end", part[1:-1], ("content_tag", "code"))
                    else:
                        # Busca emojis no texto para substituir por imagens coloridas
                        curr_text = part
                        for emoji_char, icon_img in self.emoji_map.items():
                            if emoji_char in curr_text:
                                parts_emoji = curr_text.split(emoji_char)
                                for i, p in enumerate(parts_emoji):
                                    tk_internal.insert("end", p, "content_tag")
                                    if i < len(parts_emoji) - 1:
                                        tk_internal.image_create("end", image=self.tk_emojis[emoji_char])
                                curr_text = "" # Texto já processado
                        if curr_text:
                            tk_internal.insert("end", curr_text, "content_tag")
                tk_internal.insert("end", "\n")

        # Garante que o widget tenha conteúdo antes de calcular altura
        tk_internal.insert("end", "")
        msg_textbox.configure(state="disabled")

        # Botão de copiar (apenas para usuário e agente)
        if sender in ["Você", "Agente"]:
            btn_copy = ctk.CTkButton(msg_container, text="", image=self.icon_copy, width=25, height=25, 
                                     fg_color="transparent", text_color=self.system_text_color,
                                     hover_color=self.border_color,
                                     command=lambda: self._copy_to_clipboard(text))
            btn_copy.pack(side="right", anchor="ne", padx=5)

        self.after(50, lambda: self._adjust_textbox_height(msg_textbox))
        self.after(100, self._scroll_to_bottom)

    def _scroll_to_bottom(self):
        self.history_frame._parent_canvas.yview_moveto(1.0)

    def _copy_to_clipboard(self, text):
        self.clipboard_clear()
        self.clipboard_append(text)
        # Feedback visual opcional?
        print("Copiado!")

    def _adjust_textbox_height(self, textbox):
        # Check if the textbox widget still exists before trying to adjust its height
        if not textbox.winfo_exists():
            return
        try:
            textbox.update_idletasks() # Garante que o widget esteja renderizado para obter dimensões corretas
            tk_text_widget = textbox._textbox
            
            # 'displaylines' conta as linhas visuais reais (incluindo quebras automáticas de texto/wrap)
            res = tk_text_widget.count("1.0", "end", "displaylines")
            num_lines = res[0] if isinstance(res, (tuple, list)) else res
            num_lines = num_lines if num_lines is not None else 1
            
            # Calcula a altura em pixels com base nas métricas da fonte
            font_obj = tkFont.Font(font=tk_text_widget.cget("font"))
            line_height = font_obj.metrics("linespace")
            
            # Ajusta a altura com base no número de linhas visuais + um respiro (margem)
            new_height_pixels = (num_lines * line_height) + line_height
            textbox.configure(height=new_height_pixels)
        except Exception as e:
            print(f"Erro ao ajustar altura do textbox: {e}")
            textbox.configure(height=5) # Altura padrão em caso de erro

    def _on_send(self):
        user_text = self.entry.get("1.0", "end-1c")
        if not user_text.strip():
            return
            
        self.entry.delete("1.0", 'end')
        self._check_placeholder() # Restaura o label se vazio
        
        # Intercepta Comandos Rápidos (Slash Commands)
        if user_text.startswith("/"):
            self._handle_local_command(user_text)
            return

        # 1. Adiciona a mensagem do usuário na MEMÓRIA do agente para persistir no redesenho
        self.agent.memory.append({"role": "user", "content": user_text})
        
        # 2. Redesenha a memória imediatamente para mostrar a mensagem do usuário
        self._redraw_memory()
        
        self._set_status("Agente Processando...", is_busy=True)
        
        # Desativa UI enquanto processa
        self.entry.configure(state="disabled")
        self.btn_send.configure(state="disabled")
        
        # Processa na thread
        threading.Thread(target=self._process_agent, args=(user_text,), daemon=True).start()

    def _handle_local_command(self, command_text):
        parts = command_text.split()
        cmd = parts[0].lower()
        args = parts[1:] if len(parts) > 1 else []
        
        self._add_message("Você", command_text)
        
        if cmd == "/run":
            if not args:
                self._add_message("Sistema", "Uso: /run <nome_do_script> [argumentos]")
                return
            script_name = args[0]
            script_args = " ".join(args[1:])
            self._add_message("Sistema", f"🛠️ Executando script local: {script_name}...")
            # Usa o executor de scripts que já criamos para as skills
            from src.skills.script_executor import executar_scripts
            result = executar_scripts("executar_script_habilidade", {"nome_script": script_name, "argumentos": script_args})
            self._add_message("Sistema", f"✅ Resultado:\n{result}")
            
        elif cmd == "/ls":
            self._add_message("Sistema", f"📂 Arquivos em {os.getcwd()}:")
            try:
                files = os.listdir(".")
                self._add_message("Sistema", "\n".join(files))
            except Exception as e:
                self._add_message("Sistema", f"Erro: {e}")
                
        elif cmd == "/cls":
            for widget in self.history_frame.winfo_children():
                widget.destroy()
            self._add_message("Sistema", "Chat limpo.")
            
        elif cmd == "/help":
            help_text = (
                "Comandos Rápidos Disponíveis:\n"
                "- /run <script> [args]: Executa script em /scripts\n"
                "- /ls: Lista arquivos locais\n"
                "- /cls: Limpa o histórico do chat\n"
                "- /help: Mostra este menu"
            )
            self._add_message("Sistema", help_text)
        else:
            self._add_message("Sistema", f"Comando desconhecido: {cmd}. Digite /help para ver a lista.")

    def _process_agent(self, task: str):
        try:
            # Passamos um callback para atualizar a UI e a barra de status!
            def on_step():
                self.after(0, self._update_ui_state)
                self.after(0, lambda: self._set_status("Executando Ferramenta...", is_busy=True))

            self.agent.process_task(task, callback=on_step)
            
            # Força uma atualização final da UI para exibir a resposta concluída da LLM
            self.after(0, self._update_ui_state)
            
            # Refresh do Explorer apenas ao concluir toda a tarefa (mais performático)
            self.after(500, self.sidebar.refresh)
            self.after(0, lambda: self._set_status("Pronto", is_busy=False))
        except Exception as e:
            err_msg = str(e)
            self.after(0, lambda: self._add_message("Sistema", f"Erro: {err_msg}"))
            self.after(0, lambda: self._set_status("Erro no Processamento", is_busy=False))
        finally:
            self.after(0, lambda: self.entry.configure(state="normal"))
            self.after(0, lambda: self.btn_send.configure(state="normal"))
            self.after(0, lambda: self.entry.focus())

    def _on_global_zoom(self, event):
        """Escalade a interface inteira suavemente."""
        if event.delta > 0:
            self.ui_scaling = min(2.0, self.ui_scaling + 0.1)
        else:
            self.ui_scaling = max(0.7, self.ui_scaling - 0.1)
            
        ctk.set_widget_scaling(self.ui_scaling)
        self._set_status(f"Escala da UI: {int(self.ui_scaling * 100)}%")
        return "break"

if __name__ == "__main__":
    app = HarnessApp()
    app.mainloop()
