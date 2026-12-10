# Compatibility and evidence

Historical test evidence is from the maintainer's 10 December 2026 hardware handover, not a new execution by the development environment.

| Platform | Version | Result |
|---|---|---|
| Synology DS3615xs, x86_64, kernel 3.10.108, glibc 2.26, systemd 219 | DSM 7.1.1-42962 Update 10 | Private prototype 0.1.0-0001 passed listed tests |
| Same platform | 0.1.0-0002 | Offline build/test only; DSM test pending |
| Other DSM releases, NAS models and architectures | Any | Unknown |

The metadata minimum 7.0-40761 is the documented resource API floor, not a support guarantee. Do not assume new upstream releases work on the old kernel.

## Prototype 0001 — passed on hardware

- Manual SPK install; DSM-managed account provisioning; binary execution; token authentication; DSM systemd user-unit registration.
- Package Center startup, shutdown, status and stop/start recovery.
- Four ready QUIC connections with strict PQ option enabled; curve preferences included X25519MLKEM768. Preference logs are not direct negotiated-algorithm telemetry.
- SIGKILL of the identified connector followed by successful recovery in about 30 seconds; readiness HTTP 200, four ready connections, package reported running.
- Unprivileged UID/GID and zero effective, permitted and inheritable capabilities.
- Native-only cutover; five external HTTPS checks returned successful responses or redirects (not complete authenticated application tests).
- Approximate observed memory: Docker 54.55 MiB, standalone native 32.41 MiB, SPK 31.77 MiB (about 42% below the earlier Docker measurement). Uncontrolled measurements, not a performance guarantee.

## Not tested

- Reboot persistence, upgrade preservation, complete uninstall cleanup.
- Other hardware/DSM/architectures, full private network/WARP/ICMP/IPv6 support (earlier native logs reported limitations).
- New 0002 package on hardware, wizard, GUI, sandboxing improvements and controlled performance benchmark.
