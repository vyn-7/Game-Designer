#!/usr/bin/env python3
"""Optional network check of source URLs in research/sources/*.yaml.

Usage: python3 tools/url_check.py [--timeout 20] [--limit N] [--stream TAG]

Performs HTTP(S) GET (streams body minimally) with a browser-like user agent and reports status
codes. This only checks reachability, not that page content matches the source title/claim.
Returns exit code 1 if any URL fails (network errors or HTTP >= 400).
"""
from __future__ import annotations

import argparse
import sys
import urllib.error
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (X11; Linux x86_64) game-designer-source-check/1.0"


def check_url(url: str, timeout: int) -> tuple[bool, str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return (200 <= resp.status < 400), f"HTTP {resp.status}"
    except urllib.error.HTTPError as e:
        return False, f"HTTP {e.code}"
    except Exception as e:  # noqa: BLE001 - report any network failure
        return False, f"{type(e).__name__}: {e}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--timeout", type=int, default=20)
    ap.add_argument("--limit", type=int, default=0, help="max URLs to check (0 = all)")
    ap.add_argument("--stream", default="", help="only check <tag>.yaml stream")
    args = ap.parse_args(argv)
    failures = 0
    checked = 0
    files = sorted((ROOT / "research/sources").glob("*.yaml"))
    if args.stream:
        files = [f for f in files if f.stem.casefold() == args.stream.casefold()]
        if not files:
            ap.error(f"unknown research stream: {args.stream}")
    for f in files:
        try:
            entries = yaml.safe_load(f.read_text()) or []
        except yaml.YAMLError as e:
            print(f"YAML ERROR {f.relative_to(ROOT)}: {e}")
            failures += 1
            continue
        for s in entries:
            if not isinstance(s, dict) or not s.get("url"):
                continue
            if args.limit and checked >= args.limit:
                break
            ok, detail = check_url(s["url"], args.timeout)
            checked += 1
            if not ok:
                failures += 1
                print(f"FAIL {s.get('id')} {s['url']} :: {detail}")
        if args.limit and checked >= args.limit:
            break
    print(f"Checked {checked} URLs; failures={failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
