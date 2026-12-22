#!/usr/bin/env python3
"""Validate a copy of the TaxLocus open dataset against its manifest.

Published as ``scripts/validate.py`` in github.com/taxlocus/taxlocus-data by
db/seeds/export_open_data.py (dataset 5.0.0 on). Standard library only, Python
3.9 or newer, so anyone can run it on a download:

    python3 scripts/validate.py            # checks ./data
    python3 scripts/validate.py path/to/data

Checks, for every table in data/manifest.json:

* each listed file's sha256, byte size and row count;
* the CSV header is the table's documented columns, in order;
* the CSV and the JSON hold the same rows, value for value;
* no two rows share the table's unique key;
* every value of an enum column is one of the values the manifest (and so the
  data dictionary) lists.

Exits 0 when everything passes, 1 with one line per problem otherwise.
"""

from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import sys


def _csv_text(value: object) -> str:
    """The text csv.DictWriter wrote for a JSON value."""
    if value is None:
        return ""
    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def validate(data_dir: pathlib.Path) -> list[str]:
    # filing_forms carries long JSON cells; raise the csv module's field limit
    # for this call only (it is process-wide state).
    old_limit = csv.field_size_limit(min(sys.maxsize, 2**31 - 1))
    try:
        return _validate(data_dir)
    finally:
        csv.field_size_limit(old_limit)


def _validate(data_dir: pathlib.Path) -> list[str]:
    problems: list[str] = []
    manifest_path = data_dir / "manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [f"cannot read {manifest_path}: {exc}"]

    for name, facts in sorted((manifest.get("files") or {}).items()):
        path = data_dir / name
        if not path.exists():
            problems.append(f"{name}: listed in manifest.json but missing")
            continue
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != facts.get("sha256"):
            problems.append(f"{name}: sha256 does not match manifest.json")
        if len(raw) != facts.get("bytes"):
            problems.append(f"{name}: {len(raw)} bytes, manifest.json says {facts.get('bytes')}")

    for stem, table in sorted((manifest.get("tables") or {}).items()):
        columns = table.get("columns") or []
        key = table.get("key") or []
        enums = table.get("enums") or {}
        csv_path, json_path = data_dir / f"{stem}.csv", data_dir / f"{stem}.json"
        try:
            with csv_path.open(newline="", encoding="utf-8") as fh:
                reader = csv.DictReader(fh)
                header = reader.fieldnames or []
                csv_rows = list(reader)
            json_rows = json.loads(json_path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            problems.append(f"{stem}: cannot read its files: {exc}")
            continue

        if header != columns:
            problems.append(f"{stem}.csv: header {header} is not the documented columns {columns}")
        for label, n in (("csv", len(csv_rows)), ("json", len(json_rows))):
            listed = (manifest.get("files") or {}).get(f"{stem}.{label}", {}).get("rows")
            if n != table.get("rows") or (listed is not None and n != listed):
                problems.append(f"{stem}.{label}: {n} rows, manifest.json says {table.get('rows')}")

        for i, (c_row, j_row) in enumerate(zip(csv_rows, json_rows)):  # noqa: B905 (3.9)
            if list(j_row) != columns:
                problems.append(f"{stem}.json row {i}: keys {list(j_row)} are not the columns")
                break
            diff = [c for c in columns if c_row.get(c, "") != _csv_text(j_row.get(c))]
            if diff:
                problems.append(f"{stem} row {i}: CSV and JSON differ in {diff}")
                break

        if key:
            seen: set[tuple] = set()
            for i, row in enumerate(json_rows):
                k = tuple(_csv_text(row.get(c)) for c in key)
                if k in seen:
                    problems.append(f"{stem}: duplicate key {dict(zip(key, k))} at row {i}")  # noqa: B905
                    break
                seen.add(k)

        for col, allowed in sorted(enums.items()):
            bad = sorted({_csv_text(r.get(col)) for r in json_rows} - set(allowed) - {""})
            if bad:
                problems.append(f"{stem}.{col}: {bad[:10]} not in the documented set {allowed}")
    return problems


def main(argv: list[str]) -> int:
    root = pathlib.Path(__file__).resolve().parent.parent
    data_dir = pathlib.Path(argv[0]) if argv else root / "data"
    problems = validate(data_dir)
    for p in problems:
        print(f"FAIL {p}")
    if problems:
        return 1
    print(f"OK {data_dir}: every file matches manifest.json")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
