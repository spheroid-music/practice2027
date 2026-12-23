import json

from .helpers import ProjectCase

SPEC = "# Spec\n\n## Acceptance criteria\n\n- AC-1. It opens.\n- AC-2. It saves.\n"


class FreshTemplate(ProjectCase):
    def test_fresh_template_passes(self):  # AC-2
        self.no_project_commands()
        r = self.run_script("check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("PASS", r.stdout)


class Consistency(ProjectCase):
    def setUp(self):
        super().setUp()
        self.no_project_commands()
        self.write("SPEC.md", SPEC)

    def features(self, feats):
        self.write("features.json", json.dumps(feats))

    def test_uncovered_ac_fails(self):  # AC-3
        self.features([{"id": "F-1", "ac": ["AC-1"], "passes": False}])
        r = self.run_script("check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("AC-2", r.stdout)

    def test_unknown_ac_fails(self):  # AC-3
        self.features([{"id": "F-1", "ac": ["AC-1", "AC-2", "AC-9"], "passes": False}])
        r = self.run_script("check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("AC-9", r.stdout)

    def test_covered_spec_passes_and_warns_on_untested_pass(self):
        self.features([{"id": "F-1", "ac": "AC-1", "passes": True},
                       {"id": "F-2", "ac": ["AC-2"], "passes": False}])
        r = self.run_script("check")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("F-1 passes but lists no tests", r.stdout)

    def test_missing_test_file_fails(self):
        self.features([{"id": "F-1", "ac": ["AC-1", "AC-2"], "passes": True,
                        "tests": ["tests/nope.py::test_x"]}])
        self.assertEqual(self.run_script("check").returncode, 1)

    def test_claude_md_must_be_pointer(self):  # AC-3
        self.write("CLAUDE.md", "@AGENTS.md\nAlso do this.\n")
        r = self.run_script("check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("CLAUDE.md", r.stdout)


class Decisions(ProjectCase):
    def setUp(self):
        super().setUp()
        self.no_project_commands()

    def test_stale_index_fails_then_fix_repairs(self):  # AC-3
        r = self.run_script("new-adr", "Store data in SQLite")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("0002-store-data-in-sqlite.md", r.stdout)
        readme = self.root / "docs/decisions/README.md"
        readme.write_text(readme.read_text().replace("0002", "0009"))
        self.assertEqual(self.run_script("check").returncode, 1)
        self.assertEqual(self.run_script("check", "--fix").returncode, 0)
        self.assertEqual(self.run_script("check").returncode, 0)

    def test_editing_accepted_record_fails_but_superseding_passes(self):
        rec = self.root / "docs/decisions/0001-use-the-claude-playbook.md"
        original = rec.read_text()
        rec.write_text(original.replace("Ad-hoc prompting", "Vibes"))
        self.assertEqual(self.run_script("check").returncode, 1)
        rec.write_text(original.replace("status: accepted", "status: superseded by 0002"))
        self.run_script("new-adr", "Replace the playbook", "--supersedes", "0001")
        r = self.run_script("check")
        self.assertEqual(r.returncode, 0, r.stdout)
