# Human tasks (priority order)

Last updated 30 October 2026. Tick a task by changing `[ ]` to `[x]` and adding the date
and a one-line outcome. Tasks H1–H3 decide whether the project can go ahead.

## H1. Allow network access for this project's data sources — BLOCKING
- [ ] The cloud environment's network policy blocked every data source, so no data could
  be collected. In the environment settings (session title bar → cloud environment →
  Edit → Network access; steps at
  https://code.claude.com/docs/en/cloud-environments#network-access), add these hosts
  under **Allowed domains**, keeping "Allow package managers" ticked:
  - `api.trove.nla.gov.au`, `trove.nla.gov.au`
  - `www.awm.gov.au`
  - `recordsearch.naa.gov.au`, `www.naa.gov.au`
  - `www.ausstats.abs.gov.au`, `www.abs.gov.au`
  - `placenames.fsdf.org.au`, `data.gov.au`, `ecat.ga.gov.au`
  - `babel.hathitrust.org`, `www.aph.gov.au`, `parlinfo.aph.gov.au`
  - `catalogue.nla.gov.au`, `nla.gov.au`
  - `www.legislation.gov.au`, `en.wikipedia.org` (fact checks)
- Do **not** add `aif.adfa.edu.au` unless permission (H2) has been granted.

## H2. Read Withers (1982) — top literature task (kill check 0.1 is UNCLEAR until done)
- [ ] Obtain Withers, G. (1982), "The 1916–1917 conscription referenda: a cliometric
  re-appraisal", *Historical Studies* 20(78) (Taylor & Francis; through a university
  library). Record in `docs/literature/novelty.md`:
  1. the correct page range (sources give 36–47, 38–46 and 38–48);
  2. the unit of analysis (division, subdivision or other) and the number of units;
  3. every independent variable — in particular, **does any casualty, death, wounded or
     enlistment variable appear?**;
  4. whether the dependent variable is the 1916 vote, the 1917 vote, or the **change**;
  5. the source of the voting data (look for a CPP reference: it tells us where
     subdivision returns are);
  6. any statement that subdivision data exist or do not exist.
- If Withers estimates an effect of local deaths on the change **below division level**,
  kill check 0.1 FAILS: tell Claude, and stop.

## H3. Confirm subdivision-level referendum returns exist for both years — decides kill check 0.3
- [ ] Find the official statistical returns for the 1916 referendum and the 1917
  referendum (Commonwealth Parliamentary Papers, 1914–17 and 1917–19 sessions). Try:
  Parliament of Australia library (ParlInfo, "Parliamentary Papers"), HathiTrust,
  Trove digitised books, or the State Library of NSW.
- For each year, record in `docs/data_sources.md`:
  - the exact paper number, volume and page numbers;
  - whether NSW results are given **by subdivision** (or only by division);
  - whether civilian and soldiers' votes are separated;
  - whether enrolment and informal votes are given by subdivision;
  - for the divisions of Newcastle, Hunter and New England, the number of subdivisions.
- Save page images or PDFs to `data/raw/referenda/` (do not edit them) and log them in
  `data/PROVENANCE.md`.
- If either year is division-level only, kill check 0.3 FAILS. Then search Trove for
  newspaper reports by subdivision or polling place (e.g. *Newcastle Morning Herald*,
  *Maitland Daily Mercury*, *Armidale Express*, *Northern Daily Leader*,
  22 Dec 1917–15 Jan 1918 and 30 Oct–20 Nov 1916) before declaring failure.

## H4. Ask the AWM about research access to the Roll of Honour and Embarkation Rolls
- [ ] Email the AWM (research centre enquiry form) asking whether automated retrieval
  of Roll of Honour and Embarkation Roll records (name, number, unit, date of death,
  place of association, address, next of kin) is permitted for non-commercial research
  at a throttled rate, or whether a data extract is available. Record the reply in
  `docs/permissions/awm_bulk_access.md` with `status: granted` or `status: refused`.

## H5. Register for a Trove API key
- [ ] Apply at trove.nla.gov.au (Trove account → API keys). State: academic research;
  newspaper searches for referendum results and casualty lists, 1915–1918; requested rate
  e.g. 60 calls/minute. Accept the Trove API Terms of Use. Record the approved rate in
  `docs/access_terms.md`. Store the key as `TROVE_API_KEY` in the environment's
  secrets, **not** in the repository.

## H6. Send the AIF Project permission request
- [ ] Complete and send `docs/permissions/aif_request_draft.md`. Record the reply in
  `docs/permissions/aif_permission.md`.

## H7. Verify facts and terms that rest on search snippets
- [ ] Confirm battle dates in the window against the AWM or Bean's Official History.
- [ ] Confirm whether the 1917 proposal's trigger was 7,000 a month (see
  `docs/literature/background_facts.md`).
- [ ] Confirm NSW totals for 1917 from the official return.
- [ ] Confirm licences: ABS historical census PDFs; Geoscience Australia Composite
  Gazetteer; NAA RecordSearch terms on automated access.
- [ ] Locate the 1911 Census table of population by town / LGA for NSW (likely Vol. I).

## H8. Remaining literature (paywalled or theses)
- [ ] Gilbert (1969), *Historical Studies* 14(53): 54–72 — record the unit of analysis and
  the source of subdivision returns he refers to.
- [ ] Metherell (1971, Sydney PhD) — confirm whether this is the same as the "Monash BA
  (Hons)" thesis cited elsewhere; unit; any casualty or enlistment variables.
- [ ] Stock (1985) *Historical Studies* 21(84) and the 1978 thesis — unit (subdivision?
  polling place?); variables; any enlistment/casualty variables.
- [ ] Bertrand (1974) *Labour History* 26 — unit; whether the 1916–1917 change is
  analysed; any casualty or enlistment discussion.
- [ ] Beaumont, *Broken Nation* (2013), chapters on 1916 and 1917 — any quantitative
  claims about bereavement and the vote.
- [ ] Levi (1997), *Consent, Dissent, and Patriotism* — check whether there is an
  Australian chapter and whether it uses sub-national data.
- [ ] Kildea (2016) — copy its list of quantitative studies into `novelty.md`.

## H9. Archival judgements (later, during Stage 1)
- [ ] Review fuzzy matches flagged "review" or "ambiguous" in
  `data/interim/match_review.csv`.
- [ ] Decide crosswalk cases where a subdivision changed between 1916 and 1917.
