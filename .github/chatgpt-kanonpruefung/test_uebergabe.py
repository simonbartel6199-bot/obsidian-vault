import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name("uebergabe.py").resolve()
ROOT = Path("10 Welten/Firbrook")
OWN = ROOT / "Werkzeuge/ChatGPT"
TECH = OWN / "Technische_Pruefung"


class HandoffTest(unittest.TestCase):
    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo).decode().strip()

    def write(self, path, content):
        path = self.repo / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def commit(self):
        self.git("add", ".")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Test")
        for path in [ROOT / "Bände/Rahmenfestlegung.md", ROOT / "Bände/Ausnahmenregister.md",
                     ROOT / "Werkzeuge/personen_ids.json", OWN / "README.md",
                     ROOT / "Bände/Chronologie.md"]:
            self.write(path, "initial\n")
        self.baseline = self.commit()
        self.write(OWN / "stand.json", json.dumps({"daily_audit": {
            "status": "partial", "change_baseline": self.baseline, "source_commit": "wrong"}}))
        self.write(ROOT / "Bände/Chronologie.md", "geändert\n")
        self.write(ROOT / "Bände/Geologie.md", "outside scope")
        self.write(OWN / "Prüfberichte/2026-12-01.md", "old report")
        self.write("00 Inbox/Nachtprüfung 2026-12-20.md", "other worlds not copied")
        self.write("00 Inbox/Nachtprüfung 2026-12-22.md", "other worlds not copied")
        self.head = self.commit()

    def run_handoff(self, technical_commit):
        self.write(TECH / "latest.json", json.dumps({
            "source_commit": technical_commit, "status": "implemented_rules_completed"}))
        output = self.repo / "out"
        env = dict(os.environ, TECHNICAL_OUTCOME="success", GITHUB_RUN_ID="42")
        subprocess.run([sys.executable, str(SCRIPT), "--dest", str(output)],
                       cwd=self.repo, env=env, check=True, capture_output=True)
        return output, json.loads((self.repo / TECH / "uebergabe.json").read_text())

    def test_partial_baseline_and_source_integrity(self):
        # Even dirty working-copy contents must not replace the pinned git blob.
        self.write(ROOT / "Bände/Chronologie.md", "dirty working copy")
        output, manifest = self.run_handoff(self.head)
        self.assertEqual(manifest["status"], "ready")
        self.assertEqual(manifest["semantic_change_baseline"], self.baseline)
        self.assertEqual(manifest["source_commit"], self.head)
        self.assertEqual((output / "sources" / ROOT / "Bände/Chronologie.md").read_text(), "geändert\n")
        self.assertFalse((output / "sources" / ROOT / "Bände/Geologie.md").exists())
        self.assertFalse((output / "sources" / OWN / "Prüfberichte/2026-12-01.md").exists())
        self.assertFalse((output / "sources/00 Inbox").exists())
        self.assertEqual(manifest["claude"]["latest_report_path"], "00 Inbox/Nachtprüfung 2026-12-22.md")
        self.assertTrue(any(x["path"].endswith("Geologie.md") and not x["in_source_package"] for x in manifest["change_inventory"]))

    def test_stale_technical_data(self):
        output, manifest = self.run_handoff(self.baseline)
        self.assertEqual(manifest["status"], "partial")
        self.assertTrue(any(x["phase"] == "technical_result" for x in manifest["errors"]))
        self.assertFalse((output / "technical-latest.json").exists())


if __name__ == "__main__":
    unittest.main()
