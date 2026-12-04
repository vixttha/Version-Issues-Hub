import copy
import json
import time
import unittest
from unittest.mock import patch
from tools import install, session

REPO = "example/existing"
PIN = "a" * 40
HEAD = "b" * 40
FIX = "c" * 40
CANDIDATE = "d" * 40
TREE = "e" * 40
NEXT = "f" * 40
RUN = "https://github.com/" + REPO + "/actions/runs/123/attempts/1"
POST_RUN = "https://github.com/" + REPO + "/actions/runs/124/attempts/1"
BASE = "1" * 40
PROPOSED = "3" * 40
FIX2 = "2" * 40

def state():
    return {"prefix": "/repos/" + REPO, "ref": HEAD, "product_sha": HEAD,
            "manifest": {"baseline_version": "v1.0.6", "target_version": "v1.0.7",
                         "product_branch": "trunk", "target_repository_id": 42, "source_sha": PIN},
            "ledger": {"schema_version": 1, "repository": REPO, "issues": []},
            "handoff": {"schema_version": 1, "active": None, "history": []}}

class Fake:
    def __init__(self):
        self.ref = HEAD
        self.writes = []
        self.product = BASE
        self.pre_run = {"id":123,"run_attempt":1,"repository":{"id":42},"event":"pull_request",
                        "head_sha":CANDIDATE,"status":"completed","conclusion":"success",
                        "pull_requests":[{"number":8,"head":{"sha":CANDIDATE},"base":{"sha":BASE}}]}
        self.merge_parents = [{"sha": BASE}, {"sha": CANDIDATE}]
        self.run = {"id":124,"run_attempt":1,"repository":{"id":42},"head_repository":{"id":42},
                    "workflow_id":52,"event":"push","head_branch":"trunk","head_sha":NEXT,
                    "status":"completed","conclusion":"success"}
        self.jobs = [{"id":987,"name":"test","run_id":124,"run_attempt":1,"head_sha":NEXT,
                      "status":"completed","conclusion":"success",
                      "steps":[{"name":"Run acceptance","status":"completed","conclusion":"success"}]}]
        self.pr = {"number": 8, "head": {"sha": CANDIDATE,"repo":{"id":42}},
                   "base": {"ref": "trunk", "sha":BASE, "repo": {"id": 42}},
                   "state": "open", "merged": False, "merge_commit_sha": PROPOSED}
    def request(self, method, path, body=None):
        if method != "GET":
            self.writes.append((method, path, body))
        if method == "GET" and path == "/repos/" + REPO:
            return {"id":42,"full_name":REPO,"private":False,"default_branch":"trunk"}
        if method == "GET" and path.endswith("/git/ref/heads/trunk"):
            return {"ref":"refs/heads/trunk","object":{"type":"commit","sha": self.product}}
        if method == "GET" and path.endswith("/git/commits/" + self.pr["merge_commit_sha"]) and self.pr["merged"] is False:
            return {"sha":self.pr["merge_commit_sha"],"tree":{"sha":TREE},"parents":[{"sha":self.pr["base"]["sha"]},{"sha":self.pr["head"]["sha"]}]}
        if method == "GET" and (path.endswith("/actions/runs/" + str(self.pre_run["id"])) or path.endswith("/actions/runs/" + str(self.pre_run["id"]) + "/attempts/1")):
            return self.pre_run
        if method == "GET" and path.endswith("/git/commits/" + PROPOSED):
            return {"sha":PROPOSED,"tree":{"sha":TREE},"parents":[{"sha":BASE},{"sha":CANDIDATE}]}
        if method == "GET" and path.endswith("/git/commits/" + CANDIDATE):
            return {"sha":CANDIDATE,"tree":{"sha":TREE}}
        if method == "GET" and path.endswith("/git/commits/" + NEXT):
            return {"sha":NEXT,"tree":{"sha":TREE},"parents":self.merge_parents}
        if method == "GET" and "/compare/" in path:
            first,last = path.rsplit("/",1)[1].split("...")
            ok = (first in (FIX,FIX2) and last in (CANDIDATE,NEXT)) or (first==NEXT and last in (NEXT,HEAD))
            return {"status":("identical" if first==last else "ahead") if ok else "diverged",
                    "merge_base_commit":{"sha":first if ok else BASE}}
        if method == "GET" and path.endswith("/attempts/1/jobs?per_page=100"):
            return {"total_count":len(self.jobs),"jobs":self.jobs}
        if method == "GET" and (path.endswith("/actions/runs/124") or path.endswith("/actions/runs/124/attempts/1")):
            return self.run
        if method == "GET" and "/issues/" in path:
            return {"number": int(path.split("/")[-1]), "state": "open", "title": "Issue"}
        if method == "GET" and "/pulls/" in path:
            return self.pr
        if method == "GET" and "/git/ref/heads/" in path:
            return {"ref": "refs/heads/" + install.BRANCH, "object": {"type": "commit", "sha": self.ref}}
        if method == "GET" and path.endswith("/git/commits/" + HEAD):
            return {"sha": HEAD, "tree": {"sha": TREE}}
        if method == "POST" and path.endswith("/git/trees"):
            assert body["base_tree"] == TREE
            assert {x["path"] for x in body["tree"]} == {session.LEDGER, session.HANDOFF}
            return {"sha": TREE}
        if method == "POST" and path.endswith("/git/commits"):
            assert body["parents"] == [HEAD]
            return {"sha": NEXT}
        if method == "PATCH" and path.endswith("/git/refs/heads/" + install.BRANCH):
            assert body == {"sha": NEXT, "force": False}
            self.ref = NEXT
            return {}
        raise AssertionError((method, path))


def post_policy(s, number=247):
    active = s["handoff"]["active"] or next(
        r["handoff"] for r in reversed(s["handoff"]["history"]) if r["handoff"]["issue"]==number)
    row = next(r for r in s["ledger"]["issues"] if r["issue"]==number)
    return {"schema_version":1,"repository":REPO,"repository_id":42,"product_branch":"trunk",
            "source_sha":PIN,"installed_sha":s["ref"],"pull_request":8,"head_sha":CANDIDATE,
            "base_sha":BASE,"merge_sha":NEXT,"issues":[{"issue":number,"version":row["version"],
            "fix_sha":active["fix_sha"],"criteria":[{"text":criterion,"checks":[
                {"run":124,"attempt":1,"workflow_id":52,"job_name":"test","steps":["Run acceptance"]}
            ]} for criterion in row["acceptance"]]}]}

def bounded_deferral(s, api, next_issue):
    """Fixture: deliberately authorize one subsequent issue at current target."""
    s["product_sha"] = api.product
    active = s["handoff"]["active"]
    now = int(time.time())
    row = next(r for r in s["ledger"]["issues"] if r["issue"] == active["issue"])
    policy = {"schema_version": 1, "repository": s["ledger"]["repository"],
              "repository_id": s["manifest"]["target_repository_id"],
              "product_branch": s["manifest"]["product_branch"],
              "product_sha": s["product_sha"], "criteria": row["acceptance"],
              **{k: active[k] for k in ("issue", "version", "fix_sha", "candidate_sha", "pull_request")},
              "approved_at": now, "expires_at": now + 3600,
              "authorized_next_issue": next_issue, "reason": "Review bounded batch",
              "review_trigger": "Before accepting another issue",
              "next_action": "Integrate reviewed PR or reconcile with owner"}
    return session.DEFERRAL_DECISION + json.dumps(policy, sort_keys=True)


class SessionTests(unittest.TestCase):
    def setUp(self):
        self.api = Fake()
        self.state = state()

    def claim(self):
        self.state["ledger"], self.state["handoff"] = session.claim(self.api, self.state, 247, ["test"], "Fix")
        return self.state["handoff"]["active"]

    def advance(self, **kw):
        self.state["ledger"], self.state["handoff"] = session.advance(self.api, self.state, "next", **kw)

    def test_fresh_session_recovers_active_issue(self):
        active = self.claim()
        self.assertEqual(active["version"], "v1.0.6.1")
        report = session.inspect(self.api, self.state)
        self.assertEqual(report["status"], "resume")
        self.assertEqual(report["installed_source_sha"], PIN)
        self.assertEqual(report["product_branch"], "trunk")
        self.assertEqual(json.loads(install.render(report)), report)
        self.assertEqual(report["canonical_active_phases"], {"247": "Worker"})
        self.assertEqual(session.inspect(self.api, self.state, 248)["status"], "blocked_other_active_issue")
        with self.assertRaisesRegex(ValueError, "Another issue"):
            session.claim(self.api, self.state, 248, ["test"], "Fix")
        self.assertEqual(session.claim(self.api, self.state, 247, ["test"], "Retry"),
                         (self.state["ledger"], self.state["handoff"]))

    def test_explicit_recovery_policy_rejects_json_null_before_claim(self):
        import contextlib
        import io
        import sys
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as directory:
            policy = Path(directory) / "policy.json"
            policy.write_text("null", encoding="utf-8")
            args = ["session", "--target", REPO, "claim", "247", "--note", "Recover",
                    "--owner-approved", "--recovery-policy", str(policy)]
            stderr = io.StringIO()
            with patch.object(sys, "argv", args), patch.object(session, "load", return_value=self.state), \
                    patch.object(session, "claim") as claim, contextlib.redirect_stderr(stderr):
                with self.assertRaises(SystemExit) as error:
                    session.main()
            self.assertEqual(error.exception.code, 1)
            self.assertIn("Recovery-only claim policy must be a JSON object", stderr.getvalue())
            claim.assert_not_called()

    def test_handoff_loop_and_owner_integration(self):
        self.claim()
        self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
        self.advance(evidence=[RUN])
        self.advance()
        self.assertEqual(self.state["handoff"]["active"]["phase"], "Head")
        with self.assertRaisesRegex(ValueError, "merged"):
            session.finish(self.api, self.state, "integrated", "Owner accepted")
        self.api.pr.update(state="closed", merged=True, merge_commit_sha=NEXT)
        self.api.product=NEXT
        ledger, handoff = session.finish(self.api, self.state, "integrated", "Owner accepted", policy=post_policy(self.state))
        self.assertIsNone(handoff["active"])
        self.assertEqual(handoff["history"][0]["merged_sha"], NEXT)
        self.assertEqual(ledger["issues"][0]["state"], "integrated")

    def test_stale_pr_and_rework(self):
        self.claim()
        self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
        self.api.pr["head"]["sha"] = NEXT
        self.assertEqual(session.inspect(self.api, self.state)["status"], "stale_candidate")
        with self.assertRaisesRegex(ValueError, "changed"):
            self.advance(evidence=[RUN])
        self.advance(rework=True)
        self.assertIsNone(self.state["handoff"]["active"]["candidate_sha"])
        self.assertEqual(self.state["handoff"]["active"]["evidence"], [])

    def test_evidence_required_and_repo_bound(self):
        self.claim()
        self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
        with self.assertRaisesRegex(ValueError, "requires evidence"):
            self.advance()
        with self.assertRaisesRegex(ValueError, "run-attempt"):
            self.advance(evidence=["https://github.com/other/repo/actions/runs/1/attempts/1"])

    def test_blocked_handoff_preserved(self):
        self.claim()
        self.advance(return_to_head=True)
        ledger, handoff = session.finish(self.api, self.state, "blocked", "Missing access")
        self.assertIsNone(handoff["active"])
        self.assertEqual(ledger["issues"][0]["state"], "blocked")
        self.assertEqual(handoff["history"][0]["decision"], "Missing access")

    def test_atomic_save_and_stale_lease(self):
        ledger, handoff = session.claim(self.api, self.state, 247, ["test"], "Fix")
        self.assertEqual(session.save(self.api, self.state, ledger, handoff)["status"], "planned")
        self.assertEqual(self.api.writes, [])
        self.assertEqual(session.save(self.api, self.state, ledger, handoff, True)["installed_sha"], NEXT)
        with self.assertRaisesRegex(ValueError, "advanced"):
            session.save(self.api, self.state, ledger, handoff, True)
        self.assertEqual(len(self.api.writes), 3)

    def test_rejects_pr_as_issue(self):
        with patch.object(self.api, "request", return_value={"number": 247, "state": "open", "pull_request": {}}):
            with self.assertRaisesRegex(ValueError, "actual GitHub issue"):
                session.claim(self.api, self.state, 247, ["test"], "Fix")

    def test_invalid_active_mapping(self):
        self.claim()
        self.state["handoff"]["active"]["version"] = "v1.0.6.2"
        with self.assertRaisesRegex(ValueError, "mapping"):
            session.validate_handoff(self.state["handoff"], self.state["ledger"])

    def test_pinned_bootstrap_and_tampered_package(self):
        import hashlib
        package = {p: "content " + p for p in install.PACKAGE.values()}
        manifest = {**self.state["manifest"], "schema_version": 1, "package": install.BRANCH,
                    "source_repository": install.SOURCE, "source_sha": PIN,
                    "target_repository": REPO, "install_branch": install.BRANCH,
                    "product_baseline_sha": HEAD,
                    "package_files_sha256": {p: hashlib.sha256(v.encode()).hexdigest() for p, v in package.items()}}
        files = {**package, "vib-install.json": json.dumps(manifest),
                 session.LEDGER: json.dumps(self.state["ledger"]),
                 session.HANDOFF: json.dumps(self.state["handoff"])}
        with patch.object(self.api, "request", return_value={"id": 42, "full_name": REPO, "default_branch": "trunk"}), \
             patch.object(install, "read_ref", return_value=HEAD), \
             patch.object(install, "source_files", return_value=package), \
             patch.object(install, "read_text", side_effect=lambda api, prefix, path, ref: files[path]):
            self.assertEqual(session.load(self.api, REPO, HEAD)["ref"], HEAD)
            with self.assertRaisesRegex(ValueError, "advanced"):
                session.load(self.api, REPO, NEXT)
            files["AGENTS.md"] = "changed"
            with self.assertRaisesRegex(ValueError, "pinned source"):
                session.load(self.api, REPO, HEAD)


    def test_stage_two_issues_and_reconcile_only_after_merge(self):
        self.claim()
        self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
        self.advance(evidence=[RUN])
        self.advance()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", bounded_deferral(self.state, self.api, 248),
            deferral_approved=True)
        self.assertEqual(self.state["ledger"]["issues"][0]["state"], "staged")
        self.assertIsNone(self.state["handoff"]["active"])
        self.state["ledger"], self.state["handoff"] = session.claim(
            self.api, self.state, 248, ["test second"], "Fix second")
        self.assertEqual(self.state["handoff"]["active"]["version"], "v1.0.6.2")
        self.advance(fix=FIX2, candidate=CANDIDATE, pr=8)
        self.advance(evidence=[RUN])
        self.advance()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", "Owner stages second issue")
        with self.assertRaisesRegex(ValueError, "merged"):
            session.reconcile(self.api, self.state, 247, "Owner integrates")
        self.api.pr.update(state="closed", merged=True, merge_commit_sha=NEXT)
        self.api.product=NEXT
        for issue in (247, 248):
            self.state["ledger"], self.state["handoff"] = session.reconcile(
                self.api, self.state, issue, "Owner integrates", policy=post_policy(self.state, issue))
        self.assertEqual([r["state"] for r in self.state["ledger"]["issues"]], ["integrated", "integrated"])
        self.assertEqual([r["disposition"] for r in self.state["handoff"]["history"]],
                         ["staged", "staged", "integrated", "integrated"])

    def test_staged_stale_candidate_refused_and_prior_evidence_retained(self):
        self.claim()
        self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
        self.advance(evidence=[RUN])
        self.advance()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", "Owner stages")
        self.api.pr["head"]["sha"] = NEXT
        self.api.pr.update(state="closed", merged=True)
        with self.assertRaisesRegex(ValueError, "changed"):
            session.reconcile(self.api, self.state, 247, "Owner integrates")
        self.api.pr.update(state="open", merged=False)
        self.claim()
        self.assertEqual(self.state["handoff"]["active"]["version"], "v1.0.6.1")
        self.assertEqual(self.state["handoff"]["active"]["fix_sha"], FIX)
        self.api.pre_run.update(id=125, head_sha=NEXT, pull_requests=[{"number":8,"head":{"sha":NEXT},"base":{"sha":BASE}}])
        self.advance(evidence=[RUN.replace("/123/","/125/")])
        self.advance(rework=True)
        old = self.state["handoff"]["history"]
        self.assertEqual(old[0]["handoff"]["fix_sha"], FIX)
        self.assertEqual(old[0]["handoff"]["evidence"], [RUN])
        self.assertEqual(old[-1]["disposition"], "rework")
        self.assertEqual(old[-1]["handoff"]["candidate_sha"], NEXT)


    def test_inspect_distinguishes_closed_and_merged_pr(self):
        self.claim()
        self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
        self.api.pr.update(state="closed", merged=True, merge_commit_sha=NEXT)
        self.api.product=NEXT
        before = copy.deepcopy(self.state)
        self.assertEqual(session.inspect(self.api, self.state)["status"], "merged_reconciliation_required")
        with self.assertRaisesRegex(ValueError, "merged"):
            self.advance(evidence=[RUN])
        self.assertEqual(self.state, before)
        self.api.pr.update(state="closed", merged=False)
        self.assertEqual(session.inspect(self.api, self.state)["status"], "closed_pr_rework_required")
        with self.assertRaisesRegex(ValueError, "not open"):
            self.advance(evidence=[RUN])
        self.api.pr.update(state="open", merged=False, draft=True, merge_commit_sha=PROPOSED)
        self.api.product=BASE
        self.assertEqual(session.inspect(self.api, self.state)["status"], "resume")
        self.api.pr["head"]["sha"] = NEXT
        self.assertEqual(session.inspect(self.api, self.state)["status"], "stale_candidate")
        self.assertEqual(session.inspect(self.api, self.state, 248)["status"], "blocked_other_active_issue")
        self.assertEqual(self.api.writes, [])

    def test_closed_issue_requires_head_reconciliation(self):
        self.claim()
        with patch.object(self.api, "request", return_value={"number": 247, "state": "closed"}):
            self.assertEqual(session.inspect(self.api, self.state)["status"], "issue_reconciliation_required")
            with self.assertRaisesRegex(ValueError, "not open"):
                self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
            self.advance(return_to_head=True)
        self.assertEqual(self.state["handoff"]["active"]["phase"], "Head")
        self.assertEqual(self.api.writes, [])


    def test_orphan_in_progress_rows_fail_closed(self):
        self.state["ledger"]["issues"].append({"issue": 247, "version": "v1.0.6.1",
            "state": "in_progress", "acceptance": ["test"]})
        before = copy.deepcopy(self.state)
        with self.assertRaisesRegex(ValueError, "Orphan"):
            session.validate_handoff(self.state["handoff"], self.state["ledger"])
        with self.assertRaisesRegex(ValueError, "Orphan"):
            session.claim(self.api, self.state, 248, ["test"], "New work")
        self.assertEqual(self.state, before)
        self.assertEqual(self.api.writes, [])

    def test_multiple_in_progress_rows_fail_closed(self):
        self.claim()
        self.state["ledger"]["issues"].append({"issue": 248, "version": "v1.0.6.2",
            "state": "in_progress", "acceptance": ["test"]})
        with self.assertRaisesRegex(ValueError, "sole in-progress"):
            session.validate_handoff(self.state["handoff"], self.state["ledger"])
        with self.assertRaisesRegex(ValueError, "sole in-progress"):
            session.advance(self.api, self.state, "next", return_to_head=True)
        self.state["ledger"]["issues"][1]["state"] = "assigned"
        session.validate_handoff(self.state["handoff"], self.state["ledger"])
        self.state["ledger"]["issues"][0]["state"] = "assigned"
        with self.assertRaisesRegex(ValueError, "sole in-progress"):
            session.validate_handoff(self.state["handoff"], self.state["ledger"])
        self.assertEqual(self.api.writes, [])


    def test_explicit_prior_line_recovery_preserves_assignment(self):
        for old_state in ("assigned", "blocked", "deferred"):
            with self.subTest(old_state=old_state):
                s = state()
                s["ledger"]["issues"].append({"issue": 247, "version": "v1.0.5.7",
                    "state": old_state, "acceptance": ["original"]})
                before = copy.deepcopy(s)
                with self.assertRaisesRegex(ValueError, "resume-prior-line"):
                    session.claim(self.api, s, 247, [], "Resume")
                with self.assertRaisesRegex(ValueError, "criteria differ"):
                    session.claim(self.api, s, 247, ["changed"], "Resume", resume_prior_line=True)
                ledger, handoff = session.claim(self.api, s, 247, [], "Resume", resume_prior_line=True)
                self.assertEqual(s, before)
                self.assertEqual(ledger["issues"][0]["version"], "v1.0.5.7")
                self.assertEqual(ledger["issues"][0]["acceptance"], ["original"])
                self.assertEqual(handoff["active"]["version"], "v1.0.5.7")
                session.validate_handoff(handoff, ledger)
                self.assertEqual(session.save(self.api, s, ledger, handoff)["status"], "planned")
        self.assertEqual(self.api.writes, [])

    def test_prior_line_recovery_refuses_terminal_future_and_new_rows(self):
        for version, old_state in (("v1.0.5.7", "integrated"), ("v1.0.5.7", "retired"),
                                   ("v1.0.5.7", "staged"), ("v1.0.7.1", "assigned")):
            with self.subTest(version=version, old_state=old_state):
                s = state()
                s["ledger"]["issues"].append({"issue": 247, "version": version,
                    "state": old_state, "acceptance": ["original"]})
                with self.assertRaises(ValueError):
                    session.claim(self.api, s, 247, [], "Resume", resume_prior_line=True)
        with self.assertRaisesRegex(ValueError, "existing eligible"):
            session.claim(self.api, state(), 247, ["test"], "Resume", resume_prior_line=True)
        self.assertEqual(self.api.writes, [])


    def test_rework_requires_open_issue_and_unmerged_pr(self):
        self.claim()
        self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
        before = copy.deepcopy(self.state)
        for status in ({"state": "closed", "merged": True},
                       {"state": "closed", "merged": True, "head": {"sha": NEXT}},
                       {"state": "open", "merged": None}):
            with self.subTest(status=status):
                self.api.pr.update(status)
                with self.assertRaisesRegex(ValueError, "owner reconciliation"):
                    self.advance(rework=True)
                self.assertEqual(self.state, before)
        self.api.pr.update(state="closed", merged=False, head={"sha": CANDIDATE})
        with patch.object(session, "get_issue", return_value={"number":247, "state":"closed"}):
            with self.assertRaisesRegex(ValueError, "Issue is not open"):
                self.advance(rework=True)
            self.assertEqual(self.state, before)
        self.advance(rework=True)
        self.assertEqual(self.state["handoff"]["active"]["phase"], "Worker")
        self.assertEqual(self.state["handoff"]["history"][-1]["disposition"], "rework")
        self.assertEqual(self.api.writes, [])

    def test_stage_rejects_unverified_pr_flags_without_writes(self):
        self.claim()
        self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
        self.advance(evidence=[RUN])
        self.advance()
        before = copy.deepcopy(self.state)
        for flag in (None, "false", "true", 0, 1, True):
            with self.subTest(flag=flag):
                self.api.pr["merged"] = flag
                with self.assertRaises(ValueError):
                    session.finish(self.api, self.state, "staged", "Owner")
                self.assertEqual(self.state, before)
                self.assertEqual(self.api.writes, [])
        del self.api.pr["merged"]
        with self.assertRaises(ValueError):
            session.finish(self.api, self.state, "staged", "Owner")
        self.assertEqual(self.state, before)
        self.assertEqual(self.api.writes, [])
        self.api.pr["merged"] = False
        ledger, _ = session.finish(self.api, self.state, "staged", "Owner")
        self.assertEqual(ledger["issues"][0]["state"], "staged")

    def test_finish_and_reconcile_require_coherent_closed_merged_pr(self):
        self.claim()
        self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
        self.advance(evidence=[RUN])
        self.advance()
        before = copy.deepcopy(self.state)
        self.api.pr.update(state="open", merged=True)
        with self.assertRaisesRegex(ValueError, "merged"):
            session.finish(self.api, self.state, "integrated", "Owner")
        self.assertEqual(self.state, before)
        self.assertEqual(self.api.writes, [])
        self.api.pr.update(state="open", merged=False)
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", "Owner")
        before = copy.deepcopy(self.state)
        for status, flag in (("open", True), (None, True), ("closed", None),
                             ("closed", "true"), ("closed", 1), ("closed", False)):
            with self.subTest(status=status, flag=flag):
                self.api.pr.update(state=status, merged=flag)
                with self.assertRaises(ValueError):
                    session.reconcile(self.api, self.state, 247, "Owner")
                self.assertEqual(self.state, before)
                self.assertEqual(self.api.writes, [])
        self.api.pr.update(state="closed", merged=True, merge_commit_sha=NEXT)
        self.api.product = NEXT
        ledger, _ = session.reconcile(self.api, self.state, 247, "Owner", policy=post_policy(self.state))
        self.assertEqual(ledger["issues"][0]["state"], "integrated")

    def test_hcr_foreign_evidence_never_authorizes_active_or_new_archive(self):
        self.claim()
        self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
        active = copy.deepcopy(self.state["handoff"]["active"])
        active["phase"] = "Head"
        active["evidence"] = [RUN, RUN.replace(REPO, "other/pilot")]
        ledger = copy.deepcopy(self.state["ledger"])
        with self.assertRaisesRegex(ValueError, "exact repository"):
            session.validate_active(active, ledger)
        record = {"handoff": active, "disposition": "integrated",
                  "decision": "unapproved external evidence", "merged_sha": NEXT}
        ledger["issues"][0]["state"] = "integrated"
        handoff = {"schema_version": 1, "active": None, "history": [record]}
        with self.assertRaisesRegex(ValueError, "exact repository"):
            session.validate_handoff(handoff, ledger)
        with self.assertRaisesRegex(ValueError, "exact repository"):
            session._archive_run_ids(REPO, 0, record)

    def test_hcr_projection_preserves_stale_local_runs_and_exact_binding(self):
        self.claim()
        self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
        repo = install.SOURCE
        local = RUN.replace(REPO, repo)
        foreign = RUN.replace(REPO, "other/pilot").replace("/123/", "/987/")
        active = copy.deepcopy(self.state["handoff"]["active"])
        active.update(phase="Head", evidence=[local, foreign])
        record = {"handoff": active, "disposition": "integrated",
                  "decision": "historical fixture", "merged_sha": NEXT}
        original = copy.deepcopy(record)
        # Synthetic binding tests mechanics; lifecycle tests use actual pinned
        # repository records and the unmocked production digest table.
        with patch.object(session, "_HISTORICAL_ARCHIVE_DIGESTS", {0: session.closure_digest(record)}):
            projected = session._archive_operational_handoff(repo, 0, record)
            self.assertEqual(projected["evidence"], [local])
            self.assertEqual(session._archive_run_ids(repo, 0, record), {123})
            state = {"ledger": {"repository": repo}, "handoff": {"history": [record]}}
            changed = {**active, "candidate_sha": NEXT}
            self.assertEqual(session.invalidated_archive_runs(state, changed), {123})
            self.assertEqual(record, original)
            for target, index, row in (
                (repo, 1, record),
                ("other/project", 0, record),
                (repo, 0, {**record, "decision": "changed"}),
            ):
                with self.subTest(target=target, index=index):
                    with self.assertRaisesRegex(ValueError, "exact repository"):
                        session._archive_run_ids(target, index, row)
            # The active parser remains strict even with the matching archive.
            with self.assertRaisesRegex(ValueError, "exact repository"):
                session.evidence_links(repo, active["evidence"])
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                session.evidence_links(repo, [local, local.upper()])

    def test_final_head_archive_projects_exact_metadata_and_preserves_all_evidence(self):
        repo = install.SOURCE
        evidence = [
            "https://github.com/" + repo + "/commit/091ced289f90b9784cc087f24104d337cad987ff",
            "https://github.com/" + repo + "/pull/107",
            "https://github.com/" + repo + "/commit/7aeff32a060e693af48fbbc385721b7b40065380",
            "https://github.com/" + repo + "/actions/runs/46370204110/attempts/1",
            "https://github.com/" + repo + "/actions/runs/46370204168/attempts/1",
            "https://github.com/" + repo + "/actions/runs/46370204107/attempts/1",
            "https://github.com/" + repo + "/pull/107#issuecomment-7269578795",
            "https://github.com/" + repo + "/actions/runs/46354659160/attempts/2",
            "https://github.com/" + repo + "/issues/96",
        ]
        active = {
            "issue": 96, "version": "v0.0.0.43", "phase": "Head",
            "next_action": "FINAL HEAD ACCEPTANCE RECORDED",
            "fix_sha": "f442a1c21386c6ac1734e8eb15ad48513284fcfd",
            "candidate_sha": "62ffdbb7f2eca48097f95a544f6488819735c52a",
            "pull_request": 107, "evidence": evidence,
            "integration_base_sha": "c8d14165a832ea21085338a15aa4950b16f850c9",
            "integration_merge_sha": "7aeff32a060e693af48fbbc385721b7b40065380",
            **session._FINAL_HEAD_ARCHIVE_METADATA,
        }
        record = {
            "handoff": active, "disposition": "integrated",
            "decision": "FINAL HEAD ACCEPTANCE fixture", "merged_sha": "7aeff32a060e693af48fbbc385721b7b40065380",
        }
        original = copy.deepcopy(record)
        historical_rows = []
        historical_ledger = []
        for issue in [*range(1, 96), *range(97, 101)]:
            version = f"v1.0.0.{issue}"
            historical_rows.append({
                "handoff": {
                    "issue": issue, "version": version, "phase": "Head",
                    "next_action": "Historical blocked fixture",
                    "fix_sha": None, "candidate_sha": None,
                    "pull_request": None, "evidence": [],
                },
                "disposition": "blocked", "decision": "Historical blocked fixture",
                "merged_sha": None,
            })
            historical_ledger.append({
                "issue": issue, "version": version, "state": "blocked",
                "acceptance": ["Historical fixture"],
            })
        ledger = {
            "schema_version": 1, "repository": repo,
            "issues": historical_ledger + [{
                "issue": 96, "version": "v0.0.0.43", "state": "integrated",
                "acceptance": ["Bounded incident-only disposition"],
            }],
        }
        handoff = {"schema_version": 1, "active": None,
                   "history": historical_rows + [record]}
        run_links = [evidence[i] for i in (3, 4, 5, 7)]
        with patch.object(session, "_FINAL_HEAD_ARCHIVE_DIGESTS",
                          {99: session.closure_digest(record)}):
            projected = session._archive_operational_handoff(repo, 99, record)
            self.assertEqual(set(projected), session.ACTIVE_KEYS | session.PIN_KEYS)
            self.assertEqual(projected["evidence"], run_links)
            self.assertEqual(session._archive_run_ids(repo, 99, record),
                             {46370204110, 46370204168, 46370204107, 46354659160})
            session.validate_handoff(handoff, ledger)
        self.assertEqual(record, original)
        self.assertEqual(record["handoff"]["evidence"], evidence)
        self.assertEqual(len(record["handoff"]["evidence"]), 9)

    def test_final_head_archive_compatibility_is_occurrence_and_digest_bound(self):
        repo = install.SOURCE
        evidence = [
            "https://github.com/" + repo + "/commit/091ced289f90b9784cc087f24104d337cad987ff",
            "https://github.com/" + repo + "/pull/107",
            "https://github.com/" + repo + "/commit/7aeff32a060e693af48fbbc385721b7b40065380",
            "https://github.com/" + repo + "/actions/runs/46370204110/attempts/1",
            "https://github.com/" + repo + "/actions/runs/46370204168/attempts/1",
            "https://github.com/" + repo + "/actions/runs/46370204107/attempts/1",
            "https://github.com/" + repo + "/pull/107#issuecomment-7269578795",
            "https://github.com/" + repo + "/actions/runs/46354659160/attempts/2",
            "https://github.com/" + repo + "/issues/96",
        ]
        active = {
            "issue": 96, "version": "v0.0.0.43", "phase": "Head",
            "next_action": "FINAL HEAD ACCEPTANCE RECORDED",
            "fix_sha": "f442a1c21386c6ac1734e8eb15ad48513284fcfd",
            "candidate_sha": "62ffdbb7f2eca48097f95a544f6488819735c52a",
            "pull_request": 107, "evidence": evidence,
            "integration_base_sha": "c8d14165a832ea21085338a15aa4950b16f850c9",
            "integration_merge_sha": "7aeff32a060e693af48fbbc385721b7b40065380",
            **session._FINAL_HEAD_ARCHIVE_METADATA,
        }
        record = {
            "handoff": active, "disposition": "integrated",
            "decision": "FINAL HEAD ACCEPTANCE fixture", "merged_sha": "7aeff32a060e693af48fbbc385721b7b40065380",
        }
        ledger = {
            "schema_version": 1, "repository": repo,
            "issues": [{
                "issue": 96, "version": "v0.0.0.43", "state": "integrated",
                "acceptance": ["Bounded incident-only disposition"],
            }],
        }
        with patch.object(session, "_FINAL_HEAD_ARCHIVE_DIGESTS",
                          {99: session.closure_digest(record)}):
            for target, index, changed in (
                (repo, 98, record),
                ("other/project", 99, record),
                (repo, 99, {**record, "decision": "changed"}),
            ):
                projected = session._archive_operational_handoff(target, index, changed)
                with self.subTest(target=target, index=index):
                    with self.assertRaisesRegex(ValueError, "Invalid active handoff schema"):
                        session.validate_active(projected, ledger)

            # The compatibility projection is never available to active handoffs.
            with self.assertRaisesRegex(ValueError, "exact repository"):
                session.evidence_links(repo, evidence)

            malformed = copy.deepcopy(record)
            malformed["handoff"]["evidence"][0] = "https://example.com/foreign-proof"
            with patch.object(session, "_FINAL_HEAD_ARCHIVE_DIGESTS",
                              {99: session.closure_digest(malformed)}):
                with self.assertRaisesRegex(ValueError, "Unsupported final Head evidence URL"):
                    session._archive_operational_handoff(repo, 99, malformed)

            duplicate = copy.deepcopy(record)
            duplicate["handoff"]["evidence"][1] = duplicate["handoff"]["evidence"][0]
            with patch.object(session, "_FINAL_HEAD_ARCHIVE_DIGESTS",
                              {99: session.closure_digest(duplicate)}):
                with self.assertRaisesRegex(ValueError, "Invalid final Head evidence set"):
                    session._archive_operational_handoff(repo, 99, duplicate)

            changed_metadata = copy.deepcopy(record)
            changed_metadata["handoff"]["strict_validation"] = "PASSED"
            with patch.object(session, "_FINAL_HEAD_ARCHIVE_DIGESTS",
                              {99: session.closure_digest(changed_metadata)}):
                with self.assertRaisesRegex(ValueError, "Invalid final Head archive metadata"):
                    session._archive_operational_handoff(repo, 99, changed_metadata)

    def test_archived_success_requires_candidate_and_evidence(self):
        self.claim()
        self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
        self.advance(evidence=[RUN])
        self.advance()
        for disposition in ("staged", "integrated"):
            self.api.pr.update(state="closed" if disposition == "integrated" else "open",
                               merged=disposition == "integrated")
            if disposition == "integrated":
                self.api.pr["merge_commit_sha"] = NEXT
                self.api.product = NEXT
            policy = post_policy(self.state) if disposition == "integrated" else None
            ledger, handoff = session.finish(self.api, self.state, disposition, "Owner", policy=policy)
            session.validate_handoff(handoff, ledger)
            for changes in (
                {"fix_sha": None, "candidate_sha": None, "pull_request": None, "evidence": []},
                {"evidence": []},
                {"fix_sha": None}, {"candidate_sha": None}, {"pull_request": None},
                {"evidence": [RUN.replace("/attempts/1", "")]},
                {"evidence": [RUN, RUN]},
            ):
                with self.subTest(disposition=disposition, changes=changes):
                    broken = copy.deepcopy(handoff)
                    broken["history"][0]["handoff"].update(changes)
                    with self.assertRaises(ValueError):
                        session.validate_handoff(broken, ledger)
            expected = [RUN, RUN.replace("/123/", "/124/")] if disposition == "integrated" else [RUN]
            self.assertEqual(handoff["history"][0]["handoff"]["evidence"], expected)

    def test_archived_nonsuccess_dispositions_preserve_unverified_history(self):
        self.claim()
        self.advance(return_to_head=True)
        for disposition in ("blocked", "deferred"):
            ledger, handoff = session.finish(self.api, self.state, disposition, "Owner")
            session.validate_handoff(handoff, ledger)
            self.assertEqual(handoff["history"][0]["handoff"]["evidence"], [])
        self.state["handoff"]["active"]["phase"] = "Worker"
        self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
        self.advance(rework=True)
        session.validate_handoff(self.state["handoff"], self.state["ledger"])
        self.assertEqual(self.state["handoff"]["history"][0]["disposition"], "rework")

    def test_case_insensitive_run_urls_and_duplicate_identity(self):
        self.claim()
        self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            session.evidence_links(REPO, [RUN, RUN.upper()])
        self.advance(evidence=[RUN.upper()])
        self.advance()
        self.assertEqual(self.state["handoff"]["active"]["evidence"], [RUN.upper()])

    def test_staged_closed_unmerged_rework_preserves_history(self):
        self.claim()
        self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
        self.advance(evidence=[RUN])
        self.advance()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", "Owner stages")
        before = copy.deepcopy(self.state)
        for status, merged in (("open", False), ("closed", True), ("closed", None)):
            self.api.pr.update(state=status, merged=merged)
            with self.assertRaisesRegex(ValueError, "verified closed unmerged"):
                session.claim(self.api, self.state, 247, [], "rework", rework_staged=True)
        self.api.pr.update(state="closed", merged=False)
        ledger, handoff = session.claim(self.api, self.state, 247, [], "rework", rework_staged=True)
        self.assertEqual(handoff["active"]["phase"], "Worker")
        self.assertIsNone(handoff["active"]["pull_request"])
        self.assertEqual(handoff["history"], before["handoff"]["history"])
        self.assertEqual(ledger["issues"][0]["version"], before["ledger"]["issues"][0]["version"])
        self.assertEqual(ledger["issues"][0]["acceptance"], before["ledger"]["issues"][0]["acceptance"])
        self.assertEqual(self.state, before)

    def test_staged_rework_rechecks_closed_pr_at_publication(self):
        self.claim()
        self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
        self.advance(evidence=[RUN])
        self.advance()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", "Owner stages")
        self.api.pr.update(state="closed", merged=False)
        ledger, handoff = session.claim(self.api, self.state, 247, [], "rework", rework_staged=True)
        original = self.api.request
        for status, merged in (("open", False), ("closed", True)):
            self.api.pr.update(state="closed", merged=False)
            def race(method, path, body=None):
                result = original(method, path, body)
                if method == "POST" and path.endswith("/git/commits"):
                    self.api.pr.update(state=status, merged=merged)
                return result
            with patch.object(self.api, "request", side_effect=race):
                with self.assertRaisesRegex(ValueError, "verified closed unmerged"):
                    session.save(self.api, self.state, ledger, handoff, True, issue=247)
            self.assertEqual(self.api.ref, HEAD)
            self.assertFalse(any(method == "PATCH" for method, _, _ in self.api.writes))
        self.api.pr.update(state="closed", merged=False)
        self.assertEqual(session.save(self.api, self.state, ledger, handoff, True,
                                      issue=247)["installed_sha"], NEXT)
        self.assertEqual(handoff["history"], self.state["handoff"]["history"])

    def test_integrated_publication_rechecks_policy_and_rejects_rerun(self):
        for staged in (False, True):
            with self.subTest(staged=staged):
                self.setUp()
                self.claim()
                self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
                self.advance(evidence=[RUN])
                self.advance()
                if staged:
                    self.state["ledger"], self.state["handoff"] = session.finish(
                        self.api, self.state, "staged", "Owner stages")
                self.api.pr.update(state="closed", merged=True, merge_commit_sha=NEXT)
                self.api.product = NEXT
                policy = post_policy(self.state)
                if staged:
                    ledger, handoff = session.reconcile(self.api, self.state, 247, "Owner integrates", policy=policy)
                else:
                    ledger, handoff = session.finish(self.api, self.state, "integrated", "Owner integrates", policy=policy)
                with self.assertRaisesRegex(ValueError, "policy"):
                    session.save(self.api, self.state, ledger, handoff, True)
                self.assertEqual(self.api.writes, [])
                original = self.api.request
                def race(method, path, body=None):
                    result = original(method, path, body)
                    if method == "POST" and path.endswith("/git/commits"):
                        self.api.run["run_attempt"] = 2
                    return result
                with patch.object(self.api, "request", side_effect=race):
                    with self.assertRaises(ValueError):
                        session.save(self.api, self.state, ledger, handoff, True, policy=policy)
                self.assertEqual(self.api.ref, HEAD)
                self.assertFalse(any(method == "PATCH" for method, _, _ in self.api.writes))
                self.api.run["run_attempt"] = 1
                self.assertEqual(session.save(self.api, self.state, ledger, handoff, True,
                                              policy=policy)["installed_sha"], NEXT)

    def test_ordinary_publication_rechecks_lease_after_candidate_and_ticket(self):
        for at_ticket in (False, True):
            with self.subTest(at_ticket=at_ticket):
                self.setUp()
                self.claim()
                ledger, handoff = session.advance(
                    self.api, self.state, "Return to Head", return_to_head=True)
                before = copy.deepcopy(self.state)
                competing = "7"*40
                original_request = self.api.request
                tickets = []
                def request(method, path, body=None):
                    result = original_request(method, path, body)
                    if not at_ticket and method == "POST" and path.endswith("/git/commits"):
                        self.api.ref = competing
                    return result
                self.api.request = request
                def sink(ticket):
                    tickets.append(ticket)
                    if at_ticket:
                        self.api.ref = competing
                with self.assertRaisesRegex(session.HandoffStale, "advanced before publication"):
                    session.save(self.api, self.state, ledger, handoff, True, issue=247,
                                 operation_id="a"*64, on_recovery_ticket=sink)
                self.assertEqual(self.state, before)
                self.assertEqual(self.api.ref, competing)
                self.assertEqual(len(tickets), 1)
                self.assertEqual([w[0] for w in self.api.writes], ["POST", "POST"])

    def test_staged_publication_rechecks_after_recovery_ticket_sink(self):
        self.claim()
        self.advance(fix=FIX, candidate=CANDIDATE, pr=8)
        self.advance(evidence=[RUN])
        self.advance()
        ledger, handoff = session.finish(self.api, self.state, "staged", "Owner stages")
        tickets = []
        def sink(ticket):
            tickets.append(ticket)
            self.api.pre_run["run_attempt"] = 2
        with self.assertRaises(ValueError):
            session.save(self.api, self.state, ledger, handoff, True, issue=247,
                         operation_id="a"*64, on_recovery_ticket=sink)
        self.assertEqual(len(tickets), 1)
        self.assertEqual(self.api.ref, HEAD)
        self.assertFalse(any(method == "PATCH" for method, _, _ in self.api.writes))
class BoundedAcceptanceLifecycleTests(unittest.TestCase):
    def setUp(self):
        from tools import standard
        self.standard = standard
        self.api, self.state = Fake(), state()
        self.api.pre_run["workflow_id"] = 52
        finished = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 7300))
        self.api.pre_run.update(run_started_at=finished, updated_at=finished)
        self.original_pre_run = self.api.pre_run
        self.state["bounded_supported"] = True
        self.exclusion_disabled = True
        self.check = {"run": 123, "attempt": 1, "workflow_id": 52, "job_name": "product",
                      "steps": ["Run required checks"], "checkout_sha": CANDIDATE}
        self.scope_check = {**self.check, "steps": ["Verify local operation"]}
        self.exclusion_check = {**self.check, "steps": ["Confirm live activation is disabled"]}
        self.post_check = {"run": 124, "attempt": 1, "workflow_id": 52, "job_name": "test",
                           "steps": ["Run acceptance"], "checkout_sha": NEXT}
        self.post_exclusion_check = {**self.post_check, "steps": ["Confirm production live activation is disabled"]}
        self.api.jobs[0]["steps"].append({"name": self.post_exclusion_check["steps"][0],
                                         "status": "completed", "conclusion": "success"})
        self.criteria = ["Qualify local operation and live activation"]
        ledger, handoff = session.claim(self.api, self.state, 247, self.criteria, "Implement")
        self.state.update(ledger=ledger, handoff=handoff, product_sha=BASE)
        for kwargs in ({"fix": FIX, "candidate": CANDIDATE, "pr": 8}, {"evidence": [RUN]}, {}):
            ledger, handoff = session.advance(self.api, self.state, "Handoff", **kwargs)
            self.state.update(ledger=ledger, handoff=handoff)
        ledger, handoff = session.finish(self.api, self.state, "staged", "Owner stages the candidate")
        self.state.update(ledger=ledger, handoff=handoff)
        self.archive = copy.deepcopy(handoff["history"][0])
        self.criterion_digest = session.closure_digest({"ordinal": 1, "text": self.criteria[0]})
        self.residual = session.closure_digest({"criterion_sha256": self.criterion_digest,
                                                "scope": "Live activation"})
        self.successor = {"number": 248, "state": "open", "assignees": [{"login": "owner"}],
                          "body": f"VIB residual #247 v1.0.6.1 {self.residual}"}
        self.pre = self.approve({
            "schema_version": 1, "outcome": standard.BOUNDED_ACCEPTANCE, "phase": "premerge",
            "repository": REPO, "repository_id": 42, "product_branch": "trunk",
            "source_sha": PIN, "installed_sha": HEAD, "issue": 247, "version": "v1.0.6.1",
            "fix_sha": FIX, "head_sha": CANDIDATE, "base_sha": BASE, "merge_sha": PROPOSED,
            "preview_tree": TREE, "pull_request": 8, "archive_index": 0,
            "archive_sha256": session.closure_digest(self.archive),
            "acceptance_sha256": session.closure_digest(self.criteria),
            "required_checks": [self.check],
            "matrix": [{"ordinal": 1, "text": self.criteria[0], "criterion_sha256": self.criterion_digest,
                        "evidence_status": "PARTIAL", "disposition": "DEFERRED", "deferrable": True,
                        "supported_scope": "Local operation", "evidence": [self.scope_check],
                        "residuals": [{"id": self.residual, "scope": "Live activation", "reason": "Not qualified",
                                       "review_trigger": "Before activating",
                                       "successor": {"issue": 248, "owner": "owner",
                                                     "body_sha256": session.closure_digest(self.successor["body"])},
                                       "exclusion_checks": [self.exclusion_check], "adverse_evidence": []}]}]})
        request = self.api.request

        def respond(method, path, body=None):
            if method == "GET" and path.endswith("/issues/248"):
                return self.successor
            if method == "GET" and "/actions/runs/123/attempts/1/jobs" in path:
                return {"total_count": 1, "jobs": [{"id": 986, "name": "product", "run_id": 123,
                    "run_attempt": 1, "head_sha": CANDIDATE, "status": "completed", "conclusion": "success",
                    "completed_at": finished,
                    "steps": [{"name": item["steps"][0], "status": "completed",
                               "conclusion": "success" if item != self.exclusion_check or self.exclusion_disabled
                               else "failure"} for item in (self.check, self.scope_check, self.exclusion_check)]}]}
            return request(method, path, body)

        self.api.request = respond

    @staticmethod
    def approve(policy, *, old=False):
        policy.pop("approval", None)
        now = int(time.time()) - (7200 if old else 5)
        action = {"policy_sha256": session.closure_digest(policy), "approved_at": now,
                  "expires_at": now + 1800, "owner_decision": "Owner approves this exact bounded fixture"}
        return {**policy, "approval": {**action, "approval_sha256": session.closure_digest(action)}}

    def post(self):
        merged_at = self.pre["approval"]["approved_at"]
        self.api.pr.update(state="closed", merged=True, merge_commit_sha=NEXT,
                           merged_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(merged_at)))
        self.api.product = self.state["product_sha"] = NEXT
        return self.approve({"schema_version": 1, "outcome": self.standard.BOUNDED_ACCEPTANCE,
                             "phase": "postmerge", "premerge": self.pre,
                             "premerge_sha256": session.closure_digest(self.pre), "actual_merge_sha": NEXT,
                             "merged_at": merged_at, "installed_sha": self.state["ref"],
                             "required_checks": [self.post_check],
                             "exclusion_checks": {self.residual: [self.post_exclusion_check]}})

    def evaluate(self, policy):
        with patch.object(session, "load", return_value=self.state):
            return self.standard.evaluate(self.api, REPO, policy)

    def test_advisory_and_native_publication_preserve_residual_and_original_archive(self):
        result = self.evaluate(self.pre)
        self.assertEqual(result["status"], "BOUNDED_REVIEW_REQUIRED", result)
        self.assertEqual(result["residuals"][0]["id"], self.residual)
        self.assertFalse(result["published"])
        policy = self.post()
        decision = policy["approval"]["owner_decision"]
        ledger, handoff = session.reconcile(self.api, self.state, 247, decision, policy=policy)
        with self.assertRaisesRegex(ValueError, "exact approved reconciliation"):
            session.save(self.api, self.state, ledger, handoff, issue=247, policy=policy)
        self.assertEqual(self.api.writes, [])
        result = session.save(self.api, self.state, ledger, handoff, apply=True, issue=247, policy=policy,
                              bounded_approved=True)
        self.assertEqual(result["status"], "saved")
        self.assertEqual(len([write for write in self.api.writes if write[0] == "PATCH"]), 1)
        self.assertEqual(handoff["history"][0], self.archive)
        current = {**self.state, "ledger": ledger, "handoff": handoff, "ref": NEXT}
        record = session.inspect(self.api, current, 247)
        self.assertFalse(record["complete_acceptance"])
        self.assertEqual(record["residuals"][0]["id"], self.residual)
        self.assertEqual(record["residual_successors"][0]["status"], "current")
        self.successor["state"] = "closed"
        self.assertEqual(session.inspect(self.api, current, 247)["residual_successors"][0]["status"], "review_required")
        self.assertEqual(handoff["history"][0], self.archive)
        self.assertEqual(session.unresolved_integration_debt(current)[0]["issue"], 247)
        closure = {"schema_version": 2, "repository": REPO, "issue": 247, "version": "v1.0.6.1",
                   "archive_ref": NEXT, "archive_index": 1, "archive_digest": session.closure_digest(handoff["history"][1]),
                   "reason": "not_planned", "owner_decision": "Request closure", "engineering": None}
        with self.assertRaisesRegex(ValueError, "residuals require verified fulfillment"):
            session.verify_closure_basis(self.api, {**current, "closure_supported": True}, 247, closure)
        with self.assertRaisesRegex(ValueError, "Historical issue"):
            session.claim(self.api, current, 247, self.criteria, "Must not reopen")
        with self.assertRaisesRegex(ValueError, "installed scope differs"):
            session.reconcile(self.api, current, 247, decision, policy=policy)
        continued, _ = session.claim(self.api, current, 249, ["Independent work"], "Proceed")
        self.assertEqual(continued["issues"][-1]["version"], "v1.0.6.2")

    def test_refuses_expired_wrong_scope_stale_attempt_and_invalid_successor(self):
        self.assertEqual(self.evaluate(self.approve(copy.deepcopy(self.pre), old=True))["status"], "BLOCKED")
        for key, wrong in (("issue", 248), ("source_sha", NEXT), ("installed_sha", NEXT),
                           ("fix_sha", NEXT), ("head_sha", NEXT), ("pull_request", 9),
                           ("preview_tree", NEXT), ("archive_index", 1)):
            with self.subTest(key=key):
                policy = self.approve({**copy.deepcopy(self.pre), key: wrong})
                self.assertEqual(self.evaluate(policy)["status"], "BLOCKED")
        self.successor["state"] = "closed"
        self.assertEqual(self.evaluate(self.pre)["status"], "BLOCKED")
        self.successor["state"] = "open"
        self.successor["assignees"].append({"login": "another-owner"})
        self.assertEqual(self.evaluate(self.pre)["status"], "BLOCKED")
        self.successor["assignees"].pop()
        self.api.pre_run["run_attempt"] = 2
        self.assertEqual(self.evaluate(self.pre)["status"], "BLOCKED")
        self.assertEqual(self.api.writes, [])

    def test_bounded_refuses_older_installed_reader(self):
        self.state["bounded_supported"] = False
        self.assertEqual(self.evaluate(self.pre)["status"], "BLOCKED")
        policy = self.post()
        with self.assertRaisesRegex(ValueError, "installed package lacks bounded"):
            session.reconcile(self.api, self.state, 247, policy["approval"]["owner_decision"], policy=policy)

    def test_bounded_refuses_other_staged_issues_on_the_same_pr(self):
        other = copy.deepcopy(self.archive)
        other["handoff"].update(issue=249, version="v1.0.6.2")
        self.state["handoff"]["history"].append(other)
        self.state["ledger"]["issues"].append({"issue": 249, "version": "v1.0.6.2",
                                                "state": "staged", "acceptance": ["second scope"]})
        result = self.evaluate(self.pre)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("one staged issue", result["reason"])

    def test_bounded_refuses_older_outstanding_fix_same_issue(self):
        other = copy.deepcopy(self.archive)
        other["handoff"]["fix_sha"] = FIX2
        self.state["handoff"]["history"].insert(0, other)
        prior = self.approve({**copy.deepcopy(self.pre), "archive_index": 1})
        result = self.evaluate(prior)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("unresolved fix", result["reason"])

    def test_unrelated_native_write_after_premerge_keeps_original_approval(self):
        original = copy.deepcopy(self.state)
        ledger, handoff = session.claim(self.api, self.state, 249, ["Unrelated work"], "Begin")
        self.state.update(ref=TREE, ledger=ledger, handoff=handoff)
        self.api.ref = TREE
        policy = self.approve({**self.post(), "installed_sha": TREE})
        request = self.api.request

        def respond(method, path, body=None):
            if method == "GET" and path.endswith(f"/compare/{HEAD}...{TREE}"):
                return {"status": "ahead", "merge_base_commit": {"sha": HEAD}}
            return request(method, path, body)

        self.api.request = respond
        files = {"vib-install.json": original["manifest"], session.LEDGER: original["ledger"],
                 session.HANDOFF: original["handoff"]}

        def historical(_api, _prefix, path, ref):
            self.assertEqual(ref, HEAD)
            return install.render(files[path])

        with patch.object(install, "read_text", side_effect=historical):
            ledger, result = session.reconcile(self.api, self.state, 247, policy["approval"]["owner_decision"],
                                               policy=policy)
            files["vib-install.json"]["source_sha"] = NEXT
            with self.assertRaisesRegex(ValueError, "Package identity changed"):
                session.reconcile(self.api, self.state, 247, policy["approval"]["owner_decision"], policy=policy)
        self.assertEqual(result["active"], self.state["handoff"]["active"])
        self.assertEqual(result["history"][0], self.archive)
        self.assertEqual(result["history"][-1]["bounded_receipt"]["policy"]["premerge"], self.pre)
        self.assertEqual(ledger["issues"][0]["state"], session.BOUNDED_STATE)

    def test_bounded_refresh_preserves_earlier_stage_of_same_fix(self):
        legacy = copy.deepcopy(self.archive)
        for key in session.PIN_KEYS:
            legacy["handoff"].pop(key)
        self.state["handoff"]["history"].insert(0, legacy)
        self.pre = self.approve({**copy.deepcopy(self.pre), "archive_index": 1})
        result = self.evaluate(self.pre)
        self.assertEqual(result["status"], "BOUNDED_REVIEW_REQUIRED", result)
        policy = self.post()
        _, handoff = session.reconcile(self.api, self.state, 247, policy["approval"]["owner_decision"],
                                        policy=policy)
        self.assertEqual(handoff["history"][:2], [legacy, self.archive])
        self.assertEqual(handoff["history"][-1]["disposition"], session.BOUNDED_STATE)

    def test_open_but_terminal_successor_refuses(self):
        self.state["ledger"]["issues"].append({"issue": 248, "version": "v1.0.6.2",
                                                "state": "retired", "acceptance": ["old work"]})
        result = self.evaluate(self.pre)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("terminal", result["reason"])

    def test_successor_drift_cannot_replace_the_bound_obligation(self):
        original = self.successor
        policy = self.post()
        decision = policy["approval"]["owner_decision"]
        for update in ({"state": "closed"}, {"number": 249}, {"assignees": [{"login": "someone-else"}]},
                       {"assignees": [{"login": "owner"}, {"login": "other"}]},
                       {"body": original["body"] + "\nUpdated"},
                       {"body": original["body"] + "\n" + original["body"]}):
            with self.subTest(update=update):
                self.successor = {**original, **update}
                with self.assertRaises(ValueError):
                    session.reconcile(self.api, self.state, 247, decision, policy=policy)
                self.assertEqual(self.state["handoff"]["history"], [self.archive])
        self.successor = {**original, "title": "Editorial title change"}
        _, handoff = session.reconcile(self.api, self.state, 247, decision, policy=policy)
        self.assertEqual(handoff["history"][-1]["bounded_receipt"]["policy"]["premerge"], self.pre)
        self.assertEqual(self.api.writes, [])

    def test_refuses_premerge_run_rerun_during_actual_main_verification(self):
        policy = self.post()
        request = self.api.request
        latest = dict(self.original_pre_run)

        def rerun(method, path, body=None):
            if method == "GET" and path.endswith("/actions/runs/123"):
                return latest
            if method == "GET" and path.endswith("/actions/runs/123/attempts/2"):
                raise install.ApiError(404, "GET", "superseding attempt")
            result = request(method, path, body)
            if "/actions/runs/124/attempts/1/jobs?" in path:
                latest["run_attempt"] = 2
            return result

        self.api.request = rerun
        with self.assertRaises(install.ApiError):
            session.reconcile(self.api, self.state, 247, policy["approval"]["owner_decision"], policy=policy)
        self.assertEqual(self.api.writes, [])

    def test_recovers_only_the_approved_attempt_after_a_postmerge_rerun(self):
        policy = self.post()
        request = self.api.request
        stamp = lambda epoch: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(epoch))
        later = {**self.original_pre_run, "run_attempt": 2, "conclusion": "failure",
                 "created_at": stamp(policy["merged_at"] + 1),
                 "run_started_at": stamp(policy["merged_at"] + 1)}

        def respond(method, path, body=None):
            if method == "GET" and path.endswith(("/actions/runs/123", "/actions/runs/123/attempts/2")):
                return later
            return request(method, path, body)

        self.api.request = respond
        self.assertEqual(self.evaluate(self.pre)["status"], "BLOCKED")
        for _ in range(2):
            ledger, handoff = session.reconcile(self.api, self.state, 247,
                policy["approval"]["owner_decision"], policy=policy)
            self.assertEqual(ledger["issues"][0]["state"], "bounded_integrated")
            self.assertEqual(handoff["history"][0], self.archive)
            self.assertEqual(handoff["history"][-1]["bounded_receipt"]["policy"]["premerge"], self.pre)
        self.assertEqual(self.api.writes, [])
        later["run_started_at"] = stamp(policy["merged_at"])
        with self.assertRaisesRegex(ValueError, "rerun.*merge"):
            session.reconcile(self.api, self.state, 247, policy["approval"]["owner_decision"], policy=policy)
        later["run_started_at"] = stamp(policy["merged_at"] + 1)
        later["created_at"] = stamp(policy["merged_at"] - 1)
        with self.assertRaisesRegex(ValueError, "rerun.*merge"):
            session.reconcile(self.api, self.state, 247, policy["approval"]["owner_decision"], policy=policy)
        later["created_at"] = stamp(policy["merged_at"] + 1)
        finished = self.original_pre_run["updated_at"]
        self.original_pre_run["updated_at"] = stamp(policy["merged_at"] + 1)
        with self.assertRaisesRegex(ValueError, "approval"):
            session.reconcile(self.api, self.state, 247, policy["approval"]["owner_decision"], policy=policy)
        self.assertEqual(self.api.writes, [])
        self.original_pre_run["updated_at"] = finished
        decision = policy["approval"]["owner_decision"]
        ledger, handoff = session.reconcile(self.api, self.state, 247, decision, policy=policy)
        result = session.save(self.api, self.state, ledger, handoff, apply=True, issue=247,
                              policy=policy, bounded_approved=True)
        self.assertEqual(result["status"], "saved")
        self.assertEqual(len([write for write in self.api.writes if write[0] == "PATCH"]), 1)

    def test_refuses_nondeferrable_or_enabled_exclusion(self):
        policy = copy.deepcopy(self.pre)
        policy["matrix"][0]["deferrable"] = False
        self.assertEqual(self.evaluate(self.approve(policy))["status"], "BLOCKED")
        self.exclusion_disabled = False
        self.assertEqual(self.evaluate(self.pre)["status"], "BLOCKED")
        self.assertEqual(self.api.writes, [])

    def test_unrelated_checkout_and_presumed_success_refuse(self):
        policy = copy.deepcopy(self.pre)
        policy["matrix"][0]["evidence"][0]["checkout_sha"] = NEXT
        self.assertEqual(self.evaluate(self.approve(policy))["status"], "BLOCKED")
        policy = copy.deepcopy(self.pre)
        entry = policy["matrix"][0]
        entry.update(evidence_status="FAILED", supported_scope=None, evidence=[])
        result = self.evaluate(self.approve(policy))
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("retained source", result["reason"])
        self.assertEqual(self.api.writes, [])

    def test_refuses_wrong_actual_merge_and_missing_exclusion_or_failed_required_step(self):
        policy = self.post()
        decision = policy["approval"]["owner_decision"]
        self.api.merge_parents.reverse()
        with self.assertRaisesRegex(ValueError, "parents"):
            session.reconcile(self.api, self.state, 247, decision, policy=policy)
        self.api.merge_parents.reverse()
        missing = self.approve({**copy.deepcopy(policy), "exclusion_checks": {}})
        with self.assertRaisesRegex(ValueError, "postmerge exclusions"):
            session.reconcile(self.api, self.state, 247, decision, policy=missing)
        for step in self.api.jobs[0]["steps"]:
            step["conclusion"] = "failure"
            with self.subTest(step=step["name"]), self.assertRaisesRegex(ValueError, "step"):
                session.reconcile(self.api, self.state, 247, decision, policy=policy)
            step["conclusion"] = "success"
        self.assertEqual(self.api.writes, [])
