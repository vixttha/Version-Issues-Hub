"""Read-only advisory GitHub evidence validator; not a merge-enforcement gate."""
import argparse
from datetime import datetime
import os
import re
import time
from pathlib import Path
from tools import checkpoint, gate, install, session

KEYS = gate.POLICY_KEYS - {"publisher_app_id"}
TEST_KEYS = {"run", "attempt", "workflow_id", "job_name", "steps"}

def validate_policy(policy):
    return _validate_policy(policy)

def _validate_policy(policy, *, review_only=False):
    if not isinstance(policy, dict) or set(policy) != KEYS or type(policy["schema_version"]) is not int or policy["schema_version"] != 1:
        raise ValueError("Invalid standard policy")
    install.repo_path(policy["repository"])
    session.text(policy["product_branch"], "product branch")
    for key in ("repository_id", "pull_request"):
        gate.positive(policy[key], key)
    for key in ("source_sha", "installed_sha", "head_sha", "base_sha", "merge_sha"):
        install.require(install.SHA, policy[key], key)
    seen = set()
    for row in gate.nonempty_list(policy["issues"], "owner-approved scope"):
        if not isinstance(row, dict) or set(row) != gate.ISSUE_KEYS:
            raise ValueError("Invalid issue scope")
        n = gate.positive(row["issue"], "issue")
        if n in seen:
            raise ValueError("Duplicate issue")
        seen.add(n)
        install.require(checkpoint.VERSION, row["version"], "issue version")
        install.require(install.SHA, row["fix_sha"], "fix SHA")
        for c in gate.nonempty_list(row["criteria"], "criteria"):
            if not isinstance(c, dict) or set(c) != {"text", "checks"}:
                raise ValueError("Invalid criterion")
            session.text(c["text"], "criterion")
            checks = c["checks"] if review_only else gate.nonempty_list(c["checks"], "checks")
            if not isinstance(checks,list):
                raise ValueError("Invalid checks")
            for t in checks:
                if not isinstance(t, dict) or set(t) != TEST_KEYS:
                    raise ValueError("Invalid standard check")
                for k in ("run", "attempt", "workflow_id"):
                    gate.positive(t[k], k)
                session.text(t["job_name"], "job name")
                steps = gate.nonempty_list(t["steps"], "steps")
                if any(not isinstance(s, str) or not s.strip() for s in steps) or len(steps) != len(set(steps)):
                    raise ValueError("Invalid steps")

def check_pr_run(item, policy, run, attempt, *, api=None, prefix=None):
    """Bind exact run metadata to the preview revision or an identical Git tree."""
    item = install.response_object(item, "workflow run")
    if (not install.same_id(item.get("id"), run) or not install.same_id(item.get("run_attempt"), attempt)
            or not install.same_id(install.response_object(item.get("repository"), "run repository").get("id"), policy["repository_id"])
            or item.get("event") != "pull_request"
            or item.get("head_sha") not in (policy["head_sha"], policy["merge_sha"])
            or item.get("status") != "completed" or item.get("conclusion") != "success"):
        raise ValueError("Run is stale, unsuccessful or unrelated")
    prs = install.response_rows(item.get("pull_requests", []), "run PR associations")
    if ((prs or item["head_sha"] != policy["merge_sha"])
            and not any(install.same_id(p.get("number"), policy["pull_request"])
                        and install.response_object(p.get("head"), "run PR head").get("sha") == policy["head_sha"]
                        and install.response_object(p.get("base"), "run PR base").get("sha") == policy["base_sha"] for p in prs)):
        raise ValueError("Run PR association does not match current head and base")
    if item["head_sha"] != policy["merge_sha"]:
        if api is None or not isinstance(prefix, str) or not prefix:
            raise ValueError("Exact run/preview tree evidence requires repository access")
        # GitHub can report the branch head for pull_request runs. It is not
        # interchangeable with a merge preview unless the full trees match.
        # Exact checkout and required workflow steps still need owner review.
        def tree_at(sha):
            sha = install.require(install.SHA, sha, "run/preview commit")
            commit = install.response_object(api.request("GET", prefix + "/git/commits/" + sha),
                                             "run/preview commit")
            if commit.get("sha") != sha:
                raise ValueError("Run/preview commit identity mismatch")
            tree = install.response_object(commit.get("tree"), "run/preview tree")
            return install.require(install.SHA, tree.get("sha"), "run/preview tree")
        if tree_at(item["head_sha"]) != tree_at(policy["merge_sha"]):
            raise ValueError("Run head tree differs from exact merge preview; head-only metadata cannot qualify a different tree. Require an exact-preview run or an independently reviewed updated head/base with identical trees; rerunning an unchanged head-only PR is insufficient")

def check_test(api, prefix, policy, evidence, test, *, post_merge=False, bounded_checkout=None,
               historical_bounded=False):
    if historical_bounded and (post_merge or bounded_checkout is None):
        raise ValueError("Historical attempts are only supported for bounded premerge evidence")
    run, attempt = test["run"], test["attempt"]
    url = f"https://github.com/{policy['repository']}/actions/runs/{run}/attempts/{attempt}"
    if url.lower() not in {link.lower() for link in evidence}:
        raise ValueError("Run is not in staged evidence")
    root = prefix + "/actions/runs/" + str(run)
    paths = [root + "/attempts/" + str(attempt)]
    if not historical_bounded:
        paths.insert(0, root)
    for path in paths:
        item = api.request("GET", path)
        item = install.response_object(item, "workflow run")
        if (not install.same_id(item.get("id"), run) or not install.same_id(item.get("run_attempt"), attempt)
                or not install.same_id(install.response_object(item.get("repository"), "run repository").get("id"), policy["repository_id"])
                or not install.same_id(item.get("workflow_id"), test["workflow_id"])
                or (not post_merge and (item.get("event") != "pull_request"
                    or item.get("head_sha") not in (policy["head_sha"], policy["merge_sha"])))
                or (post_merge and (item.get("event") not in ("push", "workflow_dispatch")
                    or item.get("head_sha") != policy["merge_sha"]
                    or item.get("head_branch") != policy["product_branch"]
                    or not install.same_id(install.response_object(item.get("head_repository"), "run head repository").get("id"), policy["repository_id"])))
                or item.get("status") != "completed" or item.get("conclusion") != "success"):
            raise ValueError("Run is stale, unsuccessful or unrelated")
        if not post_merge:
            check_pr_run(item, policy, run, attempt, api=api, prefix=prefix)
    jobs = gate.exact_collection(api, root + "/attempts/" + str(attempt) + "/jobs?per_page=100", "jobs")
    matches = [j for j in jobs if j.get("name") == test["job_name"]]
    if len(matches) != 1 or matches[0].get("status") != "completed" or matches[0].get("conclusion") != "success":
        raise ValueError("Required job missing or unsuccessful")
    job = matches[0]
    if post_merge and (not install.same_id(job.get("run_id"), run) or not install.same_id(job.get("run_attempt"), attempt)
            or job.get("head_sha") != policy["merge_sha"]):
        raise ValueError("Post-merge job identity mismatch")
    if bounded_checkout is not None:
        if (not install.same_id(job.get("run_id"), run) or not install.same_id(job.get("run_attempt"), attempt)
                or job.get("head_sha") not in (policy["head_sha"], policy["merge_sha"])):
            raise ValueError("Bounded premerge job identity differs")
        if historical_bounded and actions_epoch(job.get("completed_at")) > policy["approval"]["approved_at"]:
            raise ValueError("Bounded premerge job completed after owner approval")
        # Job metadata does not expose a workflow's actual checkout. Bind the
        # owner's reviewed checkout and verify its exact Git tree separately.
        verify_bounded_checkout(api, prefix, policy, bounded_checkout)
    for step in test["steps"]:
        matches = [s for s in install.response_rows(job.get("steps", []), "job steps") if s.get("name") == step]
        if len(matches) != 1 or matches[0].get("status") != "completed" or matches[0].get("conclusion") != "success":
            raise ValueError("Required step missing or unsuccessful")
    if post_merge:
        latest = install.response_object(api.request("GET", root), "latest run")
        if not install.same_id(latest.get("id"), run) or not install.same_id(latest.get("run_attempt"), attempt) or latest.get("status") != "completed" or latest.get("conclusion") != "success":
            raise ValueError("Post-merge run changed during review")
    return {"run": run, "attempt": attempt, "job_id": gate.positive(job["id"], "job ID"),
            "url": url, "checkout_review_required": True}


ACTIVE_HEAD_RECOVERY = "active_head_recovery"


def verify_active_head_recovery(api, state, active, pr, policy):
    """Verify a fresh preview for an already merged active Head, retaining old pins."""
    if (set(policy) != {"schema_version", "outcome", "head_digest", "premerge", "review"}
            or type(policy["schema_version"]) is not int or policy["schema_version"] != 1
            or state["handoff"]["schema_version"] != 1):
        raise ValueError("Invalid active Head recovery policy")
    original = session.select_active(state["handoff"], active["issue"])
    if (original["phase"] != "Head" or not original["evidence"]
            or session.closure_digest(original) != policy["head_digest"]
            or {k:v for k,v in original.items() if k != "evidence"} !=
               {k:v for k,v in active.items() if k != "evidence"}
            or not set(original["evidence"]).issubset(active["evidence"])):
        raise ValueError("Active Head recovery requires the exact original Head")
    review = policy["review"]
    validate_policy(review)
    old_base = install.require(install.SHA, original.get("integration_base_sha"), "original base")
    old_preview = install.require(install.SHA, original.get("integration_merge_sha"), "original preview")
    if (review["base_sha"] == old_base or review["head_sha"] != original["candidate_sha"]
            or review["pull_request"] != original["pull_request"]):
        raise ValueError("Active Head recovery requires a changed base and unchanged candidate/PR")
    pre = policy["premerge"]
    if not isinstance(pre, dict) or set(pre) != {"merge_sha", "evidence"}:
        raise ValueError("Invalid active Head recovery premerge evidence")
    preview = install.require(install.SHA, pre["merge_sha"], "recovery preview")
    fresh = session.evidence_links(state["ledger"]["repository"], pre["evidence"])
    if not fresh or preview == old_preview:
        raise ValueError("Active Head recovery requires fresh preview evidence")
    prefix = state["prefix"]
    repo_id = state["manifest"]["target_repository_id"]
    old = install.response_object(api.request("GET", prefix + "/git/commits/" + old_preview),
                                  "original integration preview")
    if (old.get("sha") != old_preview or
            [p.get("sha") for p in install.response_rows(old.get("parents"), "original preview parents")]
            != [old_base, original["candidate_sha"]]):
        raise ValueError("Original integration preview differs")
    candidate = {**original, "integration_base_sha": review["base_sha"],
                 "integration_merge_sha": preview, "evidence": fresh}
    invalidated = session.invalidated_archive_runs(state, candidate)
    invalidated.update(session.evidence_run(state["ledger"]["repository"], link)[0]
                       for link in original["evidence"])
    preview_policy = {"repository_id": repo_id, "pull_request": original["pull_request"],
                      "head_sha": original["candidate_sha"], "base_sha": review["base_sha"],
                      "merge_sha": preview}
    def check_fresh():
        for link in fresh:
            run, attempt = session.evidence_run(state["ledger"]["repository"], link)
            if run in invalidated:
                raise ValueError("Active Head recovery cannot reuse stale run evidence")
            root = prefix + "/actions/runs/" + str(run)
            for suffix in ("", "/attempts/" + str(attempt)):
                item = install.response_object(api.request("GET", root + suffix), "recovery preview run")
                check_pr_run(item, preview_policy, run, attempt, api=api, prefix=prefix)
                if not install.response_rows(item.get("pull_requests", []), "recovery PR associations"):
                    raise ValueError("Active Head recovery requires exact PR association")
        for link in fresh:
            run, attempt = session.evidence_run(state["ledger"]["repository"], link)
            item = install.response_object(api.request("GET", prefix + "/actions/runs/" + str(run)),
                                           "latest recovery preview run")
            check_pr_run(item, preview_policy, run, attempt, api=api, prefix=prefix)
            if not install.response_rows(item.get("pull_requests", []), "recovery PR associations"):
                raise ValueError("Active Head recovery requires exact PR association")
    def read_merged():
        item = session.get_pr(api, state, original)
        if (item.get("state") != "closed" or item.get("merged") is not True
                or item.get("merge_commit_sha") != review["merge_sha"]
                or not install.same_id((item["head"].get("repo") or {}).get("id"), repo_id)):
            raise ValueError("Active Head recovery requires exact merged PR identity")
        return item
    if pr != read_merged():
        raise ValueError("Merged PR changed before recovery review")
    check_fresh()
    merged, post = verify_integration(api, state, candidate, pr, review)
    check_fresh()
    read_merged()
    branch = state["manifest"]["product_branch"]
    current = install.require(install.SHA, install.read_ref(api, prefix, branch), "current product revision")
    gate.check_ancestry(api, prefix, merged, current)
    if (install.read_ref(api, prefix, branch) != current
            or install.read_ref(api, prefix, install.BRANCH) != state["ref"]):
        raise ValueError("Product or installed revision changed during active Head recovery")
    return merged, list(dict.fromkeys(fresh + post))


def verify_integration(api, state, active, pr, policy):
    if isinstance(policy,dict) and policy.get("outcome")==CODE_STACK_RECOVERY:
        return verify_incident_recovery(api,state,active,pr,policy)
    return _verify_integration(api,state,active,pr,policy)

# Incident-scoped compatibility profile. This does not change ordinary Standard v1.
CODE_STACK_RECOVERY = "code_stack_1_mixed_evidence_v1"
INCIDENT_REPOSITORY = "vixttha/Code-Stack"
INCIDENT_ID = 1478643543
INCIDENT_OLD = "35fbde94148d445d218bb7d10ba915501bef1fd0"
INCIDENT_SOURCE = "c8d14165a832ea21085338a15aa4950b16f850c9"
INCIDENT_MERGE = "da61fb92b41f024481b739709757954bdd56ded1"
INCIDENT_BASE = "802e352157a7e5a25a70f69fca265efbe5dae76d"
INCIDENT_HEAD = "86cafad017cf54ef8ef8bf7b4da3b94d62928269"
INCIDENT_PREVIEW = "fd78bd10f1bb1b2c94f01f9d5b443386e6057d65"
INCIDENT_TREE = "0eba85cd4f567db29403946ecfedd607703f84d3"
INCIDENT_CRITERIA = ["AC-01 — All three historical branches remain unchanged.","AC-02 — Original license grants and evidence remain preserved.","AC-03 — Existing v0.0.3 engine behavior passes applicable regression tests.","AC-04 — Historical evidence remains distinct from new verification.","AC-05 — Installation identity and source revision are recoverable.","AC-06 — Technology records have identifiable canonical authority.","AC-07 — Owner decisions remain distinct from generated recommendations.","AC-08 — Project state is isolated from reusable template source.","AC-09 — No mandatory external engineering tool is introduced.","AC-10 — Stack has a discoverable functional specialist identity.","AC-11 — Permitted operations and owner-reserved decisions are explicit.","AC-12 — A new session can locate its instructions and durable project context.","AC-13 — The five sequential development responsibilities are preserved.","AC-14 — Technology recommendations cannot authorize implementation.","AC-15 — The primary skill follows the Agent Skills format.","AC-16 — Skill instructions resolve the correct installation and revision.","AC-17 — Unavailable capabilities produce an explicit limitation.","AC-18 — No mandatory CLI, MCP server or host-specific dependency is introduced.","AC-19 — Provenistem package identity and catalog state are verified.","AC-20 — VIB baseline and checkpoint assignment are correctly reconciled.","AC-21 — Applicable free public-runner checks pass.","AC-22 — Candidate, tests and evidence are revision-bound.","AC-23 — Owner authorization precedes integration.","AC-24 — Actual production state is verified before closure."]
INCIDENT_TYPES = ["repository","repository","automated","contract","contract","contract","contract","automated","contract","contract","contract","contract","native_tool","contract","automated","contract","contract","contract","native_tool","native_tool","automated","repository","owner_review","repository"]
# The source-reviewed matrix separates actual regression assertions from other evidence.
INCIDENT_AUTOMATED = frozenset((2,3,5,7,8,10,11,12,13,15,21,22,24))
INCIDENT_MATRIX_SHA256 = "95bf4cbdb2934d00e0c08ad14dcd8bfb41dc4ac4d510cba8ba63e6f7ddf446cf"
INCIDENT_LOG_DIGESTS = {142346746349:"370b396599bf46ce31cc2a60c22b46a353823050bb46b0b6b1f2072fdc74eb91",142346746752:"6a7844a25d8e8ba818dc952e9b2f4e7d8368f10178c6d7362cb16fc461c1272c"}
INCIDENT_PACKAGE_PATHS = frozenset(("tools/standard.py","tools/session.py","tools/lifecycle.py","STANDARD.md","LIFECYCLE.md","WORKFLOW.md"))

def incident_required_checks(number):
    if number not in INCIDENT_AUTOMATED:
        return []
    steps = (INCIDENT_STEPS if number in (21,24) else
             [INCIDENT_STEPS[0]] if number == 22 else [INCIDENT_STEPS[1]])
    return [{"run":INCIDENT_POST,"attempt":1,"workflow_id":INCIDENT_WORKFLOW,
             "job_name":name,"steps":list(steps)} for name in INCIDENT_JOBS]
INCIDENT_POST = 46561146915
INCIDENT_PRE = 46560590856
INCIDENT_WORKFLOW = 436431169
INCIDENT_JOBS = {"regression (ubuntu-latest)":142346746349,
                 "regression (windows-latest)":142346746752}
INCIDENT_STEPS = ["Exact checkout","Historical regression and foundation structural checks","Unchanged checkout"]
INCIDENT_ARCHIVES = {"v0.0.1":"1d9c7142599193c43f70769e0f8388761c7d1bd5",
                     "v0.0.2":"0d291a47f5ab8f6ea3f9b64aecc82aa3617be052",
                     "v0.0.3":"61a894a2fe8157a2a23c4e2ea2ecf850a9e700de"}
# Distinct native-tool evidence: workflow revision, branch, workflow ID, job and actual step.
INCIDENT_NATIVE = (
 (46556330287,"0156ac5637324336456956b825e34ed8a39e2905","verify/provenistem-catalog-a7b0c139",436408518,"catalog","Native catalog and dossier validation"),
 (46559647173,"44e57bdec93507edbe279ef338c082ecf62a17be","verify/vib-baseline-179a067f",436427508,"inspect","Native read-only VIB inspection"),
 (46559790792,"c78ee0d22469370fcf5996c110a24b3e25b186d2","verify/vib-claim-1",436428515,"claim","Native readback"),
 (46560804650,"0a321ef37e76e3247eca8067efdf18976fc47df7","verify/vib-validate-audit-head-1",436434233,"review","Readback Head"),
)

def incident_state(api, state, active=None):
    """Read the original exact adopter state; never accept a different incident."""
    manifest = state["manifest"]
    if (manifest["target_repository"] != INCIDENT_REPOSITORY
            or manifest["target_repository_id"] != INCIDENT_ID
            or manifest["product_branch"] != "main" or manifest["enforcement"] != "disabled"
            or state["product_sha"] != INCIDENT_MERGE
            or state["handoff"]["schema_version"] != 1
            or session.pending_closure(state["handoff"]) is not None
            or state["prefix"] != install.repo_path(INCIDENT_REPOSITORY)):
        raise ValueError("Incident recovery target differs")
    original_ledger = checkpoint.parse_json(install.read_text(api,state["prefix"],session.LEDGER,INCIDENT_OLD))
    original_handoff = checkpoint.parse_json(install.read_text(api,state["prefix"],session.HANDOFF,INCIDENT_OLD))
    original_manifest = checkpoint.parse_json(install.read_text(api,state["prefix"],"vib-install.json",INCIDENT_OLD))
    if (state["ledger"] != original_ledger or state["handoff"] != original_handoff
            or {k:v for k,v in manifest.items() if k not in ("source_sha","package_files_sha256")}
            != {k:v for k,v in original_manifest.items() if k not in ("source_sha","package_files_sha256")}):
        raise ValueError("Incident original ledger, handoff or manifest changed")
    head = session.select_active(state["handoff"],1)
    if (head["phase"] != "Head" or head["version"] != "v0.0.3.1"
            or head["fix_sha"] != INCIDENT_HEAD or head["candidate_sha"] != INCIDENT_HEAD
            or head["pull_request"] != 2 or head.get("integration_base_sha") != INCIDENT_BASE
            or head.get("integration_merge_sha") != INCIDENT_PREVIEW
            or head["evidence"] != [f"https://github.com/{INCIDENT_REPOSITORY}/actions/runs/{INCIDENT_PRE}/attempts/1"]
            or len(state["ledger"]["issues"]) != 1
            or state["ledger"]["issues"][0]["state"] != "in_progress"
            or state["ledger"]["issues"][0]["acceptance"] != INCIDENT_CRITERIA):
        raise ValueError("Incident original Head differs")
    if active is not None and ({k:v for k,v in active.items() if k!="evidence"} !=
            {k:v for k,v in head.items() if k!="evidence"} or not set(head["evidence"]).issubset(active["evidence"])):
        raise ValueError("Incident proposed Head differs")
    session.require_unheld_scope(state,[1])
    if (install.read_ref(api,state["prefix"],"main") != INCIDENT_MERGE
            or install.read_ref(api,state["prefix"],install.BRANCH) != state["ref"]):
        raise ValueError("Incident target refs changed")
    pr = session.get_pr(api,state,head)
    if (pr.get("state")!="closed" or pr.get("merged") is not True
            or pr.get("merge_commit_sha")!=INCIDENT_MERGE
            or not install.same_id((pr["head"].get("repo") or {}).get("id"),INCIDENT_ID)):
        raise ValueError("Incident exact merged PR required")
    return head, pr

def incident_approval(policy):
    """Cooperative explicit owner review; not a cryptographic identity assertion."""
    import time
    approval = policy.get("approval")
    if (not isinstance(approval,dict) or set(approval)!={"policy_sha256","owner_decision","approved_at","expires_at"}
            or approval["policy_sha256"]!=session.closure_digest({k:v for k,v in policy.items() if k!="approval"})):
        raise ValueError("Incident exact policy approval required")
    session.text(approval["owner_decision"],"owner decision")
    a,b=approval["approved_at"],approval["expires_at"]
    if type(a) is not int or type(b) is not int or not 0<b-a<=86400 or not a<=time.time()<b:
        raise ValueError("Incident approval expired or invalid")
    return approval["owner_decision"]

def incident_matrix(api, prefix, policy):
    # Review is bound to the specific existing criterion-by-criterion issue receipt.
    comment = install.response_object(api.request("GET",prefix+"/issues/comments/7298730475"),"criterion evidence receipt")
    body = comment.get("body")
    if (not install.same_id(comment.get("id"),7298730475)
            or comment.get("issue_url") != "https://api.github.com"+prefix+"/issues/1"
            or not isinstance(body,str) or policy["matrix_sha256"]!=INCIDENT_MATRIX_SHA256
            or session.closure_digest(body)!=INCIDENT_MATRIX_SHA256):
        raise ValueError("Incident evidence receipt changed")
    rows=[line for line in body.splitlines() if line.startswith("| AC-")]
    if len(rows)!=24:
        raise ValueError("Incident evidence matrix incomplete")
    records=policy["review_records"]
    if not isinstance(records,list) or len(records)!=24:
        raise ValueError("Incident criterion reviews incomplete")
    for n,(record,kind,line) in enumerate(zip(records,INCIDENT_TYPES,rows),1):
        if (not isinstance(record,dict) or set(record)!={"criterion","kind","receipt_row"}
                or record["criterion"]!=INCIDENT_CRITERIA[n-1] or record["kind"]!=kind
                or not line.startswith(f"| AC-{n:02d} |") or record["receipt_row"]!=line):
            raise ValueError("Incident criterion review differs from source receipt")
    for branch,sha in INCIDENT_ARCHIVES.items():
        if install.read_ref(api,prefix,branch)!=sha:
            raise ValueError("Incident historical archive ref changed")
    # Recheck the native tool runs in their own identity space, never as main CI.
    for run,sha,branch,wf,job,step in INCIDENT_NATIVE:
        native={"repository":INCIDENT_REPOSITORY,"repository_id":INCIDENT_ID,
                "merge_sha":sha,"product_branch":branch}
        link=f"https://github.com/{INCIDENT_REPOSITORY}/actions/runs/{run}/attempts/1"
        check_test(api,prefix,native,[link],{"run":run,"attempt":1,"workflow_id":wf,
                   "job_name":job,"steps":[step]},post_merge=True)

def incident_premerge(api,prefix,policy):
    # The original Head contains this exact previously verified run. Missing
    # association is tolerated ONLY for this archived incident, with explicit
    # owner-reviewed checkout log provenance and identical pinned trees.
    pre=policy["premerge"]
    if (not isinstance(pre,dict) or set(pre)!={"run","attempt","preview_sha","jobs"}
            or pre["run"]!=INCIDENT_PRE or pre["attempt"]!=1 or pre["preview_sha"]!=INCIDENT_PREVIEW
            or not isinstance(pre["jobs"],list) or len(pre["jobs"])!=2):
        raise ValueError("Incident original premerge receipt required")
    reviewed={}
    for item in pre["jobs"]:
        if (not isinstance(item,dict) or set(item)!={"job_id","checkout_sha","log_sha256"}
                or type(item["job_id"]) is not int or item["job_id"] in reviewed
                or item["checkout_sha"]!=INCIDENT_PREVIEW
                or item["log_sha256"]!=INCIDENT_LOG_DIGESTS.get(item["job_id"])):
            raise ValueError("Incident reviewed checkout log provenance required")
        reviewed[item["job_id"]]=item
    if set(reviewed)!=set(INCIDENT_JOBS.values()):
        raise ValueError("Incident original premerge job identities differ")
    for sha in (INCIDENT_HEAD,INCIDENT_PREVIEW):
        c=install.response_object(api.request("GET",prefix+"/git/commits/"+sha),"incident premerge commit")
        if c.get("sha")!=sha or c.get("tree",{}).get("sha")!=INCIDENT_TREE:
            raise ValueError("Incident original head/preview tree differs")
        if sha==INCIDENT_PREVIEW and [p.get("sha") for p in c.get("parents",[])]!=[INCIDENT_BASE,INCIDENT_HEAD]:
            raise ValueError("Incident preview parents differ")
    root=prefix+"/actions/runs/"+str(INCIDENT_PRE)
    binding={"repository_id":INCIDENT_ID,"pull_request":2,"head_sha":INCIDENT_HEAD,
             "base_sha":INCIDENT_BASE,"merge_sha":INCIDENT_PREVIEW}
    def run_identity(item):
        if (not install.same_id(item.get("id"),INCIDENT_PRE)
                or not install.same_id(item.get("run_attempt"),1)
                or not install.same_id(item.get("repository",{}).get("id"),INCIDENT_ID)
                or not install.same_id(item.get("head_repository",{}).get("id"),INCIDENT_ID)
                or not install.same_id(item.get("workflow_id"),INCIDENT_WORKFLOW)
                or item.get("event")!="pull_request" or item.get("head_branch")!="development/v0.0.3.1"
                or item.get("head_sha") not in (INCIDENT_HEAD,INCIDENT_PREVIEW)
                or item.get("status")!="completed" or item.get("conclusion")!="success"):
            raise ValueError("Incident premerge run identity differs")
        prs=install.response_rows(item.get("pull_requests",[]),"incident PR associations")
        if prs or item["head_sha"]==INCIDENT_PREVIEW:
            check_pr_run(item,binding,INCIDENT_PRE,1,api=api,prefix=prefix)
        # An empty association is not manufactured. Approval explicitly
        # attests reviewed checkout logs; metadata alone does not prove checkout.
    for suffix in ("","/attempts/1"):
        run_identity(api.request("GET",root+suffix))
    jobs=gate.exact_collection(api,root+"/attempts/1/jobs?per_page=100","jobs")
    for name,job_id in INCIDENT_JOBS.items():
        matches=[j for j in jobs if j.get("name")==name]
        if len(matches)!=1:
            raise ValueError("Incident premerge job missing")
        j=matches[0]
        if (not install.same_id(j.get("id"),job_id) or not install.same_id(j.get("run_id"),INCIDENT_PRE)
                or not install.same_id(j.get("run_attempt"),1) or j.get("head_sha") not in (INCIDENT_HEAD,INCIDENT_PREVIEW)
                or j.get("status")!="completed" or j.get("conclusion")!="success"):
            raise ValueError("Incident premerge job identity differs")
        for step in INCIDENT_STEPS:
            found=[s for s in install.response_rows(j.get("steps",[]),"incident job steps") if s.get("name")==step]
            if len(found)!=1 or found[0].get("status")!="completed" or found[0].get("conclusion")!="success":
                raise ValueError("Incident premerge required step failed")
    run_identity(api.request("GET",root))

def incident_upgrade_identity(api,state,policy):
    from tools import lifecycle
    prefix=state["prefix"]
    source=state["manifest"]["source_sha"]
    if state["ref"]==INCIDENT_OLD or source==INCIDENT_SOURCE:
        raise ValueError("Incident recovery requires reviewed compatible package")
    installed=install.response_object(api.request("GET",prefix+"/git/commits/"+state["ref"]),"incident installed commit")
    digest=policy["upgrade_policy_sha256"]
    if (not isinstance(digest,str) or not __import__("re").fullmatch(r"[a-f0-9]{64}",digest)
            or installed.get("sha")!=state["ref"] or [p.get("sha") for p in installed.get("parents",[])]!=[INCIDENT_OLD]
            or installed.get("message","").splitlines()[-1:]!=["VIB-Active-Head-Policy: "+digest]):
        raise ValueError("Incident compatible package must preserve exact parent and approval receipt")
    upstream=install.repo_path(install.SOURCE)
    if install.read_ref(api,upstream,"main")!=source:
        raise ValueError("Incident compatible package source is not current reviewed upstream main")
    gate.check_ancestry(api,upstream,INCIDENT_SOURCE,source)
    _,old=lifecycle.tree_entries(api,prefix,INCIDENT_OLD)
    _,new=lifecycle.tree_entries(api,prefix,state["ref"],commit=installed)
    old={p:v for p,v in old.items() if v[0]!="tree"}
    new={p:v for p,v in new.items() if v[0]!="tree"}
    changed={p for p in set(old)|set(new) if old.get(p)!=new.get(p)}
    if (set(old)!=set(new) or changed!=INCIDENT_PACKAGE_PATHS|{"vib-install.json"}
            or any(new[p][:2]!=("blob","100644") for p in changed)):
        raise ValueError("Incident package preservation tree differs")

def verify_incident_recovery(api,state,active,pr,policy):
    if (set(policy)!={"schema_version","outcome","head_digest","matrix_sha256","review_records","premerge","review","approval","upgrade_policy_sha256"}
            or type(policy["schema_version"]) is not int or policy["schema_version"]!=1):
        raise ValueError("Invalid incident recovery policy")
    incident_approval(policy)
    original,observed=incident_state(api,state,active)
    if observed!=pr or session.closure_digest(original)!=policy["head_digest"]:
        raise ValueError("Incident original Head digest or PR differs")
    incident_upgrade_identity(api,state,policy)
    review=policy["review"]
    _validate_policy(review,review_only=True)
    if (review["base_sha"]!=INCIDENT_BASE or review["head_sha"]!=INCIDENT_HEAD
            or review["merge_sha"]!=INCIDENT_MERGE or len(review["issues"])!=1
            or [c["text"] for c in review["issues"][0]["criteria"]]!=INCIDENT_CRITERIA):
        raise ValueError("Incident review scope differs")
    for n,c in enumerate(review["issues"][0]["criteria"],1):
        checks=c["checks"]
        expected=incident_required_checks(n)
        if checks!=expected:
            raise ValueError("Incident automated evidence mapping differs")
    incident_matrix(api,state["prefix"],policy)
    incident_premerge(api,state["prefix"],policy)
    merged,links=_verify_integration(api,state,original,pr,review,review_only=True)
    # Recheck mutable evidence, owner approval and leases after the shared verification.
    incident_matrix(api,state["prefix"],policy)
    incident_premerge(api,state["prefix"],policy)
    incident_state(api,state,active)
    incident_upgrade_identity(api,state,policy)
    incident_approval(policy)
    return merged,links

def _verify_integration(api, state, active, pr, policy, *, review_only=False):
    """Reuse Standard mappings for one issue's actual merged revision; read-only."""
    session.require_unheld_scope(state, [active["issue"]])
    if state["handoff"]["schema_version"] == 2:
        session.require_experimental_parallel()
    if policy is None:
        raise ValueError("Integration requires an owner-reviewed post-merge policy")
    if isinstance(policy, dict) and policy.get("outcome") == ACTIVE_HEAD_RECOVERY:
        return verify_active_head_recovery(api, state, active, pr, policy)
    _validate_policy(policy,review_only=review_only)
    if active.get("integration_base_sha") != policy["base_sha"]:
        raise ValueError("Stale or unpinned integration base; historical reconciliation required")
    preview_sha = install.require(install.SHA, active.get("integration_merge_sha"), "pinned integration preview")
    prefix = state["prefix"]
    def preview_tree():
        preview = install.response_object(api.request("GET", prefix + "/git/commits/" + preview_sha),
                                          "pinned integration preview")
        if (preview.get("sha") != preview_sha
                or [p.get("sha") for p in install.response_rows(preview.get("parents"), "preview parents")]
                != [policy["base_sha"], policy["head_sha"]]):
            raise ValueError("Pinned integration preview identity or parents differ")
        return install.require(install.SHA, install.response_object(preview.get("tree"),
                               "integration preview tree").get("sha"), "integration preview tree")
    before = preview_tree()
    branch = state["manifest"]["product_branch"]
    if review_only:
        merged, links = _verify_merged_destination(api,state,active,pr,policy,branch,
                                                   lambda: session.get_pr(api,state,active),review_only=True)
    else:
        merged, links = verify_merged_destination(api,state,active,pr,policy,branch,
                                                   lambda: session.get_pr(api,state,active))
    actual = install.response_object(api.request("GET", prefix + "/git/commits/" + merged),
                                     "actual product merge")
    if (actual.get("sha") != merged
            or [p.get("sha") for p in install.response_rows(actual.get("parents"), "actual merge parents")]
            != [policy["base_sha"], policy["head_sha"]]):
        raise ValueError("Actual merge identity or parents differ")
    actual_tree = install.require(install.SHA, install.response_object(actual.get("tree"),
                                 "actual integration tree").get("sha"), "actual integration tree")
    if preview_tree() != before or actual_tree != before:
        raise ValueError("Actual merge tree differs from tested preview")
    current = install.require(install.SHA, install.read_ref(api, prefix, branch), "current product revision")
    gate.check_ancestry(api, prefix, merged, current)
    if (install.read_ref(api, prefix, branch) != current
            or install.read_ref(api, prefix, install.BRANCH) != state["ref"]):
        raise ValueError("Product integration target or installed state changed")
    return merged, links


def verify_merged_destination(api, state, active, pr, policy, destination, read_pr):
    return _verify_merged_destination(api,state,active,pr,policy,destination,read_pr)

def _verify_merged_destination(api, state, active, pr, policy, destination, read_pr, *, review_only=False):
    """Shared exact merged-revision evidence checks; destination is selected by the caller."""
    if policy is None:
        raise ValueError("Integration requires an owner-reviewed post-merge policy")
    _validate_policy(policy,review_only=review_only)
    prefix, manifest, ledger = state["prefix"], state["manifest"], state["ledger"]
    merged = install.require(install.SHA, pr.get("merge_commit_sha"), "merged revision")
    if (policy["repository"] != ledger["repository"]
            or policy["repository_id"] != manifest["target_repository_id"]
            or policy["product_branch"] != destination
            or policy["source_sha"] != manifest["source_sha"]
            or policy["installed_sha"] != state["ref"]
            or policy["pull_request"] != active["pull_request"]
            or policy["head_sha"] != active["candidate_sha"]
            or policy["merge_sha"] != merged):
        raise ValueError("Post-merge policy identity or revision mismatch")
    meta = api.request("GET", prefix)
    if (meta.get("id") != policy["repository_id"] or meta.get("private") is not False
            or meta.get("full_name") != policy["repository"]
            or install.product_target(meta, manifest) != manifest["product_branch"]):
        raise ValueError("Post-merge verification requires the matching public repository")
    row = next(r for r in ledger["issues"] if r["issue"] == active["issue"])
    scope = policy["issues"]
    if (len(scope) != 1 or scope[0]["issue"] != active["issue"]
            or scope[0]["version"] != active["version"]
            or scope[0]["fix_sha"] != active["fix_sha"]
            or [c["text"] for c in scope[0]["criteria"]] != row["acceptance"]):
        raise ValueError("Post-merge policy must map every criterion of this issue exactly")
    def assert_merged(value):
        if (value.get("merged") is not True or value.get("state") != "closed"
                or value.get("merge_commit_sha") != merged):
            raise ValueError("Actual merged PR identity changed or is unverified")
        commit = install.response_object(api.request("GET", prefix + "/git/commits/" + merged), "merged commit")
        if (commit.get("sha") != merged or
                [p.get("sha") for p in install.response_rows(commit.get("parents"), "merge parents")] != [policy["base_sha"], policy["head_sha"]]
                or policy["base_sha"] == policy["head_sha"] or merged in (policy["base_sha"], policy["head_sha"])):
            raise ValueError("Unsupported merge history or incorrect actual merge parents")
        target = install.require(install.SHA, install.read_ref(api, prefix, policy["product_branch"]), "current product revision")
        gate.check_ancestry(api, prefix, merged, target)
    assert_merged(pr)
    gate.check_ancestry(api, prefix, active["fix_sha"], policy["head_sha"])
    links = list(dict.fromkeys(
        f"https://github.com/{policy['repository']}/actions/runs/{test['run']}/attempts/{test['attempt']}"
        for criterion in scope[0]["criteria"] for test in criterion["checks"]))
    checked = set()
    for criterion in scope[0]["criteria"]:
        for test in criterion["checks"]:
            identity = session.closure_digest(test)
            if review_only and identity in checked:
                continue
            check_test(api, prefix, policy, links, test, post_merge=True)
            checked.add(identity)
    # A run checked earlier may have been rerun while a later mapping was
    # inspected. Recheck every unique run/attempt before returning a verdict.
    mappings = {(test["run"], test["attempt"], test["workflow_id"])
                for criterion in scope[0]["criteria"] for test in criterion["checks"]}
    for run, attempt, workflow in sorted(mappings):
        latest = install.response_object(api.request("GET", prefix + "/actions/runs/" + str(run)), "latest run")
        if (not install.same_id(latest.get("id"), run) or not install.same_id(latest.get("run_attempt"), attempt)
                or not install.same_id(install.response_object(latest.get("repository"), "run repository").get("id"), policy["repository_id"])
                or not install.same_id(install.response_object(latest.get("head_repository"), "run head repository").get("id"), policy["repository_id"])
                or not install.same_id(latest.get("workflow_id"), workflow)
                or latest.get("event") not in ("push", "workflow_dispatch")
                or latest.get("head_sha") != merged or latest.get("head_branch") != policy["product_branch"]
                or latest.get("status") != "completed" or latest.get("conclusion") != "success"):
            raise ValueError("Post-merge run changed during review")
    assert_merged(read_pr())
    if install.read_ref(api, prefix, install.BRANCH) != state["ref"]:
        raise ValueError("Installed state advanced during post-merge review")
    return merged, links


BOUNDED_ACCEPTANCE = "bounded_acceptance_v1"
BOUNDED_HEADER = {"schema_version", "outcome", "phase", "approval"}
BOUNDED_IDENTITY = {"repository", "repository_id", "product_branch", "source_sha",
                    "installed_sha", "issue", "version", "fix_sha", "head_sha",
                    "base_sha", "merge_sha", "preview_tree", "pull_request",
                    "archive_index", "archive_sha256", "acceptance_sha256"}
BOUNDED_CRITERION = {"ordinal", "text", "criterion_sha256", "evidence_status",
                     "disposition", "deferrable", "supported_scope", "evidence", "residuals"}
BOUNDED_RESIDUAL = {"id", "scope", "reason", "review_trigger", "successor",
                    "exclusion_checks", "adverse_evidence"}


def bounded_object(item, keys, label):
    if not isinstance(item, dict) or set(item) != keys:
        raise ValueError("Invalid bounded " + label)


def bounded_digest(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
        raise ValueError("Invalid bounded digest")
    return value


def bounded_checks(checks, *, optional=False):
    if not isinstance(checks, list) or (not optional and not checks):
        raise ValueError("Bounded evidence requires named checks")
    seen = set()
    for check in checks:
        bounded_object(check, TEST_KEYS | {"checkout_sha"}, "check")
        for key in ("run", "attempt", "workflow_id"):
            gate.positive(check[key], key)
        install.require(install.SHA, check["checkout_sha"], "reviewed checkout")
        session.text(check["job_name"], "bounded job")
        steps = gate.nonempty_list(check["steps"], "bounded steps")
        if any(not isinstance(step, str) or not step.strip() for step in steps) or len(steps) != len(set(steps)):
            raise ValueError("Invalid bounded check steps")
        identity = session.closure_digest(check)
        if identity in seen:
            raise ValueError("Duplicate bounded check")
        seen.add(identity)


def validate_bounded_matrix(matrix, criteria):
    if not isinstance(matrix, list) or not matrix or len(matrix) != len(criteria):
        raise ValueError("Bounded matrix must contain every original criterion")
    residuals = {}
    for ordinal, (entry, original) in enumerate(zip(matrix, criteria), 1):
        bounded_object(entry, BOUNDED_CRITERION, "criterion")
        if (type(entry["ordinal"]) is not int or entry["ordinal"] != ordinal or entry["text"] != original
                or entry["criterion_sha256"] != session.closure_digest({"ordinal": ordinal, "text": original})
                or type(entry["deferrable"]) is not bool or not isinstance(entry["residuals"], list)):
            raise ValueError("Bounded criterion identity or type differs")
        session.text(original, "original criterion")
        outcome, disposition = entry["evidence_status"], entry["disposition"]
        if outcome not in ("PASSED", "PARTIAL", "FAILED", "BLOCKED", "NOT_RUN"):
            raise ValueError("Unknown bounded evidence outcome")
        has_supported_scope = outcome in ("PASSED", "PARTIAL")
        if has_supported_scope:
            session.text(entry["supported_scope"], "bounded supported scope")
        elif entry["supported_scope"] is not None or entry["evidence"]:
            raise ValueError("Unverified outcome cannot claim supported scope")
        bounded_checks(entry["evidence"], optional=not has_supported_scope)
        if disposition == "SATISFIED" and outcome == "PASSED" and not entry["residuals"]:
            continue
        if (disposition != "DEFERRED" or not entry["deferrable"] or not entry["residuals"]
                or outcome == "PASSED"):
            raise ValueError("Bounded criterion is unresolved or ineligible for deferral")
        for residual in entry["residuals"]:
            bounded_object(residual, BOUNDED_RESIDUAL, "residual")
            identifier = bounded_digest(residual["id"])
            if identifier != session.closure_digest({"criterion_sha256": entry["criterion_sha256"],
                                                      "scope": residual["scope"]}) or identifier in residuals:
                raise ValueError("Incorrect or duplicate bounded residual identity")
            for key in ("scope", "reason", "review_trigger"):
                session.text(residual[key], "residual " + key)
            bounded_checks(residual["exclusion_checks"])
            references = residual["adverse_evidence"]
            if not isinstance(references, list) or (outcome == "FAILED" and not references):
                raise ValueError("Failed bounded evidence requires an exact retained source record")
            for evidence in references:
                bounded_object(evidence, {"kind", "revision", "path", "content_sha256"}, "adverse evidence")
                if evidence["kind"] != "repository_record":
                    raise ValueError("Unsupported bounded adverse evidence source")
                install.require(install.SHA, evidence["revision"], "evidence revision")
                bounded_digest(evidence["content_sha256"])
                path = session.text(evidence["path"], "evidence repository path")
                if ("\\" in path or any(not re.fullmatch(r"[A-Za-z0-9._-]+", part) or part in (".", "..")
                                        for part in path.split("/"))):
                    raise ValueError("Unsupported bounded evidence path")
            successor = residual["successor"]
            bounded_object(successor, {"issue", "owner", "body_sha256"}, "successor")
            gate.positive(successor["issue"], "successor issue")
            session.text(successor["owner"], "successor owner")
            bounded_digest(successor["body_sha256"])
            residuals[identifier] = residual
    return residuals


def bounded_approval(policy, *, fresh):
    approval = policy["approval"]
    bounded_object(approval, {"policy_sha256", "approved_at", "expires_at", "owner_decision",
                              "approval_sha256"}, "approval")
    session.text(approval["owner_decision"], "bounded owner decision")
    approved, expires = approval["approved_at"], approval["expires_at"]
    if (type(approved) is not int or type(expires) is not int or approved < 0
            or not 0 < expires - approved <= 86400 or (fresh and not approved <= time.time() < expires)):
        raise ValueError("Bounded approval window is invalid or stale")
    stripped = {key: value for key, value in policy.items() if key != "approval"}
    action = {key: value for key, value in approval.items() if key != "approval_sha256"}
    if (approval["policy_sha256"] != session.closure_digest(stripped)
            or approval["approval_sha256"] != session.closure_digest(action)):
        raise ValueError("Bounded approval digest differs")


def bounded_premerge_shape(policy, criteria, *, fresh):
    bounded_object(policy, BOUNDED_HEADER | BOUNDED_IDENTITY | {"matrix", "required_checks"}, "premerge policy")
    if (type(policy["schema_version"]) is not int or policy["schema_version"] != 1
            or policy["outcome"] != BOUNDED_ACCEPTANCE or policy["phase"] != "premerge"):
        raise ValueError("Unsupported bounded premerge policy")
    install.repo_path(policy["repository"])
    session.text(policy["product_branch"], "bounded product branch")
    for key in ("repository_id", "issue", "pull_request"):
        gate.positive(policy[key], key)
    for key in ("source_sha", "installed_sha", "fix_sha", "head_sha", "base_sha", "merge_sha", "preview_tree"):
        install.require(install.SHA, policy[key], key)
    install.require(checkpoint.VERSION, policy["version"], "bounded version")
    if type(policy["archive_index"]) is not int or policy["archive_index"] < 0:
        raise ValueError("Invalid staged archive index")
    bounded_digest(policy["archive_sha256"])
    if policy["acceptance_sha256"] != session.closure_digest(criteria):
        raise ValueError("Original acceptance list digest differs")
    bounded_checks(policy["required_checks"])
    residuals = validate_bounded_matrix(policy["matrix"], criteria)
    if not residuals:
        raise ValueError("Bounded acceptance requires outstanding residuals")
    bounded_approval(policy, fresh=fresh)
    return residuals


def bounded_postmerge_shape(policy, criteria, *, fresh):
    bounded_object(policy, BOUNDED_HEADER | {"premerge", "premerge_sha256", "actual_merge_sha", "merged_at",
                                             "installed_sha", "required_checks", "exclusion_checks"}, "postmerge policy")
    if (type(policy["schema_version"]) is not int or policy["schema_version"] != 1
            or policy["outcome"] != BOUNDED_ACCEPTANCE or policy["phase"] != "postmerge"):
        raise ValueError("Unsupported bounded postmerge policy")
    prior = policy["premerge"]
    residuals = bounded_premerge_shape(prior, criteria, fresh=False)
    if policy["premerge_sha256"] != session.closure_digest(prior):
        raise ValueError("Bounded authorization lineage differs")
    install.require(install.SHA, policy["actual_merge_sha"], "bounded actual merge")
    install.require(install.SHA, policy["installed_sha"], "postmerge installed lease")
    bounded_checks(policy["required_checks"])
    bounded_object(policy["exclusion_checks"], set(residuals), "postmerge exclusions")
    for checks in policy["exclusion_checks"].values():
        bounded_checks(checks)
    all_checks = policy["required_checks"] + [check for group in policy["exclusion_checks"].values() for check in group]
    if any(check["checkout_sha"] != policy["actual_merge_sha"] for check in all_checks):
        raise ValueError("Bounded postmerge checkout must be the actual merge")
    bounded_approval(policy, fresh=fresh)
    merged_at = policy["merged_at"]
    if (type(merged_at) is not int
            or not prior["approval"]["approved_at"] <= merged_at < prior["approval"]["expires_at"]
            or policy["approval"]["approved_at"] < merged_at):
        raise ValueError("Actual merge must be within the premerge approval and precede postmerge approval")
    return residuals


def bounded_staged_basis(state, policy, *, publication_sha=None):
    session.require_unheld_scope(state, [policy["issue"]])
    manifest, ledger, handoff = state["manifest"], state["ledger"], state["handoff"]
    if state.get("bounded_supported") is not True:
        raise ValueError("The installed package lacks bounded receipt support; reviewed upgrade required")
    if (handoff["schema_version"] != 1 or manifest.get("enforcement", "disabled") != "disabled"
            or session.pending_closure(handoff) is not None
            or policy["repository"] != ledger["repository"]
            or (policy["installed_sha"] if publication_sha is None else publication_sha) != state["ref"]
            or policy["repository_id"] != manifest["target_repository_id"]
            or policy["source_sha"] != manifest["source_sha"]
            or policy["product_branch"] != manifest["product_branch"]):
        raise ValueError("Bounded installed scope differs")
    row = next((item for item in ledger["issues"] if item["issue"] == policy["issue"]), None)
    index = policy["archive_index"]
    if row is None or row["state"] != "staged" or row["version"] != policy["version"] or index >= len(handoff["history"]):
        raise ValueError("Bounded acceptance requires an exact staged checkpoint")
    archive = handoff["history"][index]
    active = archive["handoff"]
    if (archive["disposition"] != "staged" or session.closure_digest(archive) != policy["archive_sha256"]
            or active["issue"] != row["issue"] or active["version"] != row["version"]
            or any(record["handoff"]["issue"] == row["issue"] for record in handoff["history"][index + 1:])
            or any(active.get(key) != policy[expected] for key, expected in
                   (("fix_sha", "fix_sha"), ("candidate_sha", "head_sha"), ("pull_request", "pull_request"),
                    ("integration_base_sha", "base_sha"), ("integration_merge_sha", "merge_sha")))):
        raise ValueError("Bounded staged archive or revision identity differs")
    latest = {record["handoff"]["issue"]: record for record in handoff["history"]}
    scoped = {number for number, record in latest.items()
              if record["disposition"] == "staged" and record["handoff"]["pull_request"] == policy["pull_request"]}
    claims = session.active_rows(handoff)
    if (scoped != {row["issue"]} or (publication_sha is None and claims)
            or any(claim["pull_request"] == policy["pull_request"] for claim in claims)):
        raise ValueError("Bounded review requires one staged issue on this PR and no conflicting active claim")
    outstanding = session.outstanding_integration_records(state, proof_basis=True).get(row["issue"], [])
    if any(not session.same_staged_fix(archive, record) for record in outstanding):
        raise ValueError("Bounded acceptance would leave an earlier unresolved fix or archive")
    return row, active


def verify_bounded_successor(api, state, prior, residual):
    successor = residual["successor"]
    if successor["issue"] == prior["issue"]:
        raise ValueError("Bounded residual requires an independent successor")
    session.require_unheld_scope(state, [successor["issue"]])
    row = next((row for row in state["ledger"]["issues"] if row["issue"] == successor["issue"]), None)
    if row is not None and row["state"] in ("integrated", "retired", session.BOUNDED_STATE):
        raise ValueError("Bounded successor has a terminal version")
    item = session.get_issue(api, state, successor["issue"])
    body = item.get("body")
    users = install.response_rows(item.get("assignees"), "successor assignees")
    anchor = f"VIB residual #{prior['issue']} {prior['version']} {residual['id']}"
    if (item["state"] != "open" or [user.get("login") for user in users] != [successor["owner"]]
            or not isinstance(body, str) or session.closure_digest(body) != successor["body_sha256"]
            or body.splitlines().count(anchor) != 1):
        raise ValueError("Bounded successor is closed, unowned, changed or missing its exact residual")


def verify_bounded_successors(api, state, prior, residuals):
    for residual in residuals.values():
        verify_bounded_successor(api, state, prior, residual)
        for evidence in residual["adverse_evidence"]:
            content = install.read_text(api, state["prefix"], evidence["path"], evidence["revision"])
            if session.closure_digest(content) != evidence["content_sha256"]:
                raise ValueError("Bounded adverse evidence source differs")


def verify_bounded_preview(api, prefix, policy):
    commit = install.response_object(api.request("GET", prefix + "/git/commits/" + policy["merge_sha"]),
                                     "bounded merge preview")
    if (len({policy["base_sha"], policy["head_sha"], policy["merge_sha"]}) != 3
            or commit.get("sha") != policy["merge_sha"]
            or install.response_object(commit.get("tree"), "bounded preview tree").get("sha") != policy["preview_tree"]
            or [parent.get("sha") for parent in install.response_rows(commit.get("parents"), "bounded parents")]
            != [policy["base_sha"], policy["head_sha"]]):
        raise ValueError("Bounded preview tree or parents differ")


def verify_bounded_checkout(api, prefix, policy, checkout):
    if checkout not in (policy["head_sha"], policy["merge_sha"]):
        raise ValueError("Reviewed checkout is outside the bounded candidate")
    commit = install.response_object(api.request("GET", prefix + "/git/commits/" + checkout),
                                     "bounded reviewed checkout")
    if (commit.get("sha") != checkout
            or install.response_object(commit.get("tree"), "bounded checkout tree").get("sha") != policy["preview_tree"]):
        raise ValueError("Reviewed checkout tree differs from the bounded preview")


def bounded_premerge_evidence(api, state, prior, active, residuals, *, merged_at=None):
    prefix = state["prefix"]
    checked = {}
    groups = [prior["required_checks"]]
    groups.extend(entry["evidence"] for entry in prior["matrix"])
    groups.extend(residual["exclusion_checks"] for residual in residuals.values())
    for checks in groups:
        for check in checks:
            identity = session.closure_digest(check)
            if identity not in checked:
                check_test(api, prefix, prior, active["evidence"], check,
                           bounded_checkout=check["checkout_sha"],
                           historical_bounded=merged_at is not None)
                checked[identity] = check
    attempts = {(check["run"], check["attempt"], check["workflow_id"]) for check in checked.values()}
    recheck_bounded_premerge_attempts(api, prefix, prior, attempts, merged_at=merged_at)
    return attempts


def actions_epoch(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", value):
        raise ValueError("Bounded workflow chronology is unverified")
    stamp = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    return int((stamp - datetime(1970, 1, 1)).total_seconds())


def recheck_bounded_premerge_attempts(api, prefix, prior, attempts, *, merged_at=None):
    for run_id, attempt, workflow in sorted(attempts):
        path = prefix + "/actions/runs/" + str(run_id)
        latest = install.response_object(api.request("GET", path), "latest bounded run")
        run = latest
        if merged_at is not None:
            latest_attempt = latest.get("run_attempt")
            if (not install.same_id(latest.get("id"), run_id)
                    or not install.same_id(latest.get("workflow_id"), workflow)
                    or type(latest_attempt) is not int or latest_attempt < attempt):
                raise ValueError("Bounded workflow attempt is stale or unverified")
            run = install.response_object(api.request("GET", f"{path}/attempts/{attempt}"),
                                          "historical bounded run")
            if actions_epoch(run.get("updated_at")) > prior["approval"]["approved_at"]:
                raise ValueError("Bounded premerge attempt completed after owner approval")
            if latest_attempt > attempt:
                # Use the first superseding attempt. A later attempt could
                # otherwise conceal a rerun that already started before merge.
                following = install.response_object(api.request("GET", f"{path}/attempts/{attempt + 1}"),
                                                    "first superseding bounded run")
                if (not install.same_id(following.get("id"), run_id)
                        or not install.same_id(following.get("workflow_id"), workflow)
                        or not install.same_id(following.get("run_attempt"), attempt + 1)
                        or not install.same_id(install.response_object(
                            following.get("repository"), "superseding run repository").get("id"),
                            prior["repository_id"])
                        or following.get("event") != "pull_request"
                        or following.get("head_sha") != run.get("head_sha")
                        or actions_epoch(following.get("created_at")) <= merged_at
                        or actions_epoch(following.get("run_started_at")) <= merged_at):
                    raise ValueError("Bounded rerun must start strictly after the actual merge")
            else:
                check_pr_run(latest, prior, run_id, attempt, api=api, prefix=prefix)
        check_pr_run(run, prior, run_id, attempt, api=api, prefix=prefix)
        if not install.same_id(run.get("workflow_id"), workflow):
            raise ValueError("Bounded run workflow changed during review")


def verify_bounded_repository(api, state, prior):
    meta = install.response_object(api.request("GET", state["prefix"]), "bounded repository")
    if (meta.get("full_name") != prior["repository"] or meta.get("private") is not False
            or not install.same_id(meta.get("id"), prior["repository_id"])
            or install.product_target(meta, state["manifest"]) != prior["product_branch"]):
        raise ValueError("Bounded acceptance requires the exact public repository")


def evaluate_bounded(api, target, policy):
    if policy.get("phase") != "premerge":
        raise ValueError("Bounded postmerge requires native reconciliation")
    try:
        if install.repo_path(target).lower() != install.repo_path(policy["repository"]).lower():
            raise ValueError("Bounded target differs")
        state = session.load(api, target, policy["installed_sha"])
        row, active = bounded_staged_basis(state, policy)
        residuals = bounded_premerge_shape(policy, row["acceptance"], fresh=True)
        verify_bounded_repository(api, state, policy)
        gate.assert_current_pr(api, state["prefix"], policy)
        gate.check_ancestry(api, state["prefix"], policy["fix_sha"], policy["head_sha"])
        verify_bounded_preview(api, state["prefix"], policy)
        verify_bounded_successors(api, state, policy, residuals)
        attempts = bounded_premerge_evidence(api, state, policy, active, residuals)
        verify_bounded_successors(api, state, policy, residuals)
        recheck_bounded_premerge_attempts(api, state["prefix"], policy, attempts)
        gate.assert_current_pr(api, state["prefix"], policy)
        if install.read_ref(api, state["prefix"], install.BRANCH) != state["ref"]:
            raise ValueError("Bounded installed state changed")
        bounded_approval(policy, fresh=True)
    except (ValueError, KeyError, TypeError, OSError, install.ApiError) as exc:
        return {"status": "BLOCKED", "mode": BOUNDED_ACCEPTANCE, "reason": str(exc)}
    return {"status": "BOUNDED_REVIEW_REQUIRED", "mode": BOUNDED_ACCEPTANCE,
            "residuals": list(residuals.values()), "owner_review_required": True,
            "checkout_review_required": True, "published": False}


def verify_bounded_premerge_origin(api, state, prior):
    """Keep the original approval while proving any intervening state is compatible."""
    approved_ref = prior["installed_sha"]
    if approved_ref == state["ref"]:
        return
    prefix = state["prefix"]
    gate.check_ancestry(api, prefix, approved_ref, state["ref"])
    history = {key: checkpoint.parse_json(install.read_text(api, prefix, path, approved_ref))
               for key, path in (("manifest", "vib-install.json"),
                                 ("ledger", session.LEDGER), ("handoff", session.HANDOFF))}
    if history["manifest"] != state["manifest"]:
        raise ValueError("Package identity changed after bounded premerge approval")
    session.validate_handoff(history["handoff"], history["ledger"])
    checkpoint.check_history(state["ledger"], history["ledger"])
    archived = history["handoff"]["history"]
    if state["handoff"]["history"][:len(archived)] != archived:
        raise ValueError("Canonical archive changed after bounded premerge approval")
    bounded_staged_basis({**state, **history, "ref": approved_ref}, prior)


def verify_bounded_integration(api, state, policy):
    prior = policy["premerge"]
    row, active = bounded_staged_basis(state, prior, publication_sha=policy["installed_sha"])
    residuals = bounded_postmerge_shape(policy, row["acceptance"], fresh=True)
    verify_bounded_premerge_origin(api, state, prior)
    verify_bounded_repository(api, state, prior)
    verify_bounded_successors(api, state, prior, residuals)
    verify_bounded_preview(api, state["prefix"], prior)
    checks = policy["required_checks"] + [check for group in policy["exclusion_checks"].values() for check in group]
    # This internal mapping verifies the exact production merge and mandatory
    # jobs. Criterion dispositions remain those established by the matrix.
    projection = {key: prior[key] for key in KEYS - {"schema_version", "issues", "merge_sha"}}
    unique = {session.closure_digest(check): {key: check[key] for key in TEST_KEYS} for check in checks}
    projection.update(schema_version=1, merge_sha=policy["actual_merge_sha"], installed_sha=policy["installed_sha"],
                      issues=[{"issue": row["issue"], "version": row["version"], "fix_sha": active["fix_sha"],
                               "criteria": [{"text": text, "checks": list(unique.values())}
                                            for text in row["acceptance"]]}])
    pr = session.get_pr(api, state, active)
    try:
        merged_at = datetime.strptime(pr["merged_at"], "%Y-%m-%dT%H:%M:%SZ")
    except (KeyError, ValueError, TypeError) as exc:
        raise ValueError("Bounded actual merge timestamp is unverified") from exc
    actual_epoch = (merged_at - datetime(1970, 1, 1)).total_seconds()
    if (pr.get("state") != "closed" or pr.get("merged") is not True
            or pr.get("merge_commit_sha") != policy["actual_merge_sha"]
            or not install.same_id((pr["head"].get("repo") or {}).get("id"), prior["repository_id"])
            or pr["base"].get("sha") != prior["base_sha"] or actual_epoch != policy["merged_at"]):
        raise ValueError("Bounded merged PR head repository, base or merge time differs")
    attempts = bounded_premerge_evidence(api, state, prior, active, residuals, merged_at=policy["merged_at"])
    merged, links = _verify_integration(api, state, active, pr, projection, review_only=True)
    verify_bounded_successors(api, state, prior, residuals)
    recheck_bounded_premerge_attempts(api, state["prefix"], prior, attempts, merged_at=policy["merged_at"])
    if (install.read_ref(api, state["prefix"], install.BRANCH) != state["ref"]
            or install.read_ref(api, state["prefix"], prior["product_branch"]) != state["product_sha"]):
        raise ValueError("Bounded target or installed state advanced after final evidence review")
    bounded_approval(policy, fresh=True)
    return active, merged, links


def evaluate(api, target, policy):
    if isinstance(policy, dict) and policy.get("outcome") == BOUNDED_ACCEPTANCE:
        return evaluate_bounded(api, target, policy)
    validate_policy(policy)
    meta = api.request("GET", install.repo_path(target))
    if meta.get("private") is not False or meta.get("id") != policy["repository_id"]:
        raise ValueError("Standard public-runner profile requires a public target")
    result = gate.evaluate_scope(api, target, policy, validate_policy, check_test)
    # Recheck all mappings after job/step inspection, including earlier runs.
    prefix = install.repo_path(target)
    mappings = {(t["run"], t["attempt"], t["workflow_id"])
                for row in policy["issues"] for c in row["criteria"] for t in c["checks"]}
    for run, attempt, workflow in sorted(mappings):
        root = prefix + "/actions/runs/" + str(run)
        for path in (root + "/attempts/" + str(attempt), root):
            item = api.request("GET", path)
            check_pr_run(item, policy, run, attempt, api=api, prefix=prefix)
            if not install.same_id(item.get("workflow_id"), workflow):
                raise ValueError("Run workflow changed during review")
    if install.read_ref(api, prefix, install.BRANCH) != policy["installed_sha"]:
        raise ValueError("Installed state advanced during Standard review")
    gate.assert_current_pr(api, prefix, policy)
    # Metadata cannot establish what arbitrary product workflows executed.
    return {**result, "status": "review_required", "check": "VIB / standard advisory",
            "mode": "standard", "published": False, "merge_enforced": False,
            "owner_review_required": True, "checkout_review_required": True}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--target", required=True)
    p.add_argument("--policy", required=True, type=Path)
    args = p.parse_args()
    try:
        policy = checkpoint.parse_json(args.policy.read_text(encoding="utf-8"))
        api = install.GitHub(os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN"))
        print(install.render(evaluate(api, args.target, policy)), end="")
    except (ValueError, KeyError, TypeError, OSError, install.ApiError) as exc:
        p.exit(1, f"VIB standard validation refused: {exc}\n")

if __name__ == "__main__":
    main()
