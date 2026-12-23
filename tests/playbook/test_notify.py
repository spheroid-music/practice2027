from .helpers import ProjectCase


class Notify(ProjectCase):
    def test_never_fails_without_channels(self):
        r = self.run_script("notify", "--hook", stdin='{"message": "hi"}', env={"PATH": "/usr/bin:/bin"})
        self.assertEqual(r.returncode, 0, r.stderr)
