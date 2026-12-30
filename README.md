# Conector Google Health (pessoal)

## 1. Google Cloud (console.cloud.google.com)
1. Cria um projeto e ativa a **Google Health API**.
2. Ecrã de consentimento: **External**; adiciona o teu email como utilizador de teste.
3. Adiciona os scopes sleep, activity_and_fitness e health_metrics_and_measurements (todos `.readonly`).
4. Cria um cliente OAuth **Web application** com redirect `http://127.0.0.1:8765/` (com a barra final).
5. Descarrega o JSON e guarda-o nesta pasta como `client_secret.json`.

## 2. Autorizar (no teu PC)
    pip install -r requirements.txt
    python auth.py
No aviso "app não verificada": Advanced > continuar. Guarda os 3 valores que aparecem.

## 3. Publicar
No Render ou Cloud Run (nunca ponhas segredos no GitHub), define as variáveis:
GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REFRESH_TOKEN e MCP_KEY.

Gerar a MCP_KEY:

    python -c "import secrets; print(secrets.token_urlsafe(32))"

Comando de arranque: `python server.py`

## 4. Ligar ao Claude
Customize > Connectors > Add custom connector.
- URL: `https://O-TEU-SERVIDOR/mcp`
- Request headers: `Authorization` = `Bearer A_TUA_MCP_KEY`
- Se não houver "Request headers": define `SECRET_PATH=1` e usa `https://O-TEU-SERVIDOR/A_TUA_MCP_KEY/mcp` (menos seguro: não partilhes o URL).

## Notas
- Em modo "Testing" o refresh token expira em 7 dias. Tenta passar a "In production"; se a Google exigir verificação, volta a correr `auth.py` cada semana.
