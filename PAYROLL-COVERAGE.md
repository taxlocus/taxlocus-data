# Payroll-tax open data: coverage, gaps, and disclaimers

> **Read this before relying on this data for withholding.** TaxLocus payroll-tax
> data is informational rate reference only. It is **NOT** tax or legal advice,
> **NOT** a set of withholding tables and **NOT** a calculation engine. Errors in
> payroll withholding create Form 941 employer penalties.

_Every count in this file is generated from the data at publish time (dataset version 5.0.0, generated 2026-12-22)._

## What's in

### Federal: `payroll_federal_rates`

4 rows, tax years 2024, 2025, 2026, 2027: Social Security and Medicare rates and wage base, Additional Medicare rate and threshold, FUTA gross rate, maximum state credit and wage base.

### State personal income tax: `payroll_state_pit`

| year | states | none | flat | progressive |
|-----:|-------:|-----:|-----:|------------:|
| 2027 | 8 | 0 | 4 | 4 |
| 2026 | 51 | 9 | 15 | 27 |
| 2025 | 51 | 9 | 14 | 28 |

No wage income tax in 2026: AK, FL, NH, NV, SD, TN, TX, WA, WY. `top_marginal` is the top bracket only; use the state's own tables for withholding.

### State unemployment wage base: `payroll_state_suta`

| year | states |
|-----:|-------:|
| 2027 | 19 |
| 2026 | 51 |
| 2025 | 51 |

The SUTA tax rate itself is not published: it is experience-rated per employer and assigned by the state.

### State-to-state reciprocity: `payroll_reciprocity`

30 agreements (30 mutual, 0 one-way).

### Local income tax: `payroll_local_income_tax`

3,757 rows in 8 states, tax years 2025, 2026, 2027.

Rows for 2027 by state:

| state | rows | sources |
|---|---:|---|
| IN | 92 | Indiana DOR Departmental Notice 1 (`in_dor_dn01`) |

`rate_basis` is `approximation` for: Yonkers. Their `resident_rate` approximates a tax that is not a rate on wages; read `notes`.

Every row carries `as_of` and `citation_url`.

## What's NOT in, and why

| Excluded | Why |
|---|---|
| Withholding calculation engine | We publish rates. Turning a W-4, pay period, filing status and bracket structure into a per-paycheck amount is a separate liability surface; apply your own engine to these rates. |
| Full state PIT bracket tables | `payroll_state_pit` carries the top-line rate; `citation_url` links the official withholding tables. |
| Per-employer SUTA tax rates | Experience-rated and assigned by the state to each employer. |
| State disability and paid family leave | CA SDI, NY PFL, NJ TDI, WA PFML and similar programs have their own shapes and wage bases. Not yet covered. |
| Employer-side local payroll taxes | Newark payroll tax, San Francisco payroll expense tax, Pittsburgh payroll tax, Wilmington head tax: employer compliance, not employee withholding. |
| Garnishments and wage attachments | Court orders, not tax rates. |

## Known gaps: local income tax that exists but is not covered yet

Kentucky occupational license fees (no central registry), Iowa school district surtax, Oregon Multnomah County and Portland Metro income taxes, Alabama occupational taxes (Birmingham, Bessemer, Gadsden, Macon County), Colorado occupational privilege taxes and West Virginia city service fees (both flat amounts per employee, not percentages). Check with each jurisdiction directly.

## Refresh

The scraped sources (`pa_dced_eit`, `oh_dor`, `oh_rita`, `oh_cca`, `in_dor_dn01`) are re-read on every refresh. The curated tables (federal, state PIT, SUTA, reciprocity and the curated local rows) change about once a year and are re-cut by hand. `manifest.json` records each table's `last_changed`.

## Disclaimer

TaxLocus payroll-tax data is **informational rate reference only**: not tax or legal advice, not withholding tables, not a calculation engine. Before relying on any rate:

1. Verify the value against the linked `citation_url`.
2. Apply it in your own payroll engine, accounting for the employee's W-4, filing status, pay frequency and the state's bracket structure.
3. Consult a qualified payroll-tax professional for compliance questions.

The TaxLocus [Terms of Service](https://taxlocus.com/terms) apply, including the 90-day liability cap.

Corrections welcome at [github.com/taxlocus/taxlocus-data](https://github.com/taxlocus/taxlocus-data).
