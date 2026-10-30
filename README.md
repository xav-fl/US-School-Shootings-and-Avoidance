# War deaths and support for conscription: Australia, 1916–1917 (feasibility pilot)

This repository tests whether a dissertation design is feasible. The design links local
First World War deaths to the change in the local "Yes" share between Australia's
conscription referendums of 28 October 1916 and 20 December 1917. The pilot region is
the Hunter and New England districts of New South Wales (33rd–36th Battalions).

The question this phase answers is: **should the full national dataset be built?**
See `CLAUDE.md` for the full brief.

## Current status (30 October 2026)

| Stage | Status |
|---|---|
| 0 Desk feasibility | Done as far as possible from web-search results. Most checks are **UNCLEAR**: see `reports/stage0_feasibility.md` |
| 1 Pilot data build | **Not started.** Blocked: the computing environment could not reach Trove, the AWM, the NAA, the ABS or HathiTrust, and no source has yet been transcribed |
| 2 Kill tests A–F | Code written and unit-tested; **not run**, because there are no pilot panels |
| 3 Pilot report | Interim report with a conditional recommendation: `reports/pilot_report.md` |

No data in this repository has been invented or simulated as a stand-in for real data.
Simulated values appear only in unit-test fixtures under `tests/`.

## Where to start

1. `docs/HUMAN_TASKS.md`: actions for the researcher, in priority order.
2. `docs/DECISION_LOG.md`: kill-check results with evidence.
3. `reports/stage0_feasibility.md`: Stage 0 verdicts.
4. `reports/pilot_report.md`: interim recommendation.

## Code

```
pip install -r requirements.txt
python -m pytest            # unit tests for matching, assignment, aggregation, dose, diagnostics
python -m src.analysis.diagnostics   # runs kill tests once data/final/ panels exist
```

| Module | Purpose |
|---|---|
| `src/collect/http.py` | Cached (requests-cache), throttled session with a project User-Agent |
| `src/collect/trove.py` | Trove API v3 client (needs `TROVE_API_KEY`) |
| `src/collect/awm.py` | Record fetcher with a hard 50-record cap unless permission is recorded |
| `src/clean/names.py` | Place-name standardisation |
| `src/clean/validate.py` | Division-sum checks, 10% validation sample, error rate |
| `src/geo/match.py` | Gazetteer fuzzy matching (accept ≥ 92, review 80–91) and match rates |
| `src/geo/assign.py` | Place → subdivision assignment (name, crosswalk, nearest booth) |
| `src/build/outcome.py` | Outcome panel with changes in Yes share, enrolment and turnout |
| `src/build/dose.py` | Raw, known/unpublished, and leave-one-out shift-share doses |
| `src/analysis/diagnostics.py` | Kill tests A–F: balance, Rotemberg weights, AKM SEs, power, placebo |
