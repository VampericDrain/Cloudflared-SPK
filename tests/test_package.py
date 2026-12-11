import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import os
import struct

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_spk as b


class PackageTest(unittest.TestCase):
    def setUp(self):
        binary = bytearray(64)
        binary[:6] = b"\x7fELF\x02\x01"
        binary[18:20] = b"\x3e\x00"
        self.binary = bytes(binary)

    def fixture_build(self):
        # Only mock the pin in the test process, never in release source.
        with patch.dict(b.PIN, sha256=hashlib.sha256(self.binary).hexdigest()):
            return b.build(self.binary)

    def test_real_pin_rejects_fixture(self):
        with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
            b.build(self.binary)

    def test_wrong_elf_rejected(self):
        with patch.dict(b.PIN, sha256=hashlib.sha256(b"invalid").hexdigest()):
            with self.assertRaisesRegex(ValueError, "ELF"):
                b.build(b"invalid")

    def test_reproducible(self):
        self.assertEqual(self.fixture_build(), self.fixture_build())

    def test_structure_checksum_and_modes(self):
        with tarfile.open(fileobj=io.BytesIO(self.fixture_build()), mode="r:") as tf:
            files = {m.name for m in tf if m.isfile()}
            self.assertEqual(files, {"INFO", "package.tgz", "LICENSE", "PACKAGE_ICON.PNG",
                "PACKAGE_ICON_256.PNG", "conf/privilege", "conf/resource",
                "conf/systemd/pkguser-CloudflaredSPK.service", "scripts/start-stop-status"})
            self.assertEqual(tf.getmember("scripts/start-stop-status").mode, 0o755)
            info = tf.extractfile("INFO").read().decode()
            for field in ('package="CloudflaredSPK"', 'version="0.1.0-0003"', 'arch="x86_64"',
                          'os_min_ver="7.0-40761"', 'ctl_stop="yes"'):
                self.assertIn(field, info)
            inner = tf.extractfile("package.tgz").read()
            self.assertIn(f'checksum="{hashlib.md5(inner, usedforsecurity=False).hexdigest()}"', info)
            with tarfile.open(fileobj=io.BytesIO(inner), mode="r:gz") as payload:
                self.assertEqual({m.name for m in payload if m.isfile()}, {"bin/cloudflared",
                    "licenses/cloudflared-LICENSE", "licenses/README.txt"})
                self.assertEqual(payload.getmember("bin/cloudflared").mode, 0o755)
                self.assertEqual(payload.extractfile("bin/cloudflared").read(), self.binary)
            self.assertEqual(json.load(tf.extractfile("conf/privilege")),
                             {"defaults":{"run-as":"package"}, "username":"cloudflared-spk",
                              "groupname":"cloudflared-spk"})
            self.assertEqual(json.load(tf.extractfile("conf/resource")),
                             {"systemd-user-unit":{}})
            unit = tf.extractfile("conf/systemd/pkguser-CloudflaredSPK.service").read().decode()
            for value in ("--no-autoupdate", "--post-quantum", "--token-file ",
                          "127.0.0.1:20247", "Restart=always", "NoNewPrivileges=true", "UMask=0077"):
                self.assertIn(value, unit)
            for name, size in [("PACKAGE_ICON.PNG",64),("PACKAGE_ICON_256.PNG",256)]:
                data = tf.extractfile(name).read()
                self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
                self.assertEqual(struct.unpack(">II", data[16:24]), (size,size))

    def test_exact_baseline_contract(self):
        baseline = b.ROOT / "reference/0001"
        with tarfile.open(fileobj=io.BytesIO(self.fixture_build())) as tf:
            for name in ("conf/resource", "conf/privilege", "conf/systemd/pkguser-CloudflaredSPK.service"):
                self.assertEqual(tf.extractfile(name).read(), (baseline / name).read_bytes())
            actual = tf.extractfile("INFO").read().decode().splitlines()[:-1]
            expected = (baseline / "INFO").read_text().replace("0.1.0-0001", "0.1.0-0003").splitlines()[:-1]
            self.assertEqual(actual, expected)
            for name, digest in [("PACKAGE_ICON.PNG", "a73f146a6f8ea4642d1667049249b99ca12ae2c16d471f12494d2774b4d7bca5"), ("PACKAGE_ICON_256.PNG", "114f96d6320af23d62eefe86c4dd50284220564696dbb3ffc1a6f87c0a447444")]:
                self.assertEqual(hashlib.sha256(tf.extractfile(name).read()).hexdigest(), digest)

    def test_archive_member_safety_and_metadata(self):
        with tarfile.open(fileobj=io.BytesIO(self.fixture_build())) as outer:
            for archive in (outer, tarfile.open(fileobj=io.BytesIO(
                    outer.extractfile("package.tgz").read()), mode="r:gz")):
                with self.subTest(archive=archive.name):
                    members = archive.getmembers()
                    self.assertEqual(len(members), len({m.name for m in members}))
                    for member in members:
                        self.assertFalse(member.name.startswith("/"))
                        self.assertNotIn("..", member.name.split("/"))
                        self.assertTrue(member.isfile() or member.isdir())
                        self.assertEqual((member.uid, member.gid, member.mtime), (0, 0, 0))
                        self.assertIn(member.mode, (0o644, 0o755))
                        if member.isdir():
                            self.assertEqual(member.mode, 0o755)
                if archive is not outer:
                    archive.close()

    def test_nonzero_epoch_reproducibility_and_metadata(self):
        for epoch in (1, 1700000000, 4294967295):
            with self.subTest(epoch=epoch), patch.dict(
                    b.PIN, sha256=hashlib.sha256(self.binary).hexdigest()):
                first = b.build(self.binary, epoch)
                self.assertEqual(first, b.build(self.binary, epoch))
                with tarfile.open(fileobj=io.BytesIO(first)) as outer:
                    self.assertTrue(all(m.mtime == epoch for m in outer))
                    inner = outer.extractfile("package.tgz").read()
                    self.assertEqual(struct.unpack("<I", inner[4:8])[0], epoch)
                    with tarfile.open(fileobj=io.BytesIO(inner), mode="r:gz") as payload:
                        self.assertTrue(all(m.mtime == epoch for m in payload))

    def test_version_and_checksum_metadata_unique(self):
        with tarfile.open(fileobj=io.BytesIO(self.fixture_build())) as outer:
            fields = outer.extractfile("INFO").read().decode().splitlines()
            versions = [line for line in fields if line.startswith("version=")]
            self.assertEqual(versions, [f'version="{b.VERSION}"'])
            checksums = [line for line in fields if line.startswith("checksum=")]
            digest = hashlib.md5(outer.extractfile("package.tgz").read(),
                                 usedforsecurity=False).hexdigest()
            self.assertEqual(checksums, [f'checksum="{digest}"'])

    def test_info_template_validation(self):
        template = (b.ROOT / "packaging/INFO.template").read_text().rstrip()
        b.validate_info(template)
        for invalid in (template + '\nversion="0.1.0-0003"',
                        template + '\nchecksum="fake"',
                        template + '\nmalformed',
                        template.replace(b.VERSION, "0.0.0-0000")):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                b.validate_info(invalid)

    def test_info_literal_values_and_contract(self):
        template = (b.ROOT / "packaging/INFO.template").read_text().rstrip()
        invalid = [
            template + '\n bad="value"',
            template + '\nbad-key="value"',
            template + '\nextra=unquoted',
            template + '\nextra="$(echo unsafe)"',
            template + '\nextra="value" trailing',
            template.replace('arch="x86_64"', 'arch="noarch"'),
            template.replace('package="CloudflaredSPK"', 'package="Other"'),
            template.replace('ctl_stop="yes"', 'ctl_stop="no"'),
            template.replace('precheckstartstop="yes"', 'precheckstartstop="no"'),
            template.replace('os_min_ver="7.0-40761"', 'os_min_ver="7.0-1"'),
        ]
        for candidate in invalid:
            with self.subTest(candidate=candidate), self.assertRaises(ValueError):
                b.validate_info(candidate)

    def test_invalid_epoch(self):
        with patch.dict(b.PIN, sha256=hashlib.sha256(self.binary).hexdigest()):
            for epoch in (-1, 4294967296):
                with self.subTest(epoch=epoch), self.assertRaises(ValueError):
                    b.build(self.binary, epoch)


class LifecycleTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        ctl = self.root / "mockctl"
        ctl.write_text('#!/bin/sh\nprintf "%s %s\\n" "$1" "$2" >> "$CALLS"\n'
                       'test "$1" != get-active-status || printf "%s\\n" "$STATE"\nexit "$RESULT"\n')
        ctl.chmod(0o755)
        self.script = self.root / "script"
        original = (b.ROOT / "packaging/scripts/start-stop-status").read_text()
        self.script.write_text(original.replace("/usr/syno/bin/synosystemctl", str(ctl)).replace("/var/packages/CloudflaredSPK/var/token", str(self.root / "token")))
        self.token = self.root / "token"
        self.calls = self.root / "calls"

    def run_action(self, action, state="", result=0):
        env = dict(os.environ, SYNOPKG_PKGVAR=str(self.root), CALLS=str(self.calls),
                   STATE=state, RESULT=str(result))
        return subprocess.run(["sh", str(self.script), action], env=env, capture_output=True, timeout=5)

    def test_missing_token_refuses_start(self):
        self.assertEqual(self.run_action("prestart").returncode, 1)
        self.assertEqual(self.run_action("start").returncode, 1)
        self.assertFalse(self.calls.exists())

    def test_empty_token_and_symlink_refused(self):
        self.token.touch()
        self.assertEqual(self.run_action("start").returncode, 1)
        self.token.unlink()
        target = self.root / "other"
        target.write_text("mock-fixture")
        self.token.symlink_to(target)
        self.assertEqual(self.run_action("prestart").returncode, 1)
        self.assertEqual(self.run_action("start").returncode, 1)
        self.assertFalse(self.calls.exists())

    def test_nonregular_token_refused(self):
        for kind in ("directory", "fifo"):
            with self.subTest(kind=kind):
                if kind == "directory":
                    self.token.mkdir()
                else:
                    os.mkfifo(self.token)
                self.assertEqual(self.run_action("prestart").returncode, 1)
                self.assertEqual(self.run_action("start").returncode, 1)
                self.assertFalse(self.calls.exists())
                if kind == "directory":
                    self.token.rmdir()
                else:
                    self.token.unlink()

    def test_dangling_symlink_refused(self):
        self.token.symlink_to(self.root / "missing")
        self.assertEqual(self.run_action("prestart").returncode, 1)
        self.assertEqual(self.run_action("start").returncode, 1)
        self.assertFalse(self.calls.exists())

    def test_start_stop_only_own_unit(self):
        self.token.write_text("mock-fixture-not-a-real-token")
        self.assertEqual(self.run_action("prestart").returncode, 0)
        start = self.run_action("start")
        self.assertEqual(start.returncode, 0)
        self.assertNotIn(b"mock-fixture", start.stdout + start.stderr)
        self.assertEqual(self.run_action("stop").returncode, 0)
        self.assertEqual(self.calls.read_text().splitlines(), [
            "start pkguser-CloudflaredSPK.service", "stop pkguser-CloudflaredSPK.service"])

    def test_recovery_actions_independent_of_token(self):
        self.token.symlink_to(self.root / "missing")
        self.assertEqual(self.run_action("stop").returncode, 0)
        self.assertEqual(self.run_action("status", "inactive").returncode, 3)
        for action in ("prestop", "log", ""):
            self.assertEqual(self.run_action(action).returncode, 1 if not action else 0)
        self.assertEqual(self.calls.read_text().splitlines(), [
            "stop pkguser-CloudflaredSPK.service",
            "get-active-status pkguser-CloudflaredSPK.service"])

    def test_status_mapping(self):
        for state, expected in [("active",0),("inactive",3),("failed",1),("activating",4),("",4)]:
            with self.subTest(state=state):
                self.assertEqual(self.run_action("status", state).returncode, expected)
        self.assertEqual(self.run_action("status", "active", 1).returncode, 4)

    def test_controller_failure_and_unknown_action(self):
        self.token.write_text("mock-fixture")
        self.assertEqual(self.run_action("start", result=1).returncode, 1)
        self.assertEqual(self.run_action("stop", result=1).returncode, 1)
        self.assertEqual(self.run_action("unknown").returncode, 1)


if __name__ == "__main__":
    unittest.main()
