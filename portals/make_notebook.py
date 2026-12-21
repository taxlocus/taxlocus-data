#!/usr/bin/env python3
"""Write portals/kaggle-notebook/quickstart.ipynb (the Kaggle usage example).

Kept as a generator so the notebook source stays reviewable in a diff.
    python3 portals/make_notebook.py
"""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent / "kaggle-notebook"


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(keepends=True)}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.strip("\n").splitlines(keepends=True)}


cells = [
    md("""
# US sales tax quickstart

Three things people usually want from the [TaxLocus open sales tax dataset](https://www.kaggle.com/datasets/taxlocus/us-sales-tax-rates):
the combined rate for a place, which states' economic-nexus thresholds you are closest to, and whether a product is taxable.

Data: CC-BY 4.0, *Sales-tax data by TaxLocus, https://taxlocus.com*. Informational only, not tax advice.
"""),
    code("""
import pathlib
import pandas as pd

# On Kaggle the dataset is under /kaggle/input; elsewhere, point DATA at the repo's data/ folder.
roots = [pathlib.Path("/kaggle/input"), pathlib.Path("../../data"), pathlib.Path("data")]
DATA = next(p.parent for r in roots if r.exists() for p in r.rglob("state_rates.csv"))

state = pd.read_csv(DATA / "state_rates.csv")
local = pd.read_csv(DATA / "jurisdiction_rates.csv")
nexus = pd.read_csv(DATA / "nexus_thresholds.csv")
taxability = pd.read_csv(DATA / "taxability.csv")
local = local[local["status"] == "current"]
print(DATA, len(state), "states,", len(local), "current local rate rows")
"""),
    md("""
## 1. Combined rate for a place

The rate is the state rate plus the local rows that apply. An `all_in` row already carries the whole local rate for its place, so it is used alone;
`additive` rows are summed. Yonkers, NY has one `all_in` row:
"""),
    code("""
def combined_rate(st, name):
    rows = local[(local["state"] == st) & (local["name"] == name) & (local["rate_type"] == "sales")]
    base = state.loc[state["state"] == st, "rate"].iloc[0]
    all_in = rows[rows["stacking"] == "all_in"]
    local_rate = all_in["rate"].iloc[0] if len(all_in) else rows["rate"].sum()
    return base, local_rate, base + local_rate

base, loc, total = combined_rate("NY", "Yonkers")
print(f"NY state {base:.3%} + Yonkers local {loc:.3%} = {total:.3%}")
"""),
    md("""
Which local rows apply to a *street address* depends on boundaries this dataset does not include; the TaxLocus API resolves that.

## 2. Economic-nexus thresholds

The lowest sales thresholds, and which states also count transactions:
"""),
    code("""
cols = ["state", "sales_threshold", "transaction_threshold", "logic", "measurement_period"]
nexus.sort_values("sales_threshold")[cols].head(10)
"""),
    code("""
sales_by_state = {"TX": 450_000, "CA": 320_000, "NY": 180_000, "FL": 90_000}  # your year-to-date sales
n = nexus.set_index("state")
for st, sales in sales_by_state.items():
    limit = n.loc[st, "sales_threshold"]
    print(f"{st}: {sales:>9,} of {limit:>9,.0f} = {sales / limit:5.0%}{'  <- over' if sales >= limit else ''}")
"""),
    md("""
## 3. Is SaaS taxable?

`treatment` is `taxable`, `exempt`, `conditional` or `reduced_rate`; `conditions` holds the details and every row has its `source_url`.
"""),
    code("""
saas = taxability[taxability["category"] == "software.saas"]
saas["treatment"].value_counts()
"""),
    code("""
saas[saas["treatment"] != "exempt"][["state", "treatment", "source_url"]].head(15)
"""),
]

nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                   "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
HERE.mkdir(exist_ok=True)
(HERE / "quickstart.ipynb").write_text(json.dumps(nb, indent=1) + "\n", encoding="utf-8")
(HERE / "kernel-metadata.json").write_text(json.dumps({
    "id": "taxlocus/us-sales-tax-quickstart",
    "title": "US Sales Tax Quickstart (TaxLocus data)",
    "code_file": "quickstart.ipynb",
    "language": "python",
    "kernel_type": "notebook",
    "is_private": False,
    "enable_gpu": False,
    "enable_internet": False,
    "dataset_sources": ["taxlocus/us-sales-tax-rates"],
    "competition_sources": [],
    "kernel_sources": [],
    "keywords": ["tax", "finance"],
}, indent=2) + "\n", encoding="utf-8")
print("wrote", HERE / "quickstart.ipynb")
