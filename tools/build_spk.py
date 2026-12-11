#!/usr/bin/env python3
"""Offline, deterministic experimental DSM package builder."""
import argparse
import gzip
import hashlib
import io
import json
import os
import re
from pathlib import Path, PurePosixPath
import tarfile
from generate_icons import icon

ROOT = Path(__file__).resolve().parents[1]
PIN = json.loads((ROOT / "upstream/cloudflared.json").read_text())
VERSION = "0.1.0-0003"


def archive(files, epoch=0, compressed=False):
    """Write a USTAR archive with explicit directories and normalized metadata."""
    out = io.BytesIO()
    dirs = {str(p) for name in files for p in PurePosixPath(name).parents if str(p) != "."}
    with tarfile.open(fileobj=out, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        for name in sorted(dirs):
            info = tarfile.TarInfo(name)
            info.type = tarfile.DIRTYPE
            info.mode = 0o755
            info.mtime = epoch
            tf.addfile(info)
        for name, (content, mode) in sorted(files.items()):
            info = tarfile.TarInfo(name)
            info.mode, info.size, info.mtime = mode, len(content), epoch
            tf.addfile(info, io.BytesIO(content))
    raw = out.getvalue()
    if compressed:
        gz = io.BytesIO()
        with gzip.GzipFile(filename="", mode="wb", fileobj=gz, mtime=epoch, compresslevel=9) as f:
            f.write(raw)
        return gz.getvalue()
    return raw


def verify(binary):
    if hashlib.sha256(binary).hexdigest() != PIN["sha256"]:
        raise ValueError("Pinned upstream SHA256 mismatch; no SPK produced")
    if len(binary) < 64 or binary[:6] != b"\x7fELF\x02\x01" or binary[18:20] != b"\x3e\x00":
        raise ValueError("Invalid x86_64 little-endian ELF")


def validate_info(template):
    """Refuse ambiguous version or pre-existing payload checksum fields."""
    fields = {}
    for line in template.splitlines():
        key, sep, value = line.partition("=")
        # Our checked-in template uses only literal double-quoted values.
        # Do not accept shell syntax, control characters or ambiguous keys.
        if (not sep or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key)
                or not re.fullmatch(r'"[^"\\#!/usr/bin/env python3
"""Offline, deterministic experimental DSM package builder."""
import argparse
import gzip
import hashlib
import io
import json
import os
import re
from pathlib import Path, PurePosixPath
import tarfile
from generate_icons import icon

ROOT = Path(__file__).resolve().parents[1]
PIN = json.loads((ROOT / "upstream/cloudflared.json").read_text())
VERSION = "0.1.0-0003"


def archive(files, epoch=0, compressed=False):
    """Write a USTAR archive with explicit directories and normalized metadata."""
    out = io.BytesIO()
    dirs = {str(p) for name in files for p in PurePosixPath(name).parents if str(p) != "."}
    with tarfile.open(fileobj=out, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        for name in sorted(dirs):
            info = tarfile.TarInfo(name)
            info.type = tarfile.DIRTYPE
            info.mode = 0o755
            info.mtime = epoch
            tf.addfile(info)
        for name, (content, mode) in sorted(files.items()):
            info = tarfile.TarInfo(name)
            info.mode, info.size, info.mtime = mode, len(content), epoch
            tf.addfile(info, io.BytesIO(content))
    raw = out.getvalue()
    if compressed:
        gz = io.BytesIO()
        with gzip.GzipFile(filename="", mode="wb", fileobj=gz, mtime=epoch, compresslevel=9) as f:
            f.write(raw)
        return gz.getvalue()
    return raw


def verify(binary):
    if hashlib.sha256(binary).hexdigest() != PIN["sha256"]:
        raise ValueError("Pinned upstream SHA256 mismatch; no SPK produced")
    if len(binary) < 64 or binary[:6] != b"\x7fELF\x02\x01" or binary[18:20] != b"\x3e\x00":
        raise ValueError("Invalid x86_64 little-endian ELF")


def validate_info(template):
    """Refuse ambiguous version or pre-existing payload checksum fields."""
    fields = {}
    for line in template.splitlines():
        key, sep, value = line.partition("=")
\x00-\x1f\x7f]*"', value)
                or key in fields):
            raise ValueError("Malformed or duplicate INFO field")
        fields[key] = value
    for key, expected in {"package": "CloudflaredSPK", "arch": "x86_64",
                          "os_min_ver": "7.0-40761", "ctl_stop": "yes",
                          "precheckstartstop": "yes"}.items():
        if fields.get(key) != f\'"{expected}"\':
            raise ValueError(f"INFO {key} does not match package contract")
    if fields.get("version") != f'"{VERSION}"':
        raise ValueError("INFO version does not match builder")
    if "checksum" in fields:
        raise ValueError("INFO template must not contain checksum")


def build(binary, epoch=0):
    verify(binary)
    if not 0 <= epoch <= 4294967295:
        raise ValueError("SOURCE_DATE_EPOCH outside gzip range")
    pkg = ROOT / "packaging"
    template = (pkg / "INFO.template").read_text().rstrip()
    validate_info(template)
    payload = archive({
        "bin/cloudflared": (binary, 0o755),
        "licenses/cloudflared-LICENSE": ((ROOT / "upstream/LICENSE").read_bytes(), 0o644),
        "licenses/README.txt": ((ROOT / "upstream/README.txt").read_bytes(), 0o644),
    }, epoch, compressed=True)
    # DSM's MD5 payload checksum is a format requirement, not a security signature.
    checksum = hashlib.md5(payload, usedforsecurity=False).hexdigest()
    info = template + f'\nchecksum="{checksum}"\n'
    files = {"INFO": (info.encode(), 0o644), "package.tgz": (payload, 0o644),
             "LICENSE": ((ROOT / "LICENSE").read_bytes(), 0o644)}
    # Explicit allowlist: no secrets, configs or uncontrolled directories.
    for name in ("conf/privilege", "conf/resource", "conf/systemd/pkguser-CloudflaredSPK.service",
                 "scripts/start-stop-status"):
        files[name] = ((pkg / name).read_bytes(), 0o755 if name.startswith("scripts/") else 0o644)
    for size, name in ((64, "PACKAGE_ICON.PNG"), (256, "PACKAGE_ICON_256.PNG")):
        files[name] = (icon(size), 0o644)
    return archive(files, epoch)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary", type=Path, required=True, help="official pinned AMD64 asset")
    p.add_argument("--output-dir", type=Path, default=ROOT / "dist")
    args = p.parse_args()
    try:
        spk = build(args.binary.read_bytes(), int(os.environ.get("SOURCE_DATE_EPOCH", "0")))
    except (OSError, ValueError) as exc:
        p.exit(1, f"Build refused: {exc}\n")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    target = args.output_dir / f"CloudflaredSPK-{VERSION}-x86_64-EXPERIMENTAL.spk"
    target.write_bytes(spk)
    digest = hashlib.sha256(spk).hexdigest()
    target.with_suffix(".spk.sha256").write_text(f"{digest}  {target.name}\n")
    print(f"Built experimental SPK: {target}\nSHA256: {digest}\nNot yet NAS-tested; do not upgrade production.")


if __name__ == "__main__":
    main()
