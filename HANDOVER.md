# Cloudflared-SPK — development handover

16 December 2026 AWST — Owner-approved local-first archive and Git history rules proposed for documentation review; see [CONTRIBUTING.md](CONTRIBUTING.md). Native Git history audit, verified archive coverage, scoped selective consolidation and owner-only remote deletion are required before cleanup. No source changes, runtime tests, release or deployment performed by this documentation update.

Updated: 2026-12-11. Maintain this file with every milestone. Distinguish observed hardware results, offline tests, proposed changes and unverified assumptions.

## Project and branch
Independent unofficial AI-assisted native Synology DSM Cloudflare Tunnel package, Apache-2.0. No Vampyrse branding. Repository: VampericDrain/Cloudflared-SPK. Development branch: development/v0.1.0-0003. Previous source commit: 6c84091ff587459c7426bee80496eb2b00863703. Source-only developer preview approved; production upgrade and binary distribution remain unauthorized. Baseline correction milestone: source restored to the tested runtime contract; offline validation passed.

## Authoritative baseline
Private working 0.1.0-0001 on DS3615xs, DSM 7.1.1-42962 Update 10, x86_64, kernel 3.10.108, glibc 2.26, systemd 219. Original build script and working SPK supplied by maintainer; previous static inspection reported matching configuration, icons and checksums. Preserve originals privately until sanitized baseline source is archived. Do not reconstruct proven runtime behavior from older notes.

Recorded original SPK SHA256: 57d93a31813a2b2a6658281824e4ec6a01d2db470fa0f5b48098a22610b763ad
Pinned upstream cloudflared 2026.12.0 linux-amd64 SHA256: 55a73f40dfac9bee4a3bde83d8e8ff9364ba35816c4921adca949dc4fb9ba3ef
Previous inspection reported payload MD5 and binary SHA256 passed; original archive 20,070,400 bytes and binary 40,420,102 bytes. Original artifact checks are historical reports; independent verification against the original bytes is outstanding.

## Protected runtime contract
- Package ID CloudflaredSPK; account/group cloudflared-spk; privilege defaults run-as package.
- Resource JSON exactly {"systemd-user-unit":{}} in original build.
- Unit pkguser-CloudflaredSPK.service; Type=simple.
- ExecStart=/var/packages/CloudflaredSPK/target/bin/cloudflared tunnel --no-autoupdate --metrics 127.0.0.1:20247 run --post-quantum --token-file /var/packages/CloudflaredSPK/var/token
- Restart=always; RestartSec=10; TimeoutStopSec=45; UMask=0077; NoNewPrivileges=true.
- Lifecycle controller /usr/syno/bin/synosystemctl; start/stop/get-active-status; status active=0, inactive=3, failed=1, unknown/controller failure=4. Original prestart/start require readable nonempty token at fixed path; prestop/log return 0.
- INFO arch x86_64, os_min_ver 7.0-40761 (not a compatibility guarantee), ctl_stop=yes, precheckstartstop=yes, thirdparty=yes; maintainer VampericDrain. No network startup dependency in original.
- Original payload bin/cloudflared, two PNG icons, DSM MD5 payload checksum, outer tar and inner gzip tar. Original build requires NAS-specific tools and Docker fallback running; these are build safeguards, not runtime dependencies.

## Discrepancies to correct before 0002 hardware testing
| Item | Original | Current reconstructed 0002 | Action |
|---|---|---|---|
| Resource | systemd-user-unit only | additional systemd-unit | restore original |
| INFO dependency | absent | network-online.target | remove |
| Token path | fixed | SYNOPKG_PKGVAR fallback | restore consistency |
| Maintainer | VampericDrain | contributors | restore |
| Icons | original cloud | redesigned shield | preserve baseline icons |
| Token checks | readable/nonempty | regular file and no symlink checks | isolate and test change |
| Builder | NAS shell/tar | portable Python | retain reproducibility; compare archives |
| Payload | binary only | licensing files added | retain licensing improvements |
| DSM query | original builder invokes synopkg query | offline builder cannot | hardware validation |

Resource and INFO differences reconfirmed directly against GitHub during this handover update. Other differences recorded from prior comparison. Resource, INFO, token path, maintainer, icons and exact lifecycle restored in this milestone. Additional token checks deferred to isolated hardening. Portable builder and licensing additions retained. New regression tests passed.

## Evidence and test status
0001 reported successful manual install, account provisioning, unit registration, Package Center start/stop/status, stop/start recovery, four ready QUIC connections under strict PQ, crash recovery after SIGKILL (~30 seconds, readiness HTTP 200), nonroot UID/GID with zero effective/permitted/inheritable capabilities, native-only cutover, five external HTTPS checks (responses/redirects, not full authenticated app tests). Curve preferences X25519MLKEM768 are not direct negotiated algorithm telemetry. Observed RAM Docker 54.55 MiB, standalone 32.41 MiB, SPK 31.77 MiB; uncontrolled comparison.
0002 previous offline tests 10/10 passed; official binary verified and experimental archive built twice identically. Remote CI subsequently passed all 11 tests and real reproducible builds. No 0002 DSM installation or runtime validation. Reboot, upgrade, uninstall, rollback and other hardware remain untested.

## Security and release gates
Package-owned executable/target directories and registered user unit permit persistence if package account compromised; token root:cloudflared-spk 0640 but writable parent allows replacement. AppArmor enabled but process unconfined; bounding set unrestricted; NoNewPrivileges configured but not independently confirmed in old kernel proc status. Investigate supported DSM privilege/resource mechanisms, protected parents, AppArmor, capabilities, seccomp and unit integrity. Do not add speculative root hooks, change DSM account database or global kernel settings. Never commit credentials, private hostnames, logs or recovery secrets. Full dependency notices and redistribution review outstanding. No public binary release before lifecycle/security/licensing gates. WARP/ICMP/IPv6 support not established.

## Build and next steps
1. Completed: archive sanitized runtime configuration and checksums in reference/0001; original NAS-specific wrapper retained privately.
2. Completed: restore runtime contract and add baseline regression tests; execute tests before declaring validated.
3. Run python3 -m unittest discover -s tests -v and shell syntax checks. Fetch pinned official binary from https://github.com/cloudflare/cloudflared/releases/download/2026.12.0/cloudflared-linux-amd64 into .cache/cloudflared; run python3 tools/build_spk.py --binary .cache/cloudflared. Verify deterministic builds and compare archive layout, metadata, modes and checksums. Expected experimental output dist/CloudflaredSPK-0.1.0-0003-x86_64-EXPERIMENTAL.spk plus SHA256 sidecar.
4. Research incremental security hardening and validate each change separately.
5. Verify DSM metadata query, no-token behavior, account/unit ownership, process privileges, readiness, strict PQ, external origins, stop/start, crash recovery and port conflicts.
6. Test reboot, upgrade token preservation, uninstall cleanup and rollback on separate test NAS or approved maintenance window. See docs/TESTING.md.

## Deployment and rollback
0002 and 0003 share package ID with production 0001; installation replaces/upgrades it, not side-by-side. Never touch production without explicit approval. Before any reboot or maintenance, confirm physical access, working fallback connector, restart policy, prior SPK and protected credential backup. Use independent test tunnel on test NAS. If failure, restore approved fallback or tested prior package; DSM downgrade may require uninstall/reinstall, so validate recovery first. Never erase credentials or assume downgrade is safe.

## Roadmap
0001 private production; 0002 reproducible baseline and incremental hardening; 0.2.0 DSM desktop UI; 0.3.0 secure setup/token rotation; 0.4.0 diagnostics/security/encryption telemetry; 0.5.0 controlled updates/rollback and expanded compatibility; 1.0.0 stable public release.
UI pages: Overview, Connections, Configuration, Security, Public hostnames, Logs, Diagnostics, Updates, About. Original resizable accessible dark/light interface; DSM server-side authentication and admin authorization for operations, CSRF protection, no shell interpolation or returned tokens. Distinguish remote ingress from local configuration; tunnel token is not account API access.

## Working conventions
Use GitHub as source of truth; compare before edits; prefer small verified changes and preserve original working implementation. User performs hardware testing. Provide combined copy-paste commands with purpose, risk, expected result and rollback; wait for results. Avoid repeated audits. Keep private connection details out of public repository. Update this handover after every milestone with commit, tests, blockers and next action. See README, CHANGELOG, SECURITY and docs/ARCHITECTURE.md, COMPATIBILITY.md, ROADMAP.md, TESTING.md.

## Validation update — 2026-12-10
Commit 94a03f3: GitHub Actions run 48559832721 passed shell syntax and all 11 regression tests (Python 3.12). CI verifies repository reference fixtures, not the provenance of the original supplied SPK. CI commit f5dcba2 adds real pinned upstream binary build twice, byte comparison and payload/runtime checks; run 48563866366 passed all 11 tests and both real builds; byte comparison, pinned binary and runtime reference checks passed. No artifacts published or NAS changes. Use CI for exact checkout validation.

Real experimental SPK SHA256 (both builds): 4de35d57cdb7512430895a4e1a9e84d846c4feb0e427031a22e513eb791403c0. Offline validation only; no public artifact, no DSM installation. Next: isolate credential validation and evaluate supported DSM hardening before hardware testing.

Source-only preview approved. GitHub release publication requires maintainer UI if connector lacks release creation. No compiled asset to be attached.

Default branch renamed from `main` to `Stable` after merge of PR #1. Target `Stable` for release tags and pull requests; CI uses the exact case-sensitive branch name.

## 0003 development
Maintainer reports publishing source-only 0002 preview. Branch development/v0.1.0-0003 based on Stable. Token preflight now rejects symlinks and nonregular files in addition to missing/empty/unreadable files. CI compares unchanged baseline unit/resources and checks packaged lifecycle against current source; tests cover invalid token types. This is not a TOCTOU or parent-integrity defense. No production changes; Initial 0003 code CI run 48566078722 passed; hardware validation pending.

## 2026-12-11 recovery regression milestone
CI run 48566385036 passed at prior documentation tip d600270. Commit ec2aa2e adds bounded mock lifecycle execution (5 seconds) and verifies stop/status/prestop/log remain available with an invalid token; no runtime changes. Synology official systemd-user-unit documentation reconfirmed DSM copies user units into package home and requires synosystemctl for lifecycle; worker available since 7.0-40761. This is not a guarantee of protected unit ownership. Privilege documentation could not be retrieved during this review; defer ownership and sandbox changes pending supported mechanism and disposable DSM testing. Original SPK provenance remains unverified. New test CI pending at time of writing.

## 2026-12-11 archive integrity milestone
Recovery regression CI run 48686267264 completed successfully. Added outer and inner archive tests for duplicate names, absolute/traversal paths, special members, normalized uid/gid/mtime and permitted modes (commit 686b68a527c9429c200d6de8945ebe7079891315). These are output invariants, not a runtime filesystem integrity guarantee. New CI pending.
Official privilege documentation retrieved: https://help.synology.com/developer-guide/privilege/privilege_config.html . Default package identity recursively assigns package ownership; executable overrides address individual target paths; tool entries require package user/group. Root default also changes script identity. None establishes protected parent ownership while preserving the current lifecycle contract. User unit worker copies into package home (https://help.synology.com/developer-guide/resource_acquisition/systemd_user_unit.html). Do not change privilege or service configuration without a supported design and disposable DSM validation. Original SPK provenance unverified.

## 2026-12-11 build metadata milestone
Archive integrity milestone CI run 48694918371 passed at handover commit 35f0a57. Commit cadf08ee adds tests for nonzero reproducible epochs, gzip and tar timestamp agreement, upper/lower epoch rejection, unique INFO version matching builder and unique payload checksum. No runtime or package format changes. Official DSM INFO documentation (https://help.synology.com/developer-guide/synology_package/INFO_optional_fields.html) confirms checksum is MD5 of package.tgz and precheckstartstop invokes lifecycle prechecks; neither is a runtime integrity or authentication guarantee. Retain existing lifecycle and metadata. New CI pending; original SPK provenance and hardware validation remain outstanding.

## 2026-12-11 INFO build guard milestone
Metadata regression CI run 48702986357 passed. Builder commit 6ddf8a25 now rejects duplicate or malformed key/value lines, a version mismatch and a pre-existing checksum in INFO.template before constructing the payload. Regression commit 27b6739 covers valid and invalid templates. This is a deliberately narrow internal template guard, not a general DSM INFO parser. Official INFO format reference: https://help.synology.com/developer-guide/synology_package/INFO.html (key/value pairs). No runtime, privilege or lifecycle changes. New CI not yet visible; original SPK provenance and hardware validation remain outstanding.

## 2026-12-11 literal INFO contract milestone
Previous CI run 48710459074 (#45) passed. Tightened internal template validation to literal quoted values, ASCII identifier keys and fixed package identity, architecture, minimum DSM and lifecycle flags. Reject shell expansion characters and malformed values; this is not a general DSM parser. Official INFO reference https://help.synology.com/developer-guide/synology_package/INFO.html confirms key/value syntax and quoted examples. Regression cases in 012a048; initial builder edit had source escaping corruption, corrected in 81556f8. Final CI pending. No runtime changes; original SPK provenance, filesystem integrity and hardware validation remain open.

## 2026-12-11 sprint closeout
CI run 48717418021 (#49) completed successfully for ccfa2fc, including the corrected literal INFO guard. Consolidated hardware acceptance record in docs/TESTING.md against official Synology publication review (https://help.synology.com/developer-guide/appendix/publication_review.html): offline installation, port registration/conflicts, security scans, cleanup, errors and AppArmor/core dump checks. All hardware gates remain pending. Legacy metadata and port registration require compatibility review; no speculative changes made. Original SPK provenance remains unverified. No production access, merge, release or binary distribution. Next action is review of the exact candidate and disposable DSM validation with explicit approval, not further speculative hardening. Documentation-only closeout CI pending.
