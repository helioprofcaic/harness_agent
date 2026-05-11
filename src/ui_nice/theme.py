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
                'chat_user': '#14532d',
                'chat_agent': '#1e293b',
                'label_green': '#4ade80',
                'dark_mode': True
            },
            'github_dark': {
                'name': 'GitHub Dark',
                'bg': '#0d1117',
                'header': '#161b22',
                'border': '#30363d',
                'text': '#c9d1d9',
                'accent': '#1faee9',
                'card': '#161b22',
                'chat_user': '#05445e',
                'chat_agent': '#21262d',
                'label_green': '#7ee787',
                'dark_mode': True
            },
            'soft_light': {
                'name': 'Soft Light',
                'bg': '#f0f2f5',
                'header': '#ffffff',
                'border': '#f97316',
                'text': '#1c1e21',
                'accent': '#ea580c',
                'card': '#ffffff',
                'chat_user': '#dcfce7',
                'chat_agent': '#ffffff',
                'label_green': '#166534',
                'dark_mode': False
            }
        }

    def apply(self):
        active = self.themes[self.current_theme]
        ui.colors(primary=active['accent'])
        css = self._generate_css(active)
        ui.add_head_html(f'<style id="theme-style">{css}</style>')

    def _generate_css(self, active):
        sent_text = '#ffffff' if active['dark_mode'] else '#166534'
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
            .q-btn.bg-primary {{ background-color: {active['accent']} !important; }}
            .q-btn.bg-primary .q-icon, .q-btn.bg-primary .q-btn__content {{ color: #ffffff !important; }}
            
            /* ELEMENTOS DO EXPLORER */
            .q-drawer .q-item__section--main {{ color: {active['text']} !important; }}
            .q-drawer .q-icon {{ color: {active['accent']} !important; }}
            
            /* CHAT BUBBLES */
            .q-message-text--sent {{ background-color: {active['chat_user']} !important; color: {sent_text} !important; }}
            .q-message-text--received {{ background-color: {active['chat_agent']} !important; color: {active['text']} !important; border: 1px solid {active['border']}33; }}
            
            /* INPUTS */
            .q-field__label, .q-field__native, .q-field__input {{ color: {active['text']} !important; }}
        '''

    def set_theme(self, theme_key):
        if theme_key not in self.themes: return
        self.current_theme = theme_key
        active = self.themes[theme_key]
        ui.colors(primary=active['accent'])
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
