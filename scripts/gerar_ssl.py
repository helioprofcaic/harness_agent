import os
import subprocess
import sys

def gerar_certificados():
    """Gera certificados auto-assinados usando OpenSSL."""
    cert_dir = os.path.join(os.getcwd(), "certs")
    os.makedirs(cert_dir, exist_ok=True)
    
    cert_file = os.path.join(cert_dir, "cert.pem")
    key_file = os.path.join(cert_dir, "key.pem")
    
    print(f"--- Gerando certificados em: {cert_dir} ---")
    
    # Comando OpenSSL para gerar certificado auto-assinado por 365 dias
    # Nota: Requer OpenSSL instalado no sistema (comum em Git Bash ou via Chocolatey)
    cmd = [
        "openssl", "req", "-x509", "-newkey", "rsa:4096", 
        "-keyout", key_file, "-out", cert_file, 
        "-days", "365", "-nodes",
        "-subj", "/C=BR/ST=SP/L=SaoPaulo/O=HarnessAI/OU=Dev/CN=localhost"
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"Sucesso! Certificados criados:\n- {cert_file}\n- {key_file}")
            print("\nPara usar, altere o ui.run no app.py para:")
            print(f"ui.run(..., ssl_certfile='{cert_file}', ssl_keyfile='{key_file}')")
        else:
            print("Erro ao gerar certificados. Verifique se o OpenSSL está no seu PATH.")
            print(f"Erro: {result.stderr}")
    except FileNotFoundError:
        print("Erro: O comando 'openssl' não foi encontrado. Instale o OpenSSL para continuar.")

if __name__ == "__main__":
    gerar_certificados()
