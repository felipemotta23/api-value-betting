"""
Matching fuzzy de nomes de times entre a Odds API e as APIs de estatísticas.
"""


def find_team_stats(team_name: str, stats_map: dict[str, dict]) -> dict | None:
    """
    Tenta localizar as estatísticas de um time no dicionário pelo nome.
    Estratégias (em ordem de prioridade):
      1. Match exato
      2. Containment bidirecional (case-insensitive)
      3. Match pela última palavra (ex: "Lakers" em "Los Angeles Lakers")
    """
    if not team_name or not stats_map:
        return None

    # 1. Exato
    if team_name in stats_map:
        return stats_map[team_name]

    name_lower = team_name.lower()

    # 2. Containment bidirecional
    for key, value in stats_map.items():
        key_lower = key.lower()
        if key_lower in name_lower or name_lower in key_lower:
            return value

    # 3. Última palavra (apelido do time)
    short = team_name.split()[-1].lower()
    for key, value in stats_map.items():
        if short in key.lower():
            return value

    return None
