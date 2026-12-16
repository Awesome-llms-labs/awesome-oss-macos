# Changelog

All notable changes to this list are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and releases are tagged `vYYYY.MM.N`.

## [Unreleased]

### Fixed
- Moved repositories now point to their current homes: nix-darwin (`nix-darwin/nix-darwin`), Super Productivity (`super-productivity/super-productivity`), Hidden Bar (`consolelabs/hidden`), PeaZip (`peazip/PeaZip`), MacPass (`MacPass/MacPass`).
- Updated websites: Hidden Bar (https://dwarves.foundation/opensource/), draw.io Desktop (https://www.drawio.com/), Mailspring (https://www.getmailspring.com/).

### Added
- This changelog.

## [v2026.12.0] - 2026-12-15

The list now covers 135 open-source macOS apps, every license verified.

### Added
- 14 community-submitted apps (#29): ShotMap, MP4Flow, Any2WebP, LumaView, ezNTFS, Talis, Open Contexts, Plainsay, Daylanes, Pokelet, GlowInk, Vent, Hey Mac, Buildlume.
- Pull request template (#30).

### Changed
- `scripts/validate_data.py` now checks that every README entry matches the data file, that 🍎/native and verified counts agree, and that the markdown is well formed (#30).
- CONTRIBUTING rewritten to match how the list and its checks work (#30).

### Fixed
- CI link checking passes again; dead and moved links updated, including TextMate's website (#30).

[Unreleased]: https://github.com/Awesome-llms-labs/awesome-oss-macos/compare/v2026.12.0...HEAD
[v2026.12.0]: https://github.com/Awesome-llms-labs/awesome-oss-macos/releases/tag/v2026.12.0
