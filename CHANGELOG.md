# Changelog

All user-visible changes to Material You Web, grouped by date. Based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), but grouped by date
because versions are assigned automatically: a push to `main` is released
as the next `vX.Y.Z` unless only documents outside the download changed, and
each GitHub release lists that version's commits.
Headings give the date and the first version that included the changes.

## 2027-01-01 (from 1.0.3)

### Changed
- Updates that only change project documents outside the download no longer
  publish a new release.

## 2026-12-31 (from 1.0.1)

### Added
- Helium extension that themes web pages with the current KDE colors, using a
  bundled Dark Reader 4.9.135 engine. Open pages update when KDE colors change.
- Popup with Follow KDE, Dark and Light modes, a KDE accents switch, a per-site
  switch and a master switch.
- `install.py` to register (or `--remove`) the helper that reads KDE colors.
  It can be rerun after moving the folder.
- MIT license, and install and update steps in the README.
- Automatic releases with a zip and SHA-256 checksums.

### Changed
- Page colors follow KDE more closely. Grays, borders and muted text use KDE
  surface and text colors, links and main buttons use the accent, and other
  site colors are softened toward it. Reds, ambers and greens stay recognizable.
