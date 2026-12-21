<!--
Hand-written intro shared by the Kaggle, Hugging Face and data.world listings.
Edit freely: portals/build.py adds the generated "Tables" section (row counts,
dates) and the attribution and disclaimer below this text on every build.
-->
Free, weekly-updated **US sales tax rates and rules**, traced to published state sources. This is the open data behind [TaxLocus](https://taxlocus.com), released under **CC-BY 4.0**.

What's inside:

- **State base rates** for all 50 states and DC, with the states that have no statewide sales tax listed at 0.
- **Local rates**: county, city, parish, borough, transit and special-district rates, with FIPS codes and a `stacking` column that says how to combine them.
- **Economic-nexus thresholds** by state: the sales and transaction thresholds, how they combine, and the measurement period.
- **Product taxability matrix**: 51 states by 34 product categories (groceries, clothing, SaaS, digital goods, prescription drugs and more).
- **Reduced state rates by category**, **marketplace facilitator rules**, **filing form line maps** and an observed **rate-change frequency** summary.
- **Payroll tax reference tables**: federal FICA/FUTA, state income tax, SUTA wage bases, local income taxes and state reciprocity.

Every row carries the `source_url` it came from and the date it was retrieved, so you can check any number against the state's own publication.

**Combining rates.** The rate at an address is the state rate plus the local rows that apply there. `stacking` = `additive` rows add together; an `all_in` row already carries the whole local rate for its place, so use it alone. Worked examples for every state are in the [GitHub README](https://github.com/taxlocus/taxlocus-data#combining-rates).

**What this is not.** The dataset gives the rate for a *named* jurisdiction. Resolving a street address to the jurisdictions it falls in (the polygon geometry) is the TaxLocus API.
