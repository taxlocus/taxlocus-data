#!/usr/bin/env python3
"""Archive the open dataset on Zenodo (a citable DOI per version).

    ZENODO_TOKEN=... python3 portals/zenodo.py            # create or refresh a DRAFT, print its URL
    ZENODO_TOKEN=... python3 portals/zenodo.py --publish  # publish the current draft (mints the DOI)

Publishing on Zenodo is permanent: a published version and its DOI cannot be
deleted, only followed by a new version. So the default run stops at a draft
you can review at the printed URL. The first publish creates the record; later
runs open a new version of it, so every release shares one "all versions"
concept DOI.

Needs: ZENODO_TOKEN (zenodo.org -> Applications -> Personal access tokens,
scopes deposit:write and deposit:actions). ZENODO_URL defaults to
https://zenodo.org (use https://sandbox.zenodo.org to rehearse).
Standard library only; the description is rendered from build.py's markdown.
"""
from __future__ import annotations

import html
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build  # noqa: E402

API = os.environ.get("ZENODO_URL", "https://zenodo.org").rstrip("/") + "/api"
TOKEN = os.environ.get("ZENODO_TOKEN", "")
TITLE = "TaxLocus Open US Sales Tax Dataset"
ROOT_FILES = ["README.md", "LICENSE", "CHANGELOG.md", "PAYROLL-COVERAGE.md", "scripts/validate.py"]


def call(method: str, url: str, body=None, raw: bytes | None = None, ctype="application/json"):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(url if url.startswith("http") else API + url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {TOKEN}")
    if data is not None:
        req.add_header("Content-Type", ctype)
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                text = r.read().decode() or "{}"
                return json.loads(text)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < 4:
                time.sleep(10 * (attempt + 1))  # Zenodo's gateway times out now and then
                continue
            sys.exit(f"zenodo: {method} {url} -> HTTP {e.code}: {e.read().decode()[:500]}")
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < 4:
                time.sleep(10 * (attempt + 1))
                continue
            sys.exit(f"zenodo: {method} {url} -> {e}")


def md_to_html(md: str) -> str:
    """Enough markdown for the listing text: headings, lists, tables, quotes, bold, code, links."""
    def inline(s: str) -> str:
        s = html.escape(s, quote=False)
        s = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        return re.sub(r"(?<![\"'>])(https?://[^\s<]+)", r'<a href="\1">\1</a>', s)

    out, lines, i = [], md.strip().splitlines(), 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith("#"):
            level = min(len(line) - len(line.lstrip("#")) + 1, 6)
            out.append(f"<h{level}>{inline(line.lstrip('#').strip())}</h{level}>")
            i += 1
        elif line.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(f"<li>{inline(lines[i][2:])}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    tag = "th" if not rows else "td"
                    rows.append("<tr>" + "".join(f"<{tag}>{inline(c)}</{tag}>" for c in cells) + "</tr>")
                i += 1
            out.append("<table>" + "".join(rows) + "</table>")
        elif line.startswith(">"):
            out.append(f"<blockquote>{inline(line.lstrip('> '))}</blockquote>")
            i += 1
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r"[#|>]|- ", lines[i]):
                para.append(lines[i])
                i += 1
            out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out)


def metadata(m: dict) -> dict:
    return {"metadata": {
        "title": TITLE,
        "upload_type": "dataset",
        "description": md_to_html(build.body(m)),
        "creators": [{"name": "TaxLocus"}],
        "access_right": "open",
        "license": "cc-by-4.0",
        "version": m["dataset_version"],
        "publication_date": m["last_changed"],
        "keywords": build.KEYWORDS,
        "related_identifiers": [
            {"identifier": "https://github.com/taxlocus/taxlocus-data", "relation": "isSupplementTo", "scheme": "url"},
            {"identifier": "https://huggingface.co/datasets/taxlocus/us-sales-tax-rates", "relation": "isIdenticalTo", "scheme": "url"},
        ],
        "notes": "Sales-tax data by TaxLocus, https://taxlocus.com. Informational only, not tax advice.",
    }}


def files(m: dict) -> list[pathlib.Path]:
    out = [build.DATA / f for f in m["files"]] + [build.DATA / "manifest.json"]
    return out + [build.ROOT / f for f in ROOT_FILES if (build.ROOT / f).exists()]


def find(drafts_only: bool):
    """Our depositions, newest first. Zenodo's search is by the token's own uploads."""
    deps = call("GET", "/deposit/depositions?size=100&sort=mostrecent")
    ours = [d for d in deps if d.get("title") == TITLE or d.get("metadata", {}).get("title") == TITLE]
    return [d for d in ours if not d.get("submitted")] if drafts_only else ours


def upload(dep: dict, paths: list[pathlib.Path]) -> None:
    dep = call("GET", f"/deposit/depositions/{dep['id']}")  # list entries lack links.bucket
    for f in dep.get("files", []):  # a new version starts with the old files: replace them all
        call("DELETE", f["links"]["self"])
    bucket = dep["links"]["bucket"]
    for p in paths:
        name = p.name if p.parent != build.ROOT / "scripts" else "validate.py"
        call("PUT", f"{bucket}/{name}", raw=p.read_bytes(), ctype="application/octet-stream")


def main() -> int:
    if not TOKEN:
        print("zenodo: ZENODO_TOKEN not set, skipped")
        return 0
    m = build.load_manifest()
    draft = next(iter(find(drafts_only=True)), None)

    if "--publish" in sys.argv:
        if not draft:
            sys.exit("zenodo: no draft to publish; run without --publish first")
        rec = call("POST", f"/deposit/depositions/{draft['id']}/actions/publish")
        print(f"zenodo: published {rec['doi']}  {rec['links']['html']}")
        print(f"zenodo: all-versions DOI {rec.get('conceptdoi', '')}")
        return 0

    if draft is None:
        published = find(drafts_only=False)
        if published:
            newv = call("POST", f"/deposit/depositions/{published[0]['id']}/actions/newversion")
            draft = call("GET", newv["links"]["latest_draft"])
            print(f"zenodo: opened a new version of record {published[0]['id']}")
        else:
            draft = call("POST", "/deposit/depositions", body={})
            print("zenodo: created a new draft")
    call("PUT", f"/deposit/depositions/{draft['id']}", body=metadata(m))
    upload(draft, files(m))
    draft = call("GET", f"/deposit/depositions/{draft['id']}")
    print(f"zenodo: draft {draft['id']} ready for review, dataset {m['dataset_version']} "
          f"({len(draft.get('files', []))} files)")
    print(f"zenodo: review at {draft['links']['html']}")
    print(f"zenodo: reserved DOI {draft['metadata'].get('prereserve_doi', {}).get('doi', '(assigned on publish)')}")
    print("zenodo: nothing is public yet. Publish with: python3 portals/zenodo.py --publish")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
