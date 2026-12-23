import json

from .helpers import ProjectCase

EVENT = json.dumps({"session_id": "abc", "stop_hook_active": False})


class StopGate(ProjectCase):
    def setUp(self):
        super().setUp()
        self.no_project_commands()

    def test_noop_when_attended(self):  # AC-5
        self.write("CLAUDE.md", "broken")
        r = self.run_script("stop-gate", stdin=EVENT)
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_blocks_three_times_then_allows(self):  # AC-5
        self.write("CLAUDE.md", "broken")
        env = {"PLAYBOOK_UNATTENDED": "1"}
        for i in range(3):
            r = self.run_script("stop-gate", stdin=EVENT, env=env)
            self.assertEqual(r.returncode, 0)
            self.assertEqual(json.loads(r.stdout)["decision"], "block", f"try {i}")
        r = self.run_script("stop-gate", stdin=EVENT, env=env)
        self.assertEqual(r.stdout, "")
        self.assertIn("allowing stop", r.stderr)

    def test_allows_when_checks_pass(self):
        r = self.run_script("stop-gate", stdin=EVENT, env={"PLAYBOOK_UNATTENDED": "1"})
        self.assertEqual(r.stdout, "")
