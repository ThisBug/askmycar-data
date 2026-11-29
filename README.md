# askmycar open data

Five tables behind three reference sites, published so every number those sites print can be
re-checked without scraping a page. Nothing is recalculated on export: the CSVs are written
straight from the same source files that build the pages, so a mismatch between CSV and page is
a bug in one of them. The exporters live in `scripts/`: `export_csv.py` builds the EV tables,
`export_legal_csv.py` the state vehicle rules, and `export_obd_csv.py` the OBD code and symptom
tables. `publish_data_repo.py` assembles this repository's published files, and
`verify_public_repo.py` re-checks the published files against it.

The sites these tables support:

- **askmycar.com** — OBD-II fault codes, the symptoms they cause, and repair cost ranges:
  https://askmycar.com/
- **ev.askmycar.com** — what an EV actually costs to run, state by state:
  https://ev.askmycar.com/
- **streetlegal.askmycar.com** — tint limits, inspections, EV fees, child seats and helmets,
  with the statute behind each: https://streetlegal.askmycar.com/

Every table is also served as JSON from the sites themselves, with CORS open, for code that
would rather fetch than download:

- https://askmycar.com/data/obd-codes.json · https://askmycar.com/data/obd-symptoms.json
- https://ev.askmycar.com/data/us-residential-electricity.json · https://ev.askmycar.com/data/epa-ev-efficiency.json
- https://streetlegal.askmycar.com/data/us-vehicle-rules.json

Each response carries `dataset`, `description`, `license`, `source_url`, `generated_at`,
`count`, `columns` and `rows`, with the row values identical to the CSV.

## Packaged copies

The CSVs here are the source of truth and are free. If you would rather not assemble them,
the same files are also sold pre-packaged, with a schema, a field dictionary, a changelog and
citation metadata — the archives contain byte-identical CSVs, nothing extra is invented for
the paid version:

- Full five-table pack, 233 rows — US$19: https://payhip.com/b/W1ybL
- OBD slice: 52 codes + 36 symptoms — US$12: https://payhip.com/b/lsySw
- EV slice: 51 states + 83 EPA trims — US$12: https://payhip.com/b/48IcF
- Free five-row sample, one row from each table — US$0: https://payhip.com/b/FPMvb

## Cite this

Links below are pinned to fixed refs, not `main`, so a citation does not drift as files are added.
The two OBD tables are pinned to commit `c36e5787a7c437c3794e715a63ee2101a5e82c7a` (the commit carrying the final CSV snapshots); this
README is pinned to the `v1.0` release tag.

- This README — https://raw.githubusercontent.com/ThisBug/askmycar-data/v1.0/README.md
- `us-obd-codes-2026-11.csv` — https://raw.githubusercontent.com/ThisBug/askmycar-data/c36e5787a7c437c3794e715a63ee2101a5e82c7a/us-obd-codes-2026-11.csv
- `us-obd-symptoms-2026-11.csv` — https://raw.githubusercontent.com/ThisBug/askmycar-data/c36e5787a7c437c3794e715a63ee2101a5e82c7a/us-obd-symptoms-2026-11.csv

## us-residential-electricity-aug-2026.csv

| Column | Unit | Meaning |
|---|---|---|
| `state_slug` | — | URL segment used on the site, e.g. `california` |
| `state_code` | — | Two-letter postal code |
| `state_name` | — | State name |
| `residential_cents_per_kwh` | cents/kWh | Average **residential** price, August 2026 monthly average |
| `public_charging_stations` | count | Public charging stations in the state |
| `public_ports` | count | Public charging ports (all levels) |
| `dcfc_ports` | count | DC fast-charge ports |

Source: U.S. Energy Information Administration, *Electric Power Monthly* Table 5.6.A
"Average Price of Electricity to Ultimate Customers by End-Use Sector, by State" —
<https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_6_a>. Charger counts:
AFDC <https://afdc.energy.gov/stations/states> (2026-10-29).

Read the **Residential** column, not **All Sectors**: the all-sector average is several cents
lower and would understate what a household pays. And this is a **single month** — August is a
summer peak, so treat it as the high end rather than an annual mean.

## epa-ev-efficiency-2026.csv

| Column | Unit | Meaning |
|---|---|---|
| `slug` | — | Model page on the site, e.g. `tesla-model-3` |
| `brand`, `name` | — | Make and trim as EPA lists it |
| `model_year` | year | Model year of the EPA record |
| `drivetrain` | — | RWD / AWD / FWD as EPA codes it |
| `body_class` | — | EPA class string |
| `epa_range_mi` | miles | EPA range for **that** trim |
| `mpge` | MPGe | EPA combined |
| `kwh_per_100mi` | kWh/100 mi | EPA combined consumption |
| `charge_240v_hours` | hours | EPA 240 V full-charge time |
| `epa_annual_fuel_cost_usd` | USD/year | EPA annual fuel cost at its national electricity average |
| `epa_vehicle_id` | — | fueleconomy.gov vehicle id |
| `source_url` | URL | `https://www.fueleconomy.gov/ws/rest/vehicle/{id}` for that row |

One trim only per model: the one with the longest EPA range, because that is the figure the
model page leads with. Other trims rate differently — the site says which trim each number
belongs to, and so should anyone quoting it.

## us-vehicle-rules-2026-11.csv

One row per state, 36 columns, the rules behind https://streetlegal.askmycar.com/ . Checked
**November 2026** against the statute or DMV page named in each row — every rule carries its own
`*_statute` / `*_source_url`, so a row can be traced without trusting us.

| Column group | What it holds |
|---|---|
| `state_code`, `state_slug`, `state_name` | Postal code, URL segment, name |
| `tint_stance` | Our grouping: `strictest` / `middle` / `loosest` |
| `tint_front_side` | Minimum VLT for front side windows, as the state measures it (through glass + film) |
| `tint_front_side` vs `tint_back_side`, `tint_rear` | Front is the enforced one; back and rear are often unregulated when the car has both outside mirrors — that is stated in the cell, not left blank |
| `tint_windshield`, `tint_reflectivity`, `tint_colors_banned`, `tint_medical_exemption`, `tint_penalty` | Windshield strip rule, reflectivity cap, banned colours, medical route, what a violation costs |
| `tint_statute`, `tint_statute_url` | The section the numbers come from |
| `inspection_cadence` | `none` / `annual` / `biennial` / `county` (only some counties) |
| `inspection_headline`, `inspection_emissions`, `inspection_cost` | What is tested, whether it is emissions-only, what it costs |
| `ev_fee_bev_usd`, `ev_fee_phev_usd` | Annual EV / plug-in surcharge in USD; empty = the state does not distinguish |
| `ev_fee_headline`, `ev_fee_source_label`, `ev_fee_source_url` | Amount as printed on the site, and the statute behind it |
| `child_seat_age_rule`, `child_seat_height_rule`, `child_seat_penalty`, `child_seat_statute` | Age line, height exception, penalty, statute |
| `helmet_requirement`, `helmet_exemption`, `helmet_standard`, `helmet_penalty`, `helmet_statute` | Who must wear one, adult exemption, standard, penalty, statute |

Two things this table will not do. It does not carry a figure that could not be found in a
statute or official page — where the law is silent the cell says so in words. And it does not
average states together: these are the rules as written, current as of the check date, and they
change.

## Licence

The EIA and fueleconomy.gov figures are US government data, public domain. The state vehicle
rules are transcribed from statutes and official DMV pages cited in each row — the transcription
and the column choices are released under CC0.

## us-obd-codes-2026-11.csv

One row per released OBD-II code, 52 rows, behind https://askmycar.com/obd/ . The source
folder holds 266 code JSONs; only the 52 whose built page exists under `dist/obd/` (page
slug = the code lowercased) are exported — the other 214 have no published page and are
not carried here.

| Column | Unit | Meaning |
|---|---|---|
| `code` | — | OBD-II code as printed on the page, e.g. `P0420` |
| `code_family` | — | Code series: first letter of the code, `P` / `B` / `C` / `U` |
| `name` | — | Code name as the page prints it |
| `data_slug` | — | Long slug in the source JSON; not the URL segment |
| `page_slug` | — | URL segment, the code lowercased, e.g. `p0420` |
| `severity_level` | — | Severity tier from the code JSON: `safe` / `caution` / `stop` |
| `severity_note` | — | Severity note text from the same block |
| `can_drive` | — | Usability verdict: `yes` / `conditional` / `no` |
| `drive_window_value` | number | Planned driving window number; empty when no window is stated |
| `drive_window_unit` | — | Window unit: `days` / `week` / `weeks` / `month` / `months`; empty when no window |
| `drive_window_confidence` | — | `estimate`, or empty when no window is stated |
| `conditions` | list | Keep-driving conditions; several items joined by ` \| ` |
| `hard_stops` | list | Stop-and-park conditions; several items joined by ` \| ` |
| `source_url` | URL | Full absolute URL of the code page, no `.html`, no `www` |

The per-code risks table (timeframe, risk, repair band) is not carried in this CSV.
Multi-value cells use ` | ` (space, pipe, space) as the separator; an empty cell means the
source had no item, not a missing export. Every row's `source_url` points to its own page:
`https://askmycar.com/obd/{page_slug}/`. The CSV and the page come from the same source
file, so a mismatch between them is a bug in one of them.

Known limitation: `source_url` is not a field stored in the code JSON — it is assembled
from `page_slug` at export time. If a page's slug is renamed later, the links already
written into an older CSV will break; the row itself is still valid, only the URL needs to
be rebuilt from the current slug.

## us-obd-symptoms-2026-11.csv

One row per symptom page, 36 rows, behind https://askmycar.com/symptoms/ . All 36 symptom
JSONs have a built page, so every source row is exported.

| Column | Unit | Meaning |
|---|---|---|
| `slug` | — | Symptom page URL segment, e.g. `ac-blows-warm-air` |
| `title` | — | Symptom title as the page prints it |
| `one_liner` | — | One-line summary shown under the title |
| `can_drive_verdict` | — | Drive verdict: `safe` / `caution` / `stop` |
| `can_drive_text` | — | Full drivability note from the symptom JSON, copied verbatim; not truncated or rewritten |
| `likely_codes` | list | Codes the symptom commonly sets; several joined by ` \| `; empty means no code is recorded for it |
| `stop_if` | list | Stop-and-get-it-looked-at conditions; several joined by ` \| ` |
| `source_url` | URL | Full absolute URL of the symptom page, no `.html`, no `www` |

There is no check-count column: the symptom page renders an ordered list of first checks
but prints no standalone count, so none is exported rather than derived. Multi-value cells
use ` | ` (space, pipe, space). Every row's `source_url` points to its own page:
`https://askmycar.com/symptoms/{slug}/`. The CSV and the page come from the same source
file, so a mismatch between them is a bug in one of them.

Known limitation: `source_url` is not a field stored in the symptom JSON — it is assembled
from `slug` at export time. If a symptom page's slug is renamed later, the links already
written into an older CSV will break; the row itself is still valid, only the URL needs to
be rebuilt from the current slug.
