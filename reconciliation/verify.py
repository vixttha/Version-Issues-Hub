"""Read-only checks of the VIB adopter reconciliation snapshot, not product qualification."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def load(path):
    return json.loads((ROOT / path).read_bytes())
def blob(path):
    raw = (ROOT / path).read_bytes()
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
def require(condition, message):
    if not condition:
        raise ValueError(message)
def verify_package(upgrade):
    manifest_path = "DISTRIBUTION-MANIFEST.json"
    require(blob(manifest_path) == upgrade["manifest_blob"], "pinned upstream manifest bytes")
    manifest = load(manifest_path)
    require(manifest["version"] == upgrade["target_version"] and len(manifest["files"]) == 34, "distribution identity")
    exceptions = set(upgrade["preserved_host_indexes"])
    require(exceptions == {"ideas/INDEX.md", "features/INDEX.md"}, "host exceptions")
    paths = {row["path"] for row in manifest["files"]}
    require(len(paths) == 34 and exceptions <= paths, "manifest paths")
    for row in manifest["files"]:
        path = row["path"]
        if path in exceptions:
            continue
        raw = (ROOT / path).read_bytes()
        require(len(raw) == row["size_bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"], "package mismatch: " + path)
    require(blob("MIT-LICENSE.md") == upgrade["old_mit_blob"], "historical MIT notice changed")
    print("Provenistem v0.0.2.23: 33 exact upstream files including manifest; two host indexes preserved")

def main():
    d = load("reconciliation/catalog.json")
    verify_package(d["package_upgrade"])
    ledger = load("reconciliation/ledger-observed.json")
    require(blob("reconciliation/ledger-observed.json") == d["pins"]["ledger_blob"], "ledger bytes")
    ids = {p.stem for kind in ("ideas", "features") for p in (ROOT / kind / "records").glob("*.json")}
    expected = {f"IDEA-{i:06d}" for i in range(1, 21)} | {f"FEAT-{i:06d}" for i in range(1, 15)}
    require(ids == expected, "record inventory")
    preserved = d["preserved_records"] + d["recovered_records"]
    require(len(preserved) == 34 and len({r["path"] for r in preserved}) == 34, "preservation inventory")
    expected_paths = {f"{kind}/records/{i}.json" for kind, prefix in (("ideas", "IDEA-"), ("features", "FEAT-")) for i in expected if i.startswith(prefix)}
    require({r["path"] for r in preserved} == expected_paths, "exact preservation path coverage")
    for r in preserved:
        require(blob(r["path"]) == r["sha"], "changed record: " + r["path"])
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
if __name__ == "__main__":
    main()
