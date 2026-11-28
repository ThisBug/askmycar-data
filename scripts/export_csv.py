"""把 ev 站的两个 TS 数据文件导出成 CSV（公开仓复现副本）。

原则：只搬运，不计算、不改口径。CSV 里的每个数必须能在站内页面上找到同一个值，
否则读者会看到两份不一样的数字，比不发布更糟。

【路径假设】本文件是 askmycar-data 公开仓里的复现副本，本身不含站点源码。
它假定同一台机器上克隆了 askmycar 站点仓，且与本数据仓同级、目录名为 `site`
（即 `<data-repo>/../site`）。脚本按候选路径自适应解析站点仓根目录；在原工作
布局（仓外 `ops/dist/` 副本 / 仓内 `site/ops/dist/` 镜像）下也能回放。

用法（在站点仓与数据仓同级克隆的前提下）：
  python scripts/export_csv.py
输出（写回站点仓的数据目录）：
  <site>/data/us-residential-electricity-aug-2026.csv
  <site>/data/epa-ev-efficiency-2026.csv
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

_here = Path(__file__).resolve()
# 候选站点仓根目录：公开仓同级 ../site → 公开仓内 site/ → 仓外 ops/dist → 仓内镜像。
_candidates = [
    _here.parents[2] / "site",
    _here.parents[1] / "site",
    _here.parents[3] / "site",
]
SITE_ROOT = next((p for p in _candidates if p.is_dir()), _here.parents[2] / "site")
EV_DATA = SITE_ROOT / "apps" / "ev" / "src" / "data"
OUT = SITE_ROOT / "data"


def parse_states() -> list[dict]:
    text = (EV_DATA / "states.ts").read_text(encoding="utf-8")
    rows = []
    for m in re.finditer(
        r"row\(\s*'([^']+)',\s*'([^']+)',\s*'([^']+)',\s*([\d.]+),\s*(\d+),\s*(\d+),\s*(\d+)\s*\)",
        text,
    ):
        rows.append({
            "state_slug": m.group(1),
            "state_code": m.group(2),
            "state_name": m.group(3),
            "residential_cents_per_kwh": m.group(4),
            "public_charging_stations": m.group(5),
            "public_ports": m.group(6),
            "dcfc_ports": m.group(7),
        })
    return rows


def parse_models() -> list[dict]:
    text = (EV_DATA / "models.ts").read_text(encoding="utf-8")
    # 每个车型对象以 `slug: 'xxx',` 开头，到下一个 slug 之前都算这个对象
    chunks = re.split(r"(?=slug:\s*')", text)
    fields = {
        "brand": r"brand:\s*'([^']*)'",
        "name": r"name:\s*'([^']*)'",
        "model_year": r"year:\s*(\d+)",
        "drivetrain": r"drivetrain:\s*'([^']*)'",
        "body_class": r"bodyClass:\s*'([^']*)'",
        "epa_range_mi": r"rangeMi:\s*(\d+)",
        "mpge": r"mpge:\s*([\d.]+)",
        "kwh_per_100mi": r"kwhPer100mi:\s*([\d.]+)",
        "charge_240v_hours": r"charge240Hours:\s*([\d.]+)",
        "epa_annual_fuel_cost_usd": r"epaAnnualFuelCost:\s*(\d+)",
        "epa_vehicle_id": r"sourceUrl:\s*EPA\('(\d+)'\)",
    }
    rows = []
    for ch in chunks[1:]:
        slug = re.match(r"slug:\s*'([^']+)'", ch)
        if not slug:
            continue
        row = {"slug": slug.group(1)}
        for k, pat in fields.items():
            m = re.search(pat, ch)
            row[k] = m.group(1) if m else ""
        vid = row.get("epa_vehicle_id", "")
        row["source_url"] = f"https://www.fueleconomy.gov/ws/rest/vehicle/{vid}" if vid else ""
        rows.append(row)
    return rows


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    states = parse_states()
    p1 = OUT / "us-residential-electricity-aug-2026.csv"
    with p1.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(states[0].keys()))
        w.writeheader()
        w.writerows(states)
    print(f"{p1.name}: {len(states)} 行")

    models = parse_models()
    p2 = OUT / "epa-ev-efficiency-2026.csv"
    with p2.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(models[0].keys()))
        w.writeheader()
        w.writerows(models)
    print(f"{p2.name}: {len(models)} 行，字段 {len(models[0])} 个")


if __name__ == "__main__":
    main()
