# Pilot report (interim): war deaths and support for conscription, NSW

Date: 30 October 2026. Status: **interim — Stage 0 only.** The pilot data build (Stage 1)
and the kill tests (Stage 2) have not been run. This report says what is known, what is
not, and what must happen before the question "should the national dataset be built?"
can be answered.

## 1. Summary verdict

**No verdict on the national build is possible yet; the recommendation is to complete the
pilot, not to build the national dataset.** No kill check has failed. The decisive
check, whether subdivision-level civilian results exist for both referendums (0.3), is
unresolved, because the computing environment could not reach any archive and no primary
source was read. Desk work found nothing suggesting that the research question has
already been answered below division level, but Withers (1982) has not been checked. The
desk work also raised three design risks that the pilot must test: the pilot region's
battalions provide few, correlated shocks; the 1917 strike hit the same towns that
recruited two of the four battalions; and the 36th Battalion was not regionally
recruited.

## 2. Data feasibility

| Item | Status |
|---|---|
| Outcome coverage (subdivisions with both years) | Not known: source not yet located (H3) |
| Transcription error rate | Not measured: nothing transcribed. Validation code ready (`src/clean/validate.py`): division-sum check and 10% cell sample |
| Geocoding match rate | Not measured. Matcher ready (`src/geo/match.py`): accept at ≥ 92 (token-sort ratio), review 80–91, unmatched < 80 |
| Time per unit | Not measured. The national-build hours estimate requires timing the pilot transcription and matching |

## 3. Results of checks and kill tests

| Check | Result | Evidence | Implication |
|---|---|---|---|
| 0.1 Novelty | UNCLEAR | No study found that uses local deaths; Withers (1982) unread | Continue; read Withers (H2) |
| 0.2 Access | Done, with gaps | Trove: key needed. AWM: research use, bulk unclear. AIF: permission needed | H4–H6 |
| 0.3 Outcome data | UNCLEAR | Indirect evidence that subdivision returns exist; none seen | **Decisive**; H3 |
| 0.4 Boundaries | NOT RUN | Needs subdivision lists | After H3 |
| 0.5 Treatment data | UNCLEAR, leaning PASS | AWM Roll of Honour gives unit and place of association | Enlistments depend on AWM or AIF access |
| 0.6 Census | Partly resolved | Age by sex by county (1911 Vol. II Pt I) | Use enrolment as denominator; county controls are coarse |
| 1.3 Match rate | NOT RUN | — | — |
| A Balance | NOT RUN | Code: `balance_table`, `joint_balance_test`, `binned_scatter`, `rotemberg_weights`, `shock_level_balance` | — |
| B Electorate change | NOT RUN | Code: `electorate_change` | War-time Act affects 1917 enrolment only |
| C Variation | NOT RUN | Code: `effective_battalions`, `residual_variation_by_battalion`; threshold 10 | **At risk** (see 4) |
| D Power | NOT RUN | Code: `akm_se`, `analytic_mde`, `simulate_mde` | Needs pilot residual variances |
| E Placebo | NOT RUN | Code: `placebo`; `count_deaths` splits published / unpublished | Pre-window placebo weak for 3rd Division battalions (see 4) |
| F Concurrent shocks | NOT RUN | Code: `balance_excluding` | Strike exclusion may remove much of the sample |

Figures (map of predicted dose, balance plot, battalion death rates with battle dates)
cannot be produced until the panels exist.

## 4. Identification assessment (from desk work only)

**Threats that the design addresses, if the data allow:**
- Prior attitudes driving both enlistment and the vote: the leave-one-out shift-share dose
  and Kill test A.
- Changes in the electorate: Kill test B, and modelling Yes as a share of enrolment.
- Reverse timing: the split between deaths published before 20 December 1917 and deaths
  not yet published.

**Threats that remain or that desk work makes more serious:**
1. **Few shocks in the pilot region.** The 33rd–36th Battalions were one brigade (9th
   Brigade, 3rd Division) and fought the same battles. Battalion shocks from this group
   will be highly correlated. If the region's enlistees as of October 1916 are
   concentrated in these four battalions, Kill test C will fail in the pilot for reasons
   specific to the region. The pilot should report the effective number of battalions
   both for the region and for a comparison NSW region with dispersed enlistment.
2. **Weak pre-window placebo for these battalions.** The 3rd Division reached France in
   late 1916 (to be verified), so the 33rd–36th had few deaths before the first vote.
   The pre-window placebo must use deaths among the region's men in other units.
3. **Strike overlap.** The August–October 1917 strike affected Newcastle and the Hunter
   coalfields, the main recruiting areas of the 34th and 35th. Strike exposure and
   predicted dose may be correlated by geography. Kill test F matters here.
4. **36th Battalion.** It was raised from NSW rifle clubs, not from the region. Its
   shocks are not local shocks for the Hunter and New England.
5. **Coarse controls.** Census characteristics are available by county, not by
   subdivision, so balance tests on 1911 characteristics will have little power.

**What the national design must add:** many battalions with distinct battle histories
(1st, 2nd, 4th and 5th Divisions as well as the 3rd); the Light Horse; inference at the
shock level (Adão, Kolesár and Morales, or Borusyak, Hull and Jaravel); explicit strike
and German-settlement controls; and a check of soldiers'-vote separation.

## 5. Outstanding human tasks

In priority order (full instructions in `docs/HUMAN_TASKS.md`): H1 network access
(blocking); H2 read Withers (1982); H3 locate the CPP subdivision returns (decides 0.3);
H4 AWM bulk access; H5 Trove API key; H6 send the AIF request; H7 verify facts and
licences; H8 read the remaining literature; H9 archival judgements during Stage 1.

## 6. Recommended national design (provisional)

These are provisional and must be revised after the pilot.
- **States:** all six, subject to 0.3 passing for each state's returns.
- **Unit:** stable subdivision (the 1916–1917 crosswalk unit).
- **Outcome:** change in civilian Yes share (formal votes); secondary: Yes as a share of
  enrolment.
- **Doses:** (i) deaths in the window per 1,000 enrolled; (ii) deaths published before
  20 December 1917; (iii) leave-one-out shift-share predicted deaths per 1,000; (iv)
  returned wounded per 1,000 as a separate exposure. Moderator: share of men aged 18–44
  (1911, county level unless finer data are found).
- **Controls:** 1916 Yes share; enlistment timing shares (1914, 1915, 1916); enlistment
  per capita; religion and occupation (finest available); German-origin share;
  strike-affected indicator; state fixed effects.
- **Inference:** AKM shift-share standard errors, with clustering by battalion or brigade
  as a robustness check; randomisation inference over battalion shocks.

**Next step:** complete H1–H3, then run Stage 1 for the 33rd–35th Battalion region, and
fill in this report from `python -m src.analysis.diagnostics`.
