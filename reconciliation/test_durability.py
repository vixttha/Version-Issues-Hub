import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from reconciliation import verify
from tools import catalog_graph


class CatalogDurabilityTests(unittest.TestCase):
    def test_historical_snapshot_and_evolving_catalog_are_checked_separately(self):
        snapshot = verify.verify_snapshot()
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "catalog"
            shutil.copytree(verify.ROOT, root, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            idea_path = root / "ideas" / "records" / "IDEA-000020.json"
            idea = json.loads(idea_path.read_bytes())
            idea["id"] = "IDEA-000021"
            (idea_path.parent / "IDEA-000021.json").write_text(json.dumps(idea), encoding="utf-8")

            feature_path = root / "features" / "records" / "FEAT-000001.json"
            feature = json.loads(feature_path.read_bytes())
            feature.update(lifecycle_status="verified", implementation_status="implemented")
            feature["testing"] = {"status": "tested", "outcome": "pass", "refs": ["synthetic receipt"]}
            feature["evidence"].append({
                "kind": "test", "claim": "Synthetic evidence fixture",
                "source_sha": "a" * 40, "source_path": "tests/test_checkpoint.py",
                "receipt": "fixture:passed",
            })
            feature_path.write_text(json.dumps(feature), encoding="utf-8")
            feature["id"] = "FEAT-000015"
            feature["idea_ids"] = []
            (feature_path.parent / "FEAT-000015.json").write_text(json.dumps(feature), encoding="utf-8")

            def build():
                subprocess.run([sys.executable, "-B", "tools/library.py", "build"],
                               cwd=root, check=True, capture_output=True)

            with self.assertRaises(subprocess.CalledProcessError):
                verify.verify_current(snapshot, root)  # Stale indexes.
            build()
            verify.verify_current(snapshot, root)  # Legitimate additions and evidence.
            feature["evidence"] = []
            (feature_path.parent / "FEAT-000015.json").write_text(json.dumps(feature), encoding="utf-8")
            with self.assertRaises(subprocess.CalledProcessError):
                verify.verify_current(snapshot, root)  # Unsupported verification.

            idea_path.unlink()
            with self.assertRaisesRegex(ValueError, "Missing historical record identity"):
                verify.verify_current(snapshot, root)

    def test_navigation_includes_every_pinned_idea_without_inventing_links(self):
        commit = catalog_graph.git("rev-parse", "HEAD")
        manifest, navigation = catalog_graph.build(commit, "vixttha/Version-Issues-Hub")
        ideas = catalog_graph.records(commit, "ideas")
        features = catalog_graph.records(commit, "features")
        self.assertEqual(navigation["source_commit"], commit)
        self.assertEqual({row["id"] for row in navigation["ideas"]}, {row["id"] for _, row in ideas})
        self.assertEqual(len(manifest["features"]), len(features))
        unlinked = []
        for entry in navigation["ideas"]:
            expected = sorted(feature["id"] for _, feature in features if entry["id"] in feature["idea_ids"])
            self.assertEqual(entry["feature_ids"], expected)
            if not expected:
                unlinked.append(entry["id"])
                self.assertNotIn(entry["id"].lower(), {row["id"] for row in manifest["features"]})
        self.assertIn("IDEA-000020", unlinked)
