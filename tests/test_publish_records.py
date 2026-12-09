"""publish_records git 호출 회귀 테스트 (2026-12-10: Windows 'dubious ownership' 로 paper-log 미발행).

실행: PYTHONPATH=src .venv/bin/python -m pytest -q tests/test_publish_records.py
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import publish_records as pr  # noqa: E402


class TestGitArgv(unittest.TestCase):
    def test_publish_worktree_gets_scoped_safe_directory(self):
        argv = pr.git_argv("add", "-A", cwd=pr.WT)
        self.assertEqual(argv[:2], ["git", "-c"])
        self.assertEqual(argv[2], f"safe.directory={pr.WT.resolve().as_posix()}")
        self.assertEqual(argv[3:], ["add", "-A"])
        self.assertNotIn("safe.directory=*", argv)  # 와일드카드 전면 허용 금지

    def test_main_repo_unchanged(self):
        self.assertEqual(pr.git_argv("fetch", "-q", cwd=pr.ROOT), ["git", "fetch", "-q"])

    def test_check_failure_surfaces_git_stderr(self):
        orig = pr.subprocess.run

        def fake_run(argv, **kw):
            return pr.subprocess.CompletedProcess(argv, 128, "", "fatal: detected dubious ownership")

        pr.subprocess.run = fake_run
        try:
            with self.assertRaises(RuntimeError) as cm:
                pr._git("add", "-A", cwd=pr.WT)
        finally:
            pr.subprocess.run = orig
        self.assertIn("dubious ownership", str(cm.exception))
        self.assertIn("rc=128", str(cm.exception))

    def test_allowlist_unchanged_core_entries(self):
        dests = {d for _, d in pr.ALLOW}
        self.assertTrue(dests <= {"latest", "state", "state/loop", "state/intraday_shadow",
                                  "state/paperlab/{parent}", "intraday"})


if __name__ == "__main__":
    unittest.main()
