import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "codex-vibe.py"


class CodexVibeCliTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def run_cli(self, *args):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--root", str(self.project), *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        return result

    def test_all_routes_create_valid_bundles(self):
        self.assertEqual(self.run_cli("init").returncode, 0)
        self.assertTrue((self.project / "docs" / "PROJECT-MAP.md").exists())
        config = json.loads((self.project / ".codex-vibe" / "config.json").read_text())
        self.assertEqual(config["beginner_route"], "guided")
        self.assertTrue(config["interaction"]["guided_one_question_at_a_time"])
        self.assertEqual(config["language_policy"]["repository_artifacts"], "en")
        self.assertEqual(config["language_policy"]["conversation"], "user-preference")
        expected = {
            "quick-case": "quick",
            "guided-case": "guided",
            "standard-case": "standard",
            "formal-case": "formal",
        }
        for workflow_id, route in expected.items():
            self.assertEqual(
                self.run_cli("new", workflow_id, "--route", route).returncode,
                0,
            )
            result = self.run_cli("validate", workflow_id)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_guided_route_requires_clarification_before_research(self):
        self.assertEqual(self.run_cli("init").returncode, 0)
        created = self.run_cli("new", "beginner-case", "--route", "guided")
        self.assertEqual(created.returncode, 0, created.stdout + created.stderr)
        bundle = self.project / "docs" / "workflows" / "beginner-case"
        self.assertTrue((bundle / "02-clarify.md").exists())
        manifest = json.loads((bundle / "manifest.json").read_text())
        self.assertEqual(manifest["current_stage"], "brief")
        self.assertEqual(manifest["stages"][1], "clarify")

        self.assertEqual(self.run_cli("complete", "beginner-case", "brief").returncode, 0)
        status = self.run_cli("status", "beginner-case")
        self.assertEqual(status.returncode, 0)
        self.assertIn("Current stage: clarify", status.stdout)
        next_stage = self.run_cli("next", "beginner-case")
        self.assertEqual(next_stage.returncode, 0)
        self.assertIn("one question", next_stage.stdout.lower())

        blocked = self.run_cli("complete", "beginner-case", "clarify")
        self.assertEqual(blocked.returncode, 2)
        self.assertIn("Readiness Check", blocked.stderr)
        clarify = bundle / "02-clarify.md"
        confirmed = clarify.read_text().replace(
            "Status: open / answered / confirmed", "Status: confirmed"
        ).replace("- [ ]", "- [x]")
        clarify.write_text(confirmed)
        self.assertEqual(self.run_cli("complete", "beginner-case", "clarify").returncode, 0)
        manifest = json.loads((bundle / "manifest.json").read_text())
        self.assertEqual(manifest["current_stage"], "research")

    def test_init_preserves_authored_project_map(self):
        self.assertEqual(self.run_cli("init").returncode, 0)
        project_map = self.project / "docs" / "PROJECT-MAP.md"
        project_map.write_text("# Team-owned map\n")
        self.assertEqual(self.run_cli("init").returncode, 0)
        self.assertEqual(project_map.read_text(), "# Team-owned map\n")

    def test_complete_advances_only_the_current_stage(self):
        self.assertEqual(self.run_cli("init").returncode, 0)
        self.assertEqual(self.run_cli("new", "advance-case", "--route", "quick").returncode, 0)
        wrong_stage = self.run_cli("complete", "advance-case", "plan")
        self.assertEqual(wrong_stage.returncode, 2)
        self.assertIn("Only the current stage", wrong_stage.stderr)
        self.assertEqual(self.run_cli("complete", "advance-case", "brief").returncode, 0)
        manifest = json.loads(
            (
                self.project
                / "docs"
                / "workflows"
                / "advance-case"
                / "manifest.json"
            ).read_text()
        )
        self.assertEqual(manifest["current_stage"], "plan")
        self.assertEqual(manifest["artifacts"]["brief"]["status"], "complete")
        self.assertEqual(manifest["artifacts"]["plan"]["status"], "in_progress")

    def test_existing_bundle_is_not_overwritten(self):
        self.assertEqual(self.run_cli("init").returncode, 0)
        self.assertEqual(self.run_cli("new", "safe-case", "--route", "quick").returncode, 0)
        brief = self.project / "docs" / "workflows" / "safe-case" / "01-brief.md"
        original = brief.read_text()
        duplicate = self.run_cli("new", "safe-case", "--route", "formal")
        self.assertEqual(duplicate.returncode, 2)
        self.assertEqual(brief.read_text(), original)

    def test_validator_rejects_unpinned_marker_and_secret_pattern(self):
        self.assertEqual(self.run_cli("init").returncode, 0)
        self.assertEqual(self.run_cli("new", "unsafe-case", "--route", "quick").returncode, 0)
        brief = self.project / "docs" / "workflows" / "unsafe-case" / "01-brief.md"
        brief.write_text(brief.read_text() + "\nDependency: package@latest\n")
        result = self.run_cli("validate", "unsafe-case")
        self.assertEqual(result.returncode, 1)
        self.assertIn("unpinned latest", result.stdout)

        fake_token = "ghp_" + "1234567890" * 3
        brief.write_text(brief.read_text() + f"\nToken: {fake_token}\n")
        result = self.run_cli("validate", "unsafe-case")
        self.assertEqual(result.returncode, 1)
        self.assertIn("secret", result.stdout.lower())

    def test_validator_reports_malformed_manifest(self):
        self.assertEqual(self.run_cli("init").returncode, 0)
        self.assertEqual(self.run_cli("new", "malformed-case", "--route", "quick").returncode, 0)
        manifest = (
            self.project
            / "docs"
            / "workflows"
            / "malformed-case"
            / "manifest.json"
        )
        manifest.write_text("{not-json\n")
        result = self.run_cli("validate", "malformed-case")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Invalid JSON", result.stdout)

    def test_status_and_next_are_read_only(self):
        self.assertEqual(self.run_cli("init").returncode, 0)
        self.assertEqual(self.run_cli("new", "status-case", "--route", "standard").returncode, 0)
        manifest = self.project / "docs" / "workflows" / "status-case" / "manifest.json"
        before = manifest.read_text()
        self.assertEqual(self.run_cli("status", "status-case").returncode, 0)
        self.assertEqual(self.run_cli("next", "status-case").returncode, 0)
        self.assertEqual(manifest.read_text(), before)

    def test_install_copies_starter_without_touching_agents(self):
        target = self.project / "target"
        target.mkdir()
        agents = target / "AGENTS.md"
        agents.write_text("user-authored rules\n")
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "install", str(target)],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(agents.read_text(), "user-authored rules\n")
        self.assertTrue((target / "scripts" / "codex-vibe.py").exists())
        self.assertTrue((target / ".agents" / "skills" / "codex-vibe" / "SKILL.md").exists())
        self.assertTrue((target / "docs" / "PROJECT-MAP.md").exists())
        self.assertTrue((target / "docs" / "LANGUAGE-POLICY.md").exists())

        conflict = subprocess.run(
            [sys.executable, str(SCRIPT), "install", str(target)],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(conflict.returncode, 2)
        self.assertIn("no files were changed", conflict.stderr)

        preflight_target = self.project / "preflight-target"
        (preflight_target / "scripts").mkdir(parents=True)
        existing_script = preflight_target / "scripts" / "codex-vibe.py"
        existing_script.write_text("team-owned script\n")
        preflight = subprocess.run(
            [sys.executable, str(SCRIPT), "install", str(preflight_target)],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(preflight.returncode, 2)
        self.assertEqual(existing_script.read_text(), "team-owned script\n")
        self.assertFalse((preflight_target / ".agents" / "skills").exists())


if __name__ == "__main__":
    unittest.main()
