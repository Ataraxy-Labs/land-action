"""split_files keeps each option with its value: a value is never taken for a test path."""
import os, subprocess, sys, tempfile, unittest

sys.argv = ["test"]
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import land  # noqa: E402


class Split(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp()
        for f in ("tests/test_cart.py", "tests/test_user.py", "tests/slow/test_big.py"):
            os.makedirs(os.path.join(self.repo, os.path.dirname(f)), exist_ok=True)
            open(os.path.join(self.repo, f), "w").close()
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        subprocess.run(["git", "add", "-A"], cwd=self.repo, check=True)
        land.WS = self.repo

    def split(self, cmd):
        return {k: v.split(";")[0] for k, v in (land.split_files("t", cmd) or {}).items()}

    def test_ignore_keeps_its_value_and_drops_the_folder(self):
        self.assertEqual(self.split("python -m pytest -q tests --ignore tests/slow"), {
            "tests-test_cart": "python -m pytest -q --ignore tests/slow tests/test_cart.py",
            "tests-test_user": "python -m pytest -q --ignore tests/slow tests/test_user.py"})

    def test_ignore_equals_form_drops_the_folder(self):
        self.assertEqual(sorted(self.split("pytest --ignore=tests/slow tests")), ["tests-test_cart", "tests-test_user"])

    def test_rootdir_keeps_its_value(self):
        self.assertEqual(self.split("pytest --rootdir . tests")["tests-test_cart"], "pytest --rootdir . tests/test_cart.py")

    def test_quoted_value_stays_one_word(self):
        self.assertEqual(self.split('pytest -k "cart or user" tests')["tests-test_cart"], "pytest -k 'cart or user' tests/test_cart.py")

    def test_unknown_option_before_a_path_runs_whole(self):
        self.assertEqual(self.split("pytest --mystery tests/slow tests"), {})


if __name__ == "__main__":
    unittest.main()
