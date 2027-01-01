#!/usr/bin/env python3
"""Read the curated ecosystem catalog without installing or contacting anything."""
from pathlib import Path
import argparse
import json

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group", choices=["development","design","research","content"])
    parser.add_argument("--priority", choices=["first","optional","separate"])
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()
    items = json.loads((Path(__file__).parent / "catalog.json").read_text(encoding="utf-8"))
    rows = [r for r in items if (not args.group or r["group"] == args.group)
            and (not args.priority or r["priority"] == args.priority)]
    if args.as_json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
    else:
        for r in rows:
            print(f"{r['name']} [{r['group']}, {r['priority']}]\n  {r['use']}\n  {r['url']}\n  {r['status']}")
if __name__ == "__main__":
    main()
