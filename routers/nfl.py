from datetime import datetime, timezone

from fastapi import APIRouter

from services import odds as odds_svc
from services import matcher
from services.stats import nfl as nfl_stats

router = APIRouter(prefix="/nfl", tags=["NFL"])


@router.get("", summary="Jogos da NFL — odds + estatísticas de temporada")
def nfl_data():
    """
    Retorna os próximos jogos da NFL cruzando:
    - **Odds** (spreads e totals) da The Odds API
    - **Estatísticas** (W/L, pontos por jogo, diferencial) via nfl_data_py
    """
    raw_odds = odds_svc.fetch_odds("nfl")
    team_stats = nfl_stats.get_stats()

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
        "sport": "nfl",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_games": len(games),
        "games": games,
    }
