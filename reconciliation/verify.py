"""Verify the pinned VIB reconciliation and the evolving project catalog."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = "0a484a07bfb72c1b33aee77011b0932463114971"
CATALOG = "reconciliation/catalog.json"
LEDGER = "reconciliation/ledger-observed.json"


def snapshot_bytes(path):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "cat-file", "blob", f"{SNAPSHOT}:{path}"],
        cwd=ROOT,
    )


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_package(upgrade, read):
    manifest_path = "DISTRIBUTION-MANIFEST.json"
    manifest_bytes = read(manifest_path)
    require(blob(manifest_bytes) == upgrade["manifest_blob"], "pinned upstream manifest bytes")
    manifest = json.loads(manifest_bytes)
    require(manifest["version"] == upgrade["target_version"] and len(manifest["files"]) == 34, "distribution identity")
    exceptions = set(upgrade["preserved_host_indexes"])
    require(exceptions == {"ideas/INDEX.md", "features/INDEX.md"}, "host exceptions")
    paths = {row["path"] for row in manifest["files"]}
    require(len(paths) == 34 and exceptions <= paths, "manifest paths")
    for row in manifest["files"]:
        path = row["path"]
        if path in exceptions:
            continue
        raw = read(path)
        require(len(raw) == row["size_bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"], "package mismatch: " + path)
    require(blob(read("MIT-LICENSE.md")) == upgrade["old_mit_blob"], "historical MIT notice changed")
    print("Provenistem v0.0.2.23: 33 exact upstream files including manifest; two host indexes maintained by the catalog")


def verify_snapshot():
    d = json.loads(snapshot_bytes(CATALOG))
    ledger_bytes = snapshot_bytes(LEDGER)
    require(blob(ledger_bytes) == d["pins"]["ledger_blob"], "historical ledger bytes")
    ledger = json.loads(ledger_bytes)
    paths = subprocess.check_output(
        ["git", "--no-replace-objects", "ls-tree", "-r", "--name-only", SNAPSHOT,
         "--", "ideas/records", "features/records"],
        cwd=ROOT,
        text=True,
    ).splitlines()
    ids = {Path(path).stem for path in paths if path.endswith(".json")}
    expected = {f"IDEA-{i:06d}" for i in range(1, 21)} | {f"FEAT-{i:06d}" for i in range(1, 15)}
    require(ids == expected, "record inventory")
    preserved = d["preserved_records"] + d["recovered_records"]
    require(len(preserved) == 34 and len({r["path"] for r in preserved}) == 34, "preservation inventory")
    expected_paths = {f"{kind}/records/{i}.json" for kind, prefix in (("ideas", "IDEA-"), ("features", "FEAT-")) for i in expected if i.startswith(prefix)}
    require({r["path"] for r in preserved} == expected_paths, "exact preservation path coverage")
    for r in preserved:
        require(blob(snapshot_bytes(r["path"])) == r["sha"], "changed historical record: " + r["path"])
    require({r["id"] for r in d["ideas"]} == {i for i in ids if i.startswith("IDEA-")} and len(d["ideas"]) == 20, "idea coverage")
    require({r["id"] for r in d["features"]} == {i for i in ids if i.startswith("FEAT-")} and len(d["features"]) == 14, "feature coverage")
    require(all(r["verified"] is False for r in d["features"]), "unsupported verification promotion")
    require({r["issue"] for r in d["open_issues"] if r["status"] == "deferred_checkpoint"} <= {r["issue"] for r in ledger["issues"] if r["state"] == "deferred"}, "deferred issue consistency")
    rows = ledger["issues"]
    require(len(rows) == 43 and sum(len(r["acceptance"]) for r in rows) == 144, "checkpoint or criterion count")
    require(sum(r["state"] == "integrated" for r in rows) == 33 and sum(r["state"] == "deferred" for r in rows) == 10, "dispositions")
    require(len(d["checkpoints"]) == len(rows), "checkpoint mapping count")
    for a,b in zip(d["checkpoints"], rows):
        require((a["issue"],a["version"],a["disposition"],a["criteria_count"]) == (b["issue"],b["version"],b["state"],len(b["acceptance"])), "checkpoint identity")
        require(bool(a["feature_ids"]) and all(i in ids and i.startswith("FEAT-") for i in a["feature_ids"]), "checkpoint feature mapping")
    areas = {r["key"] for r in d["coverage_areas"]}
    versions = {r["version"] for r in rows}
    require(len(areas) == len(d["coverage_areas"]) == 26, "coverage areas")
    for a in d["coverage_areas"]:
        require(bool(a["feature_ids"]) and set(a["feature_ids"]) <= {i for i in ids if i.startswith("FEAT-")} and set(a["checkpoints"]) <= versions, "area references")
    for a in d["checkpoints"]:
        require(bool(a["coverage_areas"]) and set(a["coverage_areas"]) <= areas, "checkpoint area references")
        require(set(a["coverage_areas"]) == {x["key"] for x in d["coverage_areas"] if a["version"] in x["checkpoints"]}, "reciprocal checkpoint area mapping")
    require(len(d["open_issues"]) == len({r["issue"] for r in d["open_issues"]}) == 17, "issue observation")
    require(all(r["area"] in areas for r in d["open_issues"]), "issue area references")
    require({r["issue"] for r in d["open_issues"] if r["status"] == "confirmed_source_gap"} == {104,119,120}, "confirmed gap classification")
    print("Reconciliation: 34 preserved record blobs, 43 assignments, 144 criteria, 26 areas, 17 issue observations")
    return d


def verify_current(snapshot, root=ROOT):
    for path in (CATALOG, LEDGER):
        require((root / path).read_bytes() == snapshot_bytes(path), "Historical observation changed: " + path)
    for entry in snapshot["preserved_records"] + snapshot["recovered_records"]:
        require((root / entry["path"]).is_file(), "Missing historical record identity: " + entry["path"])
    verify_package(snapshot["package_upgrade"], lambda path: (root / path).read_bytes())
    subprocess.run([sys.executable, "-B", "tools/library.py", "check"], cwd=root, check=True)


if __name__ == "__main__":
    verify_current(verify_snapshot())
