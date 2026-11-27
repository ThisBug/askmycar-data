# askmycar open data

Two tables behind the EV reference site, published so every number the site prints can be
re-checked without scraping it. Nothing is recalculated on export: the CSVs are written straight
from the same source files that build the pages, so a mismatch between CSV and page is a bug.

The sites these tables support:

- **askmycar.com** — OBD-II fault codes, symptoms and repair cost ranges: https://askmycar.com/
- **ev.askmycar.com** — what an EV actually costs to run, state by state: https://ev.askmycar.com/
- **streetlegal.askmycar.com** — tint limits, inspections and EV fees, with the statute for each: https://streetlegal.askmycar.com/
## The tables

Two tables, exported from the same source files that build https://ev.askmycar.com/ . They are
here so anyone can re-check a figure the site prints, or use the data without scraping the pages.

Nothing is recalculated on export: `python ops/dist/export_csv.py` reads
`apps/ev/src/data/states.ts` and `apps/ev/src/data/models.ts` and writes these CSVs. If the CSV
and the page disagree, one of them is a bug — they come from the same file.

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

## Licence

The underlying figures are US government data (EIA, DOE/EPA fueleconomy.gov), public domain.
The export and the column choices are released under CC0.

