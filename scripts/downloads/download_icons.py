import urllib.request
import os

icons = {
    "folder.png": "https://img.icons8.com/neon/96/folder.png",
    "file.png": "https://img.icons8.com/neon/96/file.png",
    "copy.png": "https://img.icons8.com/neon/96/copy.png",
    "send.png": "https://img.icons8.com/neon/96/sent.png",
    "tool.png": "https://img.icons8.com/neon/96/hammer.png",
    "check.png": "https://img.icons8.com/neon/96/ok.png"
}

dest_dir = "b:/Dev/_tools/AssitenteAi/harness_agent/src/ui/assets"
os.makedirs(dest_dir, exist_ok=True)

print(f"Baixando ícones para {dest_dir}...")

for name, url in icons.items():
    try:
        urllib.request.urlretrieve(url, os.path.join(dest_dir, name))
        print(f"✓ {name} baixado.")
    except Exception as e:
        print(f"✗ Erro ao baixar {name}: {e}")

print("Concluído!")
