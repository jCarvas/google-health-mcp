# Google Health MCP connector

A read-only [MCP](https://modelcontextprotocol.io) server that lets Claude query your own Google Health data (tested with a Fitbit Air). Single user: everyone deploys their own copy with their own credentials.

## What it reads
- Sleep sessions and stages
- Resting heart rate, HRV, SpO2, respiratory rate, VO2 max
- Heart rate, skin temperature variation
- Steps, distance, activity, exercise sessions
- Weight, height, body fat (if logged)
- Daily totals for calories and floors

Availability depends on what your device records. Read only.

## Tools
| Tool | Purpose |
|---|---|
| `listar_tipos` | List supported data types |
| `obter_dados` | Data points for a type and date range |
| `obter_totais_diarios` | Daily totals for `total-calories` and `floors` |

Tool names and messages are in Portuguese.

## Setup

### 1. Google Cloud
1. Create a project and enable the **Google Health API**.
2. OAuth consent screen: **External**; add your email as a test user.
3. Add the `.readonly` scopes `sleep`, `activity_and_fitness` and `health_metrics_and_measurements`.
4. Create a **Web application** OAuth client with redirect URI `http://127.0.0.1:8765/` (keep the trailing slash).
5. Download the JSON into this folder as `client_secret.json`.

### 2. Authorize (on your computer)
    pip install -r requirements.txt
    python auth.py
Save the three values it prints. The refresh token starts with `1//`; copy all of it.

### 3. Deploy (e.g. Render)
- Build: `pip install -r requirements.txt`
- Start: `python server.py`
- Environment variables: `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REFRESH_TOKEN`, `MCP_KEY`

Generate `MCP_KEY` (at least 32 characters):

    python -c "import secrets; print(secrets.token_urlsafe(32))"

### 4. Connect to Claude
Customize > Connectors > Add custom connector.
- URL: `https://YOUR-SERVER/mcp`
- Sign-in method: API key, sent as `Authorization: Bearer`, value = your `MCP_KEY`

If your app offers no header option, set `SECRET_PATH=1` and use `https://YOUR-SERVER/YOUR_MCP_KEY/mcp` (less secure).

## Security
- Never commit `client_secret.json`, tokens or keys.
- While the OAuth app is in **Testing** mode, the refresh token expires after 7 days: run `auth.py` again and update the variable.
- This handles health data. Do not share your deployed URL and key.

## License
MIT
