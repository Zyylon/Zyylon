#!/usr/bin/env python3
"""Update live merged PR counts in assets/v3/*.svg using GitHub Search API."""
import json
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path

USERNAME = "Zyylon"
REPOS = {
    "assets/v3/oss-anyps5.svg": "boykopovar/AnyPS5",
    "assets/v3/oss-rusty-teams.svg": "danieldaeschle/rusty-teams",
}


def gh_search_count(query: str) -> int:
    url = f"https://api.github.com/search/issues?q={urllib.parse.quote(query)}&per_page=1"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Zyylon-profile-stats",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return int(json.loads(resp.read().decode("utf-8"))["total_count"])


def update_oss_svg(path: Path, count: int) -> bool:
    src = path.read_text(encoding="utf-8")
    # Matches the large right-aligned stat number right before "merged PRs"
    new_src, n = re.subn(
        r'(text-anchor="end">)(\d+\+?)(</text>\s*<text[^>]*>merged PRs</text>)',
        rf'\g<1>{count}\g<3>',
        src,
        count=1,
    )
    if n == 0 or new_src == src:
        return False
    path.write_text(new_src, encoding="utf-8")
    return True


def update_hero_svg(path: Path, total_merged: int) -> bool:
    src = path.read_text(encoding="utf-8")
    new_label = f"Open Source · {total_merged} Merged PRs"
    new_src, n = re.subn(
        r'Open Source · \d+\+? Merged PRs',
        new_label,
        src,
        count=1,
    )
    if n == 0 or new_src == src:
        return False
    path.write_text(new_src, encoding="utf-8")
    return True


def main() -> None:
    total = gh_search_count(f"is:pr is:merged is:public author:{USERNAME}")
    changed = []
    print(f"Total public merged PRs for {USERNAME}: {total}")

    hero = Path("assets/v3/hero.svg")
    if hero.exists() and update_hero_svg(hero, total):
        changed.append(str(hero))

    for svg_path, repo in REPOS.items():
        c = gh_search_count(f"is:pr is:merged author:{USERNAME} repo:{repo}")
        print(f"  {repo}: {c} merged PRs")
        p = Path(svg_path)
        if p.exists() and update_oss_svg(p, c):
            changed.append(str(p))

    if changed:
        print(f"Updated: {', '.join(changed)}")
    else:
        print("No changes needed.")


if __name__ == "__main__":
    main()
