import urllib.request
import os

icons = {
    "folder.png": "https://img.icons8.com/neon/96/folder-invoices.png",
    "send.png": "https://img.icons8.com/neon/96/paper-plane.png",
    "tool.png": "https://img.icons8.com/neon/96/hammer.png", # already got it, but just in case
    "file.png": "https://img.icons8.com/neon/96/file.png" # already got it
}

dest_dir = "b:/Dev/_tools/AssitenteAi/harness_agent/src/ui/assets"
os.makedirs(dest_dir, exist_ok=True)

for name, url in icons.items():
    try:
        urllib.request.urlretrieve(url, os.path.join(dest_dir, name))
        print(f"✓ {name} atualizado.")
    except Exception as e:
        print(f"✗ {name} falhou: {e}")
