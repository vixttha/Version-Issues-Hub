import copy
import unittest
from unittest.mock import patch
from tools import standard, session
from test_gate import Fake, fixture, REPO, HEAD, BASE, SOURCE, PREFIX, MERGE

class StandardTests(unittest.TestCase):
    def setUp(self):
        self.policy, self.state = fixture()
        self.policy.pop("publisher_app_id")
        for row in self.policy["issues"]:
            row["criteria"][0]["checks"] = [{"run":123, "attempt":1, "workflow_id":52,
                "job_name":"product-test", "steps":["Run acceptance"]}]
        self.api = Fake()
        self.api.run.update(head_sha=HEAD, event="pull_request", pull_requests=[
            {"number":8,"head":{"sha":HEAD},"base":{"sha":BASE}}])
        original = self.api.request
        self.api.request = lambda method,path,body=None: (
            {"id":42,"full_name":REPO,"private":False} if method=="GET" and path==PREFIX
            else {"sha":HEAD,"tree":{"sha":SOURCE}} if method=="GET" and path==PREFIX+"/git/commits/"+HEAD
            else {**original(method,path,body),"tree":{"sha":SOURCE}} if method=="GET" and path==PREFIX+"/git/commits/"+MERGE
            else original(method,path,body))
        patcher = patch.object(session,"load",return_value=self.state)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_standard_needs_no_app_and_never_publishes(self):
        result = standard.evaluate(self.api, REPO, self.policy)
        self.assertEqual(result["status"], "review_required")
        self.assertFalse(result["merge_enforced"])
        self.assertFalse(result["published"])
        self.assertEqual(len(result["issues"]),2)
        self.assertEqual(self.api.writes,[])

    def test_staged_evidence_url_case_matches_exact_run_attempt(self):
        check = self.policy["issues"][0]["criteria"][0]["checks"][0]
        url = f"https://github.com/{REPO}/actions/runs/123/attempts/1"
        receipt = standard.check_test(self.api, PREFIX, self.policy, [url.upper()], check)
        self.assertEqual(receipt["url"], url)
        with self.assertRaisesRegex(ValueError, "not in staged evidence"):
            standard.check_test(self.api, PREFIX, self.policy, [url.upper()[:-1] + "2"], check)
        self.assertEqual(self.api.writes, [])

    def test_matching_pr_metadata_with_different_tree_rejected(self):
        original = self.api.request
        def request(method, path, body=None):
            result = original(method, path, body)
            if method == "GET" and path == PREFIX + "/git/commits/" + MERGE:
                return {**result, "tree":{"sha":BASE}}
            return result
        self.api.request = request
        with self.assertRaisesRegex(ValueError, "differs from exact merge preview"):
            standard.evaluate(self.api, REPO, self.policy)
        self.assertEqual(self.api.writes, [])

    def test_missing_preview_tree_rejected(self):
        original = self.api.request
        def request(method, path, body=None):
            result = original(method, path, body)
            if method == "GET" and path == PREFIX + "/git/commits/" + MERGE:
                return {k:v for k,v in result.items() if k != "tree"}
            return result
        self.api.request = request
        with self.assertRaises(ValueError):
            standard.evaluate(self.api, REPO, self.policy)
        self.assertEqual(self.api.writes, [])

    def test_exact_preview_run_without_pr_association_accepted(self):
        self.api.run.update(head_sha=MERGE, pull_requests=[])
        self.assertEqual(standard.evaluate(self.api, REPO, self.policy)["status"],"review_required")
        self.assertEqual(self.api.writes, [])

    def test_stale_run_rejected(self):
        self.api.run["run_attempt"]=2
        with self.assertRaisesRegex(ValueError,"stale"):
            standard.evaluate(self.api,REPO,self.policy)

    def test_wrong_pr_rejected(self):
        self.api.run["pull_requests"][0]["number"]=9
        with self.assertRaisesRegex(ValueError,"association"):
            standard.evaluate(self.api,REPO,self.policy)

    def test_skipped_step_rejected(self):
        self.api.jobs[0]["steps"][0]["conclusion"]="skipped"
        with self.assertRaisesRegex(ValueError,"step"):
            standard.evaluate(self.api,REPO,self.policy)

    def test_incomplete_scope_rejected(self):
        self.policy["issues"].pop()
        with self.assertRaisesRegex(ValueError,"all staged"):
            standard.evaluate(self.api,REPO,self.policy)

    def test_stale_candidate_rejected(self):
        self.api.pr["head"]["sha"]=SOURCE
        with self.assertRaisesRegex(ValueError,"stale"):
            standard.evaluate(self.api,REPO,self.policy)

    def test_private_target_refused(self):
        self.api.request=lambda method,path,body=None: {"id":42,"private":True}
        with self.assertRaisesRegex(ValueError,"public target"):
            standard.evaluate(self.api,REPO,self.policy)


    def test_head_only_run_without_base_association_rejected(self):
        self.api.run["pull_requests"]=[]
        with self.assertRaisesRegex(ValueError,"association"):
            standard.evaluate(self.api,REPO,self.policy)

    def test_legacy_unpinned_stage_requires_refresh(self):
        self.state["handoff"]["history"][0]["handoff"].pop("integration_base_sha")
        self.state["handoff"]["history"][0]["handoff"].pop("integration_merge_sha")
        with self.assertRaisesRegex(ValueError,"unpinned"):
            standard.evaluate(self.api,REPO,self.policy)


    def test_unrelated_ledger_revision_requires_repin_not_new_run(self):
        before=copy.deepcopy(self.state["handoff"]["history"])
        self.assertEqual(standard.evaluate(self.api,REPO,self.policy)["status"],"review_required")
        self.state["ledger"]["issues"].append({"issue":249,"version":"v1.0.6.3",
                                               "state":"blocked","acceptance":["Other work"]})
        new_ref="2"*40
        self.state["ref"]=new_ref
        self.api.refs["Version-Issues-Hub"]=new_ref
        # The old policy is still pinned to the old installed revision.
        with self.assertRaisesRegex(ValueError,"Installed state advanced"):
            standard.evaluate(self.api,REPO,self.policy)
        self.policy["installed_sha"]=new_ref
        self.assertEqual(standard.evaluate(self.api,REPO,self.policy)["status"],"review_required")
        self.assertEqual(self.state["handoff"]["history"],before)
        self.assertEqual(self.api.writes,[])

    def test_rerun_during_standard_job_inspection_rejected(self):
        original = self.api.request
        reads=0
        def delayed(method,path,body=None):
            nonlocal reads
            result=original(method,path,body)
            if "/jobs?" in path:
                reads+=1
                if reads==2:
                    self.api.run["run_attempt"]=2
            return result
        self.api.request=delayed
        with self.assertRaisesRegex(ValueError,"stale"):
            standard.evaluate(self.api,REPO,self.policy)
        self.assertEqual(reads,2)
        self.assertEqual(self.api.writes,[])

    def test_earlier_standard_run_changes_during_later_mapping(self):
        self.policy["issues"][1]["criteria"][0]["checks"][0]["run"]=125
        self.state["handoff"]["history"][1]["handoff"]["evidence"]=[
            self.state["handoff"]["history"][1]["handoff"]["evidence"][0].replace("/123/","/125/")]
        original=self.api.request
        later={**self.api.run,"id":125}
        def request(method,path,body=None):
            if "/actions/runs/125" in path:
                if "/jobs?" in path:
                    self.api.run["run_attempt"]=2
                    return {"total_count":len(self.api.jobs),"jobs":self.api.jobs}
                return later
            return original(method,path,body)
        self.api.request=request
        with self.assertRaisesRegex(ValueError,"stale"):
            standard.evaluate(self.api,REPO,self.policy)
        self.assertEqual(self.api.writes,[])
class BoundedMatrixTests(unittest.TestCase):
    def setUp(self):
        from tools import session
        self.digest = session.closure_digest
        self.check = {"run": 7, "attempt": 1, "workflow_id": 9,
                      "job_name": "bounded plan", "steps": ["verify supported scope"], "checkout_sha": HEAD}
        self.row = {"ordinal": 1, "text": "Original requirement",
                    "criterion_sha256": self.digest({"ordinal": 1, "text": "Original requirement"}),
                    "evidence_status": "PASSED", "disposition": "SATISFIED",
                    "deferrable": False, "supported_scope": "ordinary behavior",
                    "evidence": [self.check], "residuals": []}

    def test_preserves_duplicate_text_by_ordinal(self):
        second = dict(self.row, ordinal=2,
                      criterion_sha256=self.digest({"ordinal": 2, "text": self.row["text"]}))
        standard.validate_bounded_matrix([self.row, second], [self.row["text"]] * 2)
        with self.assertRaises(ValueError):
            standard.validate_bounded_matrix([second, self.row], [self.row["text"]] * 2)

    def test_owner_disposition_cannot_turn_failure_into_pass(self):
        for status in ("FAILED", "PARTIAL", "BLOCKED", "NOT_RUN"):
            with self.subTest(status=status), self.assertRaises(ValueError):
                standard.validate_bounded_matrix([dict(self.row, evidence_status=status)],
                                                 [self.row["text"]])

    def test_unknown_fields_omissions_and_non_integer_ordinals_refuse(self):
        for matrix in ([], [dict(self.row, ordinal=True)], [dict(self.row, waived=True)],
                       [dict(self.row, text="Edited")], [dict(self.row, evidence=[])]):
            with self.subTest(matrix=matrix), self.assertRaises(ValueError):
                standard.validate_bounded_matrix(matrix, [self.row["text"]])

    def test_schedule_hq_exact_staged_archive_has_no_modern_preview_pins(self):
        # Read-only snapshot of the adopter at 61e1af0f1261efa990d09309d961b00ea1e778bb.
        # Only this original archive occurrence is projected into the fixture.
        fixture = {'archive': {'decision': 'Owner explicitly authorizes staging only under '
                                 'SHQ-R0-004-STAGE-001 Revision 1 for exact candidate '
                                 '5b3c8de58c558f37cf4b5caffb0640b99c058f68. Accepted '
                                 'bounded legacy offline scope and all deferrals in '
                                 'https://github.com/vixttha/schedule-HQ/issues/6#issuecomment-7350795608 '
                                 'and '
                                 'https://github.com/vixttha/schedule-HQ/issues/6#issuecomment-7351849706. '
                                 'All 12 original acceptance criteria, four exact '
                                 'evidence attempts, prior history, unresolved '
                                 'P04/P06/P07/P08/P09/P11/P12 and residual '
                                 'P01\u2013P03/P05/P10 obligations, incident INC-01\u201311 and '
                                 'P04\u201312, #8/#9 requirements and frozen 105 requirements '
                                 'preserved. Standard integration BLOCKED: native '
                                 'Standard requires successful exact-criterion PR '
                                 'evidence for every original criterion and has no '
                                 'per-criterion deferral mechanism. No unsupported '
                                 'success or policy mapping asserted. Staging releases '
                                 'cooperative active slot only; no integration, main '
                                 'merge, release, issue closure, new version claim, '
                                 'activation, advanced qualification or implementation '
                                 'authorized. Stop after exact staged readback.',
                     'disposition': 'staged',
                     'handoff': {'candidate_sha': '5b3c8de58c558f37cf4b5caffb0640b99c058f68',
                                 'evidence': ['https://github.com/vixttha/schedule-HQ/actions/runs/46885726469/attempts/1',
                                              'https://github.com/vixttha/schedule-HQ/actions/runs/46885726419/attempts/1',
                                              'https://github.com/vixttha/schedule-HQ/actions/runs/46885738649/attempts/1',
                                              'https://github.com/vixttha/schedule-HQ/actions/runs/46885738735/attempts/1'],
                                 'fix_sha': '5b3c8de58c558f37cf4b5caffb0640b99c058f68',
                                 'issue': 6,
                                 'next_action': 'Same-agent Internal Auditor accepts '
                                                'bounded offline P01\u2013P03 candidate for '
                                                'owner review: 14/14 ordinary source/PR '
                                                'jobs, 130 tests per OS per scope, 34 '
                                                'schema cases per scope, all 161 '
                                                'historical rollback methods per OS per '
                                                'scope. Six paths only; 79 old blobs '
                                                'unchanged, 11 unrelated refs unchanged, '
                                                'historical VIB handoff and acceptance '
                                                'intact; five adopter schedules still '
                                                'disabled. No live adapter, exclusive '
                                                'writer/shared storage, actual delivery '
                                                'or independent qualification; CodeRabbit '
                                                'draft not reviewed. Stop before P04, '
                                                'fixture activation or integration. Issue '
                                                '#6 remains in progress; PR #7 remains '
                                                'draft.',
                                 'phase': 'Head',
                                 'pull_request': 7,
                                 'version': 'v0.0.0.4'},
                     'merged_sha': None},
         'row': {'acceptance': ['Simple repository installation',
                                'Generate five configured task prompts',
                                'Repository/timezone/schedule configuration',
                                'Authorized test-repository installation',
                                'Actual read-only scheduled execution',
                                'Same-conversation reporting',
                                'Actual duplicate suppression',
                                'Permission and unavailable capabilities',
                                'Pause/resume/interruption/recovery',
                                'Uninstall and rollback',
                                'Privacy/security qualification',
                                'Genuine independent adoption trial'],
                 'issue': 6,
                 'state': 'staged',
                 'version': 'v0.0.0.4'}}
        row, archive = fixture["row"], fixture["archive"]
        self.assertEqual(len(row["acceptance"]), 12)
        self.assertEqual(self.digest(row["acceptance"]),
                         "9151a8f00b0c786866a730f045b3bb0ee6988353aa9ab00e36bcd498d1a6bc82")
        self.assertEqual(len(archive["handoff"]["evidence"]), 4)
        self.assertEqual(self.digest(archive),
                         "7e8517b46147bbb6cfb9d2ed18d76467610f311612fe6b6dd92c0218788d6c73")
        state = {"ref": "61e1af0f1261efa990d09309d961b00ea1e778bb", "bounded_supported": True,
                 "manifest": {"target_repository_id": 42, "source_sha": SOURCE, "product_branch": "main"},
                 "ledger": {"repository": "vixttha/schedule-HQ", "issues": [row]},
                 "handoff": {"schema_version": 1, "active": None, "history": [archive]}}
        policy = {"issue": 6, "repository": state["ledger"]["repository"], "installed_sha": state["ref"],
                  "repository_id": 42, "source_sha": SOURCE, "product_branch": "main", "version": row["version"],
                  "archive_index": 0, "archive_sha256": self.digest(archive),
                  "fix_sha": archive["handoff"]["fix_sha"], "head_sha": archive["handoff"]["candidate_sha"],
                  "pull_request": 7, "base_sha": BASE, "merge_sha": MERGE}
        with self.assertRaisesRegex(ValueError, "archive or revision identity differs"):
            standard.bounded_staged_basis(state, policy)
