# TaxLocus Open Sales-Tax Dataset

[![Taxlocus MCP server](https://mcprush.com/badge/taxlocus-mcp/card.svg)](https://mcprush.com/to/taxlocus-mcp?ref=badge)

Free, weekly-updated US sales-tax **rate tables**: the flat data behind
[TaxLocus](https://taxlocus.com), released as an open dataset for the community.
The section between the GENERATED markers below is rewritten by the exporter on
every publish, so its counts and dates always match the files.

<!-- BEGIN GENERATED: data-dictionary (db/seeds/export_open_data.py) -->

**Data as of 2027-01-01** (newest change in the data) · generated 2026-12-22 · dataset version 5.0.0 · updated regularly from the live TaxLocus corpus.

## What this is

A flat snapshot of US sales-tax rates and rules. Every count below is computed from the files at publish time.

- **State base rates**: 51 rows: 51 jurisdictions with a statewide sales tax (the states that have one, plus DC) and 0 without one (none), listed at 0. US territories are not covered.
- **Local jurisdiction rates**: 19,002 rate rows for 15,080 jurisdictions in 37 states (borough, city, county, parish, special_district, transit), plus 20 retired rows kept from earlier releases.
- **Reduced and alternate state rates by category**: 80 rows.
- **Economic-nexus thresholds**: 47 rows.
- **Taxability matrix**: 1,703 rows, 51 states x 34 product categories.
- **Marketplace-facilitator rules**, **filing-form line maps**, an observed **rate-change frequency** summary, and **payroll-tax** reference tables (3,757 local income tax rows; see [`PAYROLL-COVERAGE.md`](PAYROLL-COVERAGE.md)).

Both **CSV** and **JSON** are provided for every table, in [`data/`](data/).

## Combining rates

The tax at an address is the state rate plus the local rows that apply there. Which rows apply depends on the address's location, which this dataset does not resolve (that is the paid API). Once you know the rows, `stacking` says how to combine them:

- `additive`: add the row. In most states the county, city, transit and special district rates are separate taxes that sum.
- `all_in`: the row already carries the whole general local rate for its location. Use it alone: do not add the county or city row for the same place. `includes` says what it covers. Rows of that state still marked `additive` (for example Missouri and Tennessee special districts) add on top.

Worked examples. The `all_in` lines are taken from this release; the `additive` lines use illustrative numbers.

- Additive (illustrative): an address in a city in an additive state with a 6% state rate, a 1% county row and a 1.5% city row owes 6% + 1% + 1.5% = 8.5%.
- Additive on top of all-in (illustrative): a Missouri address inside a community improvement district owes the 4.225% state rate + the city's `all_in` row + the district's `additive` row. The county row is not added.
- All-in, CA: `Lancaster (CDTFA tax area)` (special_district, `CA-TAC-19093D680000`) has `rate` 0.045. With the 7.25% state rate the total is 7.25% + 4.5% = 11.75%. Do not add a county or city row.
- All-in, IL: `Calumet City` (city, `IL-P-calumetcity`) has `rate` 0.05. With the 6.25% state rate the total is 6.25% + 5% = 11.25%. Do not add a county or city row.
- All-in, LA: `Jonesville Sales` (city, `LA-1301`) has `rate` 0.07. With the 5% state rate the total is 5% + 7% = 12%. Do not add a county or city row.
- All-in, MO: `Pine Lawn` (city, `MO-P-57800-189`) has `rate` 0.07263. With the 4.225% state rate the total is 4.225% + 7.263% = 11.488%. Do not add a county or city row.
- All-in, NM: `Taos Ski Valley` (special_district, `NM-20-430`) has `rate` 0.045625. With the 4.875% state rate the total is 4.875% + 4.5625% = 9.4375%. Do not add a county or city row.
- All-in, NY: `Yonkers` (city, `NY-P-yonkers`) has `rate` 0.04875. With the 4% state rate the total is 4% + 4.875% = 8.875%. Do not add a county or city row.
- All-in, SC: `Myrtle Beach` (city, `SC-P-myrtlebeach`) has `rate` 0.03. With the 6% state rate the total is 6% + 3% = 9%. Do not add a county or city row.
- All-in, TN: `Adams` (city, `TN-P-00200`) has `rate` 0.0275. With the 7% state rate the total is 7% + 2.75% = 9.75%. Do not add a county or city row.
- All-in, VA: `James City County` (county, `VA-C-095`) has `rate` 0.017. With the 5.3% state rate the total is 5.3% + 1.7% = 7%. Do not add a county or city row.
- All-in, WA: `Edmonds` (city, `WA-P-20750`) has `rate` 0.042. With the 6.5% state rate the total is 6.5% + 4.2% = 10.7%. Do not add a county or city row.

Texas: besides city, county, transit and special-district rows, the Comptroller publishes combined areas (`TX-6...` keys, `jurisdiction_type` `city`, `stacking` `additive`). Where a special district overlaps a city and the two would exceed the 2% local cap, the combined area carries one rate for the city and district together: inside it, add the combined-area row to the county and transit rows, and do not add the city row or the district it absorbed.

Rows with `status` `retired` were published by an earlier release and are no longer current; they are kept, with the date in `retired_on`, so history is not lost. Use only `current` rows for today's rate.

Reduced state rates for some categories (groceries, drugs, digital goods) are in `state_category_rates`: `rate_basis` says whether the local rate adds to them.

## Files and schema

**Dataset version 5.0.0** · generated 2026-12-22 · newest change in the data: 2027-01-01 · updated regularly.

Every table is published as `<table>.csv` and `<table>.json`. `manifest.json` lists each file's sha256, byte size and row count, and each table's key, columns, enum values and `last_changed`. `scripts/validate.py` checks the files against it.

| table | rows | last changed | unique row key |
|-------|-----:|--------------|----------------|
| [`state_rates`](#state_rates) | 51 | 2026-12-17 | `state` |
| [`jurisdiction_rates`](#jurisdiction_rates) | 19,022 | 2026-12-22 | `source_key`, `rate_type` |
| [`nexus_thresholds`](#nexus_thresholds) | 47 | 2026-11-18 | `state` |
| [`taxability`](#taxability) | 1,703 | 2026-12-21 | `state`, `category` |
| [`state_category_rates`](#state_category_rates) | 80 | 2026-12-21 | `state`, `category`, `buyer` |
| [`marketplace_facilitator_rules`](#marketplace_facilitator_rules) | 47 | 2026-10-30 | `state` |
| [`rate_change_frequency`](#rate_change_frequency) | 26 | 2026-12-22 | `state` |
| [`filing_forms`](#filing_forms) | 46 | 2026-11-09 | `state_code` |
| [`payroll_federal_rates`](#payroll_federal_rates) | 4 | 2026-11-09 | `year` |
| [`payroll_state_pit`](#payroll_state_pit) | 110 | 2026-11-09 | `year`, `state` |
| [`payroll_state_suta`](#payroll_state_suta) | 121 | 2026-11-18 | `year`, `state` |
| [`payroll_local_income_tax`](#payroll_local_income_tax) | 3,757 | 2027-01-01 | `year`, `state`, `jurisdiction_type`, `jurisdiction_name` |
| [`payroll_reciprocity`](#payroll_reciprocity) | 30 | 2026-09-28 | `state_a`, `state_b` |

### `state_rates`

Statewide base rates: 51 rows.

Covers the 50 states and DC. US territories (Puerto Rico, Guam, the US Virgin Islands and others) are not covered.

| column | description |
|--------|-------------|
| `state` | 2-letter state code |
| `rate` | statewide base sales-tax rate (decimal, e.g. `0.0625`); `0` with a `note` for a state without a statewide sales tax |
| `effective_date` | date this value took effect (start of its validity period) |
| `source_url` | the state's own document or file the value was taken from (may be blank for baseline-curated rows) |
| `retrieved_at` | date TaxLocus first retrieved that source document and loaded this value. It does NOT move when a later run finds the value unchanged; see `source_checked_at` on jurisdiction_rates |
| `note` | `no statewide sales tax` on the rows for states without one (added in 5.0.0; their provenance columns are blank); blank otherwise |

### `jurisdiction_rates`

Local jurisdiction rates: 19,022 rows.

| column | description |
|--------|-------------|
| `state` | 2-letter state code |
| `jurisdiction_type` | kind of jurisdiction as the source models it; a CDTFA tax area (CA) and a TRD rate area (NM) are `special_district`, see `place_kind`. Values in this release: `borough`, `city`, `county`, `parish`, `special_district`, `transit` |
| `name` | jurisdiction name, NOT unique within a state; use `source_key` |
| `fips_code` | DEPRECATED in 5.0.0, removed no earlier than 6.0.0: use `source_code` (same value) or `census_fips`. Despite its name it holds the source's own code (a state or SST code), which is a Census code only for some states (may be blank) |
| `rate` | local rate for the jurisdiction (decimal). Whether it adds to other local rows is in `stacking` |
| `source_key` | stable identifier of the jurisdiction in its source (e.g. the CDTFA tax-area or Texas Comptroller code). With `rate_type`, the unique row key. |
| `rate_type` | `sales` is the general rate; each other value is the local rate on one product group (for example `food`) where it differs from `sales`; see state_category_rates for the state side. Values in this release: `diapers`, `drug`, `food`, `period`, `sales` |
| `effective_date` | date this value took effect (start of its validity period) |
| `source_url` | the state's own document or file the value was taken from (may be blank for baseline-curated rows) |
| `retrieved_at` | date TaxLocus first retrieved that source document and loaded this value. It does NOT move when a later run finds the value unchanged; see `source_checked_at` on jurisdiction_rates |
| `source_checked_at` | date of the most recent successful (promoted) run of the source that owns this row whose file still listed this jurisdiction, rate type and rate. Blank when no retained run carries the row: rows loaded by a migration or a curated seed, or a jurisdiction the source no longer lists. TaxLocus keeps the last few runs per source |
| `source_code` | the source's own code for the jurisdiction (a state or SST code; the value `fips_code` has always held). May be blank |
| `census_fips` | Census code where it is checked: 5-digit county FIPS for a county, parish or borough row (the county the row covers, in whole or the part outside cities) whose code or name matches the TIGER county; 7-digit place GEOID for a city whose source key is the Census place FIPS joined to the TIGER place layer. Blank otherwise; never guessed |
| `stacking` | `additive`: add this row to the other local rows at the location. `all_in`: this row already carries the whole general local rate for its location; do not add the county or city row to it (see Combining rates in the README). Values in this release: `additive`, `all_in` |
| `includes` | for an `all_in` row, what its rate already includes; blank for `additive` rows |
| `place_kind` | for CA tax areas and NM rate areas: `municipality`, `unincorporated`, `county_remainder`, `tribal` or `district`, derived from the source's names and codes where reliable; blank otherwise. Values in this release: `county_remainder`, `district`, `municipality`, `tribal`, `unincorporated` |
| `status` | `current`: in force today in the TaxLocus corpus. `retired`: published by an earlier release but no longer current (ended or withdrawn in the corpus); kept with its last published values so history is not lost. Added in 5.0.0. Values in this release: `current`, `retired` |
| `retired_on` | for a `retired` row, the date of the first export that no longer found it current; blank for `current` rows |

Deprecated: `fips_code` (use `source_code`, `census_fips`). It is kept unchanged for at least this major version.

### `nexus_thresholds`

Economic-nexus thresholds: 47 rows.

| column | description |
|--------|-------------|
| `state` | 2-letter state code |
| `sales_threshold` | USD sales threshold (may be blank) |
| `transaction_threshold` | transaction-count threshold (may be blank) |
| `logic` | how the two thresholds combine. Values in this release: `sales_and_count`, `sales_only`, `sales_or_count` |
| `measurement_period` | the period sales are measured over. Values in this release: `current_or_prior_cy`, `prior_4_quarters`, `prior_calendar_year`, `rolling_12_month` |
| `effective_date` | date this value took effect (start of its validity period) |
| `source_url` | the state's own document or file the value was taken from (may be blank for baseline-curated rows) |
| `retrieved_at` | date TaxLocus first retrieved that source document and loaded this value. It does NOT move when a later run finds the value unchanged; see `source_checked_at` on jurisdiction_rates |

### `taxability`

State x category taxability matrix: 1,703 rows.

| column | description |
|--------|-------------|
| `state` | 2-letter state code |
| `category` | product-category code (e.g. `food.grocery`, `clothing.general`) |
| `category_description` | plain-language description of the category |
| `taxable` | `True`/`False` |
| `treatment` | how the category is taxed; reduced and alternate state rates are also in state_category_rates. Values in this release: `conditional`, `exempt`, `reduced_rate`, `taxable` |
| `conditions` | conditions or caps that qualify the treatment (may be blank) |
| `effective_date` | date this value took effect (start of its validity period) |
| `source_url` | the state's own document or file the value was taken from (may be blank for baseline-curated rows) |
| `retrieved_at` | date TaxLocus first retrieved that source document and loaded this value. It does NOT move when a later run finds the value unchanged; see `source_checked_at` on jurisdiction_rates |

### `state_category_rates`

Reduced and alternate state rates by category: 80 rows.

Added in 5.0.0. Extracted from the current taxability rows, only where a rate is stated; the matrix itself is unchanged.

| column | description |
|--------|-------------|
| `state` | 2-letter state code |
| `category` | product-category code, as in taxability |
| `rate` | the rate the taxability rule states (decimal) |
| `rate_basis` | `state_portion`: the state's share, local rates add (`0` where the state portion is exempt); `total`: the whole rate, no local rate adds. Values in this release: `state_portion`, `total` |
| `buyer` | `all`, or `business` for a rate that applies to business buyers only. Values in this release: `all`, `business` |
| `local_rate_added` | which jurisdiction_rates `rate_type` adds on top (`sales` is the general local rate), or `none`. Values in this release: `diapers`, `drug`, `food`, `none`, `period`, `sales` |
| `stated_in` | where the taxability row states it: `rate_override` (a `reduced_rate` treatment), or the `conditions` key `state_exempt`, `reduced_state_rate` or `b2b_rate`. Values in this release: `b2b_rate`, `rate_override`, `reduced_state_rate`, `state_exempt` |
| `effective_date` | date this value took effect (start of its validity period) |
| `source_url` | the state's own document or file the value was taken from (may be blank for baseline-curated rows) |
| `retrieved_at` | date TaxLocus first retrieved that source document and loaded this value. It does NOT move when a later run finds the value unchanged; see `source_checked_at` on jurisdiction_rates |

### `marketplace_facilitator_rules`

Marketplace-facilitator rules: 47 rows.

| column | description |
|--------|-------------|
| `state` | 2-letter state code |
| `facilitator_collects` | whether the marketplace must collect on third-party sales |
| `seller_still_files` | whether the marketplace seller must still file a return |
| `counts_toward_seller_nexus` | whether marketplace sales count toward the seller's own economic-nexus threshold |
| `threshold_usd` | facilitator's own registration threshold in USD (may be blank) |
| `effective_date` | date the rule took effect |
| `citation_url` | the state's statute or guidance |
| `retrieved_at` | date TaxLocus first retrieved that source |

### `rate_change_frequency`

Observed rate-change frequency by state: 26 rows.

Derived from the TaxLocus audit change log. Only states with at least one observed change appear.

| column | description |
|--------|-------------|
| `state` | 2-letter state code |
| `rate_change_events` | genuine rate changes observed (a prior value was superseded) |
| `jurisdictions_changed` | distinct local jurisdictions among them |
| `first_change` | date of the first observed change |
| `last_change` | date of the latest observed change |
| `observation_window_days` | span of the whole change log so far, the same for every state; the corpus is young, read the next column accordingly |
| `annualized_change_rate` | events / observation_window_days x 365: observed churn extrapolated from a short window, NOT a settled long-run frequency |
| `state_window_start` | date TaxLocus began tracking this state (its first event of any kind in the change log) |
| `state_window_end` | date of the newest event in the change log |
| `state_window_days` | days from `state_window_start` to `state_window_end` (at least 1) |
| `state_annualized_change_rate` | events / state_window_days x 365, over this state's own window |

### `filing_forms`

State filing-form line definitions: 46 rows.

| column | description |
|--------|-------------|
| `state_code` | 2-letter state code |
| `form_name` | the return's form number |
| `form_title` | the return's title |
| `authority_url` | the state's page for the form |
| `effective_from` | form revision this mapping was built against |
| `version` | TaxLocus mapping version |
| `lines` | JSON array mapping aggregate metrics to form lines (a JSON string in the CSV) |
| `notes` | per-state nuance |

### `payroll_federal_rates`

Federal FICA / FUTA: 4 rows.

| column | description |
|--------|-------------|
| `year` | tax year |
| `ss_rate` | Social Security rate, each side |
| `ss_wage_base` | Social Security wage base |
| `medicare_rate` | Medicare rate, each side |
| `addl_medicare_rate` | Additional Medicare rate (employee only) |
| `addl_medicare_threshold` | wages above which Additional Medicare is withheld |
| `futa_rate_gross` | gross FUTA rate |
| `futa_credit_max` | maximum state credit against FUTA |
| `futa_wage_base` | FUTA wage base |
| `citation_url` | IRS / SSA source |
| `as_of` | date of the source document, or the date this value last changed or was last curated against its source. NOT the date of the export run. |

### `payroll_state_pit`

State personal income tax (wage withholding): 110 rows.

| column | description |
|--------|-------------|
| `year` | tax year |
| `state` | 2-letter state code |
| `tax_type` | `none` (no wage income tax), `flat` or `progressive`. Values in this release: `flat`, `none`, `progressive` |
| `flat_rate` | flat rate (when `tax_type='flat'`) |
| `top_marginal` | top marginal rate (when `tax_type='progressive'`) |
| `bracket_summary` | optional compact JSON of brackets |
| `supplemental_rate` | flat supplemental-wage (bonus) withholding rate, only where the state's withholding guide publishes one; it is quoted in `supplemental_note`. Blank where the state says to use the regular tables, or where it was not verified (`supplemental_note` says which). Never the top income-tax rate carried over |
| `supplemental_rate_verified` | `true` whenever `supplemental_rate` is filled (each one is quoted from `supplemental_source_url`); blank when `supplemental_rate` is blank |
| `citation_url` | state DOR / withholding guide |
| `notes` | per-state nuance |
| `as_of` | date of the source document, or the date this value last changed or was last curated against its source. NOT the date of the export run. |
| `supplemental_source_url` | the state withholding guide `supplemental_rate` or `supplemental_note` was read from (blank where none was verified) |
| `supplemental_note` | what the guide says about supplemental wages, quoted, or why `supplemental_rate` is blank |

### `payroll_state_suta`

State unemployment-insurance taxable wage base: 121 rows.

Wage bases only. Per-employer SUTA rates are experience-rated, assigned by the state and not lookupable.

| column | description |
|--------|-------------|
| `year` | tax year |
| `state` | 2-letter state code |
| `wage_base` | annual SUTA taxable wage base per employee |
| `new_employer_rate` | new-employer rate; NOT YET POPULATED (blank for every state) |
| `min_rate` | bottom of the experience-rate range; NOT YET POPULATED |
| `max_rate` | top of the experience-rate range; NOT YET POPULATED |
| `citation_url` | state UI agency |
| `notes` | per-state nuance |
| `as_of` | date of the source document, or the date this value last changed or was last curated against its source. NOT the date of the export run. |

### `payroll_local_income_tax`

City / county / municipal income tax: 3,757 rows.

| column | description |
|--------|-------------|
| `year` | tax year |
| `state` | 2-letter state code |
| `jurisdiction_type` | kind of taxing jurisdiction. Values in this release: `city`, `county`, `municipality` |
| `jurisdiction_name` | e.g. `Anne Arundel County`, `New York City` |
| `geoid` | jurisdiction code in its own scheme: county FIPS (MD), 2-digit county code (IN), 6-digit PSD code (PA), 4-digit Ohio MUNI code (OH); blank where none |
| `resident_rate` | rate for residents (top bracket where the locality is bracketed, see `notes`; see `rate_basis`) |
| `non_resident_rate` | rate for non-residents working there (blank where none applies) |
| `courtesy_withholding` | whether the state publishes a courtesy-withholding flag |
| `citation_url` | state DOR / local agency |
| `notes` | source document and date, brackets, credits, administrator |
| `as_of` | date of the source document, or the date this value last changed or was last curated against its source. NOT the date of the export run. |
| `source` | which source owns the row. Values in this release: `in_dor_dn01`, `md_curated`, `oh_cca`, `oh_dor`, `oh_rita`, `pa_dced_eit`, `phase2_curated` |
| `rate_basis` | `wage_rate`, or `approximation` where `notes` say `resident_rate` only approximates a tax that is not a rate on wages (Yonkers: a surcharge on state income tax); `non_resident_rate` is a wage rate either way. Added in 5.0.0. Values in this release: `approximation`, `wage_rate` |

### `payroll_reciprocity`

State income-tax reciprocity agreements: 30 rows.

| column | description |
|--------|-------------|
| `state_a` | first state |
| `state_b` | second state |
| `direction` | `mutual` or `a_to_b` (one-way). Values in this release: `mutual` |
| `citation_url` | state DOR |
| `notes` | nuance |
| `as_of` | date of the source document, or the date this value last changed or was last curated against its source. NOT the date of the export run. |

### Changelog

The full history, and how to get an older release, is in `CHANGELOG.md` at the repository root.

- **5.0.0** (2026-12-12): Strictly additive release answering the 2026-12-12 external audit: no row, column or file removed, every 4.0.0 column kept in place with its meaning. ADDED to jurisdiction_rates: `source_checked_at` (H1), `source_code` and `census_fips` (H2; `fips_code` deprecated), `stacking` and `includes` (C1), `place_kind` (H6), `status` and `retired_on` (rows no longer current are kept as retired). ADDED file state_category_rates (H4). ADDED state_rates rows at 0 for AK, DE, MT, NH, OR with a `note` column (M1). ADDED per-state window columns to rate_change_frequency (M3) and `rate_basis` to payroll_local_income_tax (L4). README counts, as-of date, enum lists and PAYROLL-COVERAGE.md numbers are generated (H3, H5, M2). ADDED scripts/validate.py and a CI workflow (L1). Transit `source_url` values now cite each district's official source (L6). 4.0.0 is tagged `v4.0.0`.
- **4.0.0** (2026-11-08): REMOVED from taxability: rows for the nine retired category codes (`digital.saas`, `digital_products.ebook`, `digital_products.music`, `digital_products.streaming`, `digital_products.video`, `food.candy_soda`, `medical.devices`, `medical.otc_drugs`, `medical.prescription_drugs`). The API has served each of them from its canonical category since 2026-08 (`software.saas`, `digital.download`, `digital.streaming`, `food.soft_drinks`, `medical.equipment`, `medical.otc`, `medical.rx`), and their own rows were no longer maintained, so some disagreed with the canonical cell. Read the canonical category's row instead. ADDED to payroll_state_pit: `supplemental_source_url` and `supplemental_note`. `supplemental_rate` is now filled only where the state's withholding guide publishes a flat supplemental rate, quoted in `supplemental_note`; values that were the top income-tax rate carried over are blank, with a note saying the state uses its regular tables or that no rate was verified. `supplemental_rate_verified` is therefore `true` on every filled row. payroll_state_suta: 2025 MI $9,000 (was the delinquent-employer $9,500) and 2025 WV $9,500 (was the 2024 $9,521). (These payroll changes were prepared as 3.1.0 and ship in 4.0.0.)
- **3.0.0** (2026-09-21): Provenance and integrity release. ADDED to state_rates, jurisdiction_rates, nexus_thresholds, taxability: `effective_date`, `source_url`, `retrieved_at`. ADDED to jurisdiction_rates: `source_key` (the stable row key; jurisdiction names are not unique: California has 57 'Unincorporated (CDTFA tax area)' rows) and `rate_type`. ADDED to marketplace_facilitator_rules: `retrieved_at`. ADDED to payroll_local_income_tax: `source`. CHANGED MEANING: payroll `as_of` is now the source document's date or the date the value last changed/was curated; it used to be the date of the weekly run. For Ohio, `geoid` is always the 4-digit Ohio MUNI code (RITA's 3-digit member code moved to `notes`). Rows are now sorted on each table's unique key. manifest.json gained dataset_version, per-file sha256/bytes/rows and per-table last_changed. This README section is generated.
- **2.0.0** (2026-05-21): Taxability matrix covers all 45 sales-tax states + DC.

<!-- END GENERATED: data-dictionary -->

## What this is *not*

This is the rate data only. The **address-level lookup API**, the polygon
**geometry** that resolves an address to its jurisdiction stack, and the
**nexus tracking tools** are the paid product at
**[taxlocus.com](https://taxlocus.com)**. This dataset gives the rate
*for a named jurisdiction*; it does not say *which* jurisdictions a given
street address falls in.

## Payroll-tax open data

Reference tables for **US payroll tax**: federal FICA/FUTA, state personal
income tax and SUTA wage bases, local income tax where it exists, and
reciprocity agreements. Every row carries a `citation_url` to the authoritative
source. This is rate and reference data only, not a withholding calculation
engine and not the per-employer SUTA experience rate. **Read
[`PAYROLL-COVERAGE.md`](PAYROLL-COVERAGE.md) before relying on it for
withholding**: it lists what is covered (generated from the data) and every
known gap.

## Validating a download

`python3 scripts/validate.py` (Python 3.9+, no dependencies) checks every file
against `data/manifest.json`: sha256, byte size and row count, CSV/JSON
parity, unique row keys, and enum values. The same check runs on every push.

## Versions and history

See [`CHANGELOG.md`](CHANGELOG.md). Each release that changes the schema is
tagged in this repository (`v4.0.0`, ...), so an older shape stays available:
`git checkout v4.0.0`. Rows are never removed to hide history; superseded
columns are kept for at least one major release and marked deprecated.

## License and attribution

This dataset is licensed under the **Creative Commons Attribution 4.0
International (CC-BY-4.0)** license; see [`LICENSE`](LICENSE).

You are free to use, share, and adapt the data, including commercially,
**provided you give credit**. Required attribution:

> Sales-tax data by **TaxLocus**, https://taxlocus.com

## Disclaimer

This dataset is provided for **informational purposes only and is not tax
advice**. Sales-tax rates and rules change frequently, special districts and
local boundaries are complex, and this snapshot may contain errors or omissions.
Always verify against the relevant state Department of Revenue before relying on
it for filing or remittance. TaxLocus makes no warranty as to accuracy,
completeness, or fitness for any purpose.

## Need address-level accuracy?

The free dataset gives you rates by named jurisdiction. To resolve a real
street address to its exact jurisdiction stack, with geometry, product
taxability, and economic-nexus tracking, use the TaxLocus API at
**[taxlocus.com](https://taxlocus.com)**.
