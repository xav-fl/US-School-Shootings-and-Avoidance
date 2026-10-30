# Data provenance

Every file under `data/` must have an entry here **before** it is used. Raw files in
`data/raw/` are read-only once saved: never edit or overwrite them; write corrected
versions to `data/interim/`.

Entry format:

```
### <path>
- Source: <URL or archive reference, with page numbers>
- Accessed: <YYYY-MM-DD>
- Method: API | download | manual transcription (by whom)
- Licence / terms: <licence or terms, with link to docs/access_terms.md row>
- Validation: <for transcriptions: division-sum check result, 10% sample error rate>
- Notes:
```

## Files

**None.** As of 30 October 2026 no data file has been collected or transcribed (see
`docs/DECISION_LOG.md`, environment constraint). The directories `data/raw/`,
`data/interim/` and `data/final/` contain only placeholder `.gitkeep` files.

## Planned files (not yet created)

| Path | Source | Method |
|---|---|---|
| `data/raw/referenda/returns_1916_nsw_pilot.csv` | CPP statistical return, 1916 referendum (H3) | Manual transcription with page refs |
| `data/raw/referenda/returns_1917_nsw_pilot.csv` | CPP statistical return, 1917 referendum (H3) | Manual transcription with page refs |
| `data/raw/referenda/division_totals.csv` | Same returns, division totals | Manual transcription |
| `data/raw/referenda/pages/` | Page images of the above | Download |
| `data/raw/deaths/awm_roll_of_honour_pilot.csv` | AWM Roll of Honour (subject to H4) | API/manual |
| `data/raw/deaths/trove_first_publication.csv` | Trove API (subject to H5) | API |
| `data/raw/census/1911_vol2_part1_ages_nsw_counties.csv` | ABS 1911 Census Vol. II Pt I | Manual transcription |
| `data/raw/gazetteer/` | Geoscience Australia Composite Gazetteer | Download |
| `data/interim/subdivision_crosswalk.csv` | Derived from 1916 / May 1917 / Dec 1917 returns | Derived |

## Search log (Stage 0 desk research, 30 October 2026)

Web-search queries run (results were snippets only; no pages opened):

1. Withers 1982 conscription referenda cliometric (two queries)
2. 1916 1917 conscription referendum results subdivision NSW statistical returns
3. Bertrand Victorian country vote; Stock South Australian rural vote
4. Metherell 1971 thesis; Gilbert 1969
5. Conscription referendum voting returns by subdivision, Commonwealth Parliamentary Papers
6. Levi *Consent, Dissent, and Patriotism*; Beaumont conscription referendums
7. AIF Project terms of use
8. Trove API v3 rate limits and terms
9. NAA fact sheet 161, series A406
10. AWM Roll of Honour fields, place of association, circulars
11. 33rd–36th Battalions, recruitment areas
12. Commonwealth Electoral (War-time) Act 1917; 1917 proposal and 7,000 figure
13. 1917 proposal, 7,000 reinforcements
14. Trove newspaper subdivision results for Newcastle, Maitland, Armidale
15. 1917 NSW General Strike dates and centres
16. 1911 Census volumes by locality, LGA, age and sex

Direct fetches attempted and blocked: `api.trove.nla.gov.au`, `trove.nla.gov.au`,
`www.awm.gov.au`, `recordsearch.naa.gov.au`, `aif.adfa.edu.au` (connection test only, no
record requested), `www.aph.gov.au`, `catalogue.nla.gov.au`, `babel.hathitrust.org`,
`en.wikipedia.org`, `www.abs.gov.au`, `placenames.fsdf.org.au`, `www.naa.gov.au`.
