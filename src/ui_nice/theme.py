from nicegui import ui

class Theme:
    def __init__(self):
        self.current_theme = 'night_orange'
        self.themes = {
            'night_orange': {
                'name': 'Night Orange',
                'bg': '#0a0b0d',
                'header': '#121417',
                'border': '#f97316',
                'text': '#e2e8f0',
                'accent': '#f97316',
                'card': '#1a1d21',
                'chat_user': '#14532d', # Fundo verde escuro
                'chat_agent': '#1e293b', # Fundo azul acinzentado
                'label_green': '#4ade80',
                'dark_mode': True,
                'chat_user_text': '#f0fdf4', # Texto claro para fundo escuro
                'chat_agent_text': '#e2e8f0' # Texto claro para fundo escuro
            },
            'github_dark': {
                'name': 'GitHub Dark',
                'bg': '#0d1117',
                'header': '#161b22',
                'border': '#30363d',
                'text': '#c9d1d9',
                'accent': '#1faee9',
                'card': '#161b22',
                'chat_user': '#05445e', # Fundo azul escuro
                'chat_agent': '#21262d', # Fundo cinza escuro
                'label_green': '#7ee787',
                'dark_mode': True,
                'chat_user_text': '#ffffff', # Texto branco
                'chat_agent_text': '#c9d1d9' # Texto claro
            },
            'soft_light': {
                'name': 'Soft Light',
                'bg': '#f0f2f5',
                'header': '#ffffff',
                'border': '#f97316',
                'text': '#1c1e21',
                'accent': '#ea580c',
                'card': '#ffffff',
                'chat_user': '#dcfce7', # Fundo verde claro
                'chat_agent': '#ffffff', # Fundo branco
                'label_green': '#166534',
                'dark_mode': False,
                'chat_user_text': '#166534', # Texto verde escuro
                'chat_agent_text': '#1c1e21' # Texto escuro
            }
        }

    def apply(self):
        active = self.themes[self.current_theme]
        ui.colors(primary=active['accent'])
        
        # Gerar o CSS completo para persistência
        css = self._generate_css(active)
        ui.add_head_html(f'<style id="theme-style">{css}</style>')

    def _generate_css(self, active):
        # Cor sent_text depende do modo e da cor de fundo da bolha
        # Agora as cores de texto das bolhas são definidas no dicionário do tema
        
        # Cor específica para botões no modo Night
        btn_color = active['accent'] if self.current_theme == 'night_orange' else active['text']

        return f'''
            body {{ 
                background-color: {active['bg']} !important; 
                color: {active['text']} !important; 
                transition: background-color 0.3s, color 0.3s;
            }}
            .q-header {{ 
                background-color: {active['header']} !important; 
                border-bottom: 2px solid {active['border']} !important;
                color: {active['text']} !important;
            }}
            .q-drawer {{ 
                background-color: {active['header']} !important; 
                border-right: 1px solid {active['border']} !important;
            }}
            .q-splitter__separator {{ 
                background-color: {active['border']} !important; 
            }}
            .q-card {{
                background-color: {active['card']} !important;
                border: 1px solid {active['border']} !important;
                color: {active['text']} !important;
            }}
            
            /* TABS (CHAT / VIEWS) */
            .q-tabs {{
                background-color: {active['header']} !important;
                color: {active['text']} !important;
                border-bottom: 1px solid {active['border']}55 !important;
            }}
            .q-tab--active {{
                color: {active['accent']} !important;
                font-weight: bold;
            }}
            .q-tab__indicator {{
                background: {active['accent']} !important;
            }}
            
            /* BOTÕES E ÍCONES */
            .q-btn {{ color: {btn_color} !important; }}
            .q-btn .q-icon {{ color: {btn_color} !important; }}
            
            /* Botões Primários (com fundo) */
            .q-btn.bg-primary {{ background-color: {active['accent']} !important; }}
            .q-btn.bg-primary .q-icon, .q-btn.bg-primary .q-btn__content {{ color: #ffffff !important; }}
            
            /* ELEMENTOS DO EXPLORER */
            .q-drawer .q-item__section--main {{ color: {active['text']} !important; }}
            .q-drawer .q-icon {{ color: {active['accent']} !important; }} /* Ícones de pasta/arquivos usam o accent */
            .q-drawer .text-grey-5 {{ color: {active['text']} !important; opacity: 0.8; }}
            
            /* CHAT BUBBLES */
            .q-message-text {{ border-radius: 12px !important; }}
            .q-message-text--sent {{ 
                background-color: {active['chat_user']} !important; 
                color: {active['chat_user_text']} !important; 
            }}
            .q-message-text--received {{ 
                background-color: {active['chat_agent']} !important; 
                color: {active['chat_agent_text']} !important;
                border: 1px solid {active['border']}33;
            }}
            
            /* INPUTS */
            .q-field__label, .q-field__native, .q-field__input, .q-placeholder {{
                color: {active['text']} !important;
            }}
            .q-field--outlined .q-field__control:before {{
                border-color: {active['border']}88 !important;
            }}
            .q-field--dark .q-field__control:before {{ border-color: {active['border']} !important; }}
        '''

    def set_theme(self, theme_key):
        if theme_key not in self.themes: return
        self.current_theme = theme_key
        active = self.themes[theme_key]
        
        # Atualiza as cores primárias do NiceGUI
        ui.colors(primary=active['accent'])
        
        # Regenera o CSS e injeta via JS
        css = self._generate_css(active).replace('\n', ' ')
        ui.run_javascript(f'''
            const style = document.getElementById("theme-style");
            style.innerHTML = `{css}`;

            if ({str(active['dark_mode']).lower()}) {{
                document.body.classList.add('body--dark');
            }} else {{
                document.body.classList.remove('body--dark');
            }}
        ''')
        ui.notify(f"Tema: {active['name']}", color=active['accent'])
