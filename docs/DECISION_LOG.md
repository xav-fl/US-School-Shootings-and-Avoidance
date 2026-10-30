# Decision log

Each entry: date, check, result (PASS / FAIL / UNCLEAR / FLAG / NOT RUN), evidence, and
what happens next. Entries are appended, never edited; corrections are new entries.

---

## 2026-10-30 — Environment constraint (applies to all entries below)

The cloud environment allowed outbound connections only to package registries.
Direct requests to Trove, the Trove API, the AWM, the NAA, the AIF Project, the ABS,
HathiTrust, the Parliament of Australia, the Geoscience Australia gazetteer and
Wikipedia all failed (proxy HTTP 403 / DNS failure). A web-search tool worked, so Stage 0
was carried out from search-result snippets. No primary document was opened, and no data
were collected. This is recorded as human task H1.

**Decision:** complete Stage 0 as far as the evidence allows; do not start Stage 1; write
all Stage 1–2 code and unit tests so the pilot can run as soon as access and the H2–H3
answers are available. No data are simulated in place of real data.

---

## 2026-10-30 — Kill check 0.1 (literature and novelty): **UNCLEAR**

- **Evidence.** Seven required studies identified with citations (`docs/literature/novelty.md`).
  None of the accounts found mentions local war deaths, casualties or enlistment as a
  variable, or an estimate of the 1916→1917 change below division level. Kildea (2016)
  describes subdivision-level statistical analysis as "limited". Withers (1982), the only
  cliometric study, reportedly used division-level returns, but its text could not be
  read.
- **Why UNCLEAR, not PASS.** The brief specifies UNCLEAR when Withers cannot be checked.
- **Next.** Continue. Reading Withers is human task H2 (top literature task).

## 2026-10-30 — Check 0.2 (access and permissions): **DONE, with gaps**

- **Evidence.** `docs/access_terms.md`. AIF Project: no bulk use without permission;
  request drafted (`docs/permissions/aif_request_draft.md`, not sent). AWM: research
  use permitted, reproduction restricted, bulk/automated access unconfirmed. Trove API:
  key required; per-key rate limit; no published figure found. NAA, ABS and Geoscience
  Australia terms not confirmed.
- **Code safeguards.** All requests use a cached, throttled session with a project
  User-Agent (`src/collect/http.py`). AIF and AWM fetchers stop at 50 records unless a
  permission file records `status: granted` (`src/collect/awm.py`).
- **Next.** H4 (AWM), H5 (Trove key), H6 (send AIF request), H7 (other licences).

## 2026-10-30 — Kill check 0.3 (subdivision-level outcome data): **UNCLEAR**

- **Evidence for availability:** Gilbert (1969) argued that subdivision returns can test
  explanations of the vote; Kildea (2016) refers to subdivision-level analysis existing
  but being limited; Bertrand (1974) and Stock (1985) analysed areas below division level;
  the APH paper by Frame cites a breakdown of the vote in the Commonwealth Parliamentary
  Papers, 1917–19.
- **Evidence missing:** no source seen confirms NSW subdivision returns for **both**
  years, or that civilian and soldiers' votes are separated at that level. NAA A406 item
  titles do not mention results.
- **Why not FAIL:** there is no evidence that only division-level results exist.
- **Why not PASS:** no table has been seen.
- **Next.** Human task H3 decides this. This is the decisive check; Stage 1 must not start
  until it is PASS.

## 2026-10-30 — Check 0.4 (boundary stability): **NOT RUN**

- Requires the 1916, May 1917 and December 1917 subdivision lists (H3). The crosswalk
  format and the aggregation code (`src/build/outcome.py`) are ready.

## 2026-10-30 — Kill check 0.5 (treatment data): **UNCLEAR, leaning PASS**

- **Evidence.** AWM Roll of Honour records carry unit, date of death, cause and a "Place
  of Association" field (seen in search-result record pages). That is a locatable place
  and a unit for each death, which meets the minimum. The next-of-kin address is in
  scanned circulars (AWM131), not a data field.
- **Uncertainty.** Whether the AWM permits automated collection at the volume a pilot
  needs is unknown (H4). A rough, unmeasured guess for the region and window is several hundred to about 1,500 records. Without it,
  manual collection is the fallback. Enlistment counts by locality and battalion are
  **dependent on AWM Embarkation Roll access or AIF permission**.
- **Next.** H4, H6. Not FAIL: an open source with both fields exists.

## 2026-10-30 — Check 0.6 (census denominators): **PARTLY RESOLVED**

- **Evidence.** 1911 Census Vol. II Part I gives age by sex **by county** (finest level
  found). Town/LGA population tables not confirmed (H7).
- **Decision (provisional).** Use enrolment from the referendum returns as the default
  population denominator; use county census shares (age 18–44, religion, birthplace) as
  coarse controls, apportioned to subdivisions. Revisit if locality tables are found.

## 2026-10-30 — Stage 1 gate: **NOT PASSED — Stage 1 not started**

- The brief allows Stage 1 if 0.1 is PASS or UNCLEAR and 0.3 and 0.5 have not FAILED.
  Formally that condition holds. In practice Stage 1 cannot start: the outcome source
  has not been located (0.3 UNCLEAR) and no source can be reached from the environment
  (H1). Starting a transcription before H3 confirms the source would risk wasted work.

## 2026-10-30 — Kill tests A–F: **NOT RUN**

- No pilot panels exist. Code in `src/analysis/diagnostics.py` is unit-tested on
  synthetic fixtures only. Running `python -m src.analysis.diagnostics` currently exits
  with a message listing the missing inputs.

## 2026-10-30 — Design observations from desk work (for the pilot report)

1. **The 36th Battalion was not regionally recruited** (raised from NSW rifle clubs
   statewide). Only the 33rd, 34th and 35th fit the "regional battalion" premise.
2. **Few shocks in the pilot region.** The 33rd–36th formed one brigade (9th Brigade, 3rd
   Division). If the region's 1916 enlistees sit mostly in these battalions, the battalion
   shocks are few and highly correlated (same brigade, same battles). Kill test C may fail
   in this pilot by construction. Men from the region who enlisted in 1914–15 served in
   other battalions, which would add variation; how much is an empirical question.
3. **Strike overlap.** The 1917 strike affected Newcastle and the Hunter coalfields: the
   recruitment areas of the 34th and 35th. Kill test F (excluding strike areas) is
   therefore likely to remove a large part of the pilot sample.
4. **War-time Electoral Act** applied to the 1917 vote only; it changes the electorate
   between votes. Kill test B should look at enrolment changes in areas with German
   settlement.
