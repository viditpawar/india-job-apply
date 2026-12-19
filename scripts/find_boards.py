#!/usr/bin/env python3
"""Find which public job-board API a company uses (Greenhouse, Lever or Ashby).

Usage:
    python3 scripts/find_boards.py razorpay razorpaysoftwareprivatelimited groww swiggy

Try a few spellings of each company name. Every name that answers with at
least one job is printed with its board type and job count; add those names
to "boards" in config.json.
"""
import json
import sys
import time
import urllib.request

ENDPOINTS = {
    "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{}/jobs",
    "lever": "https://api.lever.co/v0/postings/{}?mode=json",
    "ashby": "https://api.ashbyhq.com/posting-api/job-board/{}",
}


def count_jobs(url):
    req = urllib.request.Request(url, headers={"User-Agent": "job-board-check/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.loads(r.read())
    except Exception:
        return 0
    return len(data) if isinstance(data, list) else len(data.get("jobs", []))


def main():
    names = sys.argv[1:]
    if not names:
        sys.exit(__doc__)
    for name in names:
        found = []
        for kind, pattern in ENDPOINTS.items():
            n = count_jobs(pattern.format(name))
            if n:
                found.append(f"{kind} ({n} jobs)")
            time.sleep(0.3)
        print(f"{name}: {', '.join(found) if found else 'not found'}")


if __name__ == "__main__":
    main()
