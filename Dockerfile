# Imagem base leve com Python
FROM python:3.11-slim

# Instala dependências de sistema (incluindo openssl para o script de SSL)
RUN apt-get update && apt-get install -y \
    openssl \
    && rm -rf /var/lib/apt/lists/*

# Define o diretório de trabalho
WORKDIR /app

# Copia requisitos e instala
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia o restante do código
COPY . .

# Cria diretórios necessários para persistência
RUN mkdir -p Tasks certs chats

# Expõe a porta do NiceGUI
EXPOSE 8080

# Comando para iniciar o app
CMD ["python", "-m", "src.ui_nice.app"]
