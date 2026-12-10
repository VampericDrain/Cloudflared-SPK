# Security policy

Experimental prototype 0001 is privately deployed; 0002 and initial 0003 are offline-validated but not hardware-validated. No public binary release until the security and lifecycle gates pass.

## Controls and limitations

- Dedicated DSM-managed non-root account, no capabilities added; loopback metrics; no self-update; strict post-quantum enforcement. Readiness and negotiated encryption are distinct. No guarantee about origin TLS.
- Token file in DSM var, prototype root:package 0640; no secret arguments, logs, artifacts or diagnostics. No token wizard yet. 0003 rejects final-component symlinks and nonregular files at lifecycle preflight. Admin-only setup, secure replacement, parent integrity, permission checks, upgrade and uninstall handling remain open. Preflight is not race-safe and does not constrain direct unit starts.
- Hardware audit: executable, target and bin dirs are package-owned 0755; var is package-owned 0755; home is package-owned 0700; registered user unit is package-owned 0600. A compromised process may replace its own executable, credential file through writable parent, and unit for persistence. This is not evidence of root escalation.
- AppArmor enabled on baseline, process unconfined. Bounding set not restricted; effective/permitted/inheritable sets observed zero. NoNewPrivileges configured but not independently confirmed by old kernel proc status.
- Investigate DSM privilege rules, protected parent directories, AppArmor integration, compatible isolation, bounding capabilities, seccomp and user-unit integrity. Do not blindly chown DSM-managed directories, modify account databases, run daemon as root or add privileged hooks.
- No unsupported global kernel tweaks to address ICMP/WARP/IPv6 limitations.
- SHA-256 pin for upstream; MD5 only for DSM package format; artifact checksum for build output. Review upstream and dependency redistribution notices before publication.
- No personal addresses, domains, identities, credentials or infrastructure info in public repository.

## Disclosure

Use GitHub private security reporting if enabled, or contact maintainers privately. Do not publish actual tokens, process environment or unsanitized logs. If exposed, revoke/rotate credentials via Cloudflare.

## Release gates

Close or explicitly assess all material integrity risks, test containment on actual supported DSM, verify credentials never leak, prove reboot/upgrade/uninstall and recovery. A future management UI must use DSM-authenticated, authorized, CSRF-protected operations with no unauthenticated endpoints.
