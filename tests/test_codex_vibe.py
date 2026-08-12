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

    def bundle(self, workflow_id):
        return self.project / "docs" / "workflows" / workflow_id

    def fill_brief(self, workflow_id):
        brief = self.bundle(workflow_id) / "01-brief.md"
        text = brief.read_text()
        text = text.replace(
            "What should be easier, faster, safer, or newly possible for the user?",
            "A user can complete the smallest useful outcome.",
        )
        text = text.replace("### In scope\n\n-", "### In scope\n\n- The smallest useful increment.")
        brief.write_text(text)

    def fill_clarify(self, workflow_id):
        clarify = self.bundle(workflow_id) / "02-clarify.md"
        text = clarify.read_text()
        text = text.replace("- Question:\n", "- Question: What is the smallest useful outcome?\n")
        text = text.replace("- Why it matters:\n", "- Why it matters: It prevents unnecessary scope.\n")
        text = text.replace(
            "- Answer (original wording, if nuance matters):\n",
            "- Answer (original wording, if nuance matters): Keep it simple.\n",
        )
        text = text.replace(
            "- Decision (normalized English):\n",
            "- Decision (normalized English): Deliver the smallest useful outcome first.\n",
        )
        text = text.replace("Status: open / answered / confirmed", "Status: confirmed")
        text = text.replace(
            "|  |  |  |  |\n",
            "| Smallest useful outcome | Keep the first increment focused | Yes | 2026-08-12 |\n",
        )
        text = text.replace("- [ ]", "- [x]")
        clarify.write_text(text)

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
        bundle = self.bundle("beginner-case")
        self.assertTrue((bundle / "02-clarify.md").exists())
        manifest = json.loads((bundle / "manifest.json").read_text())
        self.assertEqual(manifest["current_stage"], "brief")
        self.assertEqual(manifest["stages"][1], "clarify")

        self.fill_brief("beginner-case")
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
        self.fill_clarify("beginner-case")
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
        self.fill_brief("advance-case")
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

        repeat = subprocess.run(
            [sys.executable, str(SCRIPT), "install", str(target)],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(repeat.returncode, 0, repeat.stdout + repeat.stderr)

        changed = target / "docs" / "CAPABILITIES.md"
        changed.write_text(changed.read_text() + "\nLocal change\n")
        diff = subprocess.run(
            [sys.executable, str(SCRIPT), "diff", str(target), "--json"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(diff.returncode, 0)
        self.assertIn("CAPABILITIES.md", diff.stdout)
        blocked_update = subprocess.run(
            [sys.executable, str(SCRIPT), "update", str(target)],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(blocked_update.returncode, 0)
        update = subprocess.run(
            [sys.executable, str(SCRIPT), "update", str(target), "--force"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(update.returncode, 0, update.stdout + update.stderr)
        self.assertTrue(list((target / "docs").glob("CAPABILITIES.md.bak.*")))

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

    def test_strict_validation_and_completion_require_meaningful_content(self):
        self.assertEqual(self.run_cli("init").returncode, 0)
        self.assertEqual(self.run_cli("new", "strict-case", "--route", "quick").returncode, 0)
        strict = self.run_cli("validate", "strict-case", "--strict")
        self.assertEqual(strict.returncode, 1)
        self.assertIn("template prompts", strict.stdout)
        blocked = self.run_cli("complete", "strict-case", "brief")
        self.assertEqual(blocked.returncode, 2)
        self.fill_brief("strict-case")
        self.assertEqual(self.run_cli("complete", "strict-case", "brief").returncode, 0)

    def test_prompt_resume_json_and_transition_history(self):
        self.assertEqual(self.run_cli("init").returncode, 0)
        self.assertEqual(
            self.run_cli(
                "new", "context-case", "--route", "guided", "--profile", "beginner-coach"
            ).returncode,
            0,
        )
        status = self.run_cli("status", "context-case", "--json")
        self.assertEqual(status.returncode, 0)
        status_data = json.loads(status.stdout)
        self.assertEqual(status_data["capability_profile"], "beginner-coach")
        self.assertEqual(status_data["transition_count"], 1)
        prompt = self.run_cli("prompt", "context-case", "--json")
        self.assertEqual(prompt.returncode, 0)
        prompt_data = json.loads(prompt.stdout)
        self.assertIn("Ask one high-impact question", prompt_data["prompt"])
        self.assertIn("01-brief", prompt_data["prompt"])
        resume = self.run_cli("resume", "context-case", "--json")
        self.assertEqual(resume.returncode, 0)
        self.assertEqual(json.loads(resume.stdout)["current_stage"], "brief")

    def test_init_migrates_schema_one_config_with_backup(self):
        self.assertEqual(self.run_cli("init").returncode, 0)
        config_path = self.project / ".codex-vibe" / "config.json"
        config = json.loads(config_path.read_text())
        config["schema_version"] = 1
        config.pop("workflow_version", None)
        config.pop("default_profile", None)
        config_path.write_text(json.dumps(config))
        migrated = self.run_cli("init")
        self.assertEqual(migrated.returncode, 0, migrated.stdout + migrated.stderr)
        current = json.loads(config_path.read_text())
        self.assertEqual(current["schema_version"], 2)
        self.assertEqual(current["workflow_version"], "0.2.0")
        self.assertTrue(list(config_path.parent.glob("config.json.bak.*")))

    def test_doctor_and_profiles(self):
        self.assertEqual(self.run_cli("init").returncode, 0)
        doctor = self.run_cli("doctor", "--json")
        self.assertEqual(doctor.returncode, 0, doctor.stdout + doctor.stderr)
        self.assertEqual(json.loads(doctor.stdout)["status"], "PASS")
        profiles = self.run_cli("profiles", "--json")
        self.assertEqual(profiles.returncode, 0)
        names = {item["name"] for item in json.loads(profiles.stdout)}
        self.assertIn("beginner-coach", names)
        self.assertIn("no-tools", names)

    def test_init_json_is_machine_readable_and_idempotent(self):
        first = self.run_cli("init", "--json")
        self.assertEqual(first.returncode, 0)
        first_data = json.loads(first.stdout)
        self.assertEqual(first_data["schema_version"], 2)
        second = self.run_cli("init", "--json")
        self.assertEqual(second.returncode, 0)
        self.assertEqual(json.loads(second.stdout)["config"], first_data["config"])

    def test_installer_rejects_symlinked_destination(self):
        self.assertEqual(self.run_cli("init").returncode, 0)
        target = self.project / "target"
        target.mkdir()
        outside = self.project / "outside"
        outside.mkdir()
        (target / "docs").symlink_to(outside, target_is_directory=True)
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "install", str(target)],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("symlink", result.stderr.lower())

    def test_no_tools_profile_is_explicit_in_context_packet(self):
        self.assertEqual(self.run_cli("init").returncode, 0)
        created = self.run_cli("new", "manual-case", "--profile", "no-tools", "--route", "quick")
        self.assertEqual(created.returncode, 0)
        prompt = self.run_cli("prompt", "manual-case", "--json")
        self.assertEqual(prompt.returncode, 0)
        data = json.loads(prompt.stdout)
        self.assertEqual(data["capability_profile"], "no-tools")
        self.assertIn("Do not claim", data["prompt"])

    def test_uninstall_is_previewable_and_reversible(self):
        target = self.project / "target"
        target.mkdir()
        installed = subprocess.run(
            [sys.executable, str(SCRIPT), "install", str(target)],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(installed.returncode, 0, installed.stdout + installed.stderr)
        preview = subprocess.run(
            [sys.executable, str(SCRIPT), "uninstall", str(target), "--json"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(preview.returncode, 0)
        self.assertTrue(json.loads(preview.stdout)["dry_run"])
        removed = subprocess.run(
            [sys.executable, str(SCRIPT), "uninstall", str(target), "--force", "--json"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(removed.returncode, 0, removed.stdout + removed.stderr)
        removed_data = json.loads(removed.stdout)
        self.assertGreater(removed_data["count"], 0)
        self.assertTrue(Path(removed_data["backup_location"]).exists())
        self.assertFalse((target / "scripts" / "codex-vibe.py").exists())

    def test_agents_snippet_is_read_only(self):
        result = self.run_cli("agents-snippet")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Codex Vibe Workflow routing", result.stdout)
        self.assertFalse((self.project / "AGENTS.md").exists())


if __name__ == "__main__":
    unittest.main()
