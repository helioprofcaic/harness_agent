# Guia de Deploy - Harness AI

O Harness AI pode ser implantado de diversas formas, dependendo da sua necessidade (uso pessoal, remoto ou em servidor dedicado). Abaixo estão as estratégias recomendadas.

---

## 1. Local com Acesso Remoto Seguro (Recomendado para Uso Pessoal)
Se você deseja rodar o Harness AI no seu computador principal mas acessá-lo pelo celular com suporte a **Microfone (HTTPS)**, a melhor opção é usar um túnel.

### Usando Cloudflare Tunnel (Gratuito)
1. Instale o `cloudflared` na sua máquina.
2. Execute o comando para criar um túnel rápido:
   ```bash
   cloudflared tunnel --url http://localhost:8080
   ```
3. Ele gerará um link `https://...trycloudflare.com`.
4. **Vantagem:** O HTTPS é gerenciado pela Cloudflare, habilitando automaticamente o microfone e áudio no navegador do celular.

---

## 2. Deploy com Docker (Universal)
O Docker garante que o ambiente seja idêntico em qualquer servidor.

### Build da Imagem
```bash
docker build -t harness-ai .
```

### Execução com Persistência
Para não perder suas aulas e logs, é vital mapear os volumes:
```bash
docker run -d \
  -p 8080:8080 \
  -v $(pwd)/Tasks:/app/Tasks \
  -v $(pwd)/certs:/app/certs \
  --name harness-instance \
  harness-ai
```

---

## 3. Deploy em Servidor VPS (Linux/Ubuntu)
Ideal para manter o assistente online 24/7.

### Requisitos
- Python 3.10+
- Nginx (para Proxy Reverso e SSL)
- Certbot (para certificados Let's Encrypt gratuitos)

### Configuração com PM2 (Gerenciador de Processo)
1. Instale o PM2: `npm install -pm2 -g`
2. Inicie o app:
   ```bash
   pm2 start "python -m src.ui_nice.app" --name harness-ai
   ```

### Exemplo de Configuração Nginx
```nginx
server {
    listen 80;
    server_name seu.dominio.com;

    location / {
        proxy_pass http://localhost:8080;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}
```

---

## 4. Deploy em PaaS (Railway / Render)
Ideal para deploy rápido direto do GitHub.

1. Conecte seu repositório à plataforma.
2. **Comando de Start:** `python -m src.ui_nice.app`
3. **Porta:** `8080`
4. **Volume:** Crie um disco/volume de pelo menos 1GB e monte em `/app/Tasks` para salvar seus dados.

---

## 💡 Dicas de Segurança
- **HTTPS é Obrigatório:** Sem ele, o microfone e algumas funções de áudio serão bloqueados pelo navegador.
- **Autenticação:** Se for publicar para a web, recomenda-se adicionar uma tela de login (o NiceGUI suporta `ui.page(auth_required=True)`).
- **Firewall:** Certifique-se de que a porta `8080` está aberta no seu servidor ou utilize o Proxy Reverso.
