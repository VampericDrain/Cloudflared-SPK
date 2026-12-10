# Roadmap

- **0.1.0-0001:** private prototype verified on DS3615xs; currently deployed; obsolete earlier prototypes discarded.
- **0.1.0-0002:** reconstruct known-good source, reproducible pinned build, original package icons, original lifecycle behavior; offline tests and real reproducible builds passed. Next gates: executable/unit/token-parent integrity research; review supported DSM security mechanisms; validate port conflicts; prove reboot, upgrade preservation, uninstall cleanup and rollback on real hardware; document sanitized evidence; complete upstream notice review. Do not upgrade private production deployment until approved.
- **0.2.0:** authenticated DSM desktop app, Overview, Connections, resource monitoring, service controls, About.
- **0.3.0:** secure setup wizard, first-run configuration, token rotation and advanced settings; no SSH for normal use.
- **0.4.0:** diagnostics, log viewer, security dashboard, sandboxing, reliable encryption telemetry, secret-safe exports.
- **0.5.0:** controlled upstream/SPK updates, rollback, expanded DSM/CPU/model support and compatibility testing.
- **1.0.0:** stable public release after functional/security review, install/upgrade/recovery docs and verified compatibility.

Priorities: protect existing production connectivity; verify reboot when maintainer has physical access; validate upgrade/uninstall using a separate test NAS or planned maintenance window with independently verified rollback. Do not retire old fallback connectors without explicit approval. Public release is gated; source may be reviewed before any installable binary release.
