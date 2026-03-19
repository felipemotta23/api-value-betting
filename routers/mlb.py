from datetime import datetime, timezone

from fastapi import APIRouter

from services import odds as odds_svc
from services import matcher
from services.stats import mlb as mlb_stats

router = APIRouter(prefix="/mlb", tags=["MLB"])


@router.get("", summary="Jogos da MLB — odds + classificação")
def mlb_data():
    """
    Retorna os próximos jogos da MLB cruzando:
    - **Odds** (spreads/runline e totals) da The Odds API
    - **Classificação** (W/L, win%, games back, run differential) via MLB-StatsAPI
    """
    raw_odds = odds_svc.fetch_odds("mlb")
    team_stats = mlb_stats.get_stats()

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
        "sport": "mlb",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_games": len(games),
        "games": games,
    }
