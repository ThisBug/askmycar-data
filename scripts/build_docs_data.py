"""Generate the static data JSON the docs/ browser reads, from the root CSVs.

Run from the repository root:

    python scripts/build_docs_data.py

Reads the five published CSVs at the repo root, writes one JSON per dataset
under ``docs/data/`` plus a ``manifest.json``. Every JSON records the SHA-256 of
the source CSV bytes, so a hand-edit to the generated file can be detected by
re-running this script and comparing hashes. Nothing is fetched over the
network; numbers are copied verbatim from the CSV, not recalculated.

The generated JSON schema mirrors the machine-readable endpoints on the three
live sites:

    { dataset, title, description, license, source_url, generated_at,
      count, columns, search_columns, table_columns, rows, source_sha256 }
"""

from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "docs" / "data"
RAW_BASE = "https://raw.githubusercontent.com/ThisBug/askmycar-data/v1.0/"

# id -> source CSV, UI metadata. search_columns are matched by the browser box;
# table_columns are the columns shown in the result table (in order).
DATASETS = [
    {
        "id": "obd-codes",
        "csv": "us-obd-codes-2026-11.csv",
        "title": "OBD-II trouble codes",
        "description": "One row per released OBD-II code: name, severity, drivability verdict, causes and cost range.",
        "search_columns": ["code", "name"],
        "table_columns": ["code", "name", "severity_level", "can_drive", "source_url"],
    },
    {
        "id": "obd-symptoms",
        "csv": "us-obd-symptoms-2026-11.csv",
        "title": "Symptoms",
        "description": "One row per symptom: keep-driving verdict, likely codes and stop-if conditions.",
        "search_columns": ["title", "one_liner", "likely_codes"],
        "table_columns": ["title", "can_drive_verdict", "likely_codes", "source_url"],
    },
    {
        "id": "us-residential-electricity",
        "csv": "us-residential-electricity-aug-2026.csv",
        "title": "Residential electricity by state",
        "description": "One row per state: residential cents/kWh, public stations, ports and DCFC ports.",
        "search_columns": ["state_name", "state_code"],
        "table_columns": ["state_name", "residential_cents_per_kwh", "public_charging_stations", "public_ports", "dcfc_ports"],
    },
    {
        "id": "epa-ev-efficiency",
        "csv": "epa-ev-efficiency-2026.csv",
        "title": "EPA EV efficiency",
        "description": "One row per 2026 model: range, MPGe, kWh per 100 miles, 240V charge time and annual fuel cost.",
        "search_columns": ["brand", "name", "slug"],
        "table_columns": ["brand", "name", "model_year", "mpge", "epa_range_mi", "kwh_per_100mi", "epa_annual_fuel_cost_usd"],
    },
    {
        "id": "us-vehicle-rules",
        "csv": "us-vehicle-rules-2026-11.csv",
        "title": "State vehicle rules",
        "description": "One row per state: tint, inspection/emissions, EV fee, child-seat and helmet rules with statute links.",
        "search_columns": ["state_name", "state_code"],
        "table_columns": ["state_name", "inspection_cadence", "ev_fee_headline", "helmet_requirement", "child_seat_age_rule"],
    },
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    generated_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    manifest = {"generated_at": generated_at, "license": "CC0-1.0", "datasets": []}

    for ds in DATASETS:
        csv_path = ROOT / ds["csv"]
        raw = csv_path.read_bytes()
        sha = sha256_bytes(raw)

        text = raw.decode("utf-8-sig")
        reader = csv.DictReader(text.splitlines())
        columns = reader.fieldnames or []
        rows = [ {k: (v or "").strip() for k, v in row.items()} for row in reader ]

        payload = {
            "dataset": ds["id"],
            "title": ds["title"],
            "description": ds["description"],
            "license": "CC0-1.0",
            "source_url": RAW_BASE + ds["csv"],
            "generated_at": generated_at,
            "count": len(rows),
            "columns": columns,
            "search_columns": ds["search_columns"],
            "table_columns": ds["table_columns"],
            "rows": rows,
            "source_sha256": sha,
        }

        out_file = DATA_DIR / f"{ds['id']}.json"
        out_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

        manifest["datasets"].append({
            "id": ds["id"],
            "title": ds["title"],
            "file": f"data/{ds['id']}.json",
            "csv": ds["csv"],
            "count": len(rows),
            "source_sha256": sha,
            "source_url": RAW_BASE + ds["csv"],
        })
        print(f"{ds['id']}: {len(rows)} rows, sha256 {sha[:12]}… -> {out_file.relative_to(ROOT)}")

    manifest_path = DATA_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"manifest -> {manifest_path.relative_to(ROOT)} ({len(manifest['datasets'])} datasets)")


if __name__ == "__main__":
    main()
