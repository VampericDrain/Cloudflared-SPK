# Tests and rollout strategy

## Automated offline

Run `python3 -m unittest discover -s tests -v`. CI runs offline tests with least-privilege permissions; mock binary and controller are test-only. Build with the exact official binary; compare resulting checksums across two builds. No secrets. Offline tests do not prove DSM behavior.

## Hardware — manual, explicit approval required

The existing 0001 production package shares identity with 0003. Installing this SPK on that NAS **upgrades/replaces it**, so do NOT install it during normal operation. Do not use this package as a side-by-side test on the same NAS. Prefer a separate compatible test NAS, or a scheduled maintenance window with verified backups and fallbacks.

1. Before reboot test of the existing prototype, verify fallback connector restart policies, physical access/recovery, readiness and external origins. Do not modify or remove any fallback automatically. Capture sanitized results.
2. For 0003, compare exact SPK files and checksum, verify DSM metadata query (not proof of install). On a test NAS, verify managed account, unit registration, all ownership/modes and PID privilege/capabilities. Start without token, with an empty token, a final-component symlink, directory or FIFO must fail without launching daemon. Test these only on a disposable install. Verify stop/status remain functional even with invalid credentials. Use only an independently created test tunnel and configure the credential privately by an authorized admin.
3. Check Package Center state, loopback readiness HTTP 200 and four connections, PQ enforcement and protocol, external HTTP responses (authenticated app flows separately), stop/start, intentional crash of this exact test process, restart recovery and port conflicts. Confirm no token in argv/logs/artifacts.
4. Reboot on-site; verify startup and origin access. Test upgrade with preserved token and config without exposing contents; test uninstall on the test system and check account/unit/file/process cleanup. Verify no unrelated package or connector affected.
5. Only after security review and documented successful results consider a production upgrade; preserve prior SPK and protected recovery credentials. Ensure existing fallback is functional and restartable. If failure, restore prior tested package or explicitly approved fallback; DSM downgrade may require uninstall/reinstall, so test that procedure first. Never assume downgrade safe or erase credentials in rollback.

## Troubleshooting

No token: check readable, nonempty regular file, no symlink, approved owner/group/mode; don't print file. Service state unknown: inspect only this package's DSM user unit using supported tools, not global unit list alone. Not ready: verify loopback metrics, DNS/connectivity, port conflict and sanitized error context. No PQ negotiation evidence: do not infer cipher from status or curve preferences. Avoid dumping process environment, service argv with credentials or raw diagnostics.

## 0003 acceptance record (all hardware gates pending)

Use a disposable DSM installation and independent tunnel. Record exact commit, SPK SHA256, DSM build, architecture, kernel, systemd version, date, pass/fail and sanitized evidence for each gate. Never include tokens, private hostnames or raw process environments.

| Gate | Required evidence |
|---|---|
| Offline build | Green CI for exact candidate, identical real builds, pinned upstream digest |
| Original provenance | Independently compare private original SPK bytes with recorded hashes and runtime reference; do not upload original publicly |
| Offline installation | Install without internet access; no unexpected installation-time network activity |
| Lifecycle | Package Center install/start/stop/status; invalid-token refusal; restart and crash recovery |
| Identity and containment | Nonroot UID/GID, capability sets, actual unit and executable ownership, parent permissions, AppArmor status; document unresolved persistence risks |
| Network | Loopback metrics, readiness, strict PQ flag and actual connection protocol; no unsupported cipher claims; check port conflict and registration requirements |
| Recovery | Reboot, upgrade preserving credentials, uninstall cleanup and tested rollback with independent fallback |
| DSM review | Security Advisor and Antivirus Essential where available; inspect package-related errors, AppArmor denials and core dumps; record unavailable checks explicitly |
| Release | Review deprecated INFO fields (including legacy thirdparty), dependency notices and redistribution rights; no public binary until approved |

Reference: [Synology publication review](https://help.synology.com/developer-guide/appendix/publication_review.html). This is a project acceptance checklist, not Synology certification. Do not change port registration, legacy metadata or runtime permissions solely to satisfy a checklist without compatibility testing.
