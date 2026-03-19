"""
Classificação da NHL via NHL Web API pública (sem autenticação).
Endpoint: https://api-web.nhle.com/v1/standings/now
"""
import requests

_NHL_API = "https://api-web.nhle.com/v1"


def get_stats() -> dict[str, dict]:
    """Retorna {nome_do_time: {wins, losses, ot_losses, points, goals_for, goals_against, goal_differential}}."""
    try:
        resp = requests.get(f"{_NHL_API}/standings/now", timeout=10)
        resp.raise_for_status()
        data = resp.json()
    except Exception as exc:
        print(f"[NHL stats] Erro ao buscar standings: {exc}")
        return {}

    result: dict[str, dict] = {}
    for team in data.get("standings", []):
        # A API retorna o nome como objeto multilíngue: {"default": "Boston Bruins", ...}
        name: str = team.get("teamName", {}).get("default", "")
        if not name:
            continue

        result[name] = {
            "wins": team.get("wins", 0),
            "losses": team.get("losses", 0),
            "ot_losses": team.get("otLosses", 0),
            "points": team.get("points", 0),
            "goals_for": team.get("goalFor", 0),
            "goals_against": team.get("goalAgainst", 0),
            "goal_differential": team.get("goalDifferential", 0),
        }
    return result
