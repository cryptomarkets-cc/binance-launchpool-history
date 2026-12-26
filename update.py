"""Rebuilds README.md, a page for each programme and data/*.csv from the free CryptoMarkets tables. Standard library only: python3 update.py"""
import csv
import io
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from statistics import median

SITE = "https://cryptomarkets.cc"
REPO = "https://github.com/cryptomarkets-cc/binance-launchpool-history"
UA = f"binance-launchpool-history/1.0 (+{REPO})"
HERE = Path(__file__).resolve().parent
CREDIT = f"Data: [CryptoMarkets]({SITE})"
WHAT = {
    "launchpool": ("Binance Launchpool", "On Launchpool people lock BNB or stablecoins for a few days and receive a new token before it starts trading."),
    "hodler-airdrops": ("Binance HODLer Airdrops", "HODLer Airdrops give a new token to people who held BNB in Binance's Simple Earn on earlier days that Binance picks afterwards."),
    "megadrop": ("Binance Megadrop", "Megadrop gives a new token for locking BNB or completing Web3 quests before the token is listed."),
    "launchpad": ("Binance Launchpad", "Launchpad sells a new token to Binance's users before it starts trading."),
}


def fetch(programme: str) -> list:
    with urllib.request.urlopen(urllib.request.Request(f"{SITE}/data/binance-{programme}.csv", headers={"User-Agent": UA}), timeout=60) as r:
        return list(csv.DictReader(io.StringIO(r.read().decode("utf-8-sig"))))


def md(s: str) -> str:
    return s.replace("|", "\\|").replace("[", "\\[").replace("]", "\\]").replace("<", "&lt;")


def day(iso: str) -> str:
    d = datetime.strptime(iso[:10], "%Y-%m-%d")
    return f"{d:%b} {d.day}, {d.year}"


def price(s: str) -> str:
    return f"${s}" if s else ""


def percent(s: str) -> str:
    return "" if s == "" else f"{'+' if float(s) > 0 else '−' if float(s) < 0 else ''}{abs(float(s)):,.1f}%"


def now_on_binance(r: dict) -> str:
    if r["traded_on_binance"] == "yes":
        return "traded" + (f" as {r['ticker_now']}" if r["ticker_now"] else "")
    return f"left {day(r['left_binance'])}" if r["left_binance"] else "not traded"


def facts(rows: list) -> str:
    changes = [float(r["change_percent"]) for r in rows if r["change_percent"] != ""]
    traded = sum(r["traded_on_binance"] == "yes" for r in rows)
    out = f"{'All' if traded == len(rows) else f'{traded} of the'} {len(rows)} tokens are still traded on Binance."
    if changes:
        up = sum(c > 0 for c in changes)
        out += f" Against the close of its first day there, the median token has changed by {percent(str(median(changes)))}; {up or 'none'} of the {len(changes)} {'is' if up == 1 else 'are'} above it."
    return out


def table(rows: list) -> list:
    return ["| Announced | Project | Token | Close of the first day | Last price | Since the first day | On Binance |", "|---|---|---|---|---|---|---|"] + [
        f"| {f'[{day(r['announced'])}]({r['notice']})' if r['notice'] else day(r['announced'])} | {md(r['project'])} | {md(r['ticker'])} | {price(r['first_day_close_usdt'])} | {price(r['last_price_usdt'])} | {percent(r['change_percent'])} | {now_on_binance(r)} |" for r in rows]


def page(programme: str, rows: list, now: str) -> str:
    name, how = WHAT[programme]
    return "\n".join([
        f"# {name}: every project and what became of its token", "",
        f"As of {now}, {name} has had {len({(r['announced'], r['project']) for r in rows})} projects since {day(min(r['announced'] for r in rows))}. The newest: {md(rows[0]['project'])} ({md(rows[0]['ticker'])}), {day(rows[0]['announced'])}. {facts(rows)} {how}", "",
        *table(rows), "", f"[All programmes](README.md) · [CSV](data/{programme}.csv) · [live]({SITE}/data/binance-{programme}) · {CREDIT}", ""])


def readme(all_: dict, now: str) -> str:
    pool = all_["launchpool"]
    best = sorted((r for rows in all_.values() for r in rows if r["change_percent"] != ""), key=lambda r: -float(r["change_percent"]))[:10]
    return "\n".join([
        "# Binance Launchpool history: every project and its token's price since", "",
        f"Every Launchpool, HODLer Airdrops, Megadrop and Launchpad project with Binance's own notice, the close of the token's first day on Binance, the last price and the change. Updated {now}.", "",
        *[f"- **[{WHAT[p][0]}]({p}.md)**: {len(rows)} tokens, the newest {md(rows[0]['project'])} ({md(rows[0]['ticker'])}, {day(rows[0]['announced'])}). {facts(rows)}" for p, rows in all_.items()], "",
        "## Every Launchpool project, the newest first", "", *table(pool), "",
        "## The ten best of all four programmes since their first day", "", "| Token | Programme | First day | Since the first day |", "|---|---|---|---|",
        *[f"| {md(r['project'])} ({md(r['ticker'])}) | {WHAT[r['programme']][0].replace('Binance ', '')} | {day(r['first_day']) if r['first_day'] else ''} | {percent(r['change_percent'])} |" for r in best], "",
        "## How to read it", "",
        "- The projects and their days come from Binance's own announcements; every row links to its notice.",
        "- The prices are those of the pair with USDT on Binance: the close of the first day (UTC) and the last price. A delisted token keeps the price of its last day there.",
        "- A token that Binance swapped for a new one is followed into it at the rate of the swap.",
        "- The change is counted from the close of the first trading day, not from what a participant paid. What earlier tokens did says nothing about the next one.", "",
        "## Data", "", *[f"- [data/{p}.csv](data/{p}.csv): {WHAT[p][0]}, {len(rows)} rows" for p, rows in all_.items()], "",
        "`update.py` rebuilds everything once a day. No key needed.", "",
        "## See also", "",
        f"- [What became of every coin listed in 2026]({SITE}/data/listing-performance-2026) on 11 exchanges",
        "- [price-after-listing](https://github.com/cryptomarkets-cc/price-after-listing): the price in the hours and days after a listing, 832 cases",
        "- [crypto-new-listings](https://github.com/cryptomarkets-cc/crypto-new-listings): which coins exchanges are listing now", "",
        f"{CREDIT}. The data is free to use with that visible link; the code is MIT. Not affiliated with Binance. Not financial advice.", ""])


def main() -> None:
    all_ = {p: fetch(p) for p in WHAT}
    assert len(all_["launchpool"]) > 50 and all(all_.values()), "a table is too short, nothing is rewritten"
    (HERE / "data").mkdir(exist_ok=True)
    t = datetime.now(timezone.utc)
    now = f"{t:%b} {t.day}, {t.year}"
    for p, rows in all_.items():
        with (HERE / "data" / f"{p}.csv").open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        (HERE / f"{p}.md").write_text(page(p, rows, now), encoding="utf-8")
    (HERE / "README.md").write_text(readme(all_, now), encoding="utf-8")
    print({p: len(r) for p, r in all_.items()})


if __name__ == "__main__":
    main()
