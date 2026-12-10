# Architecture and research

## Baseline reconstructed from successful private prototype

- Identity: `CloudflaredSPK`, display name Cloudflared SPK, version 0.1.0-0001 tested; current source 0.1.0-0002. Older branded/nonstarting prototypes and standalone systemd approach are superseded.
- Package payload: upstream binary and licence information. Standard DSM paths, never volume-specific. No runtime dependency on Docker/Entware.
- `conf/privilege`: package account `cloudflared-spk` with dynamically assigned IDs; DSM owns provisioning. `conf/resource`: systemd-user-unit worker only.
- User unit copied into package home by DSM. Do not edit DSM-generated pkgctl unit or assume global systemctl lists user units. Lifecycle uses synosystemctl for the exact named unit, not process matching.
- Unit keeps strict PQ, auto-update disabled, localhost metrics port 20247, restart always, 10s restart delay, 45s stop timeout, umask 0077 and NoNewPrivileges. Port conflicts need investigation. Active service is not equivalent to tunnel readiness.
- Prototype token at package var/token, root:cloudflared-spk mode 0640. No token stored in source, artifact or arguments. 0003 lifecycle preflight checks regular file, no final-component symlink, readability and nonempty size. This does not prevent races or writable-parent replacement. No permissions changes to the existing deployment.

## Official DSM research

- [Package layout and icon dimensions](https://help.synology.com/developer-guide/synology_package/introduction.html): 64 and 256 px icons, metadata, conf and scripts.
- [Systemd user unit](https://help.synology.com/developer-guide/resource_acquisition/systemd_user_unit.html): DSM worker installs/removes the unit; synosystemctl controls it; minimum DSM 7.0-40761. System dependency belongs in INFO, not a user-unit dependency.
- [Privilege config](https://help.synology.com/developer-guide/privilege/privilege_config.html): package defaults recursively assign package ownership; executable rules can change identity for a specific relative path, but writable parent directories still invalidate integrity. Tool rules requiring a package user/group are not a solution for root-protected directory trees. Evaluate supported mechanisms on a disposable install; no speculative root lifecycle hooks.
- [Lifecycle](https://help.synology.com/developer-guide/synology_package/scripts.html): running=0, stopped=3, unknown=4; preserve tested failed=1 mapping while validating DSM semantics.
- [INFO fields](https://help.synology.com/developer-guide/synology_package/INFO_optional_fields.html): ctl_stop, precheckstartstop and network dependency; payload checksum MD5 (not security authenticity). Historical thirdparty retained from tested metadata; current docs note it is legacy.
- [Publication review](https://help.synology.com/developer-guide/appendix/publication_review.html): test install/start/stop/upgrade/uninstall, no privileged runtime, no port conflicts, cleanup/security checks.
- [Desktop app](https://help.synology.com/developer-guide/integrate_dsm/desktopapp.html): package UI directory registered by dsmuidir; dsmappname selects Package Center Open launcher; role-specific access is possible.
- [Application authentication](https://help.synology.com/developer-guide/integrate_dsm/web_authentication.html): DSM sessions must be verified; client-side menu hiding is not authorization. Research server-side supported session validation, admin privileges and CSRF before backend implementation.
- [Cloudflare run parameters](https://developers.cloudflare.com/tunnel/reference/run-parameters/): token-file and strict PQ enforcement; as of upstream 2026.5.0, PQ works with QUIC and HTTP/2. Separate tunnel transport encryption from origin TLS; no negotiated cipher claim from flag alone.
- [SynoCommunity implementation](https://github.com/SynoCommunity/spksrc/tree/master/spk/cloudflared): existing service setup and install wizard are useful comparative references, not code adopted blindly.

## Future desktop application (v0.2+)

Original modern interface integrated with the supported DSM launcher, resizable window, dark/light themes and accessible navigation. No SSH in normal use. No proprietary UI cloning or unauthenticated management API. Server-side auth and authorization required on every operation, state-changing requests require CSRF protection, no shell interpolation, no tokens in returned data, and loopback diagnostics only. UI must not assume tunnel token grants Cloudflare account API access.

| Page | Scope |
|---|---|
| Overview | Service and tunnel status independently; connections, uptime, package/upstream versions, CPU/RAM, start/stop/restart, health and security |
| Connections | Data centres, protocol, health, events and errors |
| Configuration | Initial setup, secure token rotation, metrics port, protocol and safe advanced options |
| Security | PQ support/enforcement/connected/verified negotiation as separate facts; token and privilege checks, sandboxing and warnings |
| Public hostnames | Reliable ingress data and origin reachability; distinguish local vs remote management; no broad API access by default |
| Logs | Bounded retention, search, filter, connection events, secret redaction and export |
| Diagnostics | DNS, UDP/TCP, Cloudflare reachability, origin certificates and readiness, ownership/permissions |
| Updates | Verify artifacts, release notes, config preservation and rollback |
| About | Project, versions, source, license, contributors, AI assistance and unofficial disclaimer |

The UI backend design, credential ownership strategy, hardening and any expansion of privileged actions require review before implementation.
