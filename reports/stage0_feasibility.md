# Stage 0: desk feasibility report

Date: 30 October 2026. Pilot region: Hunter and New England, NSW.

**Limits of this report.** The computing environment could not reach any archive, library
or data source (see `docs/DECISION_LOG.md`). Every finding below comes from web-search
snippets and secondary accounts. No primary document was read and no data were
collected. The verdicts are therefore provisional, and most are UNCLEAR.

## Verdicts

**0.1 Literature and novelty — UNCLEAR.** Full citations were found for Gilbert (1969),
Withers (1982), Metherell (1971), Stock (1978; 1985), Bertrand (1974), Beaumont (2013;
2018) and Levi (1997). No account of these studies mentions local war deaths,
casualties or enlistment as a variable, and none describes an estimate of the 1916→1917
change below division level. A 2016 review (Kildea) describes subdivision-level
statistical analysis as limited. Withers (1982), the closest study, reportedly used
division-level returns, but its text was not available, so the check stays UNCLEAR as the
brief requires. Details: `docs/literature/novelty.md`.

**0.2 Access and permissions — done, with gaps.** The AIF Project may not be used in bulk
without permission; a request is drafted and not sent. AWM material is available for
non-commercial research but reproduction is restricted, and whether bulk automated access
is allowed is unknown. The Trove API needs a key with a per-key rate limit; no published
figure was found, so the client defaults to 40 requests a minute. NAA, ABS and Geoscience
Australia terms were not confirmed. Code safeguards are in place: caching, throttling, a
project User-Agent, and a 50-record cap on AIF and AWM fetchers. Details:
`docs/access_terms.md`.

**0.3 Outcome data (decisive) — UNCLEAR.** Indirect evidence suggests that subdivision
returns exist: Gilbert (1969) argued they could test explanations of the vote, regional
studies worked below division level, and the official breakdown appears in the
Commonwealth Parliamentary Papers, 1917–19. However, no NSW subdivision table for either
year was seen, and it is not confirmed that civilian and soldiers' votes are separated.
This check decides the project. Details: `docs/data_sources.md`.

**0.4 Boundary stability — not run.** This needs the subdivision lists for October 1916,
May 1917 and December 1917. The crosswalk format and the aggregation code are ready.

**0.5 Treatment data — UNCLEAR, leaning PASS.** AWM Roll of Honour records give the unit,
the date and cause of death, and a "Place of Association". That is enough to place a
death and link it to a battalion, so an open source meets the minimum. The next-of-kin
address is only in scanned circulars. Enlistment counts by locality and battalion depend
on AWM Embarkation Roll access or AIF permission.

**0.6 Census denominators — partly resolved.** The 1911 Census gives age by sex by county
(Vol. II Part I). Population by town or LGA was not confirmed. Provisional plan: use
enrolment from the referendum returns as the population denominator, and county-level
census shares as coarse controls.

## Human tasks (summary; full instructions in `docs/HUMAN_TASKS.md`)

1. **H1** Allow network access to the listed archive and data hosts. *Blocking.*
2. **H2** Read Withers (1982) and record its unit, its variables and whether it models
   the change.
3. **H3** Locate the CPP statistical returns for both referendums and confirm subdivision
   detail. *Decides 0.3.*
4. **H4** Ask the AWM about bulk research access.
5. **H5** Register for a Trove API key.
6. **H6** Send the AIF Project permission request.
7. **H7** Verify facts and licences that rest on snippets.
8. **H8** Read the remaining literature.
9. **H9** Make archival judgements during Stage 1.

## Recommendation

**Do not stop, and do not start Stage 1 yet.** No check has failed. The decisive
question, whether NSW subdivision returns exist for both years, cannot be answered
without opening the Parliamentary Papers (H3), which is a bounded library task. Do H1–H3 first. If H3 confirms subdivision returns for both years, start
Stage 1. If returns exist only at division level for either year, the design as specified
fails, and a report should be written before considering alternatives such as
polling-place results printed in newspapers.
