# Data availability: outcome, boundaries, treatment and census (Stages 0.3–0.6)

Checked 30 October 2026 from web-search results only. No source could be opened directly.

## 0.3 Outcome: subdivision-level civilian results

| Search step (brief's order) | What was found | Level | Both years? |
|---|---|---|---|
| 1. Commonwealth Parliamentary Papers (CPP) | APH *Papers on Parliament* no. 67 (Frame) cites a breakdown of the vote published in CPP **1917–19** (volume number cut off in the snippet). Not seen | Unknown | Unknown |
| 2. NAA (fact sheet 161) | Series **A406**: E1916/3585 (1916 referendum, ballot paper samples), E1918/3755 (1917 military service referendum forms and posters), E1918/2092 (1917 miscellaneous referendum). None of the descriptions mentions results by subdivision | Unknown | — |
| 3. Trove newspapers | Search results include Trove pages headed "THE 1916 REFERENDUM" with "detailed results" (page 8609600; possibly about 1917). No subdivision table was confirmed for Newcastle, Maitland or Armidale | Possibly polling place | Unknown |
| Indirect evidence | Gilbert (1969) argued that subdivision returns can test explanations of the result, which suggests they existed for at least one vote. Kildea (2016) says analysis at subdivision level is "limited", not impossible. Bertrand (1974) and Stock (1978/1985) studied areas below the division | Subdivision (inferred) | Unknown |

**What is needed to decide 0.3** (human task H3): open the CPP statistical returns for
both referendums (1914–17 and 1917–19 volumes) and check whether they tabulate NSW
results by subdivision, separately for civilian and soldiers' votes. Federal statistical
returns of this period usually reported results by subdivision within each division; if
the referendum returns follow the same form, 0.3 will pass. That is an expectation, not
a finding.

**Pilot divisions.** The Hunter and New England region fell mainly in the federal
divisions of **Newcastle**, **Hunter** and **New England**, with parts possibly in
**Gwydir** and **Robertson**. The list of subdivisions in each division (1916 and 1917)
must come from the returns themselves or from the electoral rolls.

## 0.4 Boundary stability

Not assessed. The May 1917 federal election returns and the 1916 and 1917 referendum
returns must be compared subdivision by subdivision. The crosswalk will be built in
`data/interim/subdivision_crosswalk.csv` (columns: division, subdivision_1916,
subdivision_1917, unit_id, change_type, source). `src/build/outcome.py` already
aggregates counts to `unit_id`, so split or merged subdivisions are handled once the
crosswalk exists.

## 0.5 Treatment: deaths and enlistments

**AWM Roll of Honour** (from individual record pages shown in search results):
- Fields: name, service number, rank, unit, date of death, cause of death (e.g. killed in
  action, died of wounds, died of illness), cemetery or memorial, **"Place of
  Association"** (e.g. "Mendooran, New South Wales, Australia"), source (AWM145 Roll of
  Honour cards).
- Many records link a scanned **Roll of Honour circular** (AWM131), the form completed by
  next of kin. Circulars typically record the soldier's address, the next of kin and
  their address, birthplace and occupation, but they are images, not data fields.
- No bulk download was found.

Assessment: the Roll of Honour gives **unit** and a **locatable place** (place of
association) for each death, which meets the minimum for kill check 0.5. It does **not**
give the next-of-kin address as a field; that would come from circulars (images, with
reuse restrictions) or the AIF Project. Whether automated collection is permitted is
unresolved (H4).

**Enlistments by locality and battalion.** Candidate open sources (descriptions below
are from prior knowledge and were not re-checked in this session):
- AWM **Embarkation Rolls** (AWM8 unit embarkation nominal rolls): name, number, unit,
  address, next of kin, enlistment date. These give soldier address and unit for every
  embarking man, so they could support enlistment counts by locality and battalion. Terms
  and bulk access are unknown (same as H4).
- NAA **B2455** service records: complete but digitised as images; transcription at
  scale is not feasible for a pilot.
- The AIF Project: has the needed fields in structured form, but requires permission.

Status: **dependent on AWM bulk access or AIF permission.**

## 0.6 Census denominators

From ABS-hosted 1911 Census PDFs in search results:
- **Vol. II, Part I "Ages"**: males and females by five-year age group **for each
  county**. This is the finest age-by-sex level found. Men aged 18–44 can be approximated
  from the 15–19 to 40–44 groups (18–19 must be interpolated).
- **Vol. II, Part II "Birthplaces"** and **Part VI "Religions"**: likely state and county
  level (not opened).
- Population by town or local government area was **not confirmed**. Vol. I is the most
  likely location. The 1933 Census has an NSW LGA analysis volume; the 1911 equivalent
  needs checking (H7).

Mapping to subdivisions: counties and LGAs do not nest in subdivisions. Population per
subdivision would need either (a) enrolment from the referendum returns as the
denominator (available in both years, and close to the adult population), or (b) areal
or locality-based apportionment of county figures. Option (a) is simpler and should be
the default; census shares (age, religion, birthplace) would then be apportioned from
counties, which is coarse.
