# Changelog

## 0.1.0-0003 (unreleased)

- 16 December 2026 — Document local-first archive and verified selective history consolidation rules; documentation only, no release or runtime change.
- Reject symlink, nonregular, empty, missing or unreadable token files during prestart/start.
- Preserve DSM service identity and controller behavior; expand negative regression tests.
- This preflight does not prevent races, writable-parent replacement or direct service startup bypass. Hardware validation pending.

## 0.1.0-0002 (Developer Preview 1, source only)
- Restore exact tested 0001 runtime configuration from original SPK; archive sanitized reference and checksums.
- Remove untested system resource and network dependency; restore fixed token path, original maintainer and icons. Defer stricter token checks to isolated hardening.
- Add SHA-256 pinned upstream verification, deterministic assembly, DSM payload MD5 and release checksum; package icons, original lifecycle prechecks.
- Record historical evidence, security gaps, DSM application requirements and roadmap.
- 11 regression tests and two byte-identical real SPK builds passed; actual 0002 install, hardening, upgrade, reboot and uninstall unverified.

## 0.1.0-0001 (private prototype, not published)
- Installed and verified native, unprivileged, strict-PQ connector through DSM package system. Native-only deployment and crash recovery passed; reboot/upgrade/uninstall not tested.
