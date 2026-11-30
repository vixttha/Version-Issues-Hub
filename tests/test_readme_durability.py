"""Focused documentation regressions; no network."""
import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import check_vib_readme_durability as d

class Durability(unittest.TestCase):
    def setUp(self):
        self.lock = d.load_lock()
        self.manifest = {"schema_version": 1, "target_repository": self.lock["repository"],
                         "source_repository": self.lock["repository"], "install_branch": "Version-Issues-Hub",
                         "product_branch": "main", "source_sha": "a"*40, "target_version": "v0.0.1", "enforcement": "disabled"}
        self.ledger = {"schema_version": 1, "repository": self.lock["repository"],
                       "issues": [{"issue": 96, "version": "v0.0.0.43", "state": "integrated"}]}
        self.handoff = {"schema_version": 1, "active": None}

    def render(self):
        return d.render_status(self.lock, self.manifest, self.ledger, self.handoff)

    def test_status_deterministic_and_bounded_acceptance(self):
        a = self.render()
        self.assertEqual(a, self.render())
        self.assertIn("integrated", a)
        self.assertIn("Final bounded canonical Head acceptance", a)
        self.assertIn("Strict historical validation remains BLOCKED", a)
        self.assertIn("not active", a)
        self.assertEqual(self.lock["publication_target"], "main:README.md")
        self.assertRegex(self.lock["publication_preview_sha"], r"^[0-9a-f]{40}$")
        self.assertRegex(self.lock["publication_docs_sha"], r"^[0-9a-f]{40}$")

    def test_acceptance_requires_integrated_idle_state(self):
        self.handoff["active"] = {"issue": 96, "version": "v0.0.0.43", "phase": "Worker"}
        self.ledger["issues"][0]["state"] = "in_progress"
        with self.assertRaises(ValueError):
            self.render()

    def test_acceptance_pins_and_blocked_status_are_binding(self):
        acceptance = self.lock["head_acceptance"]
        for key, value in (("strict_validation", "PASS"),
                           ("canonical_commit", "f"*40),
                           ("product_merge_sha", "e"*40),
                           ("closure_event_commit", "7aeff32a060e693af48fbbc385721b7b40065380")):
            original = acceptance[key]
            acceptance[key] = value
            with self.assertRaises(ValueError):
                self.render()
            acceptance[key] = original

    def test_orphan_or_wrong_version_refused(self):
        self.ledger["issues"][0]["state"] = "in_progress"
        self.handoff["active"] = None
        with self.assertRaises(ValueError):
            self.render()
        self.handoff["active"] = {"issue": 96, "version": "v0.0.0.44", "phase": "Head"}
        with self.assertRaises(ValueError):
            self.render()

    def test_schema_target_and_duplicate_refused(self):
        for key, value in (("schema_version", 2), ("target_repository", "other/repo"), ("product_branch", "other")):
            original = self.manifest[key]
            self.manifest[key] = value
            with self.assertRaises(ValueError):
                self.render()
            self.manifest[key] = original
        self.ledger["issues"].append(copy.deepcopy(self.ledger["issues"][0]))
        with self.assertRaises(ValueError):
            self.render()

    def test_status_tamper_and_duplicate_refused(self):
        expected = self.render()
        d.check_generated(expected, expected)
        for text in (expected.replace("1 integrated", "2 integrated"), expected + expected, ""):
            with self.assertRaises(ValueError):
                d.check_generated(text, expected)

    def test_freshness_ref_change_missing_and_invalid(self):
        expected = self.lock["refs"]
        self.assertEqual(d.compare_refs(expected, expected), {})
        self.assertIn("main", d.compare_refs(expected, dict(expected, main="f"*40)))
        for actual in ({}, dict(expected, main="wrong")):
            with self.assertRaises(ValueError):
                d.compare_refs(expected, actual)

    def test_unavailable_fails_strict_only(self):
        with patch.object(d, "git", side_effect=OSError("offline")):
            self.assertEqual(d.freshness(self.lock), 2)
            self.assertEqual(d.freshness(self.lock, advisory=True), 0)

    def test_live_freshness_strict_and_advisory(self):
        obs = self.lock["observation"]
        metadata = [{"number": obs["issue"], "state": obs["github_issue_state"]},
                    {"number": obs["pull_request"], "merged": obs["merged"], "merge_commit_sha": obs["merge_sha"]}, []]
        def remote(refs):
            return "".join(f"{sha}\trefs/heads/{name}\n" for name, sha in refs.items()).encode()
        expected = self.lock["refs"]
        changed = dict(expected, main="f"*40)
        for refs, result, advisory in ((expected, 0, False), (changed, 1, False), (changed, 0, True)):
            with patch.object(d, "git", return_value=remote(refs)), patch.object(d, "api", side_effect=metadata):
                self.assertEqual(d.freshness(self.lock, advisory=advisory), result)
        with patch.object(d, "git", return_value=remote(expected)), patch.object(d, "api", side_effect=[dict(metadata[0], state="open"), *metadata[1:]]):
            self.assertEqual(d.freshness(self.lock), 1)

    def test_cli_removed_flag_and_apply_refused(self):
        guide = (d.W / "GUIDE.md").read_text(encoding="utf-8")
        installer = "p.add_argument('--target'); p.add_argument('--source-sha'); p.add_argument('--baseline')"
        lifecycle = "p.add_argument('--target'); p.add_argument('--source-sha'); p.add_argument('--expected-sha'); p.add_parser('upgrade')"
        d.check_commands(guide, installer, lifecycle)
        with self.assertRaises(ValueError):
            d.check_commands(guide, installer.replace("--baseline", "--other"), lifecycle)
        with self.assertRaises(ValueError):
            d.check_commands(guide.replace("--baseline v0.0.0", "--baseline v0.0.0 --apply"), installer, lifecycle)

    def test_selection_swap_refused(self):
        original = (d.W / "TECHNIQUES.md").read_text(encoding="utf-8")
        d.check_selection(original, original)
        with self.assertRaises(ValueError):
            d.check_selection(original, original.replace("techniques/project-purpose-statement.md) | Homepage |", "techniques/project-purpose-statement.md) | Supporting |", 1))

    def test_root_missing_asset_or_link_refused(self):
        draft = (d.W / "DRAFT.md").read_text(encoding="utf-8")
        for altered in (draft.replace("assets/vib-logo.svg", "assets/missing.svg"), draft.replace("(GUIDE.md)", "(missing.md)")):
            with self.assertRaises(ValueError):
                d.check_root_layout(altered)

if __name__ == "__main__":
    unittest.main()
