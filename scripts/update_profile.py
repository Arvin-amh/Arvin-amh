"""Refresh the profile's public GitHub activity without reading private data."""

import json
import os
import re
from datetime import datetime
from html import escape
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen


OWNER = "Arvin-amh"
START = "<!-- public-work:start -->"
END = "<!-- public-work:end -->"
API = "https://api.github.com"
REPO_NAME = re.compile(r"[A-Za-z0-9-]+/[A-Za-z0-9._-]+")
ROOT = Path(__file__).resolve().parents[1]


def fetch(path, **params):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{OWNER}-public-profile",
    }
    if token := os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    request = Request(f"{API}{path}?{urlencode(params)}", headers=headers)
    with urlopen(request, timeout=20) as response:
        return json.load(response)


def display(value):
    escaped = escape(" ".join(value.split()), quote=False)
    return re.sub(r"([\[\]*_`\\|])", r"\\\1", escaped)


def date_only(value):
    return datetime.fromisoformat(value).date().isoformat()


def repository_rows():
    rows = []
    for repo in fetch(f"/users/{OWNER}/repos", type="owner", sort="pushed", per_page=30):
        name = repo["full_name"]
        if (
            repo["private"] or repo["fork"] or repo["archived"]
            or name.casefold() == f"{OWNER}/{OWNER}".casefold()
            or not REPO_NAME.fullmatch(name)
            or not repo["pushed_at"]
        ):
            continue
        rows.append(
            f'| [{display(repo["name"])}](https://github.com/{name})'
            f' | {date_only(repo["pushed_at"])} |'
        )
    return rows[:4]


def pull_request_rows():
    result = fetch(
        "/search/issues",
        q=f"is:pr is:merged is:public author:{OWNER}",
        sort="updated",
        order="desc",
        per_page=30,
    )
    if result.get("incomplete_results"):
        raise RuntimeError("GitHub returned an incomplete pull request search")

    merged = []
    for item in result["items"]:
        name = item["repository_url"].removeprefix(f"{API}/repos/")
        merged_at = item["pull_request"].get("merged_at")
        if REPO_NAME.fullmatch(name) and merged_at:
            link = f'https://github.com/{name}/pull/{int(item["number"])}'
            merged.append((merged_at, item["title"], name, link))

    return [
        f"| [{display(title)}]({link}) | {display(name)} | {date_only(merged_at)} |"
        for merged_at, title, name, link in sorted(merged, reverse=True)[:4]
    ]


def activity():
    repos = repository_rows()
    pull_requests = pull_request_rows()
    sections = ["*Refreshed weekly from public GitHub data.*"]
    if repos:
        sections.extend([
            "", "### Public repositories", "",
            "| Repository | Last push |", "| --- | --- |", *repos,
        ])
    if pull_requests:
        sections.extend([
            "", "### Recently merged pull requests", "",
            "| Pull request | Repository | Merged |",
            "| --- | --- | --- |", *pull_requests,
        ])
    if not repos and not pull_requests:
        sections.extend(["", "Public GitHub activity will appear here when available."])
    return "\n".join(sections)


def main():
    readme = ROOT / "README.md"
    current = readme.read_text(encoding="utf-8")
    if current.count(START) != 1 or current.count(END) != 1 or current.index(START) > current.index(END):
        raise RuntimeError("Expected exactly one ordered public-work section")
    before, rest = current.split(START, 1)
    _, after = rest.split(END, 1)
    updated = f"{before}{START}\n\n{activity()}\n\n{END}{after}"
    if updated != current:
        readme.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
