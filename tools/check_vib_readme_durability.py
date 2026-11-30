"""Read-only VIB README durability checks; no remote mutations."""
import argparse
import ast
import collections
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import shutil
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
W = ROOT / "workspace/v0.0.2"
GH = "https://github.com/vixttha/Version-Issues-Hub"
SHA = re.compile(r"[0-9a-f]{40}")
VERSION = re.compile(r"v[0-9]+(?:\.[0-9]+){2,}")
STATES = ("integrated", "staged", "deferred", "in_progress", "blocked")

def require(condition, message):
    if not condition:
        raise ValueError(message)

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=90)

def read(ref, path):
    require(SHA.fullmatch(ref), "full SHA required")
    return git("show", ref + ":" + path).decode("utf-8")

def load_lock():
    lock = json.loads((W / "source-lock.json").read_text(encoding="utf-8"))
    require(lock["schema"] == 1 and lock["repository"] == "vixttha/Version-Issues-Hub", "unsupported source lock")
    require(set(lock["refs"]) == {"main", "Version-Issues-Hub", "Brand-Identity"}, "unexpected source ref set")
    require(all(SHA.fullmatch(x) for x in [*lock["refs"].values(), lock["historical_example"], lock["technique_catalog"], lock["selection_baseline"]]), "invalid source pin")
    acceptance = lock.get("head_acceptance")
    require(isinstance(acceptance, dict) and acceptance.get("status") == "accepted_bounded_incident_only", "bounded Head acceptance evidence missing")
    require(SHA.fullmatch(acceptance.get("canonical_commit", "")) and acceptance["canonical_commit"] == lock["refs"]["Version-Issues-Hub"], "canonical acceptance pin mismatch")
    require(SHA.fullmatch(acceptance.get("product_merge_sha", "")) and acceptance["product_merge_sha"] == lock["refs"]["main"], "product synchronization pin mismatch")
    require(acceptance.get("strict_validation") == "BLOCKED", "strict historical validation must remain BLOCKED")
    require(acceptance.get("closure_state") == "closed" and SHA.fullmatch(acceptance.get("closure_event_commit", "")) and acceptance["closure_event_commit"] != acceptance["product_merge_sha"], "closure reconciliation pins invalid")
    require(type(acceptance.get("closure_event_id")) is int and acceptance["closure_event_id"] > 0, "invalid closure event")
    require(type(acceptance.get("product_sync_pr")) is int and acceptance["product_sync_pr"] > 0, "invalid product synchronization PR")
    require(type(acceptance.get("runtime_verification_run")) is int and acceptance["runtime_verification_run"] > 0 and type(acceptance.get("runtime_verification_attempt")) is int and acceptance["runtime_verification_attempt"] > 0, "invalid runtime recovery evidence")
    require(type(acceptance.get("issue_comment_id")) is int and acceptance["issue_comment_id"] > 0, "final Head acceptance comment missing")
    for key in ("publication_docs_sha", "readme_hq_workspace_sha", "publication_preview_sha"):
        require(SHA.fullmatch(lock.get(key, "")), "invalid publication preview pin: " + key)
    require(lock.get("publication_preview_branch") == "review/readme-v0.0.2-publication-preview", "publication preview branch mismatch")
    require(type(lock.get("publication_preview_pr")) is int and lock["publication_preview_pr"] > 0, "publication preview PR missing")
    require(lock.get("publication_target") == "main:README.md", "publication destination mismatch")
    require(lock["publication"] == "draft_only", "publication authority not granted")
    return lock

def project_state(manifest, ledger, handoff, repository):
    require(manifest["schema_version"] == ledger["schema_version"] == handoff["schema_version"] == 1, "unsupported canonical schema; review adapter")
    require(manifest["target_repository"] == manifest["source_repository"] == ledger["repository"] == repository, "repository mismatch")
    require(manifest["install_branch"] == "Version-Issues-Hub" and manifest["product_branch"] == "main", "branch designation changed")
    require(SHA.fullmatch(manifest["source_sha"]) and VERSION.fullmatch(manifest["target_version"]), "invalid manifest pin/version")
    require(manifest["enforcement"] in ("disabled", "enabled"), "unknown enforcement state")
    rows = ledger["issues"]
    require(isinstance(rows, list) and all(type(r["issue"]) is int and r["issue"] > 0 and VERSION.fullmatch(r["version"]) and r["state"] in STATES for r in rows), "invalid ledger row")
    require(len({r["issue"] for r in rows}) == len(rows) == len({r["version"] for r in rows}), "duplicate issue/version")
    active = handoff["active"]
    pending = [r for r in rows if r["state"] == "in_progress"]
    if active is None:
        require(not pending, "orphaned active ledger row")
    else:
        require(active["phase"] in ("Head", "Worker", "Validate", "Internal Auditor"), "unknown phase")
        require(len(pending) == 1 and (active["issue"], active["version"]) == (pending[0]["issue"], pending[0]["version"]), "handoff/ledger mismatch")
    return collections.Counter(r["state"] for r in rows), active

def render_status(lock, manifest, ledger, handoff):
    counts, active = project_state(manifest, ledger, handoff, lock["repository"])
    ref = lock["refs"]["Version-Issues-Hub"]
    obs = lock["observation"]
    require(type(obs["issue"]) is int and obs["issue"] > 0 and type(obs["pull_request"]) is int and obs["pull_request"] > 0, "invalid observation identity")
    require(obs["github_issue_state"] in ("open", "closed") and type(obs["merged"]) is bool and type(obs["public_releases_observed"]) is int and obs["public_releases_observed"] >= 0, "invalid metadata observation")
    row = next((r for r in ledger["issues"] if r["issue"] == obs["issue"]), None)
    require(row is not None, "reviewed issue absent")
    acceptance = lock["head_acceptance"]
    require(acceptance.get("status") == "accepted_bounded_incident_only" and acceptance.get("canonical_commit") == ref, "canonical Head acceptance mismatch")
    require(acceptance.get("product_merge_sha") == lock["refs"]["main"] and acceptance.get("strict_validation") == "BLOCKED", "acceptance status/pin mismatch")
    require(acceptance.get("closure_event_commit") != acceptance.get("product_merge_sha"), "closure event cannot be treated as product merge")
    require(acceptance["product_sync_pr"] == obs["pull_request"] and acceptance["product_merge_sha"] == obs["merge_sha"], "acceptance/product observation mismatch")
    require(acceptance["closure_state"] == obs["github_issue_state"], "acceptance/issue closure mismatch")
    require(row["state"] == "integrated" and active is None, "final Head acceptance requires an integrated idle canonical state")
    phase = active["phase"] if active and active["issue"] == row["issue"] else "not active"
    require(not obs["merged"] or obs["merge_sha"] == lock["refs"]["main"], "reviewed merge/product mismatch; review observation")
    parts = [f"{counts[k]} {k.replace('_', ' ')}" for k in STATES if counts[k]]
    first = (f"**Reviewed snapshot · {row['version']}** — [Canonical issue #{row['issue']}]({GH}/blob/{ref}/ledger/issue-versions.json): "
             f"\x60{row['state']}\x60; [handoff]({GH}/blob/{ref}/ledger/handoff.json): \x60{phase}\x60. "
             f"[Installed manifest]({GH}/blob/{ref}/vib-install.json): source \x60{manifest['source_sha']}\x60, "
             f"target \x60{manifest['target_version']}\x60, enforcement \x60{manifest['enforcement']}\x60. Canonical ledger: {', '.join(parts)}.")
    merge = (f"was merged into [product revision]({GH}/commit/{obs['merge_sha']})" if obs["merged"] else "was not observed merged")
    release = "No public releases were observed." if not obs["public_releases_observed"] else f"{obs['public_releases_observed']} public release record(s) were observed."
    stable = " Stable v0.0.1 is not released at the reviewed snapshot." if not obs["public_releases_observed"] else ""
    second = (f"At this review, [PR #{obs['pull_request']}]({GH}/pull/{obs['pull_request']}) {merge}; GitHub issue #{obs['issue']} was {obs['github_issue_state']}. "
              f"{release} Final bounded canonical Head acceptance is recorded at [the acceptance receipt]({GH}/commit/{acceptance['canonical_commit']}); "
              f"closure event {acceptance['closure_event_id']} (`{acceptance['closure_event_commit']}`) was reconciled by observation only, and issue #{obs['issue']} was not reopened or reclosed. "
              f"Strict historical validation remains BLOCKED. HCR-001 runtime recovery was separately verified by [run {acceptance['runtime_verification_run']}/{acceptance['runtime_verification_attempt']}]({GH}/actions/runs/{acceptance['runtime_verification_run']}/attempts/{acceptance['runtime_verification_attempt']}); "
              f"it does not substitute for strict historical validation.{stable} [Evidence and status](EVIDENCE.md) · [Live installation branch]({GH}/tree/Version-Issues-Hub) · [Releases]({GH}/releases). Snapshot facts can age; review live state before acting.")
    return "<!-- vib-status:start -->\n" + first + "\n\n" + second + "\n<!-- vib-status:end -->"

def check_generated(draft, expected):
    blocks = re.findall(r"<!-- vib-status:start -->.*?<!-- vib-status:end -->", draft, re.S)
    require(len(blocks) == 1 and blocks[0] == expected, "generated status missing, duplicated or stale")

def check_claims(lock, draft):
    claims = lock["claims"]
    require(len(claims) == len({c["id"] for c in claims}) == 7, "claim registry changed")
    paths = set()
    for c in claims:
        require(c["claim"] in draft and c["boundary"] and c["sources"], "claim text/boundary missing: " + c["id"])
        paths.update(c["sources"] + c["tests"])
    require(paths == set(lock["source_blobs"]), "claim source mapping incomplete")
    for path, blob in lock["source_blobs"].items():
        require(SHA.fullmatch(blob) and git("rev-parse", lock["refs"]["main"] + ":" + path).decode().strip() == blob, "claim source drift: " + path)
    print("7 high-impact claim records and 17 exact source/test blobs verified; semantic review still required")

def flags(source):
    return {arg.value for call in ast.walk(ast.parse(source)) if isinstance(call, ast.Call)
            and isinstance(call.func, ast.Attribute) and call.func.attr in ("add_argument", "add_parser")
            for arg in call.args if isinstance(arg, ast.Constant) and isinstance(arg.value, str)}

def check_commands(guide, installer, lifecycle):
    commands = re.findall(r"\x60\x60\x60sh\n(.*?)\n\x60\x60\x60", guide, re.S)
    expected = [
        "python tools/install.py --target OWNER/REPO --source-sha REVIEWED_SOURCE_SHA --baseline v0.0.0",
        "python -m tools.lifecycle --target OWNER/REPO --expected-sha STATE_SHA upgrade --source-sha NEW_SOURCE_SHA",
    ]
    require(commands == expected, "review changed plan-only example")
    for command, source in zip(commands, (installer, lifecycle)):
        argv = shlex.split(command)
        require({x for x in argv if x.startswith("--")} <= flags(source), "documented CLI flag drift")
    require("upgrade" in flags(lifecycle), "upgrade subcommand drift")

def selection_rows(text):
    return re.findall(r"^\| \d+ \| \[[^\n]+?\]\(https://github.com/vixttha/README-HQ/blob/[0-9a-f]{40}/techniques/([a-z0-9-]+)\.md\) \| (Homepage|Supporting|Conditional|Exclude) \| ([^|\n]+) \|$", text, re.M)

def check_selection(old, new):
    rows = selection_rows(old)
    require(len(rows) == 144 and rows == selection_rows(new), "approved technique selection drift")

def check_root_layout(draft, lock=None):
    from check_readme_hq import MARKDOWN_LINK, markdown_lines, headings
    from urllib.parse import urlsplit, unquote
    lock = lock or load_lock()
    repo = lock["repository"]
    docs_sha = lock["publication_docs_sha"]
    hq_sha = lock["readme_hq_workspace_sha"]

    # Reproduce the exact root-destination adaptations used by the publication preview.
    root_readme = draft.replace(
        f"https://github.com/{repo}/blob/{lock['refs']['main']}/AGENTS.md",
        f"https://github.com/{repo}/blob/{docs_sha}/AGENTS.md")
    root_readme = root_readme.replace(
        f"https://github.com/{repo}/blob/{lock['refs']['main']}/docs/v0.0.0.43.md",
        f"https://github.com/{repo}/blob/{docs_sha}/docs/v0.0.0.43.md")
    root_readme = root_readme.replace("Historical .43 corrective history", "Current .43 corrective history")

    guide = (W / "GUIDE.md").read_text(encoding="utf-8").replace("DRAFT.md", "README.md")
    guide = guide.replace("../v0.0.1/accepted/README.md",
        f"https://github.com/{repo}/blob/{hq_sha}/workspace/v0.0.1/accepted/README.md")
    guide = guide.replace("../README.md",
        f"https://github.com/{repo}/blob/{hq_sha}/workspace/README.md")
    guide = guide.replace(f"https://github.com/{repo}/blob/{lock['refs']['main']}/AGENTS.md",
        f"https://github.com/{repo}/blob/{docs_sha}/AGENTS.md")
    guide = guide.replace(f"https://github.com/{repo}/blob/{lock['refs']['main']}/docs/v0.0.0.43.md",
        f"https://github.com/{repo}/blob/{docs_sha}/docs/v0.0.0.43.md")

    evidence = (W / "EVIDENCE.md").read_text(encoding="utf-8")
    evidence = evidence.replace("](DRAFT.md)", "](README.md)").replace("](DRAFT.md#", "](README.md#")
    evidence = evidence.replace("[Brand and plan](README.md)",
        f"[Brand and plan](https://github.com/{repo}/blob/{hq_sha}/workspace/v0.0.2/README.md)")
    durability = (W / "DURABILITY.md").read_text(encoding="utf-8")
    durability = durability.replace("](DRAFT.md)", "](README.md)").replace("](DRAFT.md#", "](README.md#")
    techniques = (W / "TECHNIQUES.md").read_text(encoding="utf-8")
    techniques = techniques.replace("](DRAFT.md)", "](README.md)").replace("](DRAFT.md#", "](README.md#")

    root_files = {
        "README.md": root_readme, "GUIDE.md": guide, "EVIDENCE.md": evidence,
        "DURABILITY.md": durability, "TECHNIQUES.md": techniques
    }
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        for name, content in root_files.items():
            (root / name).write_text(content, encoding="utf-8")
        for name in ("source-lock.json", "asset-lock.json"):
            shutil.copyfile(W / name, root / name)
        shutil.copytree(W / "assets", root / "assets")
        checked_links = 0
        for name in root_files:
            page = root / name
            for line in markdown_lines(page):
                for raw in MARKDOWN_LINK.findall(line):
                    url = urlsplit(raw.strip("<>"))
                    if url.scheme or url.netloc:
                        continue
                    target = (root / unquote(url.path)).resolve() if url.path else page
                    require(target.is_relative_to(root) and target.exists(), "publication root link missing in " + name + ": " + raw)
                    if url.fragment and target.suffix == ".md":
                        require(unquote(url.fragment) in headings(target), "publication anchor missing in " + name + ": " + raw)
                    checked_links += 1
        for attr in re.findall(r'(?:src|srcset)="([^"]+)"', root_readme):
            for candidate in attr.split(","):
                asset = candidate.strip().split()[0]
                target = (root / asset).resolve()
                require(target.is_relative_to(root) and target.is_file(), "publication asset missing: " + asset)
    print(f"Simulated publication root: {checked_links} Markdown links and all theme assets resolve across five documents; actual GitHub page is separately browser-checked")

def compare_refs(expected, actual):
    require(set(actual) == set(expected), "missing or unexpected remote ref")
    require(all(SHA.fullmatch(x) for x in actual.values()), "invalid remote ref")
    return {k: {"reviewed": expected[k], "observed": actual[k]} for k in expected if expected[k] != actual[k]}

def api(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "VIB-README-durability"}
    if os.environ.get("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com/repos/vixttha/Version-Issues-Hub/" + path, headers=headers), timeout=20) as response:
        return json.load(response)

def freshness(lock, advisory=False):
    try:
        expected = lock["refs"]
        def refs():
            data = git("ls-remote", "--refs", GH + ".git", *("refs/heads/" + x for x in expected)).decode().splitlines()
            actual = {}
            for line in data:
                sha, ref = line.split("\t")
                require(ref.startswith("refs/heads/") and ref[11:] not in actual, "unexpected ref response")
                actual[ref[11:]] = sha
            return actual
        first = refs()
        drift = compare_refs(expected, first)
        obs = lock["observation"]
        issue = api("issues/" + str(obs["issue"]))
        pr = api("pulls/" + str(obs["pull_request"]))
        releases = api("releases?per_page=100")
        require(isinstance(releases, list) and len(releases) < 100, "release listing incomplete")
        observed = {"issue": issue["number"], "github_issue_state": issue["state"], "pull_request": pr["number"],
                    "merged": pr["merged"], "merge_sha": pr["merge_commit_sha"], "public_releases_observed": sum(not r["draft"] for r in releases)}
        if observed != obs:
            drift["metadata"] = {"reviewed": obs, "observed": observed}
        second = refs()
        compare_refs(expected, second)
        if second != first:
            drift["concurrent_ref_change"] = {"first": first, "second": second}
        print(json.dumps({"freshness": "STALE" if drift else "FRESH", "differences": drift}, sort_keys=True))
        return 0 if advisory or not drift else 1
    except Exception as exc:
        print(json.dumps({"freshness": "UNAVAILABLE", "reason": type(exc).__name__ + ": " + str(exc)}))
        return 0 if advisory else 2

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    for flag in ("--fetch-reviewed", "--render-status", "--check", "--freshness", "--freshness-advisory"):
        mode.add_argument(flag, action="store_true")
    args = parser.parse_args()
    lock = load_lock()
    if args.freshness or args.freshness_advisory:
        return freshness(lock, args.freshness_advisory)
    if args.fetch_reviewed:
        git("fetch", "--no-tags", "--depth=1", GH + ".git", *sorted(set([*lock["refs"].values(), lock["historical_example"], lock["selection_baseline"]])))
        git("fetch", "--no-tags", "--depth=1", "https://github.com/vixttha/README-HQ.git", lock["technique_catalog"])
        return 0
    state = lock["refs"]["Version-Issues-Hub"]
    manifest, ledger, handoff = (json.loads(read(state, p)) for p in ("vib-install.json", "ledger/issue-versions.json", "ledger/handoff.json"))
    expected = render_status(lock, manifest, ledger, handoff)
    if args.render_status:
        print(expected)
        return 0
    draft = (W / "DRAFT.md").read_text(encoding="utf-8")
    check_generated(draft, expected)
    check_claims(lock, draft)
    product = lock["refs"]["main"]
    check_commands((W / "GUIDE.md").read_text(encoding="utf-8"), read(product, "tools/install.py"), read(product, "tools/lifecycle.py"))
    check_selection(read(lock["selection_baseline"], "workspace/v0.0.2/TECHNIQUES.md"), (W / "TECHNIQUES.md").read_text(encoding="utf-8"))
    check_root_layout(draft, lock)
    print("Generated status, plan-only CLI flags and unchanged 144-row selection passed")
    return 0

if __name__ == "__main__":
    sys.exit(main())
