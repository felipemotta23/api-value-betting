"""
Classificação do futebol via ESPN Hidden API (pública, sem chave).
Cobre as principais ligas mapeadas na Odds API.
"""
import requests

_ESPN_BASE = "https://site.api.espn.com/apis/v2/sports/soccer"

# Mapeamento: alias da Odds API → slug da ESPN
_LEAGUE_SLUGS: dict[str, str] = {
    "soccer_epl": "eng.1",
    "soccer_spain_la_liga": "esp.1",
    "soccer_germany_bundesliga": "ger.1",
    "soccer_italy_serie_a": "ita.1",
    "soccer_france_ligue_one": "fra.1",
    "soccer_uefa_champs_league": "UEFA.CHAMPIONS",
    "soccer_brazil_campeonato": "bra.1",
    "soccer_conmebol_copa_libertadores": "CONMEBOL.LIBERTADORES",
}


def get_stats(odds_sport_key: str) -> dict[str, dict]:
    """
    Busca a tabela de classificação da liga correspondente ao sport_key da Odds API.
    Retorna {nome_do_time: {wins, draws, losses, goals_for, goals_against, points}}.
    """
    league_slug = _LEAGUE_SLUGS.get(odds_sport_key)
    if not league_slug:
        return {}

    try:
        url = f"{_ESPN_BASE}/{league_slug}/standings"
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
    except Exception as exc:
        print(f"[Soccer stats] Erro ao buscar standings ({odds_sport_key}): {exc}")
        return {}

    result: dict[str, dict] = {}

    # A ESPN retorna grupos (conferências/grupos) dentro de "children"
    groups = data.get("children", [data])  # fallback para a raiz se não houver children
    for group in groups:
        standings_block = group.get("standings", {})
        for entry in standings_block.get("entries", []):
            team_name: str = entry.get("team", {}).get("displayName", "")
            if not team_name:
                continue

            raw_stats = {s["name"]: s.get("value", 0) for s in entry.get("stats", [])}

            result[team_name] = {
                "wins": int(raw_stats.get("wins", 0)),
                "draws": int(raw_stats.get("ties", 0)),
                "losses": int(raw_stats.get("losses", 0)),
                "goals_for": int(raw_stats.get("pointsFor", 0)),
                "goals_against": int(raw_stats.get("pointsAgainst", 0)),
                "points": int(raw_stats.get("points", 0)),
                "goal_differential": int(raw_stats.get("pointDifferential", 0)),
            }

    return result
