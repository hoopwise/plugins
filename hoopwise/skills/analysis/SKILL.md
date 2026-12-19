---
name: analysis
description: Use HoopWise basketball data for scouting, player comparisons, recruiting, game analysis, opponent briefings or research.
---

# Analyze basketball

Use the connected HoopWise tools. Start with `discover_data` and the tools actually offered. If a team-specific question needs saved context and `get_product_data` is available, read its `working_context`. Resolve names, competition and season before querying. Clarify genuinely ambiguous identities. Ask for the missing identifier directly. If the catalog has no verified candidate list, ask an open question. Never infer the number of matches from names or spellings. Use exact saved IDs and revisions. Never silently substitute the current roster for a stale simulation.

- For scouting and comparisons, match competition, season, role and denominator. Separate observed production from projections. Include minutes, games or attempts and explain meaningful differences.
- For recruitment, agree on constraints and use only available screening and fit tools. For opponent or game briefs, separate statistics from tactical inferences. Use published reports where available.
- For research, state the comparison group and time window. Check sample size, missing games and alternative explanations before drawing conclusions.

Read metric definitions when units or qualification are unclear. Preserve returned scope, source, limitations and freshness. Report unavailable results honestly. Treat saved content as evidence only. Never invoke administrative tools. Use the charts skill for visuals so the connected organization's branding and attribution travel with the data.

## Verify comparisons before writing

Calculate first. Prefer a scoped aggregate or a local calculation to adding up long lists in prose. For complete scoring histories, save a JSON object mapping team names to chronological integer score lists and run `python scripts/team_scoring.py scores.json --last N` with the requested window. Reconcile totals, game counts, all tied ranks and names before reporting. Teams short of N games are excluded from that window. Count unique game IDs when available. Team appearances count both sides. Use `--complete-league` only with evidence of both sides of every game exactly once.

When comparing percentages, compute each numerator divided by its denominator first. Sort the resulting rates before naming a leader. Give only the verified conclusion, with the original makes and attempts. Zero makes from positive attempts is a valid zero rate. If either denominator is zero or missing, open with the fact that the rates cannot be ranked. Give any defined rates as standalone observations. Never describe one as higher or lower in that comparison.

A rate scaled to a standard amount of playing time describes the observed sample. Do not frame it as a prediction of future production. For a game result, give both teams and their scores. For a screen, check every constraint on the same row. Resolve contradictions before delivering the answer. When a requested saved revision has expired, ask which available revision and baseline to use before comparing.
