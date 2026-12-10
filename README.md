# Cloudflared-SPK

An independent, unofficial, AI-assisted native Cloudflare Tunnel package for Synology DSM. Not affiliated with, endorsed by, or sponsored by Cloudflare or Synology. Original project code is Apache-2.0 licensed; upstream software has its own notices.

**Status: 0003 development — experimental, unreleased.** Previous public source-only preview: v0.1.0-0002. 0002 passed 11 offline regression tests and reproducible real builds; initial 0003 code CI also passed. The previous 0001 prototype was tested on DS3615xs with DSM 7.1.1; Neither 0002 nor 0003 has been installed on DSM. Do not deploy to production. No compiled SPK is distributed.

## Design

- Native Linux AMD64 cloudflared 2026.12.0; no Docker or Entware runtime requirement.
- DSM-managed `cloudflared-spk` user/group and `pkguser-CloudflaredSPK.service`; no custom supervisor or global systemd unit.
- Post-quantum enforcement by default, loopback metrics, token-file authentication, disabled daemon self-updates, systemd crash recovery.
- Package Center start/stop/status; token wizard and authenticated desktop app are planned, not implemented.
- Compatibility claims are limited to testing of the **previous prototype**, not this revision. See [compatibility](docs/COMPATIBILITY.md), [test plan](docs/TESTING.md) and [security](SECURITY.md).

## Reproducible developer build

Python 3.9+ (standard library), on a development computer:

```sh
mkdir -p .cache
curl -fL https://github.com/cloudflare/cloudflared/releases/download/2026.12.0/cloudflared-linux-amd64 -o .cache/cloudflared
python3 -m unittest discover -s tests -v
python3 tools/build_spk.py --binary .cache/cloudflared
```

The builder matches the exact release SHA-256 in `upstream/cloudflared.json`, checks the ELF target, produces a deterministic SPK with a DSM payload checksum and writes an artifact SHA-256. The file is deliberately labelled EXPERIMENTAL and contains no token. Do not use an arbitrary checksum or change the pin to bypass validation. The upstream asset and digest were checked independently against the official release API during development. New pins require an upstream verification and NAS retest.

The build is for private development only until redistribution notices, security review and lifecycle test gates are complete. Do not publish the SPK as a release. No production NAS actions occur during build. See [installation and rollback](docs/TESTING.md).

## Development

- [Roadmap](docs/ROADMAP.md)
- [Architecture and research](docs/ARCHITECTURE.md)
- [Hardware test evidence](docs/COMPATIBILITY.md)
- [Security policy](SECURITY.md)
- [Contributing](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)

The project uses AI-assisted development; generated code requires human review, tests and clear evidence before release.

The default release branch is `Stable`; active development takes place on `development/**` branches.
