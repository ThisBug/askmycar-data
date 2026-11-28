"""拼装公开数据仓的内容目录（公开仓复现副本）。

仓库版 README 和站内 site/data/README.md 只差开头一段（仓库版要放三站完整 URL 和
仓库定位），正文必须逐字一致，否则同一个字段会在两处有两种说法。

【路径假设】本文件是 askmycar-data 公开仓里的复现副本，本身不含站点源码。
它假定同一台机器上克隆了 askmycar 站点仓，且与本数据仓同级、目录名为 `site`
（即 `<data-repo>/../site`）。脚本按候选路径自适应解析站点仓根目录；在原工作
布局（仓外 `ops/dist/` 副本 / 仓内 `site/ops/dist/` 镜像）下也能回放。

用法（在站点仓与数据仓同级克隆的前提下）：
  python scripts/publish_data_repo.py
输出：
  %TEMP%\\askmycar-data-publish\\  已填充 README.md + 五份 CSV
"""

from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

_here = Path(__file__).resolve()
_candidates = [
    _here.parents[2] / "site",
    _here.parents[1] / "site",
    _here.parents[3] / "site",
]
SITE_ROOT = next((p for p in _candidates if p.is_dir()), _here.parents[2] / "site")
DATA = SITE_ROOT / "data"
OUT = Path(tempfile.gettempdir()) / "askmycar-data-publish-v2"

CSVS = [
    "us-residential-electricity-aug-2026.csv",
    "epa-ev-efficiency-2026.csv",
    "us-vehicle-rules-2026-11.csv",
    "us-obd-codes-2026-11.csv",
    "us-obd-symptoms-2026-11.csv",
]

HEAD = """# askmycar open data

Five tables behind three reference sites, published so every number those sites print can be
re-checked without scraping a page. Nothing is recalculated on export: the CSVs are written
straight from the same source files that build the pages, so a mismatch between CSV and page is
a bug in one of them. The exporters live in `scripts/`: `export_csv.py` builds the EV tables,
`export_legal_csv.py` the state vehicle rules, and `export_obd_csv.py` the OBD code and symptom
tables. `verify_public_repo.py` re-checks the published files against this repository.

The sites these tables support:

- **askmycar.com** — OBD-II fault codes, the symptoms they cause, and repair cost ranges:
  https://askmycar.com/
- **ev.askmycar.com** — what an EV actually costs to run, state by state:
  https://ev.askmycar.com/
- **streetlegal.askmycar.com** — tint limits, inspections, EV fees, child seats and helmets,
  with the statute behind each: https://streetlegal.askmycar.com/

"""

ANCHOR = "## us-residential-electricity-aug-2026.csv"


def main() -> None:
    body = (DATA / "README.md").read_text(encoding="utf-8")
    if ANCHOR not in body:
        raise SystemExit(f"site/data/README.md 里找不到锚点 {ANCHOR!r}")
    text = HEAD + body[body.index(ANCHOR) :]

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "README.md").write_text(text, encoding="utf-8", newline="\n")
    for name in CSVS:
        shutil.copy2(DATA / name, OUT / name)
    print(str(OUT))
    for name in sorted(p.name for p in OUT.iterdir()):
        print(" ", name, (OUT / name).stat().st_size)


if __name__ == "__main__":
    sys.exit(main())
