"""Exercise the workflow's run blocks with a PATH containing only test doubles."""

import re
import shutil
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path


WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/daily-algorithm.yml"


class WorkflowShell(unittest.TestCase):
    def setUp(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        blocks = re.findall(r"^        run: \|\n((?:          .*\n)+)", text, re.M)
        self.publish, self.save = map(textwrap.dedent, blocks)
        self.workflow_text = text
        directory = tempfile.TemporaryDirectory(prefix="lanmao-r1-publisher-workflow-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.bash = shutil.which("bash")
        self.assertIsNotNone(self.bash)
        self.stub("python3", 'echo "python3 $*"\nexit "$PYTHON_RESULT"')
        self.stub("git", """echo "git $*"
case "$1" in
    config|add) exit 0 ;;
    diff) exit "$DIFF_RESULT" ;;
    commit) exit "$COMMIT_RESULT" ;;
    push) exit "$PUSH_RESULT" ;;
    *) exit 99 ;;
esac""")

    def stub(self, name, body):
        path = self.root / name
        path.write_text(f"#!{self.bash}\n{body}\n", encoding="utf-8")
        path.chmod(0o700)

    def shell(self, block, expected=0, **settings):
        env = {
            "PATH": str(self.root), "DEFAULT_BRANCH": "default-test", "TARGET_DAY": "",
            "PYTHON_RESULT": "0", "DIFF_RESULT": "1", "COMMIT_RESULT": "0", "PUSH_RESULT": "0",
            **settings,
        }
        result = subprocess.run([self.bash, "-e", "-c", block], cwd=self.root, env=env,
                                capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout.splitlines()

    def test_blank_and_explicit_day_and_validation_error(self):
        self.assertIn("GITHUB_REPOSITORY: " + "${{ github.repository }}", self.workflow_text)
        command = "python3 -B scripts/publish_daily.py"
        self.assertEqual(self.shell(self.publish), [command])
        self.assertEqual(self.shell(self.publish, TARGET_DAY="07"), [command + " --day=07"])
        self.shell(self.publish, expected=1, PYTHON_RESULT="1")

    def test_no_changes_stop_without_commit_or_push(self):
        lines = self.shell(self.save, DIFF_RESULT="0")
        self.assertIn("git add -- state.json README.md", lines)
        self.assertEqual(lines[-1], "git diff --cached --quiet")

    def test_git_diff_errors_and_commit_failures_stop_before_push(self):
        for failure in ({"DIFF_RESULT": "128"}, {"COMMIT_RESULT": "1"}):
            with self.subTest(failure=failure):
                lines = self.shell(self.save, expected=1, **failure)
                self.assertIn("::error::", lines[-1])
                self.assertFalse(any(line.startswith("git push") for line in lines))

    def test_normal_push_or_rejection_uses_only_one_non_forced_attempt(self):
        for code in (0, 1):
            with self.subTest(code=code):
                lines = self.shell(self.save, expected=code, PUSH_RESULT=str(code))
                self.assertEqual([line for line in lines if line.startswith("git push")],
                                 ["git push origin HEAD:refs/heads/default-test"])
                if code:
                    self.assertIn("推送失败", lines[-1])
                self.assertFalse(any(line.startswith(("git pull", "git reset")) for line in lines))
