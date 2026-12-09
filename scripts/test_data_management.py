#!/usr/bin/env python3
"""Check the data for the data management lookup at /internal/data-management/.

The page takes each institution's category from `compute_access.yml` and maps
it to a kind of guidance in `data_management.yml`. Every compute category must
map to a kind that exists, every kind must carry all its fields, and every
institution with links must be in the directory, or the page silently shows a
visitor nothing.
"""

import sys

import yaml

from repo_paths import SITE_ROOT

DATA = SITE_ROOT / "_data" / "data_management.yml"
COMPUTE = SITE_ROOT / "_data" / "compute_access.yml"
INSTITUTIONS = SITE_ROOT / "_directory" / "institutions"

REQUIRED_KIND_FIELDS = ["label", "start_here", "personal_data", "storage", "archive", "ask"]
OUTSIDE = "outside-norway"


def directory_slugs() -> set[str]:
    return {
        d.name
        for d in INSTITUTIONS.iterdir()
        if d.is_dir() and not d.name.startswith("_") and (d / "index.md").exists()
    }


def main() -> int:
    data = yaml.safe_load(DATA.read_text(encoding="utf-8"))
    compute = yaml.safe_load(COMPUTE.read_text(encoding="utf-8"))
    kinds = data.get("kinds") or {}
    category_kind = data.get("category_kind") or {}
    listed = data.get("institutions") or {}
    errors = []

    if not data.get("last_checked"):
        errors.append("data_management.yml has no last_checked date")

    for name, kind in kinds.items():
        for field in REQUIRED_KIND_FIELDS:
            if not (kind or {}).get(field):
                errors.append(f"kind '{name}' is missing '{field}'")
    if OUTSIDE not in kinds:
        errors.append(f"kind '{OUTSIDE}' is missing")

    for category in compute.get("categories") or {}:
        kind = category_kind.get(category)
        if not kind:
            errors.append(f"compute category '{category}' has no kind in category_kind")
        elif kind not in kinds:
            errors.append(f"compute category '{category}' maps to unknown kind '{kind}'")

    slugs = directory_slugs()
    for slug, entry in sorted(listed.items()):
        if slug not in slugs:
            errors.append(f"data_management.yml lists '{slug}', which is not in the directory")
        services = (entry or {}).get("services") or []
        if not services:
            errors.append(f"institution '{slug}' has no services")
        for service in services:
            if not service.get("name") or not service.get("note") or not service.get("url"):
                errors.append(f"institution '{slug}' has a service without a name, note or url")
            elif not str(service["url"]).startswith("https://"):
                errors.append(f"institution '{slug}' has a service url that is not https")

    if errors:
        print(f"data management lookup: {len(errors)} problem(s)")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(
        f"data management lookup: {len(kinds)} kinds, "
        f"{len(listed)} institutions with checked links"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
