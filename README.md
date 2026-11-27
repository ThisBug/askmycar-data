# askmycar open data

Three tables behind three reference sites, published so every number those sites print can be
re-checked without scraping a page. Nothing is recalculated on export: the CSVs are written
straight from the same source files that build the pages, so a mismatch between CSV and page is
a bug in one of them.

The sites these tables support:

- **askmycar.com** — OBD-II fault codes, the symptoms they cause, and repair cost ranges:
  https://askmycar.com/
- **ev.askmycar.com** — what an EV actually costs to run, state by state:
  https://ev.askmycar.com/
- **streetlegal.askmycar.com** — tint limits, inspections, EV fees, child seats and helmets,
  with the statute behind each: https://streetlegal.askmycar.com/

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
