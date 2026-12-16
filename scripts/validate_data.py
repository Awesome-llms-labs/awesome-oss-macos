#!/usr/bin/env python3

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "oss-macos.json"
README_FILE = ROOT / "README.md"

REQUIRED_FIELDS = {
    "name",
    "repo_url",
    "homepage",
    "description",
    "license",
    "category",
    "macos_native",
    "last_commit_verified",
    "oss_verified",
    "source_url",
    "status",
}
VALID_STATUSES = {"active", "maintenance", "archived"}
VALID_CATEGORIES = {
    "developer-tools",
    "productivity",
    "utilities",
    "media",
    "design",
    "security-privacy",
    "terminal-system",
    "notes-knowledge",
    "communication",
    "browsers",
}


NON_CATEGORY_HEADINGS = {"Contents", "Notable exclusions", "Docs", "Documentation", "Contributing", "License"}

# - **[Name](https://github.com/owner/repo)** 🍎 *(status)* — Description. [`LICENSE`](url) · [website](url)
ENTRY_RE = re.compile(
    r"^- \*\*\[(?P<name>[^\]]+)\]\((?P<url>https://github\.com/[^)\s]+)\)\*\*"
    r"(?P<native> 🍎)?"
    r"(?: \*\((?P<status>[a-z]+)\)\*)?"
    r" — (?P<desc>.+?) \[`(?P<license>[^`]+)`\]\((?P<license_url>https://[^)\s]+)\)"
    r"(?: · \[website\]\((?P<website>https://[^)\s]+)\))?\s*$"
)


def normalize_heading(title: str) -> str:
    cleaned = "".join(ch for ch in title if ch.isalnum() or ch.isspace() or ch in "-")
    cleaned = cleaned.replace("&", " ")
    return re.sub(r"[^a-z0-9]+", "-", cleaned.lower()).strip("-")


def load_data() -> list[dict]:
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    assert isinstance(data, list) and data, "oss-macos.json must be a non-empty list"
    for i, entry in enumerate(data):
        missing = REQUIRED_FIELDS - entry.keys()
        assert not missing, f"entry {i} ({entry.get('name')}) missing {sorted(missing)}"
        assert entry["category"] in VALID_CATEGORIES, f"entry {i} bad category {entry['category']}"
        assert entry["status"] in VALID_STATUSES, f"entry {i} bad status {entry['status']}"
        assert isinstance(entry["oss_verified"], bool), f"entry {i} oss_verified not bool"
        assert isinstance(entry["last_commit_verified"], bool), f"entry {i} last_commit_verified not bool"
        assert isinstance(entry["macos_native"], bool), f"entry {i} macos_native not bool"
        assert entry["repo_url"].startswith("https://github.com/"), (
            f"entry {i} repo_url must be https://github.com/..."
        )
        if entry["homepage"]:
            assert entry["homepage"].startswith("https://"), f"entry {i} homepage must be https"
        if entry["oss_verified"]:
            assert entry["source_url"].startswith("https://"), (
                f"entry {i} verified entry needs https source_url"
            )
            assert entry["license"] != "unverified", (
                f"entry {i} verified entry must name a license"
            )
    names = [entry["name"] for entry in data]
    assert len(names) == len(set(names)), "duplicate names"
    return data


def validate_readme(data: list[dict]) -> None:
    readme_text = README_FILE.read_text(encoding="utf-8")
    match = re.search(r"A curated list of \*\*(\d+)\s+open-source macOS applications\*\*", readme_text)
    assert match, "README summary line is missing the total entry count"
    reported_total = int(match.group(1))
    assert reported_total == len(data), (
        f"README summary count ({reported_total}) does not match data file ({len(data)})"
    )

    toc_counts = {
        match.group(1): int(match.group(2))
        for match in re.finditer(
            r"^- \[[^\]]+\]\(#([^\)]+)\)\s+\((\d+)\)\s*$",
            readme_text,
            re.M,
        )
    }
    assert toc_counts, "README contents section counts were not found"

    heading_matches = list(re.finditer(r"^##\s+(.+)$", readme_text, re.M))
    actual_counts: dict[str, int] = {}
    for idx, heading_match in enumerate(heading_matches):
        title = heading_match.group(1).strip()
        if title in NON_CATEGORY_HEADINGS:
            continue
        start = heading_match.end()
        end = heading_matches[idx + 1].start() if idx + 1 < len(heading_matches) else len(readme_text)
        section_text = readme_text[start:end]
        section_count = len(re.findall(r"^- \*\*\[", section_text, re.M))
        actual_counts[normalize_heading(title)] = section_count

    for slug, expected in toc_counts.items():
        assert slug in actual_counts, f"README section #{slug} missing a matching heading"
        assert actual_counts[slug] == expected, (
            f"README section #{slug} reports {expected} entries but has {actual_counts[slug]}"
        )


def check_markdown(readme_text: str) -> None:
    """Basic markdown hygiene: balanced bold markers and no stray inline-code ticks."""
    in_code = False
    for lineno, line in enumerate(readme_text.splitlines(), 1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        assert line.count("**") % 2 == 0, f"README line {lineno}: unbalanced ** (bold) markers: {line[:80]}"
        assert line.count("`") % 2 == 0, f"README line {lineno}: unbalanced ` (code) markers: {line[:80]}"


def iter_entry_lines(readme_text: str):
    """Yield (category_slug, lineno, line) for every bullet inside a category section."""
    current = None
    for lineno, line in enumerate(readme_text.splitlines(), 1):
        heading = re.match(r"^##\s+(.+)$", line)
        if heading:
            title = heading.group(1).strip()
            current = None if title in NON_CATEGORY_HEADINGS else normalize_heading(title)
            continue
        if current and line.startswith("- "):
            yield current, lineno, line


def validate_entries(data: list[dict]) -> None:
    readme_text = README_FILE.read_text(encoding="utf-8")
    check_markdown(readme_text)
    by_name = {entry["name"]: entry for entry in data}
    seen: set[str] = set()
    readme_native = 0
    for _slug, lineno, line in iter_entry_lines(readme_text):
        match = ENTRY_RE.match(line)
        assert match, (
            f"README line {lineno}: entry does not match the format "
            f"'- **[Name](https://github.com/owner/repo)** [🍎] — Description. [`LICENSE`](url) [· [website](url)]': {line[:80]}"
        )
        name = match.group("name")
        assert name in by_name, f"README line {lineno}: '{name}' has no record in data/oss-macos.json"
        assert name not in seen, f"README line {lineno}: '{name}' is listed more than once"
        seen.add(name)
        entry = by_name[name]
        assert match.group("url").rstrip("/").lower() == entry["repo_url"].rstrip("/").lower(), (
            f"README line {lineno}: '{name}' links {match.group('url')} but data has {entry['repo_url']}"
        )
        is_native = bool(match.group("native"))
        assert is_native == entry["macos_native"], (
            f"README line {lineno}: '{name}' 🍎 marker ({is_native}) does not match macos_native ({entry['macos_native']})"
        )
        readme_native += is_native
    missing = sorted(set(by_name) - seen)
    assert not missing, f"data records with no README bullet: {missing}"

    native_total = sum(entry["macos_native"] for entry in data)
    native_match = re.search(r"🍎 \*\*(\d+)\*\* native macOS apps", readme_text)
    assert native_match, "README is missing the '🍎 **N** native macOS apps' summary line"
    assert int(native_match.group(1)) == native_total, (
        f"README native-app count ({native_match.group(1)}) does not match data file ({native_total})"
    )

    verified_match = re.search(r"✅ \*\*(\d+)/(\d+)\*\* licenses verified", readme_text)
    assert verified_match, "README is missing the '✅ **X/Y** licenses verified' summary line"
    verified_total = sum(entry["oss_verified"] for entry in data)
    assert (int(verified_match.group(1)), int(verified_match.group(2))) == (verified_total, len(data)), (
        f"README verified count ({verified_match.group(1)}/{verified_match.group(2)}) "
        f"does not match data file ({verified_total}/{len(data)})"
    )


def main() -> None:
    data = load_data()
    validate_readme(data)
    validate_entries(data)
    print(f"OK: data/oss-macos.json: {len(data)} entries validated")
    print("OK: README.md: summary and category counts match the data file")
    print("OK: README.md: every bullet has a data record, 🍎/native and verified counts match, markdown is balanced")


if __name__ == "__main__":
    main()
