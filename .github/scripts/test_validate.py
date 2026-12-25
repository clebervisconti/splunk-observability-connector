#!/usr/bin/env python3
"""Negative tests for validate.py. Standard library plus the validator."""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VALIDATE = Path(__file__).resolve().parent / "validate.py"


def run_validate(root: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(VALIDATE), "--root", str(root)],
        capture_output=True,
        text=True,
        check=False,
    )


class ValidateTests(unittest.TestCase):
    def copy_repo(self) -> Path:
        tmp = Path(tempfile.mkdtemp(prefix="validate-"))
        dest = tmp / "repo"
        shutil.copytree(
            ROOT,
            dest,
            ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"),
        )
        self.addCleanup(shutil.rmtree, tmp, True)
        return dest

    def test_repository_passes(self):
        result = run_validate(ROOT)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("All checks passed.", result.stdout)

    def test_malformed_yaml_fails(self):
        repo = self.copy_repo()
        skill = repo / "skills" / "splunk-observability-safe-queries" / "SKILL.md"
        text = skill.read_text(encoding="utf-8")
        skill.write_text(text.replace('description: "', "description: ", 1), encoding="utf-8")
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("frontmatter is not valid YAML", result.stdout)

    def test_http_url_fails(self):
        repo = self.copy_repo()
        readme = repo / "README.md"
        text = readme.read_text(encoding="utf-8")
        readme.write_text(
            text.replace(
                "https://region-pdx10.api.scs.splunk.com/system/mcp-gateway/v1/",
                "http://region-pdx10.api.scs.splunk.com/system/mcp-gateway/v1/",
                1,
            ),
            encoding="utf-8",
        )
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("must use https, not http", result.stdout)

    def test_swapped_host_fails(self):
        repo = self.copy_repo()
        readme = repo / "README.md"
        text = readme.read_text(encoding="utf-8")
        old = "| us1, us2, us3 | `https://region-pdx10.api.scs.splunk.com/system/mcp-gateway/v1/` |"
        new = "| us1, us2, us3 | `https://region-dub10.api.scs.splunk.com/system/mcp-gateway/v1/` |"
        self.assertIn(old, text)
        readme.write_text(text.replace(old, new, 1), encoding="utf-8")
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("does not match realm", result.stdout)

    def test_url_query_key_fails(self):
        repo = self.copy_repo()
        readme = repo / "README.md"
        text = readme.read_text(encoding="utf-8")
        readme.write_text(
            text.replace(
                "https://region-iad10.api.scs.splunk.com/system/mcp-gateway/v1/",
                "https://region-iad10.api.scs.splunk.com/system/mcp-gateway/v1/?token=placeholder",
                1,
            ),
            encoding="utf-8",
        )
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("URL query must not contain credentials or keys", result.stdout)


if __name__ == "__main__":
    unittest.main()
