from .helpers import ProjectCase


class Overnight(ProjectCase):
    def test_dry_run_shows_caps_and_build_settings(self):  # AC-6
        r = self.run_script("overnight", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        for part in ("--max-budget-usd 5", "--max-turns 60", "settings.build.json",
                     "--permission-mode auto", "PLAYBOOK_UNATTENDED=1"):
            self.assertIn(part, r.stdout)

    def test_refuses_dirty_tree(self):  # AC-6
        self.write("scratch.txt", "uncommitted")
        r = self.run_script("overnight", "--dry-run")
        self.assertEqual(r.returncode, 1)
        self.assertIn("uncommitted", r.stderr)

    def test_overrides(self):
        r = self.run_script("overnight", "--dry-run", "--budget", "2", "--turns", "10")
        self.assertIn("--max-budget-usd 2.0", r.stdout)
        self.assertIn("--max-turns 10", r.stdout)
