#!/usr/bin/env python3
"""Stage the open dataset for Kaggle, Hugging Face and data.world.

    python3 portals/build.py            # writes portals/build/{kaggle,huggingface,dataworld}

Standard library only. Reads data/manifest.json and portals/description.md, so
the row counts, dates and version in every listing match the files published
in this repository. portals/sync.sh runs this, then uploads each staged folder.
portals/build/ is not committed.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
PORTALS = ROOT / "portals"
OUT = PORTALS / "build"

OWNER_KAGGLE = os.environ.get("KAGGLE_OWNER", "taxlocus")
OWNER_HF = os.environ.get("HF_OWNER", "taxlocus")
OWNER_DW = os.environ.get("DW_OWNER", "taxlocus")
SLUG = "us-sales-tax-rates"

TITLE = "US Sales Tax Rates and Rules (TaxLocus)"  # Kaggle: 6-50 chars
SUBTITLE = "Weekly US state and local sales tax rates, nexus thresholds and taxability"  # Kaggle: 20-80
SHORT = "Weekly US state and local sales tax rates, nexus thresholds and taxability, with sources. CC-BY 4.0."  # data.world: <=120
TAGLINE = ("TaxLocus is a US sales tax rate API, MCP server, and free address lookup tool with Shopify and "
           "QuickBooks Online apps for multi-state sales tax nexus, product taxability, and filing deadlines "
           "at predictable flat pricing.")
KEYWORDS = ["sales tax", "tax", "united states", "finance", "business", "economics", "government", "ecommerce"]

TABLE_BLURBS = {
    "state_rates": "Statewide base sales tax rate per state and DC.",
    "jurisdiction_rates": "Local rates: county, city, parish, borough, transit and special districts, with stacking rules.",
    "nexus_thresholds": "Economic-nexus sales and transaction thresholds per state.",
    "taxability": "Taxability of 34 product categories in every state.",
    "state_category_rates": "Reduced or alternate state rates by product category.",
    "marketplace_facilitator_rules": "Marketplace facilitator rules per state.",
    "rate_change_frequency": "Observed frequency of local rate changes per state.",
    "filing_forms": "State sales tax return forms and their line maps.",
    "payroll_federal_rates": "Federal FICA and FUTA rates and wage bases by year.",
    "payroll_state_pit": "State personal income tax reference rates by year.",
    "payroll_state_suta": "State unemployment (SUTA) wage bases and new-employer rates by year.",
    "payroll_local_income_tax": "Local (city, county, school district) income taxes.",
    "payroll_reciprocity": "State income tax reciprocity agreements.",
}

ATTRIBUTION = """## Attribution and license

Licensed under **Creative Commons Attribution 4.0 International (CC-BY-4.0)**. You may use, share and adapt the data, including commercially, provided you give credit:

> Sales-tax data by **TaxLocus**, https://taxlocus.com

## Disclaimer

Informational only, not tax advice. Rates and rules change often and this snapshot may contain errors. Verify against the state Department of Revenue before filing or remitting.

## About TaxLocus

{tagline} Source repository and full data dictionary: https://github.com/taxlocus/taxlocus-data
"""


def load_manifest() -> dict:
    return json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))


def intro() -> str:
    text = (PORTALS / "description.md").read_text(encoding="utf-8")
    return re.sub(r"<!--.*?-->\s*", "", text, flags=re.S).strip()


def tables_section(m: dict) -> str:
    lines = [
        f"## Tables",
        "",
        f"Dataset version **{m['dataset_version']}**, data as of **{m['last_changed']}**, refreshed weekly. "
        "Each table is one CSV; `manifest.json` lists every file's sha256, row count, key and columns.",
        "",
        "| table | rows | last changed | what it holds |",
        "|---|---:|---|---|",
    ]
    for name, t in m["tables"].items():
        lines.append(f"| `{name}.csv` | {t['rows']:,} | {t['last_changed']} | {TABLE_BLURBS.get(name, '')} |")
    return "\n".join(lines)


def body(m: dict) -> str:
    return "\n\n".join([intro(), tables_section(m), ATTRIBUTION.format(tagline=TAGLINE)]).strip() + "\n"


def csv_files(m: dict) -> list[str]:
    return [f"{name}.csv" for name in m["tables"]]


def fresh(path: pathlib.Path) -> pathlib.Path:
    shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True)
    return path


def build_kaggle(m: dict) -> None:
    d = fresh(OUT / "kaggle")
    for f in csv_files(m) + ["manifest.json"]:
        shutil.copy2(DATA / f, d / f)
    meta = {
        "title": TITLE,
        "subtitle": SUBTITLE,
        "description": body(m),
        "id": f"{OWNER_KAGGLE}/{SLUG}",
        "licenses": [{"name": "CC-BY-4.0"}],
        "keywords": KEYWORDS,
        "resources": [
            {"path": f"{name}.csv", "description": TABLE_BLURBS.get(name, "")} for name in m["tables"]
        ] + [{"path": "manifest.json", "description": "sha256, row count, key and columns of every file."}],
    }
    (d / "dataset-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


def build_huggingface(m: dict) -> None:
    d = fresh(OUT / "huggingface")
    (d / "data").mkdir()
    for f in m["files"]:
        shutil.copy2(DATA / f, d / "data" / f)
    shutil.copy2(DATA / "manifest.json", d / "data" / "manifest.json")
    (d / "scripts").mkdir()
    shutil.copy2(ROOT / "scripts" / "validate.py", d / "scripts" / "validate.py")
    shutil.copy2(ROOT / "LICENSE", d / "LICENSE")
    total = sum(t["rows"] for t in m["tables"].values())
    size = "10K<n<100K" if total < 100_000 else "100K<n<1M"
    yaml = ["---", "license: cc-by-4.0", f"pretty_name: {TITLE}", "language:", "- en",
            "size_categories:", f"- {size}", "tags:"] + [f"- {k}" for k in KEYWORDS] + ["configs:"]
    for i, name in enumerate(m["tables"]):
        yaml += [f"- config_name: {name}", f"  data_files: data/{name}.csv"]
        if name == "jurisdiction_rates":
            yaml.append("  default: true")
    yaml.append("---")
    usage = (
        "## Load it\n\n```python\nfrom datasets import load_dataset\n\n"
        f"rates = load_dataset(\"{OWNER_HF}/{SLUG}\", \"jurisdiction_rates\", split=\"train\")\n"
        f"nexus = load_dataset(\"{OWNER_HF}/{SLUG}\", \"nexus_thresholds\", split=\"train\")\n```\n\n"
        "Each table is its own config. Check a download against the manifest with "
        "`python3 scripts/validate.py data`."
    )
    text = "\n".join(yaml) + f"\n\n# {TITLE}\n\n" + body(m).replace("## Tables", usage + "\n\n## Tables", 1)
    (d / "README.md").write_text(text, encoding="utf-8")


def build_dataworld(m: dict) -> None:
    d = fresh(OUT / "dataworld")
    for f in csv_files(m):
        shutil.copy2(DATA / f, d / f)
    meta = {
        "title": TITLE,
        "description": SHORT,
        "summary": body(m),
        "license": "CC-BY",
        "visibility": "OPEN",
        "tags": KEYWORDS,
    }
    (d / "dataset.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


def main() -> int:
    m = load_manifest()
    assert 6 <= len(TITLE) <= 50, "Kaggle title must be 6-50 characters"
    assert 20 <= len(SUBTITLE) <= 80, "Kaggle subtitle must be 20-80 characters"
    assert len(SHORT) <= 120, "data.world description must be 120 characters or fewer"
    missing = [f for f in m["files"] if not (DATA / f).exists()]
    assert not missing, f"manifest lists files that are missing: {missing}"
    build_kaggle(m)
    build_huggingface(m)
    build_dataworld(m)
    print(f"staged dataset {m['dataset_version']} ({m['last_changed']}) in {OUT.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
