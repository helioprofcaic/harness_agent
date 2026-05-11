class Theme:
    # Cores Principais (Estilo VS Code Dark Neon)
    BG_DARK = "#1e1e1e"
    BG_SIDEBAR = "#252526"
    BG_HEADER = "#2d2d2d"
    BG_MAIN = "#1e1e1e" # Alias para compatibilidade
    
    ACCENT = "#007acc"
    ACCENT_HOVER = "#1a8ad4"
    
    BORDER = "#333333"
    SELECTION = "#37373d"
    
    # Cores de Texto
    TEXT_MAIN = "#cccccc"
    TEXT_BRIGHT = "#ffffff"
    TEXT_DIM = "#888888"
    TEXT_USER = "#5698d1"
    
    # Cores de Sintaxe (Mapeamento Pygments -> HEX)
    # Suporta: Python, JSON, Java, Batch, Markdown, C, JS
    SYNTAX = {
        'Keyword': '#569cd6',          # if, def, class, while
        'Keyword.Constant': '#569cd6',
        'Keyword.Declaration': '#569cd6',
        'Keyword.Namespace': '#c586c0', # import, from
        'Keyword.Pseudo': '#569cd6',
        'Keyword.Reserved': '#569cd6',
        'Keyword.Type': '#4ec9b0',      # int, str, bool
        
        'Name.Function': '#dcdcaa',     # Nomes de funções
        'Name.Class': '#4ec9b0',        # Nomes de classes
        'Name.Builtin': '#4fc1ff',      # print, len, range
        'Name.Builtin.Pseudo': '#569cd6', # self, cls
        'Name.Variable': '#9cdcfe',      # Variáveis
        'Name.Constant': '#4fc1ff',      # Constantes em caps
        'Name.Decorator': '#dcdcaa',    # @decorator
        'Name.Attribute': '#9cdcfe',
        'Name.Tag': '#569cd6',          # HTML/XML Tags
        
        'String': '#ce9178',            # Texto entre aspas
        'String.Doc': '#6a9955',        # Docstrings
        'String.Interpol': '#569cd6',   # f-strings chars
        
        'Comment': '#6a9955',           # Comentários
        'Comment.Preproc': '#c586c0',
        
        'Number': '#b5cea8',            # 123, 0.5
        'Operator': '#d4d4d4',          # +, -, *, /
        'Operator.Word': '#569cd6',     # and, or, not
        
        'Punctuation': '#d4d4d4',       # (), [], {}
        'Literal.String.Delimiter': '#ce9178',
        
        # Markdown
        'Generic.Heading': '#569cd6',
        'Generic.Subheading': '#569cd6',
        'Generic.Emph': '#d4d4d4',
        'Generic.Strong': '#d4d4d4',
        
        # Batch (.bat)
        'Name.Label': '#c586c0',        # :label
        'Keyword.Reserved': '#569cd6'   # echo, set, call
    }
    
    # Fontes
    FONT_FAMILY_MAIN = "Consolas"
    FONT_SIZE_MAIN = 13
    FONT_SIZE_SMALL = 11
