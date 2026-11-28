"""回读公开仓已发布文件，两轮各取一次，核对关键断言（公开仓复现副本，自包含）。

【路径假设】本脚本不读本地站点仓，只走 GitHub raw 拉本仓文件；代理与 SSL 设置
与站点侧核对脚本一致（本地走 127.0.0.1:7897，不校验吊销）。它是 askmycar-data
公开仓里的复现副本，便于任何人在本地重跑这套核对。

用法：
  python scripts/verify_public_repo.py
"""

from __future__ import annotations

import ssl
import time
import urllib.error
import urllib.request

PROXY = "http://127.0.0.1:7897"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
BASE = "https://raw.githubusercontent.com/ThisBug/askmycar-data/main/"

CHECK = [
    (BASE + "README.md", lambda t: "askmycar.com" in t and "ev.askmycar.com" in t and "streetlegal.askmycar.com" in t),
    (BASE + "us-residential-electricity-aug-2026.csv", lambda t: t.count(",") > 300 and "29.75" in t),
    (BASE + "epa-ev-efficiency-2026.csv", lambda t: t.count(",") > 800 and "tesla-model-3" in t),
    (BASE + "us-vehicle-rules-2026-11.csv", lambda t: t.count(",") > 400 and "26708" in t and "new-jersey" in t),
    (BASE + "us-obd-codes-2026-11.csv", lambda t: "p0420" in t and "P0420" in t and t.strip().count("\n") + 1 == 53),
    (
        BASE + "us-obd-symptoms-2026-11.csv",
        lambda t: "ac-blows-warm-air" in t and t.strip().count("\n") + 1 == 37 and "can_drive_text" in t.splitlines()[0],
    ),
    ("https://github.com/ThisBug/askmycar-data", lambda t: "askmycar open data" in t or "Open tables" in t),
]

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
OPENER = urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}),
    urllib.request.HTTPSHandler(context=CTX),
)


def fetch(url: str, tries: int = 5) -> tuple[int, str]:
    last = ""
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with OPENER.open(req, timeout=45) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, ""
        except Exception as e:  # noqa: BLE001
            last = repr(e)
            time.sleep(2 * (i + 1))
    return 0, f"ERR {last}"


def main() -> None:
    for url, fn in CHECK:
        got = []
        for _ in range(2):
            code, body = fetch(url)
            got.append((code, fn(body)))
        print(f"{got[0][0]}/{got[1][0]} {'OK' if all(g[1] for g in got) else 'MISS'} {url}")

    for label, name in [
        ("电价 CSV", "us-residential-electricity-aug-2026.csv"),
        ("车型 CSV", "epa-ev-efficiency-2026.csv"),
        ("OBD 码 CSV", "us-obd-codes-2026-11.csv"),
        ("症状 CSV", "us-obd-symptoms-2026-11.csv"),
    ]:
        code, body = fetch(BASE + name, tries=3)
        if code == 200:
            print(f"{label} 行数 =", body.strip().count("\n") + 1)


if __name__ == "__main__":
    main()
