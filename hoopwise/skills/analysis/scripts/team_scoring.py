"""Summarize complete chronological team score lists from a single competition and cutoff."""

import argparse
import json
from fractions import Fraction
from pathlib import Path


def summarize(teams, windows=(), *, complete_league=False):
    if not isinstance(teams, dict) or not teams:
        raise ValueError("Supply a mapping of team names to chronological scores")
    for team, points in teams.items():
        if (
            not team.strip()
            or not isinstance(points, list)
            or not points
            or any(type(p) is not int or p < 0 for p in points)
        ):
            raise ValueError("Every team needs complete non-negative integer scores")
    if any(type(n) is not int or n < 1 for n in windows):
        raise ValueError("Use positive integer window sizes")

    def ranking(window):
        scored = []
        for team, scores in teams.items():
            if window and len(scores) < window:
                continue
            sample = scores[-window:] if window else scores
            scored.append((team, sum(sample), len(sample)))
        # Rank unrounded rates. Preserve ties even with unequal game counts.
        ordered = sorted(scored, key=lambda x: (-Fraction(x[1], x[2]), x[0]))
        previous = None
        rows = []
        for index, (team, total, games) in enumerate(ordered, 1):
            rate = Fraction(total, games)
            if rate != previous:
                rank = index
            rows.append(
                {"team": team, "games": games, "points": total, "ppg": float(round(rate, 1)), "rank": rank}
            )
            previous = rate
        return rows

    counts = [len(scores) for scores in teams.values()]
    result = {"teamGames": sum(counts), "season": ranking(None)}
    if complete_league:
        if sum(counts) % 2 or 2 * max(counts) > sum(counts):
            raise ValueError("Counts cannot cover both teams in every game")
        result["games"] = sum(counts) // 2
    for n in windows:
        result[f"last{n}"] = ranking(n)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scores", type=Path)
    parser.add_argument("--last", type=int, action="append", default=[])
    parser.add_argument(
        "--complete-league",
        action="store_true",
        help="Use only after verifying that both sides of every game are present once",
    )
    args = parser.parse_args()
    print(
        json.dumps(
            summarize(json.loads(args.scores.read_text()), args.last, complete_league=args.complete_league),
            ensure_ascii=False,
        )
    )
