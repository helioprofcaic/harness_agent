import pytest
from src.ui_nice.theme import Theme

def test_theme_initialization():
    theme = Theme()
    assert theme.current_theme == 'night_orange'
    assert 'night_orange' in theme.themes
    assert theme.themes['night_orange']['accent'] == '#f97316'

def test_theme_css_generation():
    theme = Theme()
    active = theme.themes['soft_light']
    css = theme._generate_css(active)
    
    # Verifica se as cores do modo light estão presentes no CSS gerado
    assert active['bg'] in css
    assert active['text'] in css
    # Verifica se a indentidade visual laranja foi mantida
    assert "#f97316" in css
