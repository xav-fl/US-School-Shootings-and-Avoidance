# Access terms and automated-access status (Stage 0.2)

Checked 30 October 2026. **None of these sites could be opened from the computing
environment**: the network policy blocked every host except package registries.
Statements below come from web-search snippets or, where marked, from prior general
knowledge that was **not re-verified**. No source has been accessed by automated means.
Until a row is marked "Verified", treat automated access as **not permitted**.

| Source | Terms found | Automated access | Status |
|---|---|---|---|
| **AIF Project** (UNSW Canberra) | Brief: records may not be reproduced without permission. Search did not surface the project's own terms page. UNSW Canberra Special Collections asks that it be acknowledged as custodian and that further re-use get permission | **Not permitted** in bulk. Up to 50 records may be viewed by hand to document structure (`src/collect/awm.py::aif_fetcher` enforces the cap) | Permission request drafted: `docs/permissions/aif_request_draft.md` (H6) |
| **AWM Roll of Honour** | AWM collection pages for Roll of Honour circulars (AWM131) are marked copyright-restricted: personal, non-commercial research and study use only; reproduction needs the copyright holder's permission. No bulk export was found | **Unclear.** Not assumed permitted. Fetcher capped at 50 records until `docs/permissions/awm_bulk_access.md` records consent | Human task H4: ask the AWM about bulk or API access for research |
| **Trove** (NLA) and **Trove API v3** | Ongoing use requires an API key; use of the API means accepting the Trove API Terms of Use. Key applications state the call rate needed; approved keys show their rate in the Trove account. Key in the `X-API-KEY` header. Third-party guides: per-key limits, HTTP 429 when exceeded. A GLAM Workbench post notes that the NLA has changed terms and may cancel keys | **Permitted with a key**, within the key's rate | Human task H5: register for a key. Endpoints below |
| **NAA RecordSearch** | Not checked (no search result on terms) | Unknown; assume manual only | H7 |
| **ABS historical census publications** (1911) | PDFs are hosted on ausstats.abs.gov.au. ABS content is generally released under CC BY 4.0 (prior knowledge, not re-verified) | Single PDF downloads are low-volume and almost certainly fine; confirm licence | H7 |
| **Geoscience Australia Gazetteer** (Composite Gazetteer of Australia) | Believed CC BY 4.0, with a bulk download (prior knowledge, not re-verified) | Bulk download, not scraping | H7 |
| **HathiTrust / Parliament of Australia library** (Parliamentary Papers) | Not checked | Manual | — |

## Trove API v3: endpoints used by `src/collect/trove.py`

| Endpoint | Use |
|---|---|
| `GET https://api.trove.nla.gov.au/v3/result?category=newspaper&q=…` | Search newspaper articles; parameters `l-state`, `sortby=dateasc`, `n` (page size), `s` (cursor), `reclevel=full`, `encoding=json` |
| `GET https://api.trove.nla.gov.au/v3/newspaper/{id}` | Single article, with `include=articletext` for OCR text |
| Date filter | Solr-style range inside `q`: `date:[1917-01-01T00:00:00Z TO 1917-12-19T00:00:00Z]` |

**Rate limit.** No published per-minute figure was found. The client defaults to one
request every 1.5 seconds (40 per minute) and caches every response. Set
`TROVE_MIN_INTERVAL` to match the rate shown in the key holder's Trove account.
These endpoint details follow the GLAM Workbench guide and the Trove "Using the API" page
as summarised in search results; confirm against the live documentation when a key is
issued.
