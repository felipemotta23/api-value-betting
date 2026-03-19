from datetime import datetime, timezone

from fastapi import APIRouter

from services import odds as odds_svc
from services import matcher
from services.stats import soccer as soccer_stats

router = APIRouter(prefix="/soccer", tags=["Futebol"])

# Alias amigável → chave da Odds API (para montar a resposta e buscar stats)
_LEAGUE_ODDS_KEY: dict[str, str] = {
    "epl": "soccer_epl",
    "la_liga": "soccer_spain_la_liga",
    "bundesliga": "soccer_germany_bundesliga",
    "serie_a": "soccer_italy_serie_a",
    "ligue_1": "soccer_france_ligue_one",
    "champions_league": "soccer_uefa_champs_league",
    "brasileirao": "soccer_brazil_campeonato",
    "libertadores": "soccer_conmebol_copa_libertadores",
}

_AVAILABLE_LEAGUES = list(_LEAGUE_ODDS_KEY.keys())


@router.get(
    "/{league}",
    summary="Jogos de futebol — odds + classificação",
)
def soccer_data(league: str):
    """
    Retorna os próximos jogos da liga escolhida cruzando:
    - **Odds** (spreads e totals) da The Odds API
    - **Classificação** (W/D/L, gols, pontos) via ESPN API pública

    **Ligas disponíveis:** epl, la_liga, bundesliga, serie_a, ligue_1,
    champions_league, brasileirao, libertadores
    """
    odds_key = _LEAGUE_ODDS_KEY.get(league)
    if not odds_key:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=404,
            detail=f"Liga '{league}' não suportada. Opções: {_AVAILABLE_LEAGUES}",
        )

    raw_odds = odds_svc.fetch_odds(league)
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
        "sport": "soccer",
        "league": league,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_games": len(games),
        "games": games,
    }
