import sys
import os

def read_file(path):
    try:
        path = path.strip().strip('"').strip("'")
        abs_path = os.path.abspath(path)
        if os.path.exists(abs_path):
            with open(abs_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                sys.stdout.write(content)
                sys.stdout.flush()
        else:
            sys.stdout.write(f"ERRO: Nao encontrado -> {abs_path}")
    except Exception as e:
        sys.stdout.write(f"ERRO_SCRIPT: {str(e)}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        read_file(" ".join(sys.argv[1:]))
