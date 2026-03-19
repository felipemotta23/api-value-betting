"""
Estatísticas da NFL via nfl_data_py.
Calcula W/L e médias de pontos a partir do schedule da temporada atual.
"""
from datetime import datetime

import nfl_data_py as nfl
import pandas as pd

# Mapeamento abreviação → nome completo (alinha com The Odds API)
_ABBREV_TO_FULL: dict[str, str] = {
    "ARI": "Arizona Cardinals",
    "ATL": "Atlanta Falcons",
    "BAL": "Baltimore Ravens",
    "BUF": "Buffalo Bills",
    "CAR": "Carolina Panthers",
    "CHI": "Chicago Bears",
    "CIN": "Cincinnati Bengals",
    "CLE": "Cleveland Browns",
    "DAL": "Dallas Cowboys",
    "DEN": "Denver Broncos",
    "DET": "Detroit Lions",
    "GB": "Green Bay Packers",
    "HOU": "Houston Texans",
    "IND": "Indianapolis Colts",
    "JAX": "Jacksonville Jaguars",
    "KC": "Kansas City Chiefs",
    "LA": "Los Angeles Rams",
    "LAC": "Los Angeles Chargers",
    "LV": "Las Vegas Raiders",
    "MIA": "Miami Dolphins",
    "MIN": "Minnesota Vikings",
    "NE": "New England Patriots",
    "NO": "New Orleans Saints",
    "NYG": "New York Giants",
    "NYJ": "New York Jets",
    "PHI": "Philadelphia Eagles",
    "PIT": "Pittsburgh Steelers",
    "SEA": "Seattle Seahawks",
    "SF": "San Francisco 49ers",
    "TB": "Tampa Bay Buccaneers",
    "TEN": "Tennessee Titans",
    "WAS": "Washington Commanders",
}


def _current_season() -> int:
    now = datetime.now()
    # A temporada NFL começa em setembro; antes de junho usamos o ano anterior
    return now.year if now.month >= 6 else now.year - 1


def get_stats() -> dict[str, dict]:
    """Retorna {nome_completo_do_time: {wins, losses, avg_points_for, avg_points_against, point_differential}}."""
    try:
        schedules = nfl.import_schedules([_current_season()])
    except Exception as exc:
        print(f"[NFL stats] Erro ao buscar schedule: {exc}")
        return {}

    completed = schedules[
        schedules["home_score"].notna() & schedules["away_score"].notna()
    ].copy()

    if completed.empty:
        return {}

    home_df = completed[["home_team", "home_score", "away_score"]].rename(
        columns={"home_team": "team", "home_score": "pf", "away_score": "pa"}
    )
    away_df = completed[["away_team", "away_score", "home_score"]].rename(
        columns={"away_team": "team", "away_score": "pf", "home_score": "pa"}
    )
    all_games = pd.concat([home_df, away_df], ignore_index=True)

    result: dict[str, dict] = {}
    for abbrev, group in all_games.groupby("team"):
        full_name = _ABBREV_TO_FULL.get(str(abbrev), str(abbrev))
        wins = int((group["pf"] > group["pa"]).sum())
        losses = int((group["pf"] < group["pa"]).sum())
        result[full_name] = {
            "wins": wins,
            "losses": losses,
            "avg_points_for": round(float(group["pf"].mean()), 1),
            "avg_points_against": round(float(group["pa"].mean()), 1),
            "point_differential": round(float((group["pf"] - group["pa"]).mean()), 1),
        }
    return result
