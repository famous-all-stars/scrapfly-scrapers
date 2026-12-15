import asyncio
import csv
import inspect
import json
import sys
from pathlib import Path

import threads  # threads.py dari repo Scrapfly


def flatten(d, prefix=""):
    out = {}
    for k, v in (d or {}).items():
        key = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(flatten(v, key + "."))
        elif isinstance(v, list):
            out[key] = json.dumps(v, ensure_ascii=False)
        else:
            out[key] = v
    return out


async def main(url: str):
    result = threads.scrape_thread(url)
    if inspect.isawaitable(result):
        result = await result

    replies = result.get("replies", [])
    code = url.rstrip("/").split("/")[-1]
    out_dir = Path("results")
    out_dir.mkdir(exist_ok=True)

    json_path = out_dir / f"replies_{code}.json"
    json_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    rows = [flatten(r) for r in replies]
    fields = sorted({k for r in rows for k in r})
    csv_path = out_dir / f"replies_{code}.csv"
    with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    print(f"{len(replies)} replies -> {json_path} & {csv_path}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Pakai: python scrape_replies.py <URL post Threads>")
    asyncio.run(main(sys.argv[1]))