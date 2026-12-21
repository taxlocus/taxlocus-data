# Dataset portals

Publishes this dataset to **Kaggle**, **Hugging Face Datasets** and **data.world**, and archives it on **Zenodo** with a DOI, from the files in `data/`. The listing text, row counts and dates come from this repository, so every portal matches GitHub.

| file | what it is |
|---|---|
| `description.md` | Hand-written intro used by all three listings. Edit this to change the copy. |
| `build.py` | Stages `build/{kaggle,huggingface,dataworld}` from `data/`, `data/manifest.json` and `description.md` (titles, Kaggle metadata, the Hugging Face dataset card, data.world metadata). Standard library only. |
| `sync.sh` | Runs `build.py`, then creates or updates each portal that has a token. |
| `zenodo.py` | Creates or refreshes a **draft** Zenodo record (files + metadata) and prints its URL; `--publish` publishes it and mints the DOI. Later runs open a new version, so all versions share one concept DOI. Needs `ZENODO_TOKEN`. |
| `make_notebook.py` | Writes `kaggle-notebook/` (the quickstart notebook and its Kaggle metadata). |
| `kaggle-notebook/` | Kaggle usage example: combined rate for a place, nexus thresholds, SaaS taxability. |

`build/` is generated and not committed. The weekly data bot (`publish-open-data.sh` in the TaxLocus repo) only writes `data/` and the root README, CHANGELOG, PAYROLL-COVERAGE, `scripts/validate.py` and the CI workflow, so this folder is left alone.

## One-time setup

1. Create a **taxlocus** account or organization on each portal (Kaggle user `taxlocus`, Hugging Face org `taxlocus`, data.world org `taxlocus`). Other names work: set `KAGGLE_OWNER`, `HF_OWNER`, `DW_OWNER`.
2. Create API tokens and add them to `/etc/taxlocus/taxlocus.env` on forge:
   - `KAGGLE_USERNAME`, `KAGGLE_KEY`: Kaggle → Settings → API → Create New Token.
   - `HF_TOKEN`: huggingface.co → Settings → Access Tokens, a **write** token for the org.
   - `DW_AUTH_TOKEN`: data.world → Settings → Advanced → API token.
3. Publish:

```bash
set -a; . /etc/taxlocus/taxlocus.env; set +a
portals/sync.sh                     # all portals with a token
portals/sync.sh kaggle              # or one at a time: kaggle, hf, dataworld
uvx kaggle kernels push -p portals/kaggle-notebook   # the quickstart notebook, once the dataset exists
```

The first run creates each dataset as public, CC-BY-4.0. Later runs add a new version.

## Weekly refresh

`sync.sh` is safe to run after every data push: it rebuilds from the current files and uploads a new version. Wiring it into `publish-open-data.sh` in the TaxLocus repo (best-effort, after the GitHub push) keeps the portals in step with GitHub.
