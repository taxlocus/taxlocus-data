# Changelog

Schema and content changes to the TaxLocus open dataset, newest first. Versions follow semver: MAJOR when a column is removed or renamed or a column's meaning changes, MINOR when columns or tables are added. Data refreshes do not change the version.

Older releases stay available as git tags in this repository: `v4.0.0` (`git checkout v4.0.0` gives the 4.0.0 files exactly as last published).

## 5.0.0 (2026-12-12)

A strictly additive release that answers the external audit of 2026-12-12 (finding codes in brackets). Nothing was removed: every 4.0.0 file, column and row is still published, each column keeps its position and meaning, and new columns are appended at the end of each file. The 4.0.0 files are tagged `v4.0.0` in this repository.

### jurisdiction_rates

- ADDED `source_checked_at` [H1]. `retrieved_at` is the date a row's source document was first loaded, and does not move when a later run finds the value unchanged, so most rows showed the initial load date (2026-05-18) although the rates were current. `source_checked_at` is the date of the most recent successful run of the owning source whose file still listed the jurisdiction at the published rate type and rate. It is blank where no retained run carries the row (rows loaded by a migration or a curated seed, or a jurisdiction the source no longer lists). `retrieved_at` is unchanged and now documented as first loaded.
- ADDED `stacking` and `includes` [C1]. Local rows are not uniformly additive: in some states one row carries the whole local rate for its location (Illinois municipalities and counties from the IDOR rate file, Missouri cities and counties, Louisiana LULSTB domiciles, California CDTFA tax areas, New Mexico GRT areas, New York, South Carolina, Tennessee, Virginia and Washington locations). Those rows are `all_in`, with `includes` saying what the rate covers; every other row is `additive`. The README gained a Combining rates section with a worked example per case.
- ADDED `source_code` and `census_fips` [H2]. `fips_code` held each source's own code (state or SST codes), not always a Census FIPS code. `source_code` carries the same value under an honest name; `census_fips` is the 5-digit county FIPS or 7-digit place GEOID only where it is checked against TIGER by code and name, and blank otherwise. `fips_code` is kept unchanged and marked deprecated.
- ADDED `place_kind` [H6] for California tax areas and New Mexico rate areas (`municipality`, `unincorporated`, `county_remainder`, `tribal`, `district`), so the places that are cities can be found. `jurisdiction_type` is unchanged.
- ADDED `status` (`current` or `retired`) and `retired_on`. A row an earlier release published that is no longer current in the corpus is kept with its last published values, marked `retired`, instead of disappearing (the first 5.0.0 publish keeps 11 Ohio SST special-district rows this way). Only published rows carry forward; a retired row stays retired unless its key becomes current again.
- Transit district rows now cite each district's official source in `source_url` [L6] (corrected in the TaxLocus corpus on 2026-12-12).

### New file: state_category_rates

- ADDED [H4]. Reduced or alternate state rates for a product category were only inside taxability `conditions` (for example Alabama's 2% grocery rate, Kansas groceries at 0% state since 2025-01-01, Utah and Virginia grocery rates, Connecticut data processing at 1%). Each stated rate is now a row with its basis (state portion or total), the local rate that adds to it, effective date and citation. Only rates the data states are included.

### state_rates

- ADDED rows for AK, DE, MT, NH and OR at rate 0, and a `note` column that marks them `no statewide sales tax` [M1]. The README says US territories are not covered.

### rate_change_frequency

- ADDED `state_window_start`, `state_window_end`, `state_window_days` and `state_annualized_change_rate` [M3]. The existing annualized rate divides every state's events by one global window; the new columns use each state's own tracking window. The old columns are kept.

### payroll_local_income_tax

- ADDED `rate_basis` [L4]: `wage_rate`, or `approximation` where the row's notes say the resident rate only approximates a tax that is not a rate on wages (Yonkers' resident surcharge).

### Documentation and integrity

- The README's as-of date and counts, the data dictionary's enum lists and the numbers in PAYROLL-COVERAGE.md are generated from the data at each publish [H3, H5, M2]; the hand-written "Data as of 2026-05-19" and "~14,000" lines are gone. Enum values are computed from the files (the 4.0.0 dictionary omitted the `drug`, `diapers` and `period` rate types already in the data). manifest.json lists each table's enum values.
- ADDED `scripts/validate.py` and `.github/workflows/validate.yml` [L1]: a dependency-free check of manifest sha256, bytes and row counts, CSV/JSON parity, unique keys and enum values, run on every push.
- ADDED this CHANGELOG.md.

## 4.0.0 (2026-11-08)

REMOVED from taxability: rows for the nine retired category codes (`digital.saas`, `digital_products.ebook`, `digital_products.music`, `digital_products.streaming`, `digital_products.video`, `food.candy_soda`, `medical.devices`, `medical.otc_drugs`, `medical.prescription_drugs`). The API has served each of them from its canonical category since 2026-08 (`software.saas`, `digital.download`, `digital.streaming`, `food.soft_drinks`, `medical.equipment`, `medical.otc`, `medical.rx`), and their own rows were no longer maintained, so some disagreed with the canonical cell. Read the canonical category's row instead. ADDED to payroll_state_pit: `supplemental_source_url` and `supplemental_note`. `supplemental_rate` is now filled only where the state's withholding guide publishes a flat supplemental rate, quoted in `supplemental_note`; values that were the top income-tax rate carried over are blank, with a note saying the state uses its regular tables or that no rate was verified. `supplemental_rate_verified` is therefore `true` on every filled row. payroll_state_suta: 2025 MI $9,000 (was the delinquent-employer $9,500) and 2025 WV $9,500 (was the 2024 $9,521). (These payroll changes were prepared as 3.1.0 and ship in 4.0.0.)

## 3.0.0 (2026-09-21)

Provenance and integrity release. ADDED to state_rates, jurisdiction_rates, nexus_thresholds, taxability: `effective_date`, `source_url`, `retrieved_at`. ADDED to jurisdiction_rates: `source_key` (the stable row key; jurisdiction names are not unique: California has 57 'Unincorporated (CDTFA tax area)' rows) and `rate_type`. ADDED to marketplace_facilitator_rules: `retrieved_at`. ADDED to payroll_local_income_tax: `source`. CHANGED MEANING: payroll `as_of` is now the source document's date or the date the value last changed/was curated; it used to be the date of the weekly run. For Ohio, `geoid` is always the 4-digit Ohio MUNI code (RITA's 3-digit member code moved to `notes`). Rows are now sorted on each table's unique key. manifest.json gained dataset_version, per-file sha256/bytes/rows and per-table last_changed. This README section is generated.

## 2.0.0 (2026-05-21)

Taxability matrix covers all 45 sales-tax states + DC.
