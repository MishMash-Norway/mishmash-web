#!/usr/bin/env python3
"""Prepare Mastodon and Bluesky posts for new news and events (issue #69).

This script is deliberately read-only and makes no network requests. It emits
post drafts for review. Publishing requires explicit account credentials and a
separate opt-in workflow.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repo_paths import SITE_ROOT

SITE_URL = "https://mishmash.no"


def split_front_matter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}
    parts = text.split("---\n", 2)
    if len(parts) < 3:
        return {}
    return yaml.safe_load(parts[1]) or {}


def public_url(page: dict, path: Path) -> str:
    permalink = str(page.get("permalink") or "").strip()
    if permalink:
        return SITE_URL + (permalink if permalink.startswith("/") else "/" + permalink)
    rel = path.relative_to(SITE_ROOT)
    if rel.suffix == ".md":
        rel = rel.with_suffix("")
    slug = str(page.get("slug") or "").strip()
    if not slug:
        slug = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", rel.name)
    if slug == "index" and len(rel.parts) > 1:
        slug = rel.parts[-2]
    collection = "news" if rel.parts[0] == "_news" else "events"
    return f"{SITE_URL}/{collection}/{slug}/"


def short_text(title: str, url: str, limit: int) -> str:
    prefix = f"{title}\n"
    suffix = f"\n{url}"
    available = limit - len(prefix) - len(suffix)
    if available >= 0:
        return prefix.strip() + suffix
    return f"{title[:limit - len(suffix) - 1].rstrip()}…{suffix}"[:limit]


def records(kind: str, since: str = "") -> list[dict]:
    folder = SITE_ROOT / kind
    out = []
    for path in sorted(folder.glob("**/*.md"), reverse=True):
        page = split_front_matter(path)
        if not page:
            continue
        title = str(page.get("title") or "").strip()
        if not title:
            continue
        date = str(page.get("date") or "").strip()
        if since and (not date or date[:10] < since):
            continue
        if page.get("published") is False or page.get("draft") is True:
            continue
        description = str(page.get("description") or "").strip()
        if "placeholder" in title.lower() or "to be announced" in description.lower():
            continue
        url = public_url(page, path)
        out.append({
            "kind": kind,
            "date": date,
            "title": title,
            "url": url,
            "mastodon": short_text(title, url, 500),
            "bluesky": short_text(title, url, 300),
        })
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="write machine-readable JSON")
    parser.add_argument("--limit", type=int, default=20, help="maximum records to prepare")
    parser.add_argument("--since", default="", help="only include records from this ISO date")
    parser.add_argument("--kind", action="append", choices=("news", "events"), help="include one or both content kinds")
    args = parser.parse_args()

    kinds = args.kind or ["news", "events"]
    posts = []
    if "news" in kinds:
        posts.extend(records("_news", args.since))
    if "events" in kinds:
        posts.extend(records("_events", args.since))
    posts.sort(key=lambda item: item["date"], reverse=True)
    posts = posts[:args.limit]

    if args.json:
        print(json.dumps(posts, ensure_ascii=False, indent=2))
    else:
        for post in posts:
            print(f"[{post['kind']} {post['date']}] {post['title']}")
            print(post["url"])
            print(f"Mastodon ({len(post['mastodon'])} chars): {post['mastodon']}")
            print(f"Bluesky ({len(post['bluesky'])} chars): {post['bluesky']}")
            print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
