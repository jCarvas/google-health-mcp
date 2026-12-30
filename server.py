"""Conector MCP pessoal para a Google Health API (só leitura)."""
import os
from datetime import date, timedelta

import httpx
from fastmcp import FastMCP
from fastmcp.server.auth.providers.jwt import StaticTokenVerifier

API = "https://health.googleapis.com/v4/users/me/dataTypes"

# tipo de dado -> campo usado no filtro de datas
TIPOS = {"sleep": "interval.end_time", "exercise": "interval.civil_start_time"}
for t in ("steps", "distance", "active-energy-burned", "active-minutes",
          "active-zone-minutes", "activity-level", "sedentary-period",
          "time-in-heart-rate-zone"):
    TIPOS[t] = "interval.start_time"
for t in ("heart-rate", "heart-rate-variability", "oxygen-saturation",
          "respiratory-rate-sleep-summary", "vo2-max", "run-vo2-max",
          "weight", "height", "body-fat"):
    TIPOS[t] = "sample_time.physical_time"
for t in ("daily-resting-heart-rate", "daily-heart-rate-variability",
          "daily-heart-rate-zones", "daily-oxygen-saturation",
          "daily-respiratory-rate", "daily-sleep-temperature-derivations",
          "daily-vo2-max"):
    TIPOS[t] = "date"

KEY = os.environ["MCP_KEY"]
if len(KEY) < 32:
    raise SystemExit("MCP_KEY tem de ter pelo menos 32 caracteres")
# SECRET_PATH=1: usa a chave no URL, caso o Claude não mostre "Request headers"
NO_URL = os.getenv("SECRET_PATH") == "1"
auth = None if NO_URL else StaticTokenVerifier(
    tokens={KEY: {"client_id": "dono", "scopes": []}})
mcp = FastMCP("Google Health", auth=auth)


def access_token() -> str:
    r = httpx.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["GOOGLE_CLIENT_ID"],
        "client_secret": os.environ["GOOGLE_CLIENT_SECRET"],
        "refresh_token": os.environ["GOOGLE_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }, timeout=20)
    r.raise_for_status()
    return r.json()["access_token"]


@mcp.tool
def listar_tipos() -> list[str]:
    """Tipos de dados que podem ser pedidos com obter_dados."""
    return sorted(TIPOS)


@mcp.tool
def obter_dados(tipo: str, inicio: str, fim: str, page_token: str = "") -> dict:
    """Dados de saúde de um tipo entre duas datas AAAA-MM-DD (inclusive).

    Se a resposta trouxer nextPageToken, há mais dados: repete com page_token.
    Para períodos longos prefere os tipos daily-*.
    """
    if tipo not in TIPOS:
        return {"erro": f"tipo desconhecido; usa um de {sorted(TIPOS)}"}
    campo = TIPOS[tipo]
    d0 = date.fromisoformat(inicio)
    d1 = date.fromisoformat(fim) + timedelta(days=1)  # limite exclusivo
    sufixo = "T00:00:00Z" if campo.endswith(("end_time", ".start_time",
                                             "physical_time")) else ""
    nome = f"{tipo.replace('-', '_')}.{campo}"
    params = {
        "filter": f'{nome} >= "{d0}{sufixo}" AND {nome} < "{d1}{sufixo}"',
        "pageSize": 25 if tipo in ("sleep", "exercise") else 500,
    }
    if page_token:
        params["pageToken"] = page_token
    r = httpx.get(f"{API}/{tipo}/dataPoints", params=params, timeout=30,
                  headers={"Authorization": f"Bearer {access_token()}"})
    if r.is_error:
        return {"erro": r.status_code, "detalhe": r.text[:500]}
    return r.json()


# só existem como totais diários -> máximo de dias por pedido
TOTAIS = {"total-calories": 14, "floors": 90}


def _civil(d: date) -> dict:
    return {"date": {"year": d.year, "month": d.month, "day": d.day}}


@mcp.tool
def obter_totais_diarios(tipo: str, inicio: str, fim: str) -> dict:
    """Totais por dia de total-calories ou floors, entre duas datas AAAA-MM-DD."""
    if tipo not in TOTAIS:
        return {"erro": f"tipo desconhecido; usa um de {sorted(TOTAIS)}"}
    d = date.fromisoformat(inicio)
    ultimo = date.fromisoformat(fim) + timedelta(days=1)  # limite exclusivo
    if (ultimo - d).days > 366:
        return {"erro": "pede no máximo um ano de cada vez"}
    pontos = []
    token = access_token()
    while d < ultimo:
        ate = min(d + timedelta(days=TOTAIS[tipo]), ultimo)
        r = httpx.post(f"{API}/{tipo}/dataPoints:dailyRollUp", timeout=30,
                       headers={"Authorization": f"Bearer {token}"},
                       json={"range": {"start": _civil(d), "end": _civil(ate)},
                             "windowSizeDays": 1})
        if r.is_error:
            return {"erro": r.status_code, "detalhe": r.text[:500]}
        pontos += r.json().get("rollupDataPoints", [])
        d = ate
    return {"rollupDataPoints": pontos}


if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0",
            port=int(os.getenv("PORT", "8000")),
            path=f"/{KEY}/mcp" if NO_URL else "/mcp")
