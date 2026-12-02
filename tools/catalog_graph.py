"""Build the feature graph manifest and complete idea navigation from one Git revision."""
import json
from pathlib import Path
import subprocess
import sys


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args]).decode("utf-8").strip()


def reference(path, anchor):
    return {"path": path, "anchor": anchor}


def records(commit, kind):
    paths = git("ls-tree", "-r", "--name-only", commit, "--", f"{kind}/records")
    return [(path, json.loads(git("cat-file", "blob", f"{commit}:{path}")))
            for path in paths.splitlines() if path.endswith(".json")]


def build(commit, repository):
    ideas = {
        row["id"]: {
            "id": row["id"], "title": row["title"], "kind": row["kind"],
            "path": path, "feature_ids": [],
        }
        for path, row in records(commit, "ideas")
    }
    features = []
    for path, feature in records(commit, "features"):
        idea_refs = []
        for idea_id in feature["idea_ids"]:
            idea = ideas[idea_id]
            idea["feature_ids"].append(feature["id"])
            idea_refs.append(reference(idea["path"], f'"id": "{idea_id}",'))
        features.append({
            "id": feature["id"].lower(),
            "label": " ".join(feature["title"].split())[:120],
            "documented_in": [reference(path, f'"id": "{feature["id"]}",'), *idea_refs],
            "changed_in": [reference(path, '"acceptance_criteria": [')],
            "tested_by": [reference(
                ".github/workflows/provenistem.yml",
                "- name: Verify the populated project catalog",
            )],
        })
    for idea in ideas.values():
        idea["feature_ids"].sort()
    source = {"repository": repository, "source_commit": commit}
    manifest = {**source, "title": "Provenistem planned capabilities and catalog validation",
                "features": features}
    navigation = {**source, "ideas": list(ideas.values())}
    return manifest, navigation


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    output = Path(sys.argv[1])
    repository = git("config", "--get", "remote.origin.url").removesuffix(".git").split("github.com/")[-1]
    manifest, navigation = build(git("rev-parse", "HEAD"), repository)
    write_json(output, manifest)
    write_json(output.with_name("ideas.json"), navigation)
