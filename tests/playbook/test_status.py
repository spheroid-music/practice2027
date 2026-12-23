import json

from .helpers import ProjectCase


class Status(ProjectCase):
    def test_short_and_informative(self):  # AC-4
        self.write("features.json", json.dumps(
            [{"id": f"F-{i}", "ac": ["AC-1"], "milestone": 1 + i // 5, "passes": i < 3} for i in range(20)]))
        self.write("STATE.md", "# State\n" + "".join(f"- line {i}\n" for i in range(80)))
        r = self.run_script("status")
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = r.stdout.strip().splitlines()
        self.assertLessEqual(len(lines), 30)
        self.assertIn("Features: 3/20 passing", r.stdout)
        self.assertIn("NO REMOTE", r.stdout)
