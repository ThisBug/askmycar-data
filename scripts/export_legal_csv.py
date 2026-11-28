"""把 streetlegal 的州合规规则导出成一份 CSV（公开仓复现副本）。

原则和 ev 站那两张表一样：只搬运，不计算、不改口径。CSV 里的每个数、每条法条号，
必须能在 https://streetlegal.askmycar.com/ 的页面上逐字找到同一个值。

这里不用正则抠字段——states.ts 是嵌套对象、字符串里带引号和 unicode 转义，
正则一碰就碎。改成一个只认字面量的极简解析器，把整段对象树读成 Python 字典。

【路径假设】本文件是 askmycar-data 公开仓里的复现副本，本身不含站点源码。
它假定同一台机器上克隆了 askmycar 站点仓，且与本数据仓同级、目录名为 `site`
（即 `<data-repo>/../site`）。脚本按候选路径自适应解析站点仓根目录；在原工作
布局（仓外 `ops/dist/` 副本 / 仓内 `site/ops/dist/` 镜像）下也能回放。

用法（在站点仓与数据仓同级克隆的前提下）：
  python scripts/export_legal_csv.py
输出（写回站点仓的数据目录）：
  <site>/data/us-vehicle-rules-2026-11.csv
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

_here = Path(__file__).resolve()
_candidates = [
    _here.parents[2] / "site",
    _here.parents[1] / "site",
    _here.parents[3] / "site",
]
SITE_ROOT = next((p for p in _candidates if p.is_dir()), _here.parents[2] / "site")
SRC = SITE_ROOT / "apps" / "streetlegal" / "src" / "data" / "states.ts"
OUT = SITE_ROOT / "data" / "us-vehicle-rules-2026-11.csv"


def unesc(raw: str) -> str:
    out, i = [], 0
    while i < len(raw):
        c = raw[i]
        if c == "\\" and i + 1 < len(raw):
            n = raw[i + 1]
            if n == "u":
                out.append(chr(int(raw[i + 2 : i + 6], 16)))
                i += 6
                continue
            if n in "nrtbf":
                out.append({"n": "\n", "r": "\r", "t": "\t", "b": "\b", "f": "\f"}[n])
                i += 2
                continue
            out.append(n)
            i += 2
            continue
        out.append(c)
        i += 1
    return "".join(out)


class Literal:
    """只解析 TS 对象/数组字面量，不执行任何东西。"""

    def __init__(self, text: str, pos: int = 0):
        self.s, self.i = text, pos

    def skip(self) -> None:
        while self.i < len(self.s):
            c = self.s[self.i]
            if c in " \t\r\n,":
                self.i += 1
                continue
            if self.s.startswith("//", self.i):
                j = self.s.find("\n", self.i)
                self.i = len(self.s) if j < 0 else j + 1
                continue
            if self.s.startswith("/*", self.i):
                j = self.s.find("*/", self.i)
                self.i = len(self.s) if j < 0 else j + 2
                continue
            break

    def string(self) -> str:
        q = self.s[self.i]
        self.i += 1
        buf = []
        while self.s[self.i] != q:
            if self.s[self.i] == "\\":
                buf.append(self.s[self.i : self.i + 2])
                self.i += 2
                if buf[-1].startswith("\\u"):
                    buf[-1] += self.s[self.i : self.i + 4]
                    self.i += 4
                continue
            buf.append(self.s[self.i])
            self.i += 1
        self.i += 1
        return unesc("".join(buf))

    def obj(self) -> dict:
        self.i += 1  # {
        out: dict = {}
        while True:
            self.skip()
            if self.s[self.i] == "}":
                self.i += 1
                return out
            if self.s[self.i] in "'\"":
                key = self.string()
            else:
                m = re.compile(r"[A-Za-z_$][\w$]*").match(self.s, self.i)
                if not m:
                    raise ValueError(f"key expected at {self.i}: {self.s[self.i:self.i+40]!r}")
                key = m.group()
                self.i = m.end()
            self.skip_colon()
            out[key] = self.value()
            self.skip()

    def skip_colon(self) -> None:
        while self.s[self.i] in " \t\r\n":
            self.i += 1
        if self.s[self.i] != ":":
            raise ValueError(f"colon expected at {self.i}: {self.s[self.i:self.i+40]!r}")
        self.i += 1

    def arr(self) -> list:
        self.i += 1  # [
        out: list = []
        while True:
            self.skip()
            if self.s[self.i] == "]":
                self.i += 1
                return out
            out.append(self.value())
            self.skip()

    def value(self):
        self.skip()
        c = self.s[self.i]
        if c == "{":
            return self.obj()
        if c == "[":
            return self.arr()
        if c in "'\"":
            return self.string()
        m = re.compile(r"-?\d+(?:\.\d+)?").match(self.s, self.i)
        if m:
            self.i = m.end()
            raw = m.group()
            return float(raw) if "." in raw else int(raw)
        m = re.compile(r"[A-Za-z_$][\w$]*").match(self.s, self.i)
        if m:
            self.i = m.end()
            word = m.group()
            if word == "true":
                return True
            if word == "false":
                return False
            if word in ("null", "undefined"):
                return None
            raise ValueError(f"unexpected identifier {word!r} as value")
        raise ValueError(f"unexpected char {c!r} at {self.i}")


def load_states() -> list[dict]:
    text = SRC.read_text(encoding="utf-8")
    anchor = text.index("export const STATES")
    pos = text.index("=", anchor) + 1
    while text[pos] in " \t":
        pos += 1
    # 跳过类型标注 `StateRules[]`
    pos = text.index("[", pos)
    return Literal(text, pos).arr()


def flat(s: dict) -> dict:
    tint, insp, ev, kid, hat = s["tint"], s["inspection"], s["evFee"], s["childSeat"], s["helmet"]
    return {
        "state_code": s["code"],
        "state_slug": s["slug"],
        "state_name": s["name"],
        "tint_stance": s["stance"],
        "tint_front_side": tint["frontSide"],
        "tint_back_side": tint["backSide"],
        "tint_rear": tint["rear"],
        "tint_windshield": tint["windshield"],
        "tint_reflectivity": tint["reflectivity"],
        "tint_colors_banned": tint["colorsBanned"],
        "tint_medical_exemption": tint["medical"],
        "tint_penalty": tint["penalty"],
        "tint_statute": tint["statute"],
        "tint_statute_url": tint["statuteUrl"],
        "inspection_cadence": insp["cadence"],
        "inspection_headline": insp["headline"],
        "inspection_emissions": insp["emissions"],
        "inspection_cost": insp["cost"],
        "inspection_source_label": insp["sourceLabel"],
        "inspection_source_url": insp["sourceUrl"],
        "ev_fee_bev_usd": ev["bev"],
        "ev_fee_phev_usd": "" if ev["phev"] is None else ev["phev"],
        "ev_fee_headline": ev["headline"],
        "ev_fee_source_label": ev["sourceLabel"],
        "ev_fee_source_url": ev["sourceUrl"],
        "child_seat_age_rule": kid["ageRule"],
        "child_seat_height_rule": kid["heightRule"],
        "child_seat_penalty": kid["penalty"],
        "child_seat_statute": kid["statute"],
        "child_seat_statute_url": kid["statuteUrl"],
        "helmet_requirement": hat["requirement"],
        "helmet_exemption": hat["exemption"],
        "helmet_standard": hat["standard"],
        "helmet_penalty": hat["penalty"],
        "helmet_statute": hat["statute"],
        "helmet_statute_url": hat["statuteUrl"],
    }


def main() -> None:
    states = load_states()
    rows = [flat(s) for s in states]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"{OUT.name}: {len(rows)} 行，{len(rows[0])} 列")
    print("州:", ", ".join(r["state_code"] for r in rows))


if __name__ == "__main__":
    sys.exit(main())
