#!/usr/bin/env bash
# Publish the open dataset to Kaggle, Hugging Face and data.world.
#
#   portals/sync.sh                 # every portal that has a token set
#   portals/sync.sh kaggle hf       # only these (kaggle, hf, dataworld)
#
# Tokens come from the environment (on forge: /etc/taxlocus/taxlocus.env):
#   KAGGLE_USERNAME + KAGGLE_KEY    Kaggle account -> Settings -> API -> Create New Token
#   HF_TOKEN                        huggingface.co -> Settings -> Access Tokens (write)
#   DW_AUTH_TOKEN                   data.world -> Settings -> Advanced -> API token (read/write)
# Owners default to "taxlocus"; override with KAGGLE_OWNER, HF_OWNER, DW_OWNER.
#
# The first run creates each dataset (public, CC-BY-4.0); later runs add a new
# version. A portal without a token is skipped. One portal failing never stops
# the others, and the script exits non-zero only if a portal it tried failed.

set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BUILD="$ROOT/portals/build"
SLUG="us-sales-tax-rates"
VERSION_MSG="data refresh $(python3 -c 'import json,sys;m=json.load(open(sys.argv[1]));print(m["last_changed"], "(dataset", m["dataset_version"] + ")")' "$ROOT/data/manifest.json")"
WANT="${*:-kaggle hf dataworld}"
failed=0

python3 "$ROOT/portals/build.py" || exit 1

# Python tools without touching the system Python: uv when present, else pip --user.
pyrun() {
    if command -v uv >/dev/null 2>&1; then uv run --quiet --no-project --with "$1" python3 -c "$2" "${@:3}"
    else python3 -m pip install --quiet --user "$1" >/dev/null && python3 -c "$2" "${@:3}"; fi
}
kaggle_cli() {
    if command -v uv >/dev/null 2>&1; then uvx --quiet kaggle "$@"
    else python3 -m pip install --quiet --user kaggle >/dev/null && python3 -m kaggle "$@"; fi
}

want() { [[ " $WANT " == *" $1 "* ]]; }

if want kaggle; then
    if [[ -z "${KAGGLE_USERNAME:-}" || -z "${KAGGLE_KEY:-}" ]]; then
        echo "kaggle: KAGGLE_USERNAME/KAGGLE_KEY not set, skipped"
    else
        id="${KAGGLE_OWNER:-taxlocus}/$SLUG"
        if kaggle_cli datasets status "$id" >/dev/null 2>&1; then
            kaggle_cli datasets version -p "$BUILD/kaggle" -m "$VERSION_MSG" -r skip \
                && echo "kaggle: new version of $id" || { echo "kaggle: version FAILED"; failed=1; }
        else
            kaggle_cli datasets create -p "$BUILD/kaggle" --public -r skip \
                && echo "kaggle: created $id" || { echo "kaggle: create FAILED"; failed=1; }
        fi
    fi
fi

if want hf; then
    if [[ -z "${HF_TOKEN:-}" ]]; then
        echo "hf: HF_TOKEN not set, skipped"
    else
        pyrun huggingface_hub '
import sys
from huggingface_hub import HfApi
repo, folder, msg = sys.argv[1:4]
api = HfApi()
api.create_repo(repo, repo_type="dataset", exist_ok=True, private=False)
api.upload_folder(repo_id=repo, repo_type="dataset", folder_path=folder, commit_message=msg,
                  delete_patterns=["data/*"])
print("hf: uploaded", repo)
' "${HF_OWNER:-taxlocus}/$SLUG" "$BUILD/huggingface" "$VERSION_MSG" || { echo "hf: upload FAILED"; failed=1; }
    fi
fi

if want dataworld; then
    if [[ -z "${DW_AUTH_TOKEN:-}" ]]; then
        echo "dataworld: DW_AUTH_TOKEN not set, skipped"
    else
        owner="${DW_OWNER:-taxlocus}"
        api="https://api.data.world/v0"
        auth=(-H "Authorization: Bearer $DW_AUTH_TOKEN")
        code=$(curl -s -o /dev/null -w '%{http_code}' "${auth[@]}" "$api/datasets/$owner/$SLUG")
        meta="$BUILD/dataworld/dataset.json"
        if [[ "$code" == "404" ]]; then
            # Create with the slug as the id: PUT creates or replaces at a given id.
            curl -sf "${auth[@]}" -X PUT -H 'Content-Type: application/json' \
                --data-binary "@$meta" "$api/datasets/$owner/$SLUG" >/dev/null \
                && echo "dataworld: created $owner/$SLUG" || { echo "dataworld: create FAILED"; failed=1; }
        elif [[ "$code" == "200" ]]; then
            curl -sf "${auth[@]}" -X PATCH -H 'Content-Type: application/json' \
                --data-binary "@$meta" "$api/datasets/$owner/$SLUG" >/dev/null \
                || { echo "dataworld: metadata update FAILED"; failed=1; }
        else
            echo "dataworld: lookup of $owner/$SLUG returned HTTP $code"; failed=1
        fi
        if [[ "$failed" == "0" || "$code" == "200" ]]; then
            n=0
            for f in "$BUILD"/dataworld/*.csv; do
                curl -sf "${auth[@]}" -X PUT -H 'Content-Type: application/octet-stream' \
                    --data-binary "@$f" "$api/uploads/$owner/$SLUG/files/$(basename "$f")" >/dev/null \
                    && n=$((n+1)) || { echo "dataworld: upload of $(basename "$f") FAILED"; failed=1; }
            done
            echo "dataworld: uploaded $n files to $owner/$SLUG"
        fi
    fi
fi

exit "$failed"
