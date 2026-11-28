"""把主站已放行的 OBD 码与症状导出成两张 CSV（公开仓复现副本）。

原则和 legal / ev 那几张表一样：只搬运，不计算、不改口径。CSV 里的每个值，
必须能在 https://askmycar.com/ 对应页面（或其同源 JSON 源文件）里找到同一个值；
不补派生数字、不四舍五入、不平均。

放行判据不是 JSON 里的 content_ready 键（它可能是 false），而是构建产物：
dist/obd 下存在以「码小写」命名的目录、dist/symptoms 下存在以 slug 命名的目录。

【路径假设】本文件是 askmycar-data 公开仓里的复现副本，本身不含站点源码。
它假定同一台机器上克隆了 askmycar 站点仓，且与本数据仓同级、目录名为 `site`
（即 `<data-repo>/../site`）。脚本按候选路径自适应解析站点仓根目录；在原工作
布局（仓外 `ops/dist/` 副本 / 仓内 `site/ops/dist/` 镜像）下也能回放。

用法（在站点仓与数据仓同级克隆的前提下）：
  python scripts/export_obd_csv.py
输出（写回站点仓的数据目录）：
  <site>/data/us-obd-codes-2026-11.csv
  <site>/data/us-obd-symptoms-2026-11.csv
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

_here = Path(__file__).resolve()
_candidates = [
    _here.parents[2] / "site",
    _here.parents[1] / "site",
    _here.parents[3] / "site",
]
SITE_ROOT = next((p for p in _candidates if p.is_dir()), _here.parents[2] / "site")
CODES_SRC = SITE_ROOT / "src" / "data" / "codes"
SYMP_SRC = SITE_ROOT / "src" / "data" / "symptoms"
DIST_OBD = SITE_ROOT / "dist" / "obd"
DIST_SYMP = SITE_ROOT / "dist" / "symptoms"
OUT_CODES = SITE_ROOT / "data" / "us-obd-codes-2026-11.csv"
OUT_SYMP = SITE_ROOT / "data" / "us-obd-symptoms-2026-11.csv"

SITE = "https://askmycar.com"
SEP = " | "


def s(value) -> str:
    """None → 空串；其余原样转字符串，不做格式化。"""
    return "" if value is None else str(value)


def join(values) -> str:
    return SEP.join(str(v) for v in (values or []))


def load_codes() -> list[dict]:
    dist_dirs = {p.name for p in DIST_OBD.iterdir() if p.is_dir()}
    rows = []
    for f in sorted(CODES_SRC.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        page_slug = d["code"].lower()
        if page_slug not in dist_dirs:
            continue
        rows.append(d)
    return rows


def flat_code(d: dict) -> dict:
    sev = d.get("severity") or {}
    usab = d.get("usability") or {}
    win = usab.get("window") or {}
    page_slug = d["code"].lower()
    return {
        "code": d["code"],
        "code_family": d["code"][0],
        "name": d["name"],
        "data_slug": d["slug"],
        "page_slug": page_slug,
        "severity_level": s(sev.get("level")),
        "severity_note": s(sev.get("note")),
        "can_drive": s(usab.get("can_drive")),
        "drive_window_value": s(win.get("value")),
        "drive_window_unit": s(win.get("unit")),
        "drive_window_confidence": s(win.get("confidence")),
        "conditions": join(usab.get("conditions")),
        "hard_stops": join(usab.get("hard_stops")),
        "source_url": f"{SITE}/obd/{page_slug}/",
    }


def load_symptoms() -> list[dict]:
    dist_dirs = {p.name for p in DIST_SYMP.iterdir() if p.is_dir()}
    rows = []
    for f in sorted(SYMP_SRC.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        if d["slug"] not in dist_dirs:
            continue
        rows.append(d)
    return rows


def flat_symptom(d: dict) -> dict:
    drive = d.get("canDrive") or {}
    return {
        "slug": d["slug"],
        "title": d["title"],
        "one_liner": d.get("oneLiner", ""),
        "can_drive_verdict": s(drive.get("verdict")),
        "can_drive_text": s(drive.get("text")),
        "likely_codes": join(d.get("likelyCodes")),
        "stop_if": join(d.get("stopIf")),
        "source_url": f"{SITE}/symptoms/{d['slug']}/",
    }


def write_csv(out: Path, rows: list[dict]) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    codes = load_codes()
    symps = load_symptoms()

    code_rows = [flat_code(d) for d in codes]
    symp_rows = [flat_symptom(d) for d in symps]

    write_csv(OUT_CODES, code_rows)
    write_csv(OUT_SYMP, symp_rows)

    print(f"{OUT_CODES.name}: {len(code_rows)} 行，{len(code_rows[0])} 列")
    print(f"{OUT_SYMP.name}: {len(symp_rows)} 行，{len(symp_rows[0])} 列")
    print("码:", ", ".join(r["code"] for r in code_rows))
    print("症状:", ", ".join(r["slug"] for r in symp_rows))


if __name__ == "__main__":
    sys.exit(main())
