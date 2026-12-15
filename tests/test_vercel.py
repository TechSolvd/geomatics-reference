"""Exercise Vercel dispatch offline with a local SHA-256 repository."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


class Bootstrap(unittest.TestCase):
    def test_rejects_unsupported_architecture_and_bad_checksums(self):
        script = Path("scripts/vercel-install.sh").resolve()
        for arch in ("unsupported", "x86_64", "aarch64"):
            with self.subTest(arch=arch), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                for command, body in {
                    "uname": f"echo {arch}",
                    "curl": "echo invalid > mise.tar.gz",
                    "tar": "touch extracted",
                }.items():
                    executable = root / command
                    executable.write_text("#!/bin/bash\n" + body + "\n")
                    executable.chmod(0o700)
                result = subprocess.run(
                    ["bash", script],
                    env=os.environ
                    | {"PATH": temp + os.pathsep + os.environ["PATH"], "LC_ALL": "C"},
                    cwd=root,
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse((root / ".generated/extracted").exists())
                if arch == "unsupported":
                    self.assertIn(
                        "Unsupported Vercel build architecture", result.stderr
                    )
                    self.assertFalse((root / ".generated").exists())
                else:
                    self.assertTrue((root / ".generated/mise.tar.gz").is_file())
                    self.assertIn("FAILED", result.stdout)


class Deployment(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / "public"
        self.workspace = self.root / "workspace"
        self.workspace.mkdir()
        self.script = Path("scripts/vercel-build.sh").resolve()
        self.git("init", "-q", "-b", "main", "--object-format=sha256", self.repo)
        self.git(
            "-C",
            self.repo,
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.invalid",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "--allow-empty",
            "-qm",
            "test: initial release",
        )
        oid = self.git("-C", self.repo, "rev-parse", "HEAD")
        # Redirect the public clone to a local fixture only. Disable network transports.
        self.env = os.environ | {
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": f"url.{self.repo.as_uri()}.insteadOf",
            "GIT_CONFIG_VALUE_0": "https://github.com/TechSolvd/geomatics-reference.git",
            "GIT_ALLOW_PROTOCOL": "file",
            "VERCEL_PROJECT_PRODUCTION_URL": "manual.example.org",
            "VERCEL_ENV": "production",
            "VERCEL_GIT_PROVIDER": "github",
            "VERCEL_GIT_REPO_OWNER": "TechSolvd",
            "VERCEL_GIT_REPO_SLUG": "geomatics-reference",
            "VERCEL_GIT_COMMIT_REF": "main",
            "VERCEL_GIT_COMMIT_SHA": oid,
        }
        mise = self.workspace / ".generated/mise/bin/mise"
        mise.parent.mkdir(parents=True)
        mise.write_text("""#!/bin/bash
set -eu
test "$MISE_EXEC_AUTO_INSTALL" = false
test "$MISE_ACTIVATE_AGGRESSIVE" = true
case "$*" in
    'install node python uv just npm:pnpm npm:sfw') ;;
    'exec -- just install') touch .installed ;;
    'exec -- just release-build')
        test -f .installed
        test "$(git rev-parse refs/remotes/origin/main)" = "$VERCEL_GIT_COMMIT_SHA"
        mkdir dist
        echo "$VERCEL_PROJECT_PRODUCTION_URL" > dist/sitemap-index.xml
        ;;
    'exec -- just build')
        test -f .installed
        test -z "${MANUAL_RELEASE:-}"
        mkdir dist
        echo draft > dist/index.html
        ;;
    *) exit 1 ;;
esac
""")
        mise.chmod(0o700)

    def git(self, *args):
        return subprocess.check_output(["git", *args], text=True).strip()

    def build(self, **overrides):
        return subprocess.run(
            ["bash", self.script],
            env=self.env | overrides,
            cwd=self.workspace,
            capture_output=True,
            text=True,
        )

    def test_configuration(self):
        config = json.loads(Path("vercel.json").read_text())
        self.assertEqual(config["installCommand"], "bash scripts/vercel-install.sh")
        self.assertEqual(config["buildCommand"], "bash scripts/vercel-build.sh")
        self.assertEqual(config["outputDirectory"], "dist")

    def test_production(self):
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            (self.workspace / "dist/sitemap-index.xml").read_text().strip(),
            self.env["VERCEL_PROJECT_PRODUCTION_URL"],
        )
        self.assertFalse((self.workspace / ".installed").exists())

    def test_fail_closed(self):
        for key, value in [
            ("VERCEL_ENV", ""),
            ("VERCEL_GIT_PROVIDER", "other"),
            ("VERCEL_GIT_REPO_OWNER", "other"),
            ("VERCEL_GIT_REPO_SLUG", "other"),
            ("VERCEL_GIT_COMMIT_REF", "topic"),
            ("VERCEL_GIT_COMMIT_SHA", ""),
            ("VERCEL_GIT_COMMIT_SHA", "0" * 64),
        ]:
            with self.subTest(key=key, value=value):
                self.assertNotEqual(self.build(**{key: value}).returncode, 0)
                self.assertFalse((self.workspace / "dist").exists())

    def test_preview(self):
        result = self.build(
            VERCEL_ENV="preview", MANUAL_RELEASE="1", VERCEL_GIT_COMMIT_REF="topic"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.workspace / "dist/index.html").is_file())
        self.assertFalse((self.workspace / "dist/sitemap-index.xml").exists())
