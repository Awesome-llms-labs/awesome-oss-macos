# Contributing

Thanks for helping keep this the most current directory of open-source macOS apps!

## What belongs here

An entry must be:

- **Open source.** The project's repository carries an OSI-approved open-source license (MIT, Apache-2.0, GPL, BSD, MPL, …) in a LICENSE file or GitHub's license metadata. Source-available or restricted licenses (SSPL, BSL, Commons Clause, non-commercial, custom "community" licenses) and proprietary freeware are **not** accepted. A paid signed binary is fine as long as the source itself is under an open-source license.
- **A macOS application or tool.** Native (Swift/SwiftUI, AppKit, Objective-C), Electron/Tauri where macOS is first-class, or a terminal tool macOS users rely on. Not accepted: iOS-only apps, web services or self-hosted platforms that merely run in a browser, editor/AI-assistant plugins, game mods, and repos that no longer exist.
- **Public and verifiable.** Hosted in a public GitHub repository (`https://github.com/owner/repo`) with a release or build instructions someone can actually run.

## Adding an entry

Every entry is **one README bullet plus one matching record in `data/oss-macos.json`**, and the README totals must be updated in the same PR.

### 1. The README bullet

Add it to the right category section of `README.md`. The exact format is:

```markdown
- **[Name](https://github.com/owner/repo)** 🍎 — One-sentence description. [`MIT`](https://github.com/owner/repo/blob/HEAD/LICENSE) · [website](https://example.com)
```

| part | rule |
|---|---|
| `**[Name](https://github.com/owner/repo)**` | App name as a **bold** link to the official GitHub repo. The closing `**` goes right after the link. |
| ` 🍎` | **Only** for native macOS apps (Swift/SwiftUI, AppKit, Objective-C). Omit it for Electron, Tauri, web, Qt, Java, or cross-platform toolkits. Must match `macos_native` in the JSON. |
| ` *(maintenance)*` / ` *(archived)*` | Optional, only when the project's status is not `active`. Goes after the 🍎 marker (if any). |
| ` — One-sentence description.` | An em dash (`—`), then one neutral, macOS-relevant sentence. |
| `` [`MIT`](…/LICENSE) `` | SPDX identifier in backticks, linking to the LICENSE file (or the repo page). Prefer `blob/HEAD/LICENSE` over links pinned to a commit SHA. |
| ` · [website](https://…)` | Optional. The project's official `https://` homepage. Leave it out if there is no homepage. |

### 2. The data record

Add a matching record to `data/oss-macos.json` with these exact fields:

| field | type | values |
|---|---|---|
| `name` | string | app name, identical to the README link text |
| `repo_url` | string | `https://github.com/owner/repo`, identical to the README link |
| `homepage` | string | official `https://` site, or `""` |
| `description` | string | one sentence |
| `license` | string | SPDX id (e.g. `"MIT"`, `"GPL-3.0"`, `"Apache-2.0"`) |
| `category` | string | one of `developer-tools`, `productivity`, `utilities`, `media`, `design`, `security-privacy`, `terminal-system`, `notes-knowledge`, `communication`, `browsers` |
| `macos_native` | bool | `true` only for native Swift/ObjC/AppKit apps (the 🍎 marker) |
| `last_commit_verified` | bool | `true` only if you checked the repo's recent commit activity |
| `oss_verified` | bool | `true` only if you confirmed the license on the official repo |
| `source_url` | string | `https://` URL proving the license (repo page or LICENSE file) |
| `status` | string | `active` / `maintenance` / `archived` |

Keep the file's formatting: 2-space indentation and UTF-8 characters written as-is (in Python, `json.dumps(data, indent=2, ensure_ascii=False)`). Don't re-encode or reorder unrelated entries.

### 3. The totals

Update all of these at the top of `README.md`:

- the total in **"A curated list of N open-source macOS applications"**,
- the **✅ X/Y** licenses-verified line,
- the **🍎 N native macOS apps** line (if you added a 🍎 entry),
- the section's count in **Contents**.

Please don't reword the opening sentence otherwise; maintainers keep it consistent.

## Rules for links

- Link the **official repo**, never a blog post, reseller, mirror, or repackaged download. If a repo has moved, use its new location.
- **No tracking parameters.** Homepage and other links must not carry `?ref=`, `?source=`, `utm_*`, affiliate, or similar referral parameters.
- All links must be `https://`.

## Disclosure

If you made, maintain, or are paid to promote the app you're adding, say so in the PR description. Maker submissions are welcome; they're held to the same criteria.

## Style rules

- Descriptions are one sentence, neutral, and macOS-relevant ("menu-bar calendar", "tiling window manager"). No marketing superlatives.
- Facts that can change (version numbers, feature lists, prices) are omitted; link the repo instead of hard-coding details that rot.
- Proprietary lookalikes (Raycast, Alfred, Bartender, Magnet, 1Password, Obsidian, Warp, Arc, Little Snitch, …) do **not** get entries. Suggest the OSS alternative instead.
- Privacy-relevant facts (network access, telemetry) must be sourced.

## Status changes

If a project is archived, goes quiet for 2+ years, or changes license, update its README entry *and* its JSON record (`status`, and `license`/`oss_verified` if the license changed), and add a line to [docs/status-changes.md](docs/status-changes.md). If it is no longer open source, move it to **Notable exclusions**.

## CI

Every PR runs:

- **Link check** (lychee) on the links your PR adds or changes: those must resolve. Dead links already in the list don't block your PR; a weekly scan tracks them in one "Dead links report" issue.
- **Data validation** (`scripts/validate_data.py`):
  - `data/oss-macos.json` parses, every record has the required fields, `category`/`status` come from the allowed sets, verified entries carry an `https://` `source_url`;
  - every README bullet matches the format above and has a matching data record (same name and repo URL), and every record has a bullet;
  - the 🍎 marker matches `macos_native`;
  - the README total, ✅ verified count, 🍎 native count, and per-section counts match the data file;
  - bold (`**`) and code (`` ` ``) markers are balanced on every line.

Run it locally before pushing:

```bash
python3 scripts/validate_data.py
```

If your branch falls behind `main` (the totals change with every merge), rebase and recompute the counts.
