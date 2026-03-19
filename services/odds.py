"""
Cliente da The Odds API — compartilhado por todos os esportes.
"""
import os
import requests
from fastapi import HTTPException

ODDS_API_KEY = os.environ.get("ODDS_API_KEY")
ODDS_API_BASE = "https://api.the-odds-api.com/v4"

# Mapeamento de alias amigável → chave interna da Odds API
SPORT_KEYS: dict[str, str] = {
    # Esportes norte-americanos
    "nba": "basketball_nba",
    "nfl": "americanfootball_nfl",
    "mlb": "baseball_mlb",
    "nhl": "icehockey_nhl",
    # Futebol — principais ligas globais
    "epl": "soccer_epl",
    "la_liga": "soccer_spain_la_liga",
    "bundesliga": "soccer_germany_bundesliga",
    "serie_a": "soccer_italy_serie_a",
    "ligue_1": "soccer_france_ligue_one",
    "champions_league": "soccer_uefa_champs_league",
    "brasileirao": "soccer_brazil_campeonato",
    "libertadores": "soccer_conmebol_copa_libertadores",
}


def fetch_odds(sport_alias: str) -> list[dict]:
    """Busca odds da The Odds API para o esporte dado (mercados: spreads e totals)."""
    if not ODDS_API_KEY:
        raise HTTPException(status_code=500, detail="Variável ODDS_API_KEY não configurada.")

    sport_key = SPORT_KEYS.get(sport_alias)
    if not sport_key:
        raise HTTPException(
            status_code=404,
            detail=f"Esporte '{sport_alias}' não suportado. Opções: {list(SPORT_KEYS.keys())}",
        )

    url = f"{ODDS_API_BASE}/sports/{sport_key}/odds"
    params = {
        "apiKey": ODDS_API_KEY,
        "regions": "us",
        "markets": "spreads,totals",
        "oddsFormat": "american",
    }

    resp = requests.get(url, params=params, timeout=15)
    if resp.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail=f"Odds API retornou {resp.status_code}: {resp.text}",
        )
    return resp.json()


def normalize_markets(bookmakers: list[dict]) -> dict:
    """
    Transforma a estrutura raw da Odds API em formato AI-friendly.

    Retorna:
        {
          "spreads": [{"bookmaker": ..., "outcomes": [{"team": ..., "line": ..., "odds": ...}]}],
          "totals":  [{"bookmaker": ..., "over": {...}, "under": {...}}]
        }
    """
    spreads: list[dict] = []
    totals: list[dict] = []

    for bk in bookmakers:
        bk_key = bk["key"]
        for market in bk.get("markets", []):
            if market["key"] == "spreads":
                outcomes = [
                    {"team": o["name"], "line": o.get("point"), "odds": o["price"]}
                    for o in market.get("outcomes", [])
                ]
                spreads.append({"bookmaker": bk_key, "outcomes": outcomes})

            elif market["key"] == "totals":
                raw = {o["name"]: o for o in market.get("outcomes", [])}
                totals.append(
                    {
                        "bookmaker": bk_key,
                        "over": {
                            "line": raw.get("Over", {}).get("point"),
                            "odds": raw.get("Over", {}).get("price"),
                        },
                        "under": {
                            "line": raw.get("Under", {}).get("point"),
                            "odds": raw.get("Under", {}).get("price"),
                        },
                    }
                )

    return {"spreads": spreads, "totals": totals}
