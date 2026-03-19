"""
Motor de Dados — Value Betting API
Esportes cobertos: NBA, NFL, MLB, NHL e Futebol (principais ligas globais)
"""
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException

from routers import nba, nfl, mlb, nhl, soccer
from services import odds as odds_svc
from services import matcher
from services.stats import nba as nba_stats
from services.stats import nfl as nfl_stats
from services.stats import mlb as mlb_stats
from services.stats import nhl as nhl_stats

app = FastAPI(
    title="Value Betting — Motor de Dados",
    description=(
        "API que cruza odds (The Odds API) com estatísticas avançadas "
        "de múltiplas fontes, pronta para alimentar um agente de IA "
        "que calcula odds justas e identifica value bets."
    ),
    version="2.0.0",
)

# ── Routers específicos por esporte ────────────────────────────────────────────
app.include_router(nba.router)
app.include_router(nfl.router)
app.include_router(mlb.router)
app.include_router(nhl.router)
app.include_router(soccer.router)


# ── Rota dinâmica (atalho único para esportes norte-americanos) ────────────────
_DYNAMIC_STATS = {
    "nba": nba_stats.get_stats,
    "nfl": nfl_stats.get_stats,
    "mlb": mlb_stats.get_stats,
    "nhl": nhl_stats.get_stats,
}


@app.get(
    "/odds/{sport}",
    summary="Rota dinâmica — qualquer esporte pelo alias",
    tags=["Dinâmico"],
)
def odds_dynamic(sport: str):
    """
    Rota genérica que aceita qualquer alias cadastrado em `SPORT_KEYS` (services/odds.py).

    Exemplos:
    - `/odds/nba` → NBA
    - `/odds/nfl` → NFL
    - `/odds/mlb` → MLB
    - `/odds/nhl` → NHL
    - `/odds/epl` → Premier League
    - `/odds/brasileirao` → Brasileirão
    - `/odds/champions_league` → Champions League

    Para futebol, as estatísticas também são retornadas quando disponíveis.
    Para os esportes norte-americanos, prefira as rotas dedicadas
    (`/nba`, `/nfl`, `/mlb`, `/nhl`) que trazem mais detalhes.
    """
    raw_odds = odds_svc.fetch_odds(sport)  # valida e levanta 404 se inválido

    # Determina de onde buscar estatísticas
    stats_fn = _DYNAMIC_STATS.get(sport)
    if stats_fn:
        team_stats = stats_fn()
    else:
        # Futebol: tenta buscar pelo odds_key correspondente
        from services.stats import soccer as soccer_stats
        odds_key = odds_svc.SPORT_KEYS.get(sport, "")
        team_stats = soccer_stats.get_stats(odds_key)

    games = []
    for game in raw_odds:
        home = game.get("home_team", "")
        away = game.get("away_team", "")
        games.append(
            {
                "game_id": game.get("id"),
                "commence_time": game.get("commence_time"),
                "home_team": {
                    "name": home,
                    "stats": matcher.find_team_stats(home, team_stats),
                },
                "away_team": {
                    "name": away,
                    "stats": matcher.find_team_stats(away, team_stats),
                },
                "markets": odds_svc.normalize_markets(game.get("bookmakers", [])),
            }
        )

    return {
        "sport": sport,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_games": len(games),
        "games": games,
    }


# ── Utilitários ────────────────────────────────────────────────────────────────
@app.get("/sports", summary="Lista todos os esportes e ligas disponíveis", tags=["Info"])
def list_sports():
    return {
        "north_america": {
            "routes": ["/nba", "/nfl", "/mlb", "/nhl"],
            "dynamic": ["/odds/nba", "/odds/nfl", "/odds/mlb", "/odds/nhl"],
        },
        "soccer": {
            "routes": [
                "/soccer/epl",
                "/soccer/la_liga",
                "/soccer/bundesliga",
                "/soccer/serie_a",
                "/soccer/ligue_1",
                "/soccer/champions_league",
                "/soccer/brasileirao",
                "/soccer/libertadores",
            ],
            "dynamic": [
                "/odds/epl",
                "/odds/la_liga",
                "/odds/bundesliga",
                "/odds/serie_a",
                "/odds/ligue_1",
                "/odds/champions_league",
                "/odds/brasileirao",
                "/odds/libertadores",
            ],
        },
        "docs": "/docs",
    }


@app.get("/health", tags=["Info"])
def health():
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}
