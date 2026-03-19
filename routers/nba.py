from datetime import datetime, timezone

from fastapi import APIRouter

from services import odds as odds_svc
from services import matcher
from services.stats import nba as nba_stats

router = APIRouter(prefix="/nba", tags=["NBA"])


@router.get("", summary="Jogos da NBA — odds + estatísticas avançadas")
def nba_data():
    """
    Retorna os próximos jogos da NBA cruzando:
    - **Odds** (spreads e totals) da The Odds API
    - **Estatísticas avançadas** (PACE, OFF_RATING, DEF_RATING, NET_RATING) via nba_api
    """
    raw_odds = odds_svc.fetch_odds("nba")
    team_stats = nba_stats.get_stats()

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
        "sport": "nba",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_games": len(games),
        "games": games,
    }
