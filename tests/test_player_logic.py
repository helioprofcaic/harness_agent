import pytest
from src.ui_nice.components.player import MediaPlayer

class MockApp:
    def __init__(self):
        self.player = None

def test_playlist_management():
    app = MockApp()
    player = MediaPlayer(app)
    
    # Testa adição individual
    player.play_specific("music1.mp3")
    assert "music1.mp3" in player.playlist
    assert player.current_index == 0
    
    # Testa adição de pasta
    player.update_playlist_from_folder(["music2.mp3", "music3.mp3"])
    assert len(player.playlist) == 3
    assert player.playlist[1] == "music2.mp3"

def test_shuffle_toggle():
    app = MockApp()
    player = MediaPlayer(app)
    assert player.is_shuffle is False
    
    # Mock do notify e props para evitar erro de UI nos testes
    class MockElement:
        def props(self, val): pass
        def tooltip(self, val): return self
    
    player.shuffle_btn = MockElement()
    player.toggle_shuffle()
    assert player.is_shuffle is True
