#!/usr/bin/env python3
"""Build the scheduled-task prompt from config.json + profile.md.

Usage:
    python3 scripts/make_prompt.py              # reads config.json, writes prompt.out.md
    python3 scripts/make_prompt.py my.json      # use another config file

Paste the contents of prompt.out.md into the scheduled task's prompt box.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def quoted(items):
    return ", ".join(f'"{x}"' for x in items)


def main():
    cfg_path = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "config.json")
    if not cfg_path.exists():
        sys.exit(f"{cfg_path.name} not found. Copy config.example.json to config.json and edit it.")
    cfg = json.loads(cfg_path.read_text())

    profile_path = ROOT / cfg.get("profile_file", "profile.md")
    if not profile_path.exists():
        sys.exit(f"{profile_path.name} not found. Copy profile.example.md to profile.md and describe yourself.")
    profile = profile_path.read_text().strip()

    for key in ("tracker_slug", "tracker_url"):
        if cfg.get(key, "").startswith("PASTE"):
            sys.exit(f'Set "{key}" in {cfg_path.name} first (README step 4).')

    s = cfg["schedule"]
    primary = cfg["primary_region"]
    city_labels = [primary["label"], *cfg["other_cities"]]
    if cfg.get("include_remote_india", True):
        city_labels.append("Remote India")

    values = {
        "DAYS_LABEL": s["days_label"],
        "TIME_LABEL": s["time_label"],
        "TIMEZONE_LABEL": s["timezone_label"],
        "RUN_ID_SUFFIX": s["run_id_suffix"],
        "MONDAY_LOOKBACK": s["monday_lookback"],
        "PROFILE": profile,
        "ROLE_TITLES": ", ".join(cfg["role_titles"]),
        "EXPERIENCE_RULE": cfg["experience_rule"],
        "SKIP_RULE": cfg["skip_rule"],
        "PRIMARY_LABEL": primary["label"],
        "PRIMARY_INCLUDES": primary["includes"],
        "OTHER_CITIES": ", ".join(cfg["other_cities"]),
        "REMOTE_LINE": " Remote within India is a plus." if cfg.get("include_remote_india", True) else "",
        "MIN_LPA": str(cfg["min_salary_lpa"]),
        "MIN_FIT": str(cfg["min_fit"]),
        "MAX_JOBS": str(cfg["max_jobs_per_run"]),
        "REPOST_GAP": f'{cfg.get("linkedin_repost_gap", 3500000):,}',
        "GREENHOUSE": ", ".join(cfg["boards"].get("greenhouse", [])) or "(none)",
        "LEVER": ", ".join(cfg["boards"].get("lever", [])) or "(none)",
        "ASHBY": ", ".join(cfg["boards"].get("ashby", [])) or "(none)",
        "INDEED_KEYWORDS": ", ".join(cfg["indeed_keywords"]),
        "INDEED_CITIES": ", ".join(cfg["indeed_cities"]),
        "CUTSHORT_PAGES": ", ".join(cfg["cutshort_pages"]),
        "KEYWORDS": quoted(cfg["search_keywords"]),
        "LINKEDIN_LOCATIONS": quoted(cfg["linkedin_locations"]),
        "CITY_LABELS": ", ".join(city_labels),
        "TRACKER_SLUG": cfg["tracker_slug"],
        "TRACKER_URL": cfg["tracker_url"],
    }

    text = (ROOT / "prompt" / "daily-job-search.template.md").read_text()
    for key, val in values.items():
        text = text.replace("{{" + key + "}}", val)
    left = sorted(set(re.findall(r"\{\{[A-Z_]+\}\}", text)))
    if left:
        sys.exit(f"Unfilled placeholders: {', '.join(left)}")

    out = ROOT / "prompt.out.md"
    out.write_text(text)
    print(f"Wrote {out.name} ({len(text):,} characters).")
    print(f'Schedule to use for the task: {s["cron"]}')


if __name__ == "__main__":
    main()
