"""
Estatísticas avançadas da NBA via nba_api.
Métricas: PACE, OFF_RATING, DEF_RATING, NET_RATING (PerGame, temporada atual).
"""
import pandas as pd
from nba_api.stats.endpoints import LeagueDashTeamStats


def get_stats() -> dict[str, dict]:
    """Retorna {nome_do_time: {PACE, OFF_RATING, DEF_RATING, NET_RATING}}."""
    try:
        endpoint = LeagueDashTeamStats(
            measure_type_simple_nullable="Advanced",
            per_mode_simple="PerGame",
        )
        df: pd.DataFrame = endpoint.get_data_frames()[0]
    except Exception as exc:
        print(f"[NBA stats] Erro ao buscar dados: {exc}")
        return {}

    result: dict[str, dict] = {}
    for _, row in df.iterrows():
        result[row["TEAM_NAME"]] = {
            "PACE": round(float(row["PACE"]), 2),
            "OFF_RATING": round(float(row["OFF_RATING"]), 2),
            "DEF_RATING": round(float(row["DEF_RATING"]), 2),
            "NET_RATING": round(float(row["NET_RATING"]), 2),
        }
    return result
