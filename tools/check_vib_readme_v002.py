"""Ordinary README v0.0.2 integrity and documented snapshot replay; no GitHub writes."""
import collections, hashlib, json, re, subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
W = ROOT / "workspace/v0.0.2"
PRODUCT = "836db80328d52b154d71c9daa8582f80076a6486"
STATE = "a131df86537e60daeb2a77c366f4377f66010a7f"
BRAND = "8ada6942a36ba1e830890dcc3f6cf2e557d94b45"
LIBRARY = "88feb6971d2f49c530535f09d0defb1e9e1808bf"

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)

def read(ref, path):
    return git("show", f"{ref}:{path}")

lock = json.loads(read(BRAND, "brand-identity/08-review/brand-lock.json"))
assert lock["decision_id"] == "VIB-BRAND-LOCK-001"
assert lock["status"] == "OWNER_APPROVED_VISUAL_BASELINE"
record = json.loads((W / "asset-lock.json").read_text(encoding="utf-8"))
assert record["brand_commit"] == BRAND and record["source_commit"] == PRODUCT
assert record["publication"] == "draft_only"
approved = {x["path"]: x for x in lock["files"]}
assert len(record["files"]) == 4
assert {x["file"] for x in record["files"]} == {
    "assets/vib-logo.svg", "assets/vib-logo-light.svg",
    "assets/vib-lockup-dark.svg", "assets/vib-lockup-light.svg",
}
for item in record["files"]:
    a = approved[item["source_path"]]
    data = (W / item["file"]).read_bytes()
    assert hashlib.sha256(data).hexdigest() == a["sha256"] == item["sha256"]
    assert hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == a["git_blob"] == item["git_blob"]
    assert data == read(BRAND, item["source_path"])
print("4/4 approved SVG bytes and Git blobs match the current brand lock")

roster = json.loads(read(LIBRARY, "versions/v0.0.1.json"))["technique_ids"]
assert len(roster) == len(set(roster)) == 144
matrix = (W / "TECHNIQUES.md").read_text(encoding="utf-8")
rows = re.findall(r"^\| (\d+) \| \[[^\n]+?\]\(https://github.com/vixttha/README-HQ/blob/" + LIBRARY + r"/techniques/([a-z0-9-]+)\.md\) \| (Homepage|Supporting|Conditional|Exclude) \|", matrix, re.M)
assert [int(r[0]) for r in rows] == list(range(1, 145))
assert [r[1] for r in rows] == roster
assert collections.Counter(r[2] for r in rows) == {"Homepage": 67, "Supporting": 37, "Conditional": 26, "Exclude": 14}
for _, ident, category in rows:
    text = read(LIBRARY, f"techniques/{ident}.md").decode("utf-8")
    meta = json.loads(re.search(r"<!-- catalog\s*(.*?)\s*-->", text, re.S).group(1))
    assert meta["title"] and meta["summary"] and meta["use_when"]
    if category in ("Homepage", "Supporting"):
        assert meta["status"] == "active"
        for section in ("**Practice.**", "**Result to check.**", "**Evidence.**"):
            assert section in text, (ident, section)
print("144/144 catalog records and 104 selected active technique records checked structurally")

draft = (W / "DRAFT.md").read_text(encoding="utf-8")
assert draft.startswith("# " + lock["product"] + " (VIB)\n")
assert len(re.findall(r"^# ", draft, re.M)) == 1
assert lock["primary_slogan"] in draft and lock["secondary_slogan"] in draft
assert 'srcset="assets/vib-logo.svg"' in draft and 'src="assets/vib-logo-light.svg"' in draft
assert "One agent. One thread. One lane." in draft
assert "Stable v0.0.1 is not released" in draft
assert "canonical acceptance" in draft
paths = set()
for file in [W / name for name in ("DRAFT.md", "GUIDE.md", "EVIDENCE.md", "README.md", "TECHNIQUES.md")]:
    text = file.read_text(encoding="utf-8")
    for ref, path in re.findall(r"https://github.com/vixttha/(?:Version-Issues-Hub|README-HQ)/blob/([0-9a-f]{40})/([^\s)#]+)", text):
        if ref in (PRODUCT, STATE, BRAND, LIBRARY):
            paths.add((ref, path))
for ref, path in paths:
    git("cat-file", "-e", f"{ref}:{path}")
print(f"{len(paths)} exact pinned source paths resolve")

manifest = json.loads(read(STATE, "vib-install.json"))
handoff = json.loads(read(STATE, "ledger/handoff.json"))
assert manifest["source_sha"] == "c7a4995c99fed8d1e87970a744c4cde378ebed1e"
assert manifest["enforcement"] == "disabled"
assert (handoff["active"]["issue"], handoff["active"]["version"], handoff["active"]["phase"]) == (96, "v0.0.0.43", "Head")
assert handoff["active"]["evidence"] == []
assert "POST-MERGE RECOVERY ONLY" in handoff["active"]["next_action"]
command = re.findall(r"```sh\n(.*?)\n```", draft, re.S)
assert len(command) == 1
with tempfile.TemporaryDirectory() as d:
    result = subprocess.run(["bash", "-e", "-c", command[0]], cwd=d, text=True, capture_output=True, check=True)
    assert STATE in result.stdout
    assert manifest["source_sha"] in result.stdout
    assert result.stdout.rstrip().endswith("96 v0.0.0.43 Head")
print("Exact documented read-only reader path passed; no remote mutation")
