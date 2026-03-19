"""
Classificação/estatísticas da MLB via MLB-StatsAPI (statsapi).
"""
import statsapi


def get_stats() -> dict[str, dict]:
    """Retorna {nome_do_time: {wins, losses, win_pct, games_back, run_differential}}."""
    try:
        # leagueId 103 = AL, 104 = NL
        raw: dict = statsapi.standings_data(leagueId="103,104", include_wildcard=True)
    except Exception as exc:
        print(f"[MLB stats] Erro ao buscar standings: {exc}")
        return {}

    result: dict[str, dict] = {}
    for division in raw.values():
        for team in division.get("teams", []):
            name: str = team.get("name", "")
            if not name:
                continue

            wins = int(team.get("w", 0))
            losses = int(team.get("l", 0))
            runs_for = team.get("runsScored")
            runs_against = team.get("runsAllowed")

            result[name] = {
                "wins": wins,
                "losses": losses,
                "win_pct": team.get("pct", ".000"),
                "games_back": team.get("gb", "-"),
                "run_differential": (
                    int(runs_for) - int(runs_against)
                    if runs_for is not None and runs_against is not None
                    else None
                ),
                "division": division.get("div_name", ""),
            }
    return result
