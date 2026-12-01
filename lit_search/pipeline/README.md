# Citing-papers review pipeline

Scripts used to content-review `../marvel_citing_papers.tsv` — locating each
paper's MARVEL input transitions and empirical energy levels and recording where
they live. **Nothing here downloads spectroscopic data**; it fetches metadata,
probes supplementary-material assets, and reads open-access PDFs of the papers
themselves.

All three tiers are reviewed: high (1-137), medium (138-204) and low (205-309),
plus extra ranks 310+ from `wos_union.py` (see "Seeds and Web of Science" below).
Every row now has a verdict. Rank 227 (HOCl) is resolved: a MARVEL update, SI
`mmc1.zip` = transitions + energy levels of both isotopologues.

**Tomsk RITZ scope (Marco, 2026-12-01).** The Tomsk critical evaluations invert
measured lines with Tashkun's RITZ code, not MARVEL. They are keeps with
`method = ritz`, recorded for completeness only: their data are not downloaded and
not loaded into the database for now, so rows without links carry
`data_status = not_chased`. Ranks: 19 (16OD), 35 (16O3), 132 (12C16O), 134 (HD18O),
185 and 264 (14N16O). Rank 15 (HD17O/HD18O, Mikhailenko 2025) stays a MARVEL
keep, `pending`, until its method is confirmed. Rank 34 (HD17O, Sinitsa 2024) is
dropped as `measurement_source`: upper levels from new lines plus known lower
levels, no network inversion.

**Student cross-check flags (Marco, 2026-12-01).** Rank 83 (Tobias 2020 SNAPS
H2-16O) is a keep, same method as 233/242, SI `MOESM3` .rar. Rank 309
(Furtenbacher & Csaszar 2008 frequency standards) is a MARVEL keep, `pending` on
its data link. Rank 179 (Markus 2019 H3+) stays dropped.

Medium needed no browser sweep: the API pass plus `pdfscan.py` settled all 67 rows.
It kept 1 (rank 144, H216O reassessment) and dropped 66 — mostly PES/line-list,
ab initio, derived-use and measurement-source papers that cite MARVEL without
running it.

Low was a shallow title/abstract pass: 100 of 105 rows dropped, 3 kept, 2 left
unresolved. One new drop reason was needed - `off_topic` (7 rows), for citations that
are simply noise (energy harvesting, vascular imaging, a diode pump). The rest:
measurement_source 26, method_paper 24, aggregator 14, ab_initio 12, derived_use 6,
non_marvel_method 5, pes_linelist 2, preprint_dup 2, linelist_only 2. The tier is
dominated by reviews, database papers and Landolt-Bornstein tables.

The three keeps all came from rows whose titles hide a network inversion, so they
needed the abstract rather than the title: 294 (ketene, 3194 validated transitions
from 12 references inverted to 1722 levels) and the two SNAPS papers, 233 (H2-16O
(200) parent) and 242 (H2-18O pure rotational energies). The rule settled here:
**a network inversion of measured lines is a keep**, even when the paper also
reports its own new measurements - what disqualifies a paper is inverting
something other than measured transitions. All three now have confirmed data
links and are merged: 294 (AIP SI zip = MARVEL input transitions + MARVEL energy
levels), 233 (T&F figshare 10.6084/m9.figshare.19355000, tables S1-S5) and 242
(AIP SI zip, NICE-OHMS transitions + relative energies).

## 2026-12-01 pass: cross-check against the student list (MARVEL_studies_ZZ.xlsx)

Verdicts changed after reading each paper's text and SI listing:

| rank | paper | was | now | evidence |
|---|---|---|---|---|
| 4 | NH2D/ND2H 2026 (stag462) | linelist_only | keep | "we invert a network of 6139 experimental transitions to derive 1788 empirical energy levels"; MARVEL transitions file in the SI zip |
| 7 | OH 2026 (h853-qnjt) | ab_initio | keep | updated MARVEL (B revised, D added); SI rar = transitions, energy levels, FCFs, line lists |
| 44 | H3+ 2023 (stad050) | linelist_only | keep | Data Availability: updated MARVEL input files + output energy levels in the SI |
| 50 | CH+ 2023 (stad3909) | linelist_only | keep | Data Availability: 12CH+ MARVEL transitions and energies in the SI |
| 62 | VO 2022 (Qu) | keep | derived_use | fits a Duo model to the 22BoHaHo MARVEL levels; SI = Duo input only |
| 95 | BeH 2018 | derived_use | keep (`trans`) | MARVEL (online) inversion for BeH/BeD/BeT; only the input transitions are located (ReSpecTh OSF) |
| 153 | HDS 2023 | measurement_source | keep, `pending` | abstract: MARVEL procedure on new + literature lines; AIP SI unreachable |
| 173 | CP 2020 (JQSRT) | linelist_only | keep | SI mmc1.zip = `Collected MARVEL wavenumbers.txt` + `MARVEL energy levels.txt` |
| 244 | PN 2021 (CPL) | ab_initio | keep | SI = `MARVEL energy levels.txt`, `MARVEL.txt`, `MARVEL_Total.txt` |

`data_status` gains one value, `trans`: MARVEL input transitions located, MARVEL
levels not. `method` gains `network` for graph inversions of measured lines that do
not use the MARVEL code (ranks 335, 336; both `pending`).

Sources that unblocked papers the browser could not reach:

- **ReSpecTh OSF** (`https://osf.io/nbmzv`, `Spectroscopy/Spectroscopic_Datasets.zip`
  + an index PDF). One folder per dataset with transitions and, where available,
  energy levels: AlH, BeH, C2, C2H2, CaOH, CH, CN, CP, H2CCO, H2CO, water
  (IUPAC/W2020/W2024), H2S, H3+, HOCl, NH, NH3, NO, O2, OH, PN, SO2, TiO, ZrO.
  The zip's member list can be read with HTTP range requests on its central
  directory, without downloading the data.
- **ELTE EDIT** (`edit.elte.hu`) is DSpace 7; the handles no longer 404. The REST
  API lists an item's files: `https://edit.elte.hu/server/api/core/items/<uuid>/bundles?embed=bitstreams`
  (the uuid is where `hdl.handle.net/10831/<n>` redirects). Accepted manuscripts
  of 233 and 242 came from there.
- **AIP**: `pubs.aip.org` answers 403, but
  `https://aipp.silverchair-cdn.com/article-minimal/<article id>` (the id is the
  number after the page in the Crossref resource URL) serves the abstract,
  references, the SI zip URL and, for open-access papers, the body.
- **Elsevier full-text API** (`C:\Code\MARVEL_pipeline\literature\crawler.py`
  `els()`, UCL IP) returns the body and the `ce:e-component` SI captions, so
  `mmc` files stop being opaque.
- **OUP**: plain HTTP is blocked, but a WebFetch-based reader got the article text
  and SI filenames.

`pdfscan.py` now takes an optional rank range (`python pdfscan.py 205 309`), like
`digest.py`, so a few rows can be chased without refetching every cached PDF.

## Running a tier

The worklist is the **original** 9-column file
(`rank doi year first_author title molecules_mentioned has_marvel_data_guess
data_location notes`), which `../marvel_citing_papers.tsv` no longer is — it now
holds the rewritten output schema. Recover the worklist from git:

```sh
git log --oneline -- ../marvel_citing_papers.tsv    # find a pre-rewrite commit
git show <rev>:lit_search/marvel_citing_papers.tsv > worklist.tsv
```

Then, in order:

```sh
python bibmap.py                       # DOI -> ExoMol key map over C:\Code\bib\**\*.bib
python harvest.py worklist.tsv medium  # Crossref + Unpaywall + Zenodo + SI asset probes
python digest.py > digest.txt          # compact per-row digest for reading
python pdfscan.py > pdfscan.txt        # OA PDFs -> Data Availability / SI statements
# ... record verdicts in decisions.py, browser-sweep results in sweep.py ...
python build_tsv.py 138 204 medium_tier_rows.tsv   # rows for that rank range + needs-browser list
```

On Windows run with `PYTHONIOENCODING=utf-8`; the console codepage cannot print
the unicode in titles and abstracts.

`build_tsv.py` emits a tier fragment (rank range + output name as argv, default
`1 137 high_tier_rows.tsv`); the 3-line header lives in
`../marvel_citing_papers.tsv`, and kept rows are merged into it by hand in the
molecules A-Z / year-newest-first order.

`harvest.py` and `pdfscan.py` are resumable — both skip rows already cached, so
re-running after an interruption is cheap. Everything they write is gitignored.

## The two hand-maintained files

- **`decisions.py`** — one verdict per rank: keep, or drop with a reason.
  This is the judgment record; the rest of the pipeline is mechanical.
- **`sweep.py`** — results of the batched browser pass over rows whose
  supplementary listings the APIs cannot reach.

Both are keyed by the worklist `rank`. `decisions.py` covers ranks 1-345 (less
264);
`sweep.py` holds the high tier only (medium needed no sweep).

## What worked, and what to reach for first

Fetching the OA PDF and grepping its Data Availability / Supporting Information
section answered the keep/drop question far more often than any metadata API
did — 63 PDFs cut a 137-row browser sweep down to 43. Run `pdfscan.py` before
reaching for the browser.

Publisher-specific notes, learned the hard way on the high tier:

| Publisher | Supplementary material |
|---|---|
| Elsevier | `ars.els-cdn.com/content/image/1-s2.0-<PII>-mmcN.<ext>` is HEAD-probeable, no browser needed — but captions are invisible, so filenames stay opaque |
| IOP / AAS | best case: MARVEL files published as machine-readable tables with clean per-table `_ascii.txt` URLs |
| RSC | clean `article-supplement/<id>/txt/<art>N_suppl/` URLs, but only on the `pubs.rsc.org/cp/article/...` page, never on `articlelanding` |
| ACS | per-file URLs |
| OUP | asset URLs are tokenised; link to the article page + `#supplementary-data`, and read the filename and caption from the DOM |
| Wiley, AIP | a single zip |
| Springer | `static-content.springer.com/esm/art%3A<doi>/MediaObjects/<art>_MOESMn_ESM.<ext>` is guessable and probeable |

OUP, ScienceDirect, IOP and RSC bot-block plain HTTP. Those are **bot-blocks,
not paywalls** — the browser pass exists to get past the blocking, not to buy
access.

`exomol.com` does not host `.marvel` files (checked via the site and its JSON
API). MARVELonline (`kkrk.chem.elte.hu/marvelonline/`) is live but login-gated,
so it is a manual-chase resource, never a recorded data link.

## Seeds and Web of Science

The first harvest (`../README.md`) used three OpenAlex seeds. `wos_union.py` adds
the fourth, MARVEL IV (Arendas et al. 2024, 10.1038/s41598-023-46665-0,
OpenAlex `W4390670550`), re-fetches all four citing sets, and unions them with any
Web of Science exports by DOI (WoS UT, then title + year, for works without a DOI):

```sh
python wos_union.py [savedrecs.txt|savedrecs.bib ...]   # -> extra_worklist.tsv, ranks 310+
python harvest.py extra_worklist.tsv extra
python digest.py 310 999
# verdicts in decisions.py, links in sweep.py, then build_tsv.py 1 999 <out>
python wos_union.py --selftest                           # parser check
```

Works already in `worklist.tsv` or `extra_worklist.tsv` are skipped; existing
ranks never change. `extra_worklist.tsv` is tracked (it holds ranks no other file
does); `worklist.tsv` is still recovered from git.

**WoS input.** WoS cannot be queried from here: there is no Clarivate API key.
The WoS Starter API needs one (`X-ApiKey`, developer.clarivate.com, UCL
subscription), and whether the Starter tier exposes citing-record
lists is unverified without a key. So WoS comes in as an export: WoS Core Collection
via UCL, search `DO=(<seed DOI>)`, "Citing articles", Export, "Tab delimited file"
(columns DI, UT, PY, AU, TI; UTF-8 or UTF-16) or "BibTeX". The 25 Nov 2026
student search (four seeds, 474 records, 284 unique) exists only as the screening
sheet of `../MARVEL_studies_ZZ.xlsx`; it is transcribed in WoS column layout as
`wos_zz_20261125.tsv` (DOI from the sheet, UT from its WoS record link, plus the
student's screening decision).

**Result (2026-12-01).** 810 records read (four OpenAlex citing sets + the WoS
sheet), 35 new works, ranks 310-344; rank 345 (TiO 2019, stz1818) was added by
hand from the student's Studies sheet, being in neither citing set. MARVEL IV
itself contributes one new work, the ExoMol CO2 line lists (staf2135,
derived_use); its other citer is rank 18. Of the 36: 3 keeps merged (HCN 2026,
NO+ 2026, TiO 2019), 3 keeps `pending` (335 arXiv graph inversion of unassigned
H2O Lamb dips, 336 H2 network of measured intervals, 337 SSRN OCS MARVEL
preprint), 30 drops. By source: 23 came from the OpenAlex re-harvest alone (mostly
theses and proceedings now indexed, plus citers published since 27 Aug 2026), 8
from both OpenAlex and the WoS sheet (incl. the HCN and NO+ keeps), and 4 from the
WoS sheet alone (ranks 341-344, all drops). So WoS adds little beyond a fresh
OpenAlex harvest, but it is the cross-check that showed this.
