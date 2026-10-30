# Project: War Deaths and Support for Conscription — Australia, 1916–1917

## Purpose of this repository

This repository tests whether a dissertation design is feasible and runs a pilot for it. The research question:

> When a community loses its own volunteers, does it turn against the war or demand that the burden be shared?

The design links local First World War deaths to the change in the local "Yes" share between Australia's two conscription referendums:
- **Referendum 1:** 28 October 1916.
- **Referendum 2:** 20 December 1917.

The pilot covers **New South Wales (NSW)**. It should start with one region whose battalions were recruited regionally: the Hunter and New England districts (33rd–36th Battalions).

Your job is to answer one question with evidence: **should the full national dataset be built?** Do not build the national dataset in this phase.

---

## Working principles (apply throughout)

1. **Provenance first.**
   - Every data file must have a matching entry in `data/PROVENANCE.md` giving the source URL or archive reference, the date accessed, the method (API, download or manual transcription) and any licence or terms.
   - Never overwrite raw data. Raw files go in `data/raw/` and are read-only once saved.
2. **Respect access terms.**
   - Check each source's terms of use before any automated collection.
   - **The AIF Project (UNSW Canberra) states that its records may not be reproduced without permission.** Do not scrape it in bulk. You may view a small number of records (no more than 50) to document the record structure. For deaths, use the open alternatives listed below unless `docs/permissions/aif_permission.md` records that permission has been granted.
   - Throttle all automated requests conservatively, identify the project in the User-Agent string, and cache every response.
3. **Make kill decisions explicit.** Each stage below ends with a **kill check**. Record the result (PASS / FAIL / UNCLEAR, with evidence) in `docs/DECISION_LOG.md` before moving on. If a kill check fails, stop and write a short report rather than working around it.
4. **Validate transcriptions.** Any value read from OCR text must be checked: totals must sum to official totals where these exist, and a random 10% sample must be double-checked against the page image. Record error rates.
5. **Separate the human's tasks.** Some steps need the researcher, not you: sending emails, reading paywalled articles, making judgement calls on ambiguous archival records. List these in `docs/HUMAN_TASKS.md` with exact instructions, and do not block other work while waiting.
6. **Write clearly.** Use neutral, precise language in all documentation. Do not overstate results.

---

## Repository structure

```
.
├── CLAUDE.md
├── README.md
├── data/
│   ├── raw/            # untouched downloads and transcriptions
│   ├── interim/        # cleaned, matched files
│   ├── final/          # analysis-ready panels
│   └── PROVENANCE.md
├── docs/
│   ├── DECISION_LOG.md
│   ├── HUMAN_TASKS.md
│   ├── permissions/
│   └── literature/
├── src/
│   ├── collect/        # API clients and scrapers (with caching)
│   ├── clean/
│   ├── geo/            # geocoding and assignment of places to subdivisions
│   ├── build/          # dose construction
│   └── analysis/
├── tests/
└── reports/
    └── pilot_report.md
```

Use Python 3.11+, with `pandas`, `geopandas`, `requests` (with a caching layer such as `requests-cache`), `rapidfuzz` for fuzzy name matching and `statsmodels`/`linearmodels` for estimation. Pin versions in `requirements.txt`. Write unit tests for the matching and aggregation functions.

---

## Key facts and dates (use these consistently)

| Item | Value |
|---|---|
| Referendum 1 | 28 Oct 1916 (national: 1,087,557 Yes; 1,160,033 No) |
| Referendum 2 | 20 Dec 1917 (national: 1,015,159 Yes; 1,181,747 No) |
| Treatment window | Deaths from 29 Oct 1916 to 19 Dec 1917 inclusive |
| Major Australian battles in window | Bullecourt (Apr–May 1917), Messines (Jun 1917), Third Ypres incl. Menin Road, Polygon Wood, Broodseinde, Passchendaele (Sep–Oct 1917) |
| Concurrent shock 1 | NSW General Strike, Aug–Oct 1917 (railway, mining and waterside centres) |
| Concurrent shock 2 | Commonwealth Electoral (War-time) Act 1917: disenfranchised certain naturalised voters born in enemy countries |
| Question change | 1917 proposal was a reinforcement ballot applied only in months when voluntary enlistment fell below 7,000 |
| Soldiers' votes | Recorded separately; the pilot outcome is the **civilian** vote by subdivision |

Verify each fact against a primary or authoritative source and cite it in `docs/literature/background_facts.md`. If a source contradicts this table, record the discrepancy rather than silently choosing one.

---

## Stage 0 — Desk feasibility (no heavy data collection)

### 0.1 Literature and novelty
- Search for and document all quantitative studies of the 1916–1917 referendum votes: at minimum Withers (1982); Gilbert (1969); Stock (SA rural vote); Bertrand (Victorian country vote); Metherell (1971 thesis); Beaumont; Levi, *Consent, Dissent, and Patriotism*.
- For each, record in `docs/literature/novelty.md`: unit of analysis; variables; whether casualties, deaths or enlistment enter; whether the 1916–1917 change is studied.
- Paywalled sources → human task with exactly what to look for.
- **Kill check 0.1:** FAIL if any study already estimates the effect of local war deaths on the 1916–1917 change at a level below the division. UNCLEAR if Withers (1982) cannot be checked (continue, top human task).

### 0.2 Access and permissions
- Record terms of use and whether automated access is permitted for: AIF Project; AWM Roll of Honour; Trove (and API); NAA RecordSearch; ABS historical census publications; Geoscience Australia Gazetteer.
- Draft (do not send) a permission request to the AIF Project in `docs/permissions/aif_request_draft.md` (academic, non-commercial purpose; fields: address, next-of-kin address, unit, enlistment date, fate, date of death; only aggregated counts published). Human task to send it.
- Human task: register for a Trove API key. Document endpoints and rate limits.

### 0.3 Outcome data availability: the decisive check
- Locate subdivision-level civilian results for both referendums for NSW, in order: Commonwealth Parliamentary Papers statistical returns; NAA series (e.g. A406); newspaper reports on Trove.
- Document level, coverage, format and page references.
- **Kill check 0.3:** PASS if subdivision results for both years for ≥80% of pilot-region subdivisions; FAIL if only division-level results exist for either year.

### 0.4 Boundary stability
- Determine whether subdivision boundaries or names changed Oct 1916–Dec 1917 (May 1917 federal election as reference). Build a crosswalk; define stable aggregated units where needed.

### 0.5 Treatment data availability
- Document AWM Roll of Honour fields; check sufficiency to locate deaths for the pilot region.
- Document open sources for enlistees' home locations and units. If enlistment by locality and battalion needs the AIF Project, mark as dependent on permission.
- **Kill check 0.5:** FAIL if no open or permitted source gives deaths with both a locatable home place and a unit for the pilot region.

### 0.6 Census denominators
- Locate 1911 Census volumes with population by locality/LGA for NSW and age-by-sex tables at the finest level (men 18–44). Record the finest level and its mapping to subdivisions.

**Output:** `reports/stage0_feasibility.md`.

---

## Stage 1 — Pilot data build (NSW pilot region only)

Proceed only if kill checks 0.1 (PASS or UNCLEAR), 0.3 and 0.5 have not FAILED.

1.1 Outcome panel: transcribe subdivision results (Yes, No, informal, enrolled, turnout) for both years into `data/raw/referenda/`, with page references; validate (sums vs division totals; 10% double-check; target error < 1%); build `data/final/outcome_panel.csv`.

1.2 Deaths and enlistments: deaths in the treatment window and pre-window (25 Apr 1915–28 Oct 1916) with service number, name, battalion, date of death, fate, soldier's address, next-of-kin address, enlistment date; enlistments by locality, battalion and year 1914–1916; returned wounded by locality if available.

1.3 Geocoding and assignment: standardise and fuzzy-match to the Gazetteer with a documented threshold; assign to subdivisions (rural by name or nearest booth; urban by suburb correspondence); next-of-kin address for bereavement, soldier's address for enlistment; report match rates overall, by urban/rural and by year; test clustering. **Kill check 1.3:** FAIL if overall match < 80% or match rates differ substantially between high- and low-death areas.

1.4 Dose construction → `data/final/dose_panel.csv`: raw dose per 1,000 (1911); deaths known before the vote (first Trove publication before 20 Dec 1917) and unpublished deaths (placebo); shift-share predicted dose with leave-one-out battalion shocks; returned wounded per 1,000; share of men 18–44 as moderator (not the share who did not enlist). Controls: enlistment timing shares; 1916 Yes share; occupation and religion; German-origin share; strike-affected indicator (centres listed with sources).

## Stage 2 — Pilot diagnostics (`src/analysis/diagnostics.py`, reported in `reports/pilot_report.md`)

- **A** Balance: 1916 Yes and 1911 characteristics on predicted dose with enlistment controls; coefficients, joint F, binned scatter; Rotemberg weights; shock-level balance. FAIL if dose predicts 1916 vote substantively and significantly.
- **B** Electorate change: enrolment, turnout, enlistments between votes on dose. FLAG if strong.
- **C** Variation: dose distribution; number of battalion shocks driving it. FAIL if residual variation concentrated in fewer than ~10 battalions.
- **D** Power: simulate national MDE (pp of Yes share per 1 death per 1,000) with AKM or battalion-region clustering. FAIL if implausibly large relative to observed variation.
- **E** Placebo: unpublished window deaths; pre-window deaths controlling for 1916 share. Informative only; report CIs.
- **F** Concurrent shocks: rerun A excluding strike areas, and separately high-German areas.

Do not report or emphasise main effect estimates as findings.

## Stage 3 — `reports/pilot_report.md`
Summary verdict; data feasibility (coverage, error rates, match rates, hours per unit → national estimate); table of checks 0.1–0.6 and tests A–F; identification assessment; outstanding human tasks; recommended national design. Figures: map of predicted dose; balance plot; battalion death rates over time with battle dates.

## Definition of done
All Stage 0 checks in `docs/DECISION_LOG.md`; pilot outcome and dose panels with provenance and validation; kill tests A–F run and reported; clear recommendation in `reports/pilot_report.md`; `docs/HUMAN_TASKS.md` lists every researcher action in priority order.
