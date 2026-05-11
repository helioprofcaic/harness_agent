import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import customtkinter as ctk
from PIL import Image, ImageTk
from src.ui.theme import Theme

class FileBrowser(ctk.CTkFrame):
    def __init__(self, master, on_open_file=None, on_change_dir=None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.on_open_file = on_open_file
        self.on_change_dir = on_change_dir
        self.node_paths = {} 
        self.current_path = os.getcwd()
        
        self._load_tree_icons()
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

    def _load_tree_icons(self):
        assets_path = os.path.join(os.path.dirname(__file__), "assets")
        
        # Carrega e redimensiona para o tamanho do Treeview (normalmente 16x16)
        img_folder = Image.open(os.path.join(assets_path, "folder.png")).resize((16, 16))
        img_file = Image.open(os.path.join(assets_path, "file.png")).resize((16, 16))
        
        self.tk_icon_folder = ImageTk.PhotoImage(img_folder)
        self.tk_icon_file = ImageTk.PhotoImage(img_file)
        
        # Header com título e botão de mudar pasta
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        self.header_frame.grid_columnconfigure(0, weight=1)
        
        self.label = ctk.CTkLabel(self.header_frame, text="Explorer", font=ctk.CTkFont(size=14, weight="bold"))
        self.label.grid(row=0, column=0, sticky="w")
        
        self.btn_open_file = ctk.CTkButton(self.header_frame, text="📄 +", width=40, height=24, 
                                            fg_color=Theme.BORDER, command=self._on_choose_file)
        self.btn_open_file.grid(row=0, column=1, padx=(0, 5), sticky="e")
        
        self.btn_change_dir = ctk.CTkButton(self.header_frame, text="📁 +", width=40, height=24, 
                                             fg_color=Theme.BORDER, command=self._on_choose_folder)
        self.btn_change_dir.grid(row=0, column=2, sticky="e")
        
        # Style for Treeview
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", 
                        background=Theme.BG_SIDEBAR, 
                        foreground=Theme.TEXT_MAIN, 
                        fieldbackground=Theme.BG_SIDEBAR, 
                        borderwidth=0)
        style.map("Treeview", background=[('selected', Theme.SELECTION)])
        
        self.tree = ttk.Treeview(self, show="tree", selectmode="browse")
        self.tree.grid(row=2, column=0, sticky="nsew", padx=5, pady=5)
        self.tree.bind("<Double-1>", self._on_double_click)
        self.tree.bind("<Button-3>", self._on_right_click) # Botão direito
        
        # Menu de Contexto
        self.context_menu = tk.Menu(self, tearoff=0, bg=Theme.BG_SIDEBAR, fg=Theme.TEXT_MAIN, activebackground=Theme.ACCENT)
        self.context_menu.add_command(label="Abrir", command=self._menu_open)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Mover para Tasks", command=self._menu_move_to_tasks)
        self.context_menu.add_command(label="Renomear", command=self._menu_rename)
        self.context_menu.add_command(label="Excluir", command=self._menu_delete)
        
        # Scrollbar
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.scrollbar.grid(row=2, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=self.scrollbar.set)
        
        self.refresh_btn = ctk.CTkButton(self, text="Atualizar Lista", height=24, command=self.refresh)
        self.refresh_btn.grid(row=3, column=0, columnspan=2, padx=10, pady=10, sticky="ew")
        
        self.populate_tree(self.current_path)

    def _on_choose_file(self):
        file_path = filedialog.askopenfilename(initialdir=self.current_path)
        if file_path and self.on_open_file:
            self.on_open_file(file_path)

    def _on_choose_folder(self):
        new_path = filedialog.askdirectory(initialdir=self.current_path)
        if new_path:
            self.current_path = new_path
            self.populate_tree(new_path)
            if self.on_change_dir:
                self.on_change_dir(new_path)

    def populate_tree(self, path):
        self.tree.delete(*self.tree.get_children())
        self.node_paths.clear()
        abspath = os.path.abspath(path)
        
        root_node = self.tree.insert("", "end", text=os.path.basename(abspath) or abspath, open=True)
        self.node_paths[root_node] = abspath
        self._load_dir(root_node, abspath)
        
        # Bind para carregamento sob demanda
        self.tree.bind("<<TreeviewOpen>>", self._on_tree_open)

    def _load_dir(self, parent_node, path):
        try:
            items = sorted(os.listdir(path), key=lambda x: (not os.path.isdir(os.path.join(path, x)), x.lower()))
            
            for item in items:
                if item.startswith('.') or item == "__pycache__" or item == "node_modules":
                    continue
                
                abspath = os.path.join(path, item)
                is_dir = os.path.isdir(abspath)
                
                tag = "directory" if is_dir else "file"
                icon = self.tk_icon_folder if is_dir else self.tk_icon_file
                node = self.tree.insert(parent_node, "end", text=f" {item}", image=icon, open=False, tags=(tag,))
                self.node_paths[node] = abspath
                
                if is_dir:
                    # Nó dummy para habilitar expansão
                    self.tree.insert(node, "end", text="carregando...")
        except Exception:
            pass

    def _on_tree_open(self, event):
        node = self.tree.focus()
        abspath = self.node_paths.get(node)
        
        if abspath and os.path.isdir(abspath):
            children = self.tree.get_children(node)
            if len(children) == 1 and self.tree.item(children[0])["text"] == "carregando...":
                self.tree.delete(children[0])
                self._load_dir(node, abspath)

    def _on_right_click(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)

    def _on_double_click(self, event):
        self._menu_open()

    def _menu_open(self):
        item = self.tree.selection()[0]
        path = self.node_paths.get(item)
        if path and os.path.isfile(path):
            self.on_open_file(path)

    def _menu_delete(self):
        item = self.tree.selection()[0]
        path = self.node_paths.get(item)
        if path and os.path.exists(path):
            if tk.messagebox.askyesno("Confirmar", f"Deseja excluir {os.path.basename(path)}?"):
                try:
                    if os.path.isdir(path):
                        os.rmdir(path)
                    else:
                        os.remove(path)
                    self.refresh()
                except Exception as e:
                    tk.messagebox.showerror("Erro", f"Não foi possível excluir: {e}")

    def _menu_rename(self):
        item = self.tree.selection()[0]
        path = self.node_paths.get(item)
        if path:
            new_name = tk.simpledialog.askstring("Renomear", "Novo nome:", initialvalue=os.path.basename(path))
            if new_name:
                try:
                    new_path = os.path.join(os.path.dirname(path), new_name)
                    os.rename(path, new_path)
                    self.refresh()
                except Exception as e:
                    tk.messagebox.showerror("Erro", f"Erro ao renomear: {e}")

    def _menu_move_to_tasks(self):
        item = self.tree.selection()[0]
        path = self.node_paths.get(item)
        if path:
            tasks_dir = os.path.join(os.getcwd(), "Tasks")
            os.makedirs(tasks_dir, exist_ok=True)
            try:
                dest_path = os.path.join(tasks_dir, os.path.basename(path))
                os.rename(path, dest_path)
                self.refresh()
            except Exception as e:
                tk.messagebox.showerror("Erro", f"Erro ao mover: {e}")

    def refresh(self):
        self.populate_tree(self.current_path)
