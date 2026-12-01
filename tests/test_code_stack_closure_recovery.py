"""Issue 116: fixed incident profile; never mutate a live repository."""
import copy
import time
import unittest
from unittest.mock import patch
from tools import standard, session, lifecycle, install

class IncidentPolicyTests(unittest.TestCase):
    def policy(self):
        p={"binding":{"state":"exact"}}
        now=int(time.time())
        p["approval"]={"policy_sha256":session.closure_digest(p),"owner_decision":"reviewed",
                       "approved_at":now-1,"expires_at":now+60}
        return p

    def test_approval_requires_exact_digest_and_expiry(self):
        p=self.policy()
        self.assertEqual(standard.incident_approval(p),"reviewed")
        for changed in ("digest","expiry","binding","missing"):
            q=copy.deepcopy(p)
            if changed=="digest": q["approval"]["policy_sha256"]="0"*64
            if changed=="expiry": q["approval"]["expires_at"]=0
            if changed=="binding": q["binding"]["state"]="other"
            if changed=="missing": del q["approval"]
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                standard.incident_approval(q)

    def test_ordinary_standard_still_refuses_empty_checks(self):
        p={"schema_version":1,"repository":standard.INCIDENT_REPOSITORY,"repository_id":standard.INCIDENT_ID,
           "product_branch":"main","source_sha":"1"*40,"installed_sha":"2"*40,"pull_request":2,
           "head_sha":standard.INCIDENT_HEAD,"base_sha":standard.INCIDENT_BASE,"merge_sha":standard.INCIDENT_MERGE,
           "issues":[{"issue":1,"version":"v0.0.3.1","fix_sha":standard.INCIDENT_HEAD,
                      "criteria":[{"text":"criterion","checks":[]}]}]}
        with self.assertRaisesRegex(ValueError,"Missing checks"):
            standard.validate_policy(p)

    def test_wrong_repository_rejected_before_remote_read(self):
        class NoRead:
            def request(self,*args): raise AssertionError("unexpected read")
        state={"manifest":{"target_repository":"example/other","target_repository_id":42,
                 "product_branch":"main","enforcement":"disabled"},"product_sha":standard.INCIDENT_MERGE,
                 "handoff":{"schema_version":1},"prefix":"/repos/example/other"}
        with self.assertRaisesRegex(ValueError,"target differs"):
            standard.incident_state(NoRead(),state)

    def test_active_upgrade_policy_binds_state(self):
        p=self.policy()
        lifecycle.check_code_stack_head_policy(p,{"state":"exact"})
        with self.assertRaisesRegex(ValueError,"binding required"):
            lifecycle.check_code_stack_head_policy(p,{"state":"changed"})

    def test_active_upgrade_mode_never_combines_with_other_modes(self):
        for kw in ({"preserve_staged":True},{"preserve_deferred":True}):
            with self.assertRaisesRegex(ValueError,"separate explicit mode"):
                lifecycle.upgrade(None,"example/product","1"*40,"2"*40,preserve_active_head=True,**kw)

    def test_wrong_premerge_scope_rejected_before_remote_reads(self):
        for pre in ({},{"run":standard.INCIDENT_PRE,"attempt":2,"preview_sha":standard.INCIDENT_PREVIEW,"jobs":[]}):
            with self.assertRaises(ValueError):
                standard.incident_premerge(None,"/repos/unused",{"premerge":pre})

    def test_original_criteria_and_automated_boundary(self):
        self.assertEqual(len(standard.INCIDENT_CRITERIA),24)
        self.assertEqual(len(standard.INCIDENT_TYPES),24)
        self.assertTrue({3,21,22,24}.issubset(standard.INCIDENT_AUTOMATED))
        self.assertNotIn(23,standard.INCIDENT_AUTOMATED)
