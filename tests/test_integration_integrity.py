"""Regression reproductions for stranded product integration (#96)."""
import copy
import json
import unittest

from tools import session
from test_session import Fake, state, bounded_deferral, FIX, CANDIDATE, RUN, NEXT


class IntegrationIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.api = Fake()
        self.state = state()

    def reach_head(self):
        self.state["ledger"], self.state["handoff"] = session.claim(
            self.api, self.state, 247, ["test"], "Fix")
        for kwargs in (dict(fix=FIX, candidate=CANDIDATE, pr=8),
                       dict(evidence=[RUN]), {}):
            self.state["ledger"], self.state["handoff"] = session.advance(
                self.api, self.state, "next", **kwargs)

    def test_independent_phase_model_agrees_with_planning_and_publication(self):
        # The expected phase sequence is the workflow contract, independent of
        # the active records constructed by the production planner.
        contract = (
            ("Worker", "Validate", {"fix": FIX, "candidate": CANDIDATE, "pr": 8}),
            ("Validate", "Internal Auditor", {"evidence": [RUN]}),
            ("Internal Auditor", "Head", {}),
        )
        self.state["ledger"], self.state["handoff"] = session.claim(
            self.api, self.state, 247, ["test"], "Implement")
        for before, after, inputs in contract:
            with self.subTest(before=before, after=after):
                self.assertEqual(self.state["handoff"]["active"]["phase"], before)
                ledger, handoff = session.advance(self.api, self.state, "Advance", **inputs)
                self.assertEqual(handoff["active"]["phase"], after)
                self.assertEqual(ledger, self.state["ledger"])
                self.assertEqual(handoff["history"], self.state["handoff"]["history"])
                self.assertEqual(session.save(self.api, self.state, ledger, handoff, issue=247)["status"],
                                 "planned")
                if before == "Worker":
                    # Construct a structurally valid later phase via the public
                    # planner, then check it cannot be published from Worker.
                    _, skipped = session.advance(
                        self.api, {**self.state, "ledger": ledger, "handoff": handoff},
                        "Verify", evidence=[RUN])
                    for apply in (False, True):
                        with self.assertRaisesRegex(ValueError, "Invalid active phase transition"):
                            session.save(self.api, self.state, ledger, skipped, apply=apply, issue=247)
                self.state.update(ledger=ledger, handoff=handoff)
        self.assertEqual(self.api.writes, [])

    def test_claim_and_block_publication_replay_their_own_planners(self):
        initial = copy.deepcopy(self.state)
        worker = session.claim(self.api, initial, 247, ["test"], "Implement")
        self.state.update(ledger=worker[0], handoff=worker[1])
        head = session.advance(self.api, self.state, "Owner review", return_to_head=True)
        with self.assertRaisesRegex(ValueError, "planned claim"):
            session.save(self.api, initial, *head, issue=247)

        reviewed = {**self.state, "ledger": head[0], "handoff": head[1]}
        blocked = session.finish(self.api, reviewed, "blocked", "Owner holds")
        for apply in (False, True):
            with self.assertRaisesRegex(ValueError, "Return to Head"):
                session.save(self.api, self.state, *blocked, apply=apply, issue=247)
        self.assertEqual(session.save(self.api, reviewed, *blocked, issue=247)["status"], "planned")
        self.assertEqual(self.api.writes, [])

    def test_unbounded_deferred_work_preserves_history_without_blocking_unrelated_claim(self):
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", "Engineering complete, integration later")
        before = copy.deepcopy(self.state)
        ledger, handoff = session.claim(self.api, self.state, 248, ["test second"], "New work")
        self.assertEqual(ledger["issues"][:-1], before["ledger"]["issues"])
        self.assertEqual(handoff["history"], before["handoff"]["history"])
        self.assertEqual(handoff["active"]["issue"], 248)
        self.assertEqual(session.save(self.api, self.state, ledger, handoff, issue=248)["status"], "planned")
        self.assertEqual(self.state, before)
        self.assertEqual(self.api.writes, [])

    def test_unbounded_staged_work_preserves_history_without_blocking_unrelated_claim(self):
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", "Owner stages")
        before = copy.deepcopy(self.state)
        ledger, handoff = session.claim(self.api, self.state, 248, ["test second"], "New work")
        self.assertEqual(ledger["issues"][:-1], before["ledger"]["issues"])
        self.assertEqual(handoff["history"], before["handoff"]["history"])
        self.assertEqual(handoff["active"]["issue"], 248)
        self.assertEqual(session.save(self.api, self.state, ledger, handoff, issue=248)["status"], "planned")
        self.assertEqual(self.state, before)
        self.assertEqual(self.api.writes, [])

    def test_ordinary_claim_publishes_with_ten_unrelated_obligations(self):
        from unittest.mock import patch

        for number in range(237, 247):
            self.state["ledger"], self.state["handoff"] = session.claim(
                self.api, self.state, number, ["original criterion"], "Prepare prior work")
            if number == 246:
                for inputs in (dict(fix=FIX, candidate=CANDIDATE, pr=8),
                               dict(evidence=[RUN]), {}):
                    self.state["ledger"], self.state["handoff"] = session.advance(
                        self.api, self.state, "Advance", **inputs)
                disposition = "staged"
            else:
                self.state["ledger"], self.state["handoff"] = session.advance(
                    self.api, self.state, "Review", return_to_head=True)
                disposition = "deferred"
            self.state["ledger"], self.state["handoff"] = session.finish(
                self.api, self.state, disposition, "Preserve prior obligation")

        before = copy.deepcopy(self.state)
        debt = session.unresolved_integration_debt(before)
        self.assertEqual(len(debt), 10)
        request = self.api.request

        def selected_issue_only(method, path, body=None):
            if method == "GET":
                if "/issues/" in path:
                    self.assertTrue(path.endswith("/issues/247"), path)
                self.assertNotIn("/pulls/", path)
                self.assertNotIn("/actions/runs/", path)
            return request(method, path, body)

        with patch.object(self.api, "request", side_effect=selected_issue_only):
            plan = session.recovery_plan(self.api, self.state, 247)
            self.assertEqual(plan["recovery_status"], "head_scope_required")
            ledger, handoff = session.claim(self.api, self.state, 247, ["new criterion"], "New work")
            result = session.save(self.api, self.state, ledger, handoff, apply=True, issue=247)

        self.assertEqual(result["installed_sha"], NEXT)
        self.assertEqual([method for method, _, _ in self.api.writes], ["POST", "POST", "PATCH"])
        published = {blob["path"]: json.loads(blob["content"])
                     for blob in self.api.writes[0][2]["tree"]}
        self.assertEqual(published[session.LEDGER], ledger)
        self.assertEqual(published[session.HANDOFF], handoff)
        self.assertEqual(ledger["issues"][:-1], before["ledger"]["issues"])
        self.assertEqual(handoff["history"], before["handoff"]["history"])
        self.assertEqual(handoff["active"]["issue"], 247)
        self.assertEqual(session.unresolved_integration_debt(
            {**before, "ledger": ledger, "handoff": handoff}), debt)
        self.assertEqual(self.state, before)

    def test_same_deferred_issue_can_be_recovered(self):
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", "Engineering complete, integration later")
        ledger, handoff = session.claim(
            self.api, self.state, 247, ["test"], "Reconcile original issue")
        self.assertEqual(handoff["active"]["issue"], 247)
        self.assertEqual(ledger["issues"][0]["version"], "v1.0.6.1")
        self.assertEqual(handoff["history"], self.state["handoff"]["history"])

    def test_recovery_sequence_preserves_unrelated_deferral_authority(self):
        from unittest.mock import patch

        self.reach_head()
        decision = bounded_deferral(self.state, self.api, 248)
        expires = json.loads(decision[len(session.DEFERRAL_DECISION):])["expires_at"]
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", decision, deferral_approved=True)
        self.state["ledger"], self.state["handoff"] = session.claim(
            self.api, self.state, 248, ["second obligation"], "Approved next issue")
        self.state["ledger"], self.state["handoff"] = session.advance(
            self.api, self.state, "Owner review", return_to_head=True)
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", "Preserve second issue for recovery")

        before = copy.deepcopy(self.state)
        with patch.object(session.time, "time", return_value=expires - 1):
            proposed = session.claim(
                self.api, self.state, 248, ["second obligation"], "Resume second issue")
            self.assertEqual(proposed[1]["history"], before["handoff"]["history"])
            self.assertEqual(session.save(self.api, self.state, *proposed, issue=248)["status"],
                             "planned")

        with patch.object(session.time, "time", return_value=expires):
            # The old receipt is still expired for explicit legacy review,
            # but expiry cannot block independent ordinary work.
            with self.assertRaisesRegex(ValueError, "deferral expired"):
                session.require_integration_debt_clear(self.api, self.state, 248)
            self.assertEqual(session.claim(self.api, self.state, 248, ["second obligation"],
                                           "Resume second issue"), proposed)
            self.assertEqual(session.save(self.api, self.state, *proposed, issue=248)["status"], "planned")
            self.assertEqual(session.recovery_plan(self.api, self.state, 248)["recovery_status"],
                             "head_scope_required")

        self.assertEqual(self.state, before)
        self.assertEqual(self.api.writes, [])

    def test_owner_recovery_only_claim_breaks_expired_two_issue_cycle(self):
        from unittest.mock import patch
        self.state["product_sha"] = self.api.product
        self.state["ledger"], self.state["handoff"] = session.claim(
            self.api, self.state, 247, ["first"], "First")
        self.state["ledger"], self.state["handoff"] = session.advance(
            self.api, self.state, "Review", return_to_head=True)
        decision = bounded_deferral(self.state, self.api, 248)
        expires = json.loads(decision[len(session.DEFERRAL_DECISION):])["expires_at"]
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", decision, deferral_approved=True)
        self.state["ledger"], self.state["handoff"] = session.claim(
            self.api, self.state, 248, ["second"], "Second")
        self.state["ledger"], self.state["handoff"] = session.advance(
            self.api, self.state, "Review", return_to_head=True)
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", "Unbounded second obligation")
        before = copy.deepcopy(self.state)
        with patch.object(session.time, "time", return_value=expires):
            for number in (247, 248, 249):
                ledger, handoff = session.claim(self.api, self.state, number,
                                                ["third"] if number == 249 else [], "Ordinary claim")
                self.assertEqual(handoff["active"]["issue"], number)
                self.assertEqual(handoff["history"], before["handoff"]["history"])
                self.assertEqual(session.save(self.api, self.state, ledger, handoff, issue=number)["status"], "planned")
            for number in (247, 248):
                binding = session.recovery_claim_binding(self.state, number)
                policy = {**binding, "approved_at": expires, "expires_at": expires + 60,
                          "reason": "Resolve existing obligation only"}
                with self.assertRaisesRegex(ValueError, "Explicit owner approval"):
                    session.claim(self.api, self.state, number, [], "Recover", recovery_policy=policy)
                proposed = session.claim(self.api, self.state, number, [], "Recover",
                                         recovery_policy=policy, recovery_approved=True)
                self.assertEqual(proposed[1]["history"], before["handoff"]["history"])
                self.assertEqual(proposed[1]["active"]["issue"], number)
                self.assertEqual(proposed[1]["active"]["version"], binding["version"])
                for row in before["ledger"]["issues"]:
                    if row["issue"] != number:
                        self.assertIn(row, proposed[0]["issues"])
                with self.assertRaises(ValueError):
                    session.save(self.api, self.state, *proposed, issue=number)
                with self.assertRaisesRegex(ValueError, "Explicit owner approval"):
                    session.save(self.api, self.state, *proposed, issue=number, policy=policy)
                self.assertEqual(session.save(self.api, self.state, *proposed, issue=number,
                    policy=policy, recovery_approved=True)["status"], "planned")
                for bad in ({**policy, "issue": 249}, {**policy, "state_sha256": "0"*64},
                            {**policy, "expires_at": expires}, {**policy, "installed_sha": "0"*40}):
                    with self.assertRaises(ValueError):
                        session.claim(self.api, self.state, number, [], "Recover",
                            recovery_policy=bad, recovery_approved=True)
                with self.assertRaises(ValueError):
                    session.claim(self.api, self.state, 249, [], "Unrelated",
                        recovery_policy=policy, recovery_approved=True)
                with self.assertRaises(ValueError):
                    session.claim(self.api, self.state, number, ["changed criteria"], "Recover",
                        recovery_policy=policy, recovery_approved=True)
                resumed = {**self.state, "ledger": proposed[0], "handoff": proposed[1]}
                with self.assertRaises(ValueError):
                    session.claim(self.api, resumed, 249, [], "New work")
                # A ticket sink can outlast authorization. No ref publication.
                def expire(_ticket):
                    clock.return_value = expires + 60
                with patch.object(session.time, "time", return_value=expires) as clock:
                    with self.assertRaisesRegex(ValueError, "Recovery-only claim authorization expired"):
                        session.save(self.api, self.state, *proposed, True, issue=number,
                            policy=policy, recovery_approved=True, operation_id="a"*64,
                            on_recovery_ticket=expire)
                self.assertFalse(any(w[0] == "PATCH" for w in self.api.writes))
                # Successful non-force publication on a fresh simulated API.
                published_api = Fake()
                published_api.product = self.api.product
                result = session.save(published_api, self.state, *proposed, True, issue=number,
                    policy=policy, recovery_approved=True)
                self.assertEqual(result["installed_sha"], NEXT)
                self.assertEqual([w[0] for w in published_api.writes], ["POST", "POST", "PATCH"])
                blobs = {b["path"]: json.loads(b["content"]) for b in published_api.writes[0][2]["tree"]}
                self.assertEqual(blobs[session.LEDGER], proposed[0])
                self.assertEqual(blobs[session.HANDOFF], proposed[1])
                self.assertEqual(blobs[session.HANDOFF]["history"], before["handoff"]["history"])
            self.assertEqual(self.state, before)
            with self.assertRaises(ValueError):
                session.recovery_claim_binding(self.state, 249)

    def test_debt_first_advisory_prioritizes_existing_recovery_without_authorizing(self):
        from unittest.mock import patch
        self.state["product_sha"] = self.api.product
        self.state["ledger"], self.state["handoff"] = session.claim(
            self.api, self.state, 247, ["first"], "First")
        self.state["ledger"], self.state["handoff"] = session.advance(
            self.api, self.state, "Review", return_to_head=True)
        decision = bounded_deferral(self.state, self.api, 248)
        expires = json.loads(decision[len(session.DEFERRAL_DECISION):])["expires_at"]
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", decision, deferral_approved=True)
        self.state["ledger"], self.state["handoff"] = session.claim(
            self.api, self.state, 248, ["second"], "Second")
        self.state["ledger"], self.state["handoff"] = session.advance(
            self.api, self.state, "Review", return_to_head=True)
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", "Unbounded second")
        before = copy.deepcopy(self.state)
        with patch.object(session.time, "time", return_value=expires):
            for requested in (None, 249):
                plan = session.recovery_plan(self.api, self.state, requested)
                if requested is None:
                    queue = plan["debt_first"]
                    self.assertIsNotNone(queue)
                else:
                    self.assertIsNone(plan["debt_first"])
                    self.assertEqual(plan["recovery_status"], "head_scope_required")
                    queue = session.debt_first_plan(self.api, self.state,
                                                    session.unresolved_integration_debt(self.state))
                self.assertEqual(queue["recommended_issue"], 247)
                self.assertEqual([x["issue"] for x in queue["queue"]], [247, 248])
                self.assertEqual(queue["queue"][0]["recovery_claim_binding"],
                                 session.recovery_claim_binding(self.state, 247))
                self.assertTrue(plan["owner_decision_required"])
                self.assertTrue(plan["read_only"])
            ledger, handoff = session.claim(self.api, self.state, 249, ["third"], "Unrelated")
            self.assertEqual(handoff["history"], before["handoff"]["history"])
            self.assertEqual(session.save(self.api, self.state, ledger, handoff, issue=249)["status"], "planned")
            original = self.api.request
            def closed(method, path, body=None):
                result = original(method, path, body)
                if method == "GET" and path.endswith("/issues/247"):
                    return {**result, "state": "closed"}
                return result
            with patch.object(self.api, "request", side_effect=closed):
                queue = session.recovery_plan(self.api, self.state)["debt_first"]
                self.assertEqual(queue["recommended_issue"], 248)
                self.assertEqual(queue["queue"][0]["action"], "owner_reconcile_closed_issue")
                self.assertIsNone(queue["queue"][0]["recovery_claim_binding"])
            def moved(method, path, body=None):
                result = original(method, path, body)
                if method == "GET" and path.endswith("/issues/248"):
                    self.api.product = NEXT
                return result
            with patch.object(self.api, "request", side_effect=moved):
                with self.assertRaisesRegex(ValueError, "Product state advanced"):
                    session.recovery_plan(self.api, self.state)
            self.api.product = before["product_sha"]
            with patch.object(session, "require_product_lineage", side_effect=ValueError("stale lineage")):
                plan = session.recovery_plan(self.api, self.state)
                self.assertEqual(plan["recovery_status"], "product_lineage_reconciliation_required")
                self.assertIsNone(plan["debt_first"])
            binding = session.recovery_claim_binding(self.state, 247)
            policy = {**binding, "approved_at": expires, "expires_at": expires + 60,
                      "reason": "Recover oldest obligation"}
            with self.assertRaises(ValueError):
                session.claim(self.api, self.state, 247, [], "Recover", recovery_policy=policy)
            ledger, handoff = session.claim(self.api, self.state, 247, [], "Recover",
                                           recovery_policy=policy, recovery_approved=True)
            active = {**self.state, "ledger": ledger, "handoff": handoff}
            self.assertEqual(session.debt_first_plan(self.api, active,
                session.unresolved_integration_debt(active))["status"], "existing_lane_or_closure")
            with patch.object(session, "pending_closure", return_value={"status": "executing"}):
                self.assertEqual(session.debt_first_plan(self.api, self.state,
                    session.unresolved_integration_debt(self.state))["status"], "existing_lane_or_closure")
        self.assertEqual(self.state, before)
        self.assertEqual(self.api.writes, [])

    def test_prior_line_staged_debt_is_reconciliation_only(self):
        self.reach_head()
        decision = bounded_deferral(self.state, self.api, 248)
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", decision, deferral_approved=True)
        self.state["ledger"], self.state["handoff"] = session.claim(
            self.api, self.state, 248, ["second"], "Second")
        self.state["ledger"], self.state["handoff"] = session.advance(
            self.api, self.state, "Review", return_to_head=True)
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", "Unbounded second")
        self.state["manifest"]["baseline_version"] = "v1.0.7"
        before = copy.deepcopy(self.state)
        queue = session.debt_first_plan(self.api, self.state,
            session.unresolved_integration_debt(self.state))
        self.assertEqual(queue["queue"][0]["action"], "owner_reconcile_prior_line_staged")
        self.assertIsNone(queue["queue"][0]["recovery_claim_binding"])
        self.assertEqual(queue["recommended_issue"], 248)
        with self.assertRaisesRegex(ValueError, "Staged prior-line issue"):
            session.recovery_claim_binding(self.state, 247)
        self.assertEqual(self.state, before)
        self.assertEqual(self.api.writes, [])

    def test_explicit_bounded_staging_authorizes_only_named_next_issue(self):
        self.reach_head()
        decision = bounded_deferral(self.state, self.api, 248)
        with self.assertRaisesRegex(ValueError, "owner approval"):
            session.finish(self.api, self.state, "staged", decision)
        ledger, handoff = session.finish(self.api, self.state, "staged", decision,
                                         deferral_approved=True)
        with self.assertRaisesRegex(ValueError, "owner approval"):
            session.save(self.api, self.state, ledger, handoff, issue=247)
        self.assertEqual(session.save(self.api, self.state, ledger, handoff, issue=247,
                                      deferral_approved=True)["status"], "planned")
        self.state.update(ledger=ledger, handoff=handoff)
        with self.assertRaisesRegex(ValueError, "(?i)integration debt"):
            session.require_integration_debt_clear(self.api, self.state, 249)
        other_ledger, other_handoff = session.claim(self.api, self.state, 249, ["other"], "Unrelated")
        self.assertEqual(other_handoff["history"], handoff["history"])
        self.assertEqual(session.save(self.api, self.state, other_ledger, other_handoff, issue=249)["status"], "planned")
        ledger, handoff = session.claim(self.api, self.state, 248, ["next"], "Approved")
        self.assertEqual(handoff["active"]["issue"], 248)
        self.assertEqual(session.save(self.api, self.state, ledger, handoff, issue=248)["status"],
                         "planned")
        self.assertEqual(self.api.writes, [])

    def test_expired_changed_target_and_stale_lease_refused(self):
        self.reach_head()
        decision = bounded_deferral(self.state, self.api, 248)
        policy = json.loads(decision[len(session.DEFERRAL_DECISION):])
        policy["approved_at"] -= 7200
        policy["expires_at"] -= 7200
        with self.assertRaisesRegex(ValueError, "expired"):
            session.finish(self.api, self.state, "staged",
                session.DEFERRAL_DECISION + json.dumps(policy), deferral_approved=True)
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", decision, deferral_approved=True)
        from test_session import BASE
        self.state["manifest"]["product_baseline_sha"] = BASE
        self.state["product_sha"] = self.api.product
        self.api.product = NEXT
        with self.assertRaisesRegex(ValueError, "lineage target advanced"):
            session.claim(self.api, self.state, 248, ["next"], "New work")
        self.api.ref = NEXT
        with self.assertRaisesRegex(ValueError, "advanced"):
            session.claim(self.api, self.state, 248, ["next"], "New work")
        self.assertEqual(self.api.writes, [])

    def test_direct_publication_cannot_bypass_claim_guard(self):
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", "Unbounded legacy decision")
        ledger, handoff = copy.deepcopy(self.state["ledger"]), copy.deepcopy(self.state["handoff"])
        ledger["issues"].append({"issue": 248, "version": "v1.0.6.3",
                                 "state": "in_progress", "acceptance": ["test second"]})
        handoff["active"] = {"issue": 248, "version": "v1.0.6.3", "phase": "Worker",
                             "next_action": "forged", "fix_sha": None, "candidate_sha": None,
                             "pull_request": None, "evidence": []}
        for apply in (False, True):
            with self.assertRaisesRegex(ValueError, "planned claim"):
                session.save(self.api, self.state, ledger, handoff, apply, issue=248)
        self.assertEqual(self.api.writes, [])

    def test_recovery_plan_reports_outstanding_integration_debt(self):
        self.state["product_sha"] = self.api.product
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", "Legacy unbounded decision")
        before = copy.deepcopy(self.state)
        result = session.recovery_plan(self.api, self.state, 248)
        self.assertEqual(result["recovery_status"], "head_scope_required")
        self.assertEqual(result["integration_debt"], [
            {"issue": 247, "version": "v1.0.6.1", "state": "deferred"}])
        self.assertEqual(self.state, before)
        self.assertEqual(self.api.writes, [])

    def test_deferral_rechecks_original_run_attempt(self):
        self.reach_head()
        decision = bounded_deferral(self.state, self.api, 248)
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", decision, deferral_approved=True)
        request = self.api.request
        def current_attempt_only(method, path, body=None):
            result = request(method, path, body)
            if method == "GET" and path.endswith("/actions/runs/123"):
                return {**result, "run_attempt": 2}
            return result
        self.api.request = current_attempt_only
        with self.assertRaises(ValueError):
            session.require_integration_debt_clear(self.api, self.state, 248)
        ledger, handoff = session.claim(self.api, self.state, 248, ["next"], "New work")
        self.assertEqual(handoff["history"], self.state["handoff"]["history"])
        self.assertEqual(session.save(self.api, self.state, ledger, handoff, issue=248)["status"], "planned")
        self.assertEqual(self.api.writes, [])

    def test_blocked_rework_cannot_hide_historical_debt(self):
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", "Legacy debt")
        self.state["ledger"], self.state["handoff"] = session.claim(
            self.api, self.state, 247, ["test"], "Rework")
        self.state["ledger"], self.state["handoff"] = session.advance(
            self.api, self.state, "Blocked", return_to_head=True)
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "blocked", "Unresolved blocker")
        self.assertEqual(session.unresolved_integration_debt(self.state)[0]["issue"],247)
        ledger, handoff = session.claim(self.api, self.state, 248, ["next"], "Unrelated")
        self.assertEqual(session.unresolved_integration_debt({**self.state, "ledger": ledger, "handoff": handoff})[0]["issue"], 247)
        self.assertEqual(handoff["history"], self.state["handoff"]["history"])
        self.assertEqual(self.api.writes, [])

    def test_ledger_only_integration_cannot_erase_debt(self):
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", "Legacy debt")
        ledger, handoff = copy.deepcopy(self.state["ledger"]), copy.deepcopy(self.state["handoff"])
        ledger["issues"][0]["state"] = "integrated"
        for apply in (False, True):
            with self.assertRaisesRegex(ValueError,"exact integration archive"):
                session.save(self.api,self.state,ledger,handoff,apply,issue=247)
        self.assertEqual(self.api.writes, [])

    def test_default_target_mismatch_is_refused(self):
        from tools import install
        meta = {"id":42, "full_name":"example/existing", "default_branch":"trunk"}
        with self.assertRaisesRegex(ValueError,"without owner designation"):
            install.product_target(meta, {"product_branch":"release"})
        self.assertEqual(install.product_target(meta, {"product_branch":"trunk"}),"trunk")
        with self.assertRaisesRegex(ValueError,"collision"):
            install.product_target(meta, {"product_branch":install.BRANCH})

    def test_product_lineage_reset_blocks_claim_and_publication(self):
        from test_session import BASE
        self.state["manifest"]["product_baseline_sha"] = BASE
        self.state["product_sha"] = BASE
        ledger, handoff = session.claim(self.api, self.state, 247, ["test"], "New work")
        self.assertEqual(handoff["active"]["issue"],247)
        self.api.product = NEXT
        for apply in (False, True):
            with self.assertRaisesRegex(ValueError,"lineage target advanced"):
                session.save(self.api,self.state,ledger,handoff,apply,issue=247)
        self.state["product_sha"] = NEXT
        with self.assertRaisesRegex(ValueError,"no longer contains"):
            session.claim(self.api,self.state,247,["test"],"New work")
        self.assertEqual(self.api.writes,[])

    def test_stale_ordinary_claim_and_direct_save_fail_before_writes(self):
        from test_session import BASE
        self.state["manifest"]["product_baseline_sha"] = BASE
        self.state["product_sha"] = BASE
        ledger, handoff = session.claim(self.api, self.state, 247, ["test"], "New work")
        self.api.ref = NEXT
        with self.assertRaisesRegex(session.HandoffStale, "Installed state advanced"):
            session.claim(self.api, self.state, 247, ["test"], "New work")
        for apply in (False, True):
            with self.assertRaisesRegex(session.HandoffStale, "Installed state advanced"):
                session.save(self.api, self.state, ledger, handoff, apply, issue=247)
        self.assertEqual(self.api.writes, [])

    def test_historical_engineering_reconciliation_preserves_original_archive(self):
        from test_session import BASE, PROPOSED, TREE, post_policy
        from unittest.mock import patch
        self.state["ledger"], self.state["handoff"] = session.claim(
            self.api, self.state, 247, ["test"], "Fix")
        self.state["ledger"], self.state["handoff"] = session.advance(
            self.api, self.state, "Head review", return_to_head=True)
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred",
            "Owner-approved engineering completion: PR #8; fix " + FIX +
            "; candidate " + CANDIDATE + "; merge " + NEXT + ".")
        archive = copy.deepcopy(self.state["handoff"]["history"])
        self.api.pr.update(state="closed",merged=True,merge_commit_sha=NEXT)
        self.api.product = NEXT
        review = post_policy(self.state)
        review["issues"][0]["fix_sha"] = FIX
        policy = {"schema_version":1, "outcome":"historical_product_integration",
                  "archive_index":0, "archive_digest":session.closure_digest(archive[0]),
                  "premerge":{"merge_sha":PROPOSED,"evidence":[RUN]}, "review":review}
        original = self.api.request
        def request(method,path,body=None):
            if method == "GET" and path.endswith("/git/commits/"+PROPOSED):
                return {"sha":PROPOSED,"tree":{"sha":TREE},"parents":[{"sha":BASE},{"sha":CANDIDATE}]}
            return original(method,path,body)
        with patch.object(self.api,"request",side_effect=request):
            with self.assertRaisesRegex(ValueError,"digest"):
                session.reconcile(self.api,self.state,247,"Owner integration",
                    policy={**policy,"archive_digest":"0"*64})
            # Matching parent pins and successful runs do not establish tree equality.
            for bad_tree in (None, {}, {"sha":"invalid"}, {"sha":"1"*40}):
                with self.subTest(actual_tree=bad_tree):
                    def wrong_tree(method,path,body=None):
                        result = request(method,path,body)
                        if method == "GET" and path.endswith("/git/commits/"+NEXT):
                            return {**result, "tree":bad_tree}
                        return result
                    with patch.object(self.api,"request",side_effect=wrong_tree):
                        with self.assertRaisesRegex(ValueError,"historical actual merge tree|Historical actual merge tree"):
                            session.reconcile(self.api,self.state,247,"Owner integration",policy=policy)
                    self.assertEqual(self.api.writes,[])
            ledger,handoff = session.reconcile(self.api,self.state,247,"Owner integration",policy=policy)
            self.assertEqual(ledger["issues"][0]["state"],"integrated")
            self.assertEqual(handoff["history"][:-1],archive)
            self.assertEqual(handoff["history"][-1]["handoff"]["fix_sha"],FIX)
            self.assertEqual(handoff["history"][-1]["merged_sha"],NEXT)
            self.assertEqual(session.save(self.api,self.state,ledger,handoff,issue=247,
                                          policy=policy)["status"],"planned")
            # A differing final preview tree must fail, even when run metadata
            # reports the exact preview rather than the branch head.
            preview_reads = [0]
            def changed_preview(method,path,body=None):
                result = request(method,path,body)
                if method == "GET" and path.endswith("/git/commits/"+PROPOSED):
                    preview_reads[0] += 1
                    if preview_reads[0] > 1:
                        return {**result, "tree":{"sha":"1"*40}}
                return result
            with patch.dict(self.api.pre_run, {"head_sha":PROPOSED}):
                with patch.object(self.api,"request",side_effect=changed_preview):
                    with self.assertRaisesRegex(ValueError,"Historical preview tree changed during review"):
                        session.reconcile(self.api,self.state,247,"Owner integration",policy=policy)
            self.assertEqual(preview_reads[0], 2)
            self.assertEqual(self.api.writes,[])
            # Revert only during the second (final) preview review.
            reads = [0]
            def rollback(method,path,body=None):
                result = request(method,path,body)
                if path.endswith("/actions/runs/123/attempts/1"):
                    reads[0] += 1
                    if reads[0] == 2:
                        self.api.product = BASE
                return result
            with patch.object(self.api,"request",side_effect=rollback):
                with self.assertRaises(ValueError):
                    session.reconcile(self.api,self.state,247,"Owner integration",policy=policy)
            self.assertEqual(reads[0], 2)
            self.api.product = NEXT
            def rerun_current_only(method, path, body=None):
                result = request(method, path, body)
                if path.endswith("/actions/runs/123"):
                    return {**result, "run_attempt": 2}
                return result
            with patch.object(self.api, "request", side_effect=rerun_current_only):
                with self.assertRaisesRegex(ValueError, "Run is stale, unsuccessful or unrelated"):
                    session.reconcile(self.api,self.state,247,"Owner integration",policy=policy)
        self.assertEqual(self.api.writes,[])

    def test_direct_integration_cannot_replace_archived_fix(self):
        from test_session import post_policy
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", "Owner stages")
        self.api.pr.update(state="closed", merged=True, merge_commit_sha=NEXT)
        self.api.product = NEXT
        policy = post_policy(self.state)
        ledger, handoff = session.reconcile(self.api, self.state, 247, "Owner integrates", policy=policy)
        self.assertEqual(session.save(self.api,self.state,ledger,handoff,issue=247,policy=policy)["status"],"planned")
        handoff["history"][-1]["handoff"]["fix_sha"] = "1"*40
        for apply in (False, True):
            with self.assertRaisesRegex(ValueError,"preserve original handoff pins"):
                session.save(self.api,self.state,ledger,handoff,apply,issue=247,policy=policy)
        self.assertEqual(self.api.writes, [])

    def test_integration_archive_without_row_transition_refused(self):
        from test_session import post_policy
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", "Owner stages")
        self.api.pr.update(state="closed", merged=True, merge_commit_sha=NEXT)
        self.api.product = NEXT
        policy = post_policy(self.state)
        ledger, handoff = session.reconcile(self.api, self.state, 247, "Owner integrates", policy=policy)
        self.assertEqual(session.save(self.api,self.state,ledger,handoff,issue=247,policy=policy)["status"],"planned")
        ledger["issues"][0]["state"] = "staged"
        for apply in (False, True):
            with self.assertRaisesRegex(ValueError, "matching integrated row transition"):
                session.save(self.api,self.state,ledger,handoff,apply,issue=247,policy=policy)
        self.assertEqual(self.api.writes, [])

    def test_historical_legacy_conflicting_pin_rejected(self):
        from test_session import post_policy, PROPOSED
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred",
            "Owner-approved engineering completion: PR #8; fix " + "1"*40 +
            "; candidate " + CANDIDATE + "; merge " + NEXT + ".")
        archive = self.state["handoff"]["history"][0]
        review = post_policy(self.state)
        review["issues"][0]["fix_sha"] = "1"*40
        policy = {"schema_version":1,"outcome":"historical_product_integration",
                  "archive_index":0,"archive_digest":session.closure_digest(archive),
                  "premerge":{"merge_sha":PROPOSED,"evidence":[RUN]},"review":review}
        with self.assertRaisesRegex(ValueError,"conflicts with archived handoff pin"):
            session.reconcile(self.api,self.state,247,"Owner integrates",policy=policy)
        self.assertEqual(self.api.writes, [])

    def test_archived_run_invalidated_when_preview_changes(self):
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", "Owner stages")
        active = copy.deepcopy(self.state["handoff"]["history"][0]["handoff"])
        self.assertEqual(session.invalidated_archive_runs(self.state, active), set())
        active["integration_merge_sha"] = "1"*40
        self.assertIn(session.evidence_run(self.state["ledger"]["repository"], RUN)[0],
                      session.invalidated_archive_runs(self.state, active))

    def test_expiry_after_final_remote_validation_refuses_patch(self):
        from unittest.mock import patch
        self.reach_head()
        decision = bounded_deferral(self.state, self.api, 248)
        approved = json.loads(decision[len(session.DEFERRAL_DECISION):])
        ledger, handoff = session.finish(self.api, self.state, "staged", decision,
                                         deferral_approved=True)
        clock = [approved["approved_at"]]
        journal = [False]
        original = session.verify_candidate_runs
        def verify(*args, **kwargs):
            result = original(*args, **kwargs)
            if journal[0]:
                clock[0] = approved["expires_at"]
            return result
        def ticket(_):
            journal[0] = True
        with patch.object(session.time, "time", side_effect=lambda: clock[0]), \
             patch.object(session, "verify_candidate_runs", side_effect=verify):
            with self.assertRaisesRegex(ValueError,"expired before publication"):
                session.save(self.api,self.state,ledger,handoff,True,issue=247,
                             deferral_approved=True,operation_id="a"*64,on_recovery_ticket=ticket)
        self.assertEqual([w[0] for w in self.api.writes], ["POST","POST"])
        self.assertEqual(self.api.ref, self.state["ref"])

    def test_final_installed_lease_cannot_outlast_deferral_target(self):
        from unittest.mock import patch

        self.reach_head()
        decision = bounded_deferral(self.state, self.api, 248)
        ledger, handoff = session.finish(self.api, self.state, "staged", decision,
                                         deferral_approved=True)
        read_ref = session.install.read_ref
        verify = session.verify_candidate_runs
        stage = {"journaled": False, "verified": 0}

        def journal(_ticket):
            stage["journaled"] = True

        def verify_runs(*args):
            result = verify(*args)
            if stage["journaled"]:
                stage["verified"] += 1
            return result

        def read(api, prefix, branch):
            result = read_ref(api, prefix, branch)
            if branch == session.install.BRANCH and stage["verified"] == 2:
                api.product = NEXT
            return result

        with patch.object(session, "verify_candidate_runs", side_effect=verify_runs), \
             patch.object(session.install, "read_ref", side_effect=read):
            with self.assertRaisesRegex(ValueError, "target changed before publication"):
                session.save(self.api, self.state, ledger, handoff, apply=True, issue=247,
                             deferral_approved=True, operation_id="a"*64, on_recovery_ticket=journal)
        self.assertEqual([method for method, _, _ in self.api.writes], ["POST", "POST"])
        self.assertEqual(self.api.ref, self.state["ref"])

    def test_pinless_deferral_cannot_hide_earlier_pinned_debt(self):
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", "Earlier pinned debt")
        self.state["ledger"], self.state["handoff"] = session.claim(
            self.api, self.state, 247, ["test"], "Same issue recovery")
        self.state["ledger"], self.state["handoff"] = session.advance(
            self.api, self.state, "Head", return_to_head=True)
        decision = bounded_deferral(self.state, self.api, 248)
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", decision, deferral_approved=True)
        with self.assertRaisesRegex(ValueError, "Unbounded integration debt"):
            session.require_integration_debt_clear(self.api, self.state, 248)
        ledger, handoff = session.claim(self.api, self.state, 248, ["next"], "Unrelated")
        self.assertEqual(handoff["history"], self.state["handoff"]["history"])
        self.assertEqual(session.save(self.api, self.state, ledger, handoff, issue=248)["status"], "planned")
        self.assertEqual(self.api.writes, [])

    def test_deferred_archive_after_integration_refused(self):
        from test_session import post_policy
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", "Owner stages")
        self.api.pr.update(state="closed", merged=True, merge_commit_sha=NEXT)
        self.api.product = NEXT
        policy = post_policy(self.state)
        ledger, handoff = session.reconcile(self.api, self.state, 247, "Owner integrates", policy=policy)
        handoff["history"].append({**copy.deepcopy(handoff["history"][-1]),
                                   "disposition": "deferred", "merged_sha": None,
                                   "decision": "Conflicting disposition"})
        for apply in (False, True):
            with self.assertRaisesRegex(ValueError, "Final archive disposition"):
                session.save(self.api,self.state,ledger,handoff,apply,issue=247,policy=policy)
        self.assertEqual(self.api.writes, [])

    def test_recovery_propagates_lineage_and_deferral_throttle(self):
        from tools import install
        from unittest.mock import patch
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", "Legacy debt")
        for name in ("require_product_lineage",):
            error = install.ApiError(429, "GET", "compare", 17)
            with patch.object(session, name, side_effect=error):
                with self.assertRaises(install.ApiError) as caught:
                    session.recovery_plan(self.api,self.state,248)
                self.assertEqual(caught.exception.retry_after,17)
        self.assertEqual(self.api.writes, [])

    def test_staged_row_without_archive_refused(self):
        self.reach_head()
        ledger, handoff = session.finish(self.api,self.state,"staged","Owner stages")
        handoff["history"] = copy.deepcopy(self.state["handoff"]["history"])
        for apply in (False, True):
            with self.assertRaisesRegex(ValueError,"matching final staged archive"):
                session.save(self.api,self.state,ledger,handoff,apply,issue=247)
        self.assertEqual(self.api.writes,[])

    def test_expired_pinless_deferral_can_be_renewed(self):
        from unittest.mock import patch
        self.state["ledger"],self.state["handoff"] = session.claim(self.api,self.state,247,["test"],"Fix")
        self.state["ledger"],self.state["handoff"] = session.advance(self.api,self.state,"Head",return_to_head=True)
        first = bounded_deferral(self.state,self.api,248)
        self.state["ledger"],self.state["handoff"] = session.finish(self.api,self.state,"deferred",first,deferral_approved=True)
        original = copy.deepcopy(self.state["handoff"]["history"])
        expiry = json.loads(first[len(session.DEFERRAL_DECISION):])["expires_at"]
        with patch.object(session.time,"time",return_value=expiry+1):
            with self.assertRaisesRegex(ValueError,"expired"):
                session.require_integration_debt_clear(self.api,self.state,248)
            ordinary = session.claim(self.api,self.state,248,["next"],"Continue")
            self.assertEqual(ordinary[1]["history"],self.state["handoff"]["history"])
            self.state["ledger"],self.state["handoff"] = session.claim(self.api,self.state,247,["test"],"Renew")
            self.state["ledger"],self.state["handoff"] = session.advance(self.api,self.state,"Head",return_to_head=True)
            second = bounded_deferral(self.state,self.api,248)
            self.state["ledger"],self.state["handoff"] = session.finish(self.api,self.state,"deferred",second,deferral_approved=True)
            ledger,handoff = session.claim(self.api,self.state,248,["next"],"Approved")
            self.assertEqual(handoff["active"]["issue"],248)
            self.assertEqual(handoff["history"][:len(original)],original)
        self.assertEqual(self.api.writes,[])

    def test_integration_does_not_clear_other_fix(self):
        from test_session import post_policy, FIX2
        self.reach_head()
        self.state["ledger"],self.state["handoff"] = session.finish(self.api,self.state,"deferred","Prior fix")
        old = copy.deepcopy(self.state["handoff"]["history"][0])
        # Simulate a separate reviewed fix for the same issue, using valid pins.
        self.state["ledger"],self.state["handoff"] = session.claim(self.api,self.state,247,["test"],"Rework")
        for kwargs in (dict(fix=FIX2,candidate=CANDIDATE,pr=8),dict(evidence=[RUN]),{}):
            self.state["ledger"],self.state["handoff"] = session.advance(self.api,self.state,"next",**kwargs)
        self.state["ledger"],self.state["handoff"] = session.finish(self.api,self.state,"staged","New fix")
        self.api.pr.update(state="closed",merged=True,merge_commit_sha=NEXT)
        self.api.product=NEXT
        policy=post_policy(self.state)
        with self.assertRaisesRegex(ValueError, "different historical fix unresolved"):
            session.reconcile(self.api, self.state, 247, "Integrate second fix", policy=policy)
        # Verify the publication guard even when a valid proposal was made
        # against a different, single-fix snapshot.
        single_fix_state = copy.deepcopy(self.state)
        single_fix_state["handoff"]["history"].pop(0)
        ledger, handoff = session.reconcile(
            self.api, single_fix_state, 247, "Integrate second fix", policy=policy)
        handoff["history"].insert(0, old)
        for apply in (False,True):
            with self.assertRaisesRegex(ValueError,"different historical fix unresolved"):
                session.save(self.api,self.state,ledger,handoff,apply,issue=247,policy=policy)
        self.assertEqual(self.api.writes,[])

    def test_expired_pinned_deferral_can_be_renewed_for_same_fix(self):
        from unittest.mock import patch
        self.reach_head()
        first=bounded_deferral(self.state,self.api,248)
        self.state["ledger"],self.state["handoff"]=session.finish(
            self.api,self.state,"deferred",first,deferral_approved=True)
        old=copy.deepcopy(self.state["handoff"]["history"])
        expiry=json.loads(first[len(session.DEFERRAL_DECISION):])["expires_at"]
        with patch.object(session.time,"time",return_value=expiry+1):
            with self.assertRaisesRegex(ValueError,"expired"):
                session.require_integration_debt_clear(self.api,self.state,248)
            ordinary = session.claim(self.api,self.state,248,["next"],"Continue")
            self.assertEqual(ordinary[1]["history"],self.state["handoff"]["history"])
            self.reach_head()
            second=bounded_deferral(self.state,self.api,248)
            ledger,handoff=session.finish(self.api,self.state,"deferred",second,deferral_approved=True)
            self.assertEqual(session.save(self.api,self.state,ledger,handoff,issue=247,
                                          deferral_approved=True)["status"],"planned")
            self.state.update(ledger=ledger,handoff=handoff)
            _,next_handoff=session.claim(self.api,self.state,248,["next"],"Approved")
            self.assertEqual(next_handoff["active"]["issue"],248)
            self.assertEqual(next_handoff["history"][:len(old)],old)
        self.assertEqual(self.api.writes,[])

    def test_direct_deferral_cannot_erase_active_head_pins(self):
        self.reach_head()
        original=copy.deepcopy(self.state)
        forged=copy.deepcopy(self.state)
        active=forged["handoff"]["active"]
        active.update(fix_sha=None,candidate_sha=None,pull_request=None,evidence=[])
        active.pop("integration_base_sha")
        active.pop("integration_merge_sha")
        decision=bounded_deferral(forged,self.api,248)
        ledger,handoff=session.finish(self.api,forged,"deferred",decision,deferral_approved=True)
        for apply in (False,True):
            with self.assertRaisesRegex(ValueError,"preserve the original active Head handoff"):
                session.save(self.api,self.state,ledger,handoff,apply,issue=247,deferral_approved=True)
        self.assertEqual(self.state,original)
        self.assertEqual(self.api.writes,[])

    def test_ordinary_deferred_archive_preserves_exact_head(self):
        self.reach_head()
        original = copy.deepcopy(self.state)
        ledger, handoff = session.finish(self.api, self.state, "deferred", "Ordinary deferral")
        self.assertEqual(session.save(self.api, self.state, ledger, handoff, issue=247)["status"],
                         "planned")
        for key, value in (("fix_sha", "9"*40), ("candidate_sha", "9"*40),
                           ("pull_request", 9), ("integration_merge_sha", "9"*40),
                           ("evidence", []), ("next_action", "Changed")):
            forged = copy.deepcopy(handoff)
            forged["history"][-1]["handoff"][key] = value
            for apply in (False, True):
                with self.subTest(key=key, apply=apply):
                    with self.assertRaisesRegex(ValueError, "preserve the original active Head handoff"):
                        session.save(self.api, self.state, ledger, forged, apply, issue=247)
        forged = copy.deepcopy(handoff)
        active = forged["history"][-1]["handoff"]
        active.update(fix_sha=None, candidate_sha=None, pull_request=None, evidence=[])
        for key in session.PIN_KEYS:
            active.pop(key, None)
        for apply in (False, True):
            with self.assertRaisesRegex(ValueError, "preserve the original active Head handoff"):
                session.save(self.api, self.state, ledger, forged, apply, issue=247)
            with self.assertRaisesRegex(ValueError, "matching final deferred archive"):
                session.save(self.api, self.state, ledger, {**handoff, "history": []},
                             apply, issue=247)
        self.assertEqual(self.state, original)
        self.assertEqual(self.api.writes, [])

    def test_ordinary_pinless_head_deferral_remains_valid(self):
        self.state["ledger"], self.state["handoff"] = session.claim(
            self.api, self.state, 247, ["test"], "Fix")
        self.state["ledger"], self.state["handoff"] = session.advance(
            self.api, self.state, "Return", return_to_head=True)
        ledger, handoff = session.finish(self.api, self.state, "deferred", "Ordinary deferral")
        self.assertEqual(handoff["history"][-1]["handoff"], self.state["handoff"]["active"])
        self.assertEqual(session.save(self.api, self.state, ledger, handoff, issue=247)["status"],
                         "planned")
        self.assertEqual(self.api.writes, [])

    def test_stage_cannot_substitute_reviewed_fix_or_pins(self):
        from test_session import FIX2
        self.reach_head()
        ledger, handoff = session.finish(self.api,self.state,"staged","Owner stages")
        self.assertEqual(session.save(self.api,self.state,ledger,handoff,issue=247)["status"],"planned")
        for key, value in (("fix_sha",FIX2),("candidate_sha","2"*40),
                           ("integration_merge_sha","2"*40),("next_action","Changed")):
            forged = copy.deepcopy(handoff)
            forged["history"][-1]["handoff"][key] = value
            for apply in (False,True):
                with self.assertRaisesRegex(ValueError,"preserve the original active Head handoff"):
                    session.save(self.api,self.state,ledger,forged,apply,issue=247)
        self.assertEqual(self.api.writes,[])

    def test_bounded_same_fix_supersedes_ordinary_debt(self):
        self.reach_head()
        self.state["ledger"],self.state["handoff"] = session.finish(
            self.api,self.state,"deferred","Ordinary prior decision")
        old = copy.deepcopy(self.state["handoff"]["history"])
        self.reach_head()
        decision = bounded_deferral(self.state,self.api,248)
        ledger,handoff = session.finish(self.api,self.state,"deferred",decision,deferral_approved=True)
        self.assertEqual(session.save(self.api,self.state,ledger,handoff,issue=247,
                                      deferral_approved=True)["status"],"planned")
        self.state.update(ledger=ledger,handoff=handoff)
        self.assertEqual(session.outstanding_integration_records(self.state)[247],[handoff["history"][-1]])
        self.assertEqual(handoff["history"][:len(old)],old)
        _,new_handoff = session.claim(self.api,self.state,248,["next"],"Approved")
        self.assertEqual(new_handoff["active"]["issue"],248)
        self.assertEqual(self.api.writes,[])

    def test_callback_cannot_replace_expired_serialized_deferral(self):
        from unittest.mock import patch
        self.reach_head()
        decision = bounded_deferral(self.state,self.api,248)
        approved = json.loads(decision[len(session.DEFERRAL_DECISION):])
        ledger,handoff = session.finish(self.api,self.state,"staged",decision,deferral_approved=True)
        clock = [approved["approved_at"]]
        def ticket(_):
            clock[0] = approved["expires_at"]
            renewed = {**approved,"approved_at":clock[0],"expires_at":clock[0]+3600}
            handoff["history"][-1]["decision"] = session.DEFERRAL_DECISION + json.dumps(renewed)
        with patch.object(session.time,"time",side_effect=lambda:clock[0]):
            with self.assertRaisesRegex(ValueError,"expired"):
                session.save(self.api,self.state,ledger,handoff,True,issue=247,
                             deferral_approved=True,operation_id="a"*64,on_recovery_ticket=ticket)
        self.assertEqual([w[0] for w in self.api.writes],["POST","POST"])
        self.assertEqual(self.api.ref,self.state["ref"])

    def test_legacy_missing_preview_requires_exact_reported_preview(self):
        from test_session import BASE, PROPOSED, post_policy
        self.reach_head()
        self.state["ledger"],self.state["handoff"] = session.finish(
            self.api,self.state,"staged","Legacy stages")
        archive = self.state["handoff"]["history"][0]
        for key in session.PIN_KEYS:
            archive["handoff"].pop(key)
        self.api.pr.update(state="closed",merged=True,merge_commit_sha=NEXT)
        self.api.product = NEXT
        review = post_policy(self.state)
        def policy():
            return {"schema_version":1,"outcome":"historical_product_integration",
                    "archive_index":0,"archive_digest":session.closure_digest(archive),
                    "premerge":{"merge_sha":PROPOSED,"evidence":[RUN]},"review":review}
        with self.assertRaisesRegex(ValueError,"exact preview run evidence"):
            session.reconcile(self.api,self.state,247,"Owner integrates",policy=policy())
        self.api.pre_run["head_sha"] = PROPOSED
        original = copy.deepcopy(self.state["handoff"]["history"])
        ledger,handoff = session.reconcile(self.api,self.state,247,"Owner integrates",policy=policy())
        self.assertEqual(ledger["issues"][0]["state"],"integrated")
        self.assertEqual(handoff["history"][:-1],original)
        self.assertEqual(session.save(self.api,self.state,ledger,handoff,issue=247,
                                      policy=policy())["status"],"planned")
        archive["handoff"]["integration_base_sha"] = BASE
        archive["handoff"]["integration_merge_sha"] = "1"*40
        with self.assertRaisesRegex(ValueError,"stale integration evidence"):
            session.reconcile(self.api,self.state,247,"Owner integrates",policy=policy())
        self.assertEqual(self.api.writes,[])

    def test_staged_replacement_pr_requires_exact_retained_content_approval(self):
        from test_session import BASE, PROPOSED, TREE, post_policy
        import time
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", "Original PR")
        original = copy.deepcopy(self.state["handoff"]["history"])
        self.api.pr.update(number=9, state="closed", merged=True, merge_commit_sha=NEXT)
        self.api.product = NEXT
        self.api.pre_run.update(id=125, head_sha=PROPOSED, pull_requests=[
            {"number":9,"head":{"sha":CANDIDATE},"base":{"sha":BASE}}])
        review = post_policy(self.state)
        review["pull_request"] = 9
        fresh = RUN.replace("/123/", "/125/")
        policy = {"schema_version":1,"outcome":"historical_product_integration",
                  "archive_index":0,"archive_digest":session.closure_digest(original[0]),
                  "premerge":{"merge_sha":PROPOSED,"evidence":[fresh]},"review":review}
        decision = "Fixture owner approves replacement only"
        with self.assertRaisesRegex(ValueError, "replacement PR approval"):
            session.reconcile(self.api, self.state, 247, decision, policy=policy)
        now = int(time.time())
        approval = {"policy_sha256":session.closure_digest(policy), "preview_tree_sha":TREE,
                    "owner_decision":decision, "content_review":"Fixture reviewed original fix and criteria; no exclusions.",
                    "approved_at":now, "expires_at":now+3600}
        policy["replacement"] = approval
        for key,value in (("policy_sha256","0"*64),("preview_tree_sha","0"*40),
                          ("expires_at",now),("content_review","")):
            wrong = copy.deepcopy(policy)
            wrong["replacement"][key] = value
            with self.assertRaises(ValueError):
                session.reconcile(self.api,self.state,247,decision,policy=wrong)
        ledger,handoff = session.reconcile(self.api,self.state,247,decision,policy=policy)
        self.assertEqual(handoff["history"][:-1],original)
        self.assertEqual(handoff["history"][-1]["handoff"]["pull_request"],9)
        self.assertEqual(ledger["issues"][0]["state"],"integrated")
        self.assertEqual(session.save(self.api,self.state,ledger,handoff,issue=247,
                                      policy=policy)["status"],"planned")
        wrong = copy.deepcopy(policy)
        wrong["replacement"]["policy_sha256"] = "0"*64
        stripped = {key:value for key,value in policy.items() if key != "replacement"}
        forged = copy.deepcopy(handoff)
        forged["history"][-1]["decision"] = session.HISTORICAL_INTEGRATION_DECISION + json.dumps(
            {"owner_decision":decision,"policy":stripped},sort_keys=True,separators=(",",":"))
        invalid_digest = copy.deepcopy(handoff)
        invalid_digest["history"][-1]["decision"] = session.HISTORICAL_INTEGRATION_DECISION + json.dumps(
            {"owner_decision":decision,"policy":wrong},sort_keys=True,separators=(",",":"))
        mislabeled = copy.deepcopy(forged)
        mislabeled["history"][-1]["handoff"]["pull_request"] = 8
        for apply in (False, True):
            with self.assertRaisesRegex(ValueError,"differs from exact reviewed proof"):
                session.save(self.api,self.state,ledger,invalid_digest,apply,issue=247,policy=wrong)
            with self.assertRaisesRegex(ValueError,"replacement PR approval"):
                session.save(self.api,self.state,ledger,forged,apply,issue=247,policy=stripped)
            with self.assertRaisesRegex(ValueError,"replacement PR approval"):
                session.save(self.api,self.state,ledger,mislabeled,apply,issue=247,policy=stripped)
        self.assertEqual(self.api.writes,[])

    def test_historical_batch_requires_every_distinct_fix(self):
        from test_session import FIX2, PROPOSED, post_policy
        self.reach_head()
        self.state["ledger"],self.state["handoff"] = session.finish(
            self.api,self.state,"staged","First fix staged")
        # Two separate reviewed historical fixes for one issue, with unchanged
        # acceptance criteria; synthesize the second archive in this fixture.
        second = copy.deepcopy(self.state["handoff"]["history"][0])
        second["handoff"]["fix_sha"] = FIX2
        second["decision"] = "Second fix staged"
        self.state["handoff"]["history"].append(second)
        original = copy.deepcopy(self.state)
        self.api.pr.update(state="closed",merged=True,merge_commit_sha=NEXT)
        self.api.product = NEXT
        proofs = []
        for index, fix in enumerate((FIX,FIX2)):
            review = post_policy(self.state)
            review["issues"][0]["fix_sha"] = fix
            proofs.append({"schema_version":1,"outcome":"historical_product_integration",
                           "archive_index":index,"archive_digest":session.closure_digest(
                               self.state["handoff"]["history"][index]),
                           "premerge":{"merge_sha":PROPOSED,"evidence":[RUN]},"review":review})
        def batch(items):
            return {"schema_version":1,"outcome":session.HISTORICAL_BATCH,"proofs":items}
        for items in ([proofs[1]], list(reversed(proofs)), [proofs[1],proofs[1]]):
            with self.assertRaises(ValueError):
                session.reconcile(self.api,self.state,247,"Owner integrates",policy=batch(items))
        corrupted = copy.deepcopy(proofs)
        corrupted[0]["archive_digest"] = "0"*64
        with self.assertRaisesRegex(ValueError,"digest"):
            session.reconcile(self.api,self.state,247,"Owner integrates",policy=batch(corrupted))
        corrupted = copy.deepcopy(proofs)
        corrupted[0]["review"]["issues"][0]["fix_sha"] = FIX2
        with self.assertRaisesRegex(ValueError,"original fix"):
            session.reconcile(self.api,self.state,247,"Owner integrates",policy=batch(corrupted))
        # A valid two-proof shape must still reject an unresolved third fix.
        middle = copy.deepcopy(self.state["handoff"]["history"][0])
        middle["handoff"]["fix_sha"] = "9"*40
        self.state["handoff"]["history"].insert(1,middle)
        incomplete = copy.deepcopy(proofs)
        incomplete[1]["archive_index"] = 2
        with self.assertRaisesRegex(ValueError,"different historical fix unresolved"):
            session.reconcile(self.api,self.state,247,"Owner integrates",policy=batch(incomplete))
        self.state["handoff"]["history"].pop(1)
        policy = batch(proofs)
        ledger,handoff = session.reconcile(self.api,self.state,247,"Owner integrates",policy=policy)
        self.assertEqual(handoff["history"][:2],original["handoff"]["history"])
        self.assertEqual([r["handoff"]["fix_sha"] for r in handoff["history"][2:]],[FIX,FIX2])
        self.assertEqual(ledger["issues"][0]["state"],"integrated")
        self.assertEqual(session.save(self.api,self.state,ledger,handoff,issue=247,
                                      policy=policy)["status"],"planned")
        forged = copy.deepcopy(handoff)
        forged["history"][2]["decision"] = forged["history"][3]["decision"]
        for apply in (False,True):
            with self.assertRaisesRegex(ValueError,"differs from reviewed intent"):
                session.save(self.api,self.state,ledger,forged,apply,issue=247,policy=policy)
        self.assertEqual(self.state,original)
        self.assertEqual(self.api.writes,[])
        self.assertEqual(session.save(self.api,self.state,ledger,handoff,True,issue=247,
                                      policy=policy)["installed_sha"],NEXT)
        self.assertEqual([w[0] for w in self.api.writes],["POST","POST","PATCH"])

    def test_retirement_cannot_strand_integration_debt(self):
        for disposition in ("staged","deferred"):
            self.setUp()
            self.reach_head()
            self.state["ledger"],self.state["handoff"] = session.finish(
                self.api,self.state,disposition,"Original debt")
            ledger = copy.deepcopy(self.state["ledger"])
            ledger["issues"][0]["state"] = "retired"
            for apply in (False, True):
                with self.assertRaisesRegex(ValueError,"retire issue with outstanding"):
                    session.save(self.api,self.state,ledger,self.state["handoff"],apply,issue=247)
            self.assertEqual(self.api.writes,[])

    def test_blocked_issue_can_reconcile_retained_proof(self):
        from test_session import PROPOSED, post_policy
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", "Stage original fix")
        self.api.pr.update(state="closed", merged=False)
        self.state["ledger"], self.state["handoff"] = session.claim(
            self.api, self.state, 247, ["test"], "Rework", rework_staged=True)
        self.state["ledger"], self.state["handoff"] = session.advance(
            self.api, self.state, "Head disposition", return_to_head=True)
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "blocked", "Wait for product integration")
        archive = copy.deepcopy(self.state["handoff"]["history"])
        self.api.pr.update(state="closed", merged=True, merge_commit_sha=NEXT)
        self.api.product = NEXT
        review = post_policy(self.state)
        review["issues"][0]["fix_sha"] = FIX
        policy = {"schema_version": 1, "outcome": "historical_product_integration",
                  "archive_index": 0, "archive_digest": session.closure_digest(archive[0]),
                  "premerge": {"merge_sha": PROPOSED, "evidence": [RUN]},
                  "review": review}
        ledger, handoff = session.reconcile(
            self.api, self.state, 247, "Owner reconciles", policy=policy)
        self.assertEqual(ledger["issues"][0]["state"], "integrated")
        self.assertEqual(handoff["history"][:-1], archive)
        self.assertEqual(session.save(self.api, self.state, ledger, handoff, issue=247,
                                      policy=policy)["status"], "planned")
        self.assertEqual(self.api.writes, [])

    def test_malformed_deferral_preserves_debt_without_authority(self):
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", "Unbounded deferral")
        archive = self.state["handoff"]["history"][0]
        archive["decision"] = session.DEFERRAL_DECISION + "{"
        self.assertEqual(session.outstanding_integration_records(self.state), {247: [archive]})
        with self.assertRaisesRegex(ValueError, "Invalid integration debt deferral record"):
            session.require_integration_debt_clear(self.api, self.state, 248)
        self.assertEqual(self.api.writes, [])

    def test_deferred_product_fix_reconciles_with_its_original_pins(self):
        from test_session import PROPOSED, post_policy
        self.reach_head()
        decision = bounded_deferral(self.state, self.api, 248)
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", decision, deferral_approved=True)
        original = copy.deepcopy(self.state["handoff"]["history"][0])
        self.api.pr.update(state="closed", merged=True, merge_commit_sha=NEXT)
        self.api.product = NEXT
        policy = {"schema_version": 1, "outcome": "historical_product_integration",
                  "archive_index": 0, "archive_digest": session.closure_digest(original),
                  "premerge": {"merge_sha": PROPOSED, "evidence": [RUN]},
                  "review": post_policy(self.state)}

        altered = copy.deepcopy(policy)
        altered["review"]["pull_request"] = 9
        with self.assertRaisesRegex(ValueError, "preserve original product pins"):
            session.reconcile(self.api, self.state, 247, "Owner integrates", policy=altered)
        ledger, handoff = session.reconcile(
            self.api, self.state, 247, "Owner integrates", policy=policy)
        self.assertEqual(handoff["history"][0], original)
        self.assertEqual(handoff["history"][-1]["handoff"]["fix_sha"], FIX)
        self.assertEqual(ledger["issues"][0]["state"], "integrated")
        self.assertEqual(session.save(self.api, self.state, ledger, handoff, issue=247,
                                      policy=policy)["status"], "planned")
        self.assertEqual(self.api.writes, [])

    def test_advanced_base_requires_new_evidence_for_same_deferred_pr(self):
        from test_session import BASE, PROPOSED, TREE, post_policy
        from unittest.mock import patch
        self.reach_head()
        decision = bounded_deferral(self.state, self.api, 248)
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", decision, deferral_approved=True)
        prior = copy.deepcopy(self.state["handoff"]["history"][0])
        new_base, new_preview = "a" * 40, "b" * 40
        fresh_run = RUN.replace("/123/", "/125/")
        self.api.pr.update(state="closed", merged=True, merge_commit_sha=NEXT)
        self.api.pr["base"]["sha"] = new_base
        self.api.product = NEXT
        self.api.merge_parents = [{"sha": new_base}, {"sha": CANDIDATE}]
        self.api.pre_run.update(id=125, head_sha=new_preview,
            pull_requests=[{"number": 8, "head": {"sha": CANDIDATE}, "base": {"sha": new_base}}])
        review = post_policy(self.state)
        review.update(base_sha=new_base)
        review["issues"][0]["fix_sha"] = FIX
        policy = {"schema_version": 1, "outcome": "historical_product_integration",
                  "archive_index": 0, "archive_digest": session.closure_digest(prior),
                  "premerge": {"merge_sha": new_preview, "evidence": [fresh_run]}, "review": review}
        request = self.api.request

        def respond(method, path, body=None):
            if path.endswith("/git/commits/" + new_preview):
                return {"sha": new_preview, "tree": {"sha": TREE}, "parents": self.api.merge_parents}
            if path.endswith(f"/compare/{BASE}...{new_base}"):
                return {"status": "ahead", "merge_base_commit": {"sha": BASE}}
            return request(method, path, body)

        with patch.object(self.api, "request", side_effect=respond):
            ledger, handoff = session.reconcile(
                self.api, self.state, 247, "Owner reviews new product base", policy=policy)
            self.assertEqual(ledger["issues"][0]["state"], "integrated")
            self.assertEqual(handoff["history"][0], prior)
            self.assertEqual(session.save(self.api, self.state, ledger, handoff, issue=247,
                                          policy=policy)["status"], "planned")
            stale = {**policy, "premerge": {**policy["premerge"], "evidence": [RUN]}}
            with self.assertRaisesRegex(ValueError, "stale integration evidence"):
                session.reconcile(self.api, self.state, 247, "Refuse stale evidence", policy=stale)
        self.assertEqual(self.api.writes, [])

    def test_pinless_deferral_preserves_older_staged_product_proof(self):
        from test_session import PROPOSED, post_policy
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", "Stage original fix")
        self.api.pr.update(state="closed", merged=False)
        self.state["ledger"], self.state["handoff"] = session.claim(
            self.api, self.state, 247, ["test"], "Rework", rework_staged=True)
        self.state["ledger"], self.state["handoff"] = session.advance(
            self.api, self.state, "Owner review", return_to_head=True)
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", "Await owner disposition")
        original = copy.deepcopy(self.state["handoff"]["history"])
        self.api.pr.update(state="closed", merged=True, merge_commit_sha=NEXT)
        self.api.product = NEXT
        review = post_policy(self.state)
        review["issues"][0]["fix_sha"] = FIX
        policy = {"schema_version": 1, "outcome": "historical_product_integration",
                  "archive_index": 0, "archive_digest": session.closure_digest(original[0]),
                  "premerge": {"merge_sha": PROPOSED, "evidence": [RUN]}, "review": review}

        ledger, handoff = session.reconcile(
            self.api, self.state, 247, "Owner integrates original fix", policy=policy)
        self.assertEqual(handoff["history"][:-1], original)
        self.assertEqual(ledger["issues"][0]["state"], "integrated")
        self.assertEqual(session.save(self.api, self.state, ledger, handoff, issue=247,
                                      policy=policy)["status"], "planned")
        self.assertEqual(self.api.writes, [])

    def test_renewed_deferral_retains_staged_reconciliation_basis(self):
        from test_session import PROPOSED, post_policy
        self.reach_head()
        self.state["ledger"],self.state["handoff"] = session.finish(
            self.api,self.state,"staged","Original stage")
        original = copy.deepcopy(self.state["handoff"]["history"][0])
        self.state["ledger"],self.state["handoff"] = session.claim(
            self.api,self.state,247,["test"],"Revalidate original stage")
        self.assertEqual(self.state["handoff"]["active"]["phase"],"Validate")
        for kwargs in ({"evidence":[RUN]},{}):
            self.state["ledger"],self.state["handoff"] = session.advance(
                self.api,self.state,"Revalidate",**kwargs)
        decision = bounded_deferral(self.state,self.api,248)
        self.state["ledger"],self.state["handoff"] = session.finish(
            self.api,self.state,"deferred",decision,deferral_approved=True)
        self.assertEqual(session.outstanding_integration_records(self.state)[247],
                         [self.state["handoff"]["history"][1]])
        self.assertEqual(session.claim(self.api,self.state,248,["next"],"Approved")[1]["active"]["issue"],248)
        self.api.pr.update(state="closed",merged=True,merge_commit_sha=NEXT)
        self.api.product = NEXT
        policy = {"schema_version":1,"outcome":"historical_product_integration",
                  "archive_index":0,"archive_digest":session.closure_digest(original),
                  "premerge":{"merge_sha":PROPOSED,"evidence":[RUN]},"review":post_policy(self.state)}
        ledger,handoff = session.reconcile(self.api,self.state,247,"Owner integrates",policy=policy)
        self.assertEqual(handoff["history"][0],original)
        self.assertEqual(ledger["issues"][0]["state"],"integrated")
        self.assertEqual(session.save(self.api,self.state,ledger,handoff,issue=247,
                                      policy=policy)["status"],"planned")
        self.assertEqual(self.api.writes,[])

    def test_renewed_stage_retains_earlier_same_fix_proof(self):
        from test_session import PROPOSED, post_policy
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "staged", "Original stage")
        original = copy.deepcopy(self.state["handoff"]["history"][0])
        old_pr, old_run = copy.deepcopy(self.api.pr), copy.deepcopy(self.api.pre_run)
        self.api.pr.update(state="closed", merged=False)
        self.state["ledger"], self.state["handoff"] = session.claim(
            self.api, self.state, 247, ["test"], "Rework", rework_staged=True)
        self.api.pr = {**copy.deepcopy(old_pr), "number": 9}
        self.api.pre_run = copy.deepcopy(old_run)
        self.api.pre_run.update(id=125)
        self.api.pre_run["pull_requests"][0]["number"] = 9
        for kwargs in (dict(fix=FIX, candidate=CANDIDATE, pr=9),
                       dict(evidence=[RUN.replace("/123/", "/125/")]), {}):
            self.state["ledger"], self.state["handoff"] = session.advance(
                self.api, self.state, "Renew same fix", **kwargs)
        decision = bounded_deferral(self.state, self.api, 248)
        ledger, handoff = session.finish(self.api, self.state, "staged", decision,
                                         deferral_approved=True)
        self.assertEqual(session.save(self.api, self.state, ledger, handoff, issue=247,
                                      deferral_approved=True)["status"], "planned")
        self.state.update(ledger=ledger, handoff=handoff)
        self.assertTrue(session.renewed_staged_basis(self.state, 247, 0))
        different = copy.deepcopy(self.state)
        different["handoff"]["history"][-1]["handoff"]["fix_sha"] = "9"*40
        self.assertFalse(session.renewed_staged_basis(different, 247, 0))
        self.api.pr, self.api.pre_run = old_pr, old_run
        self.api.pr.update(state="closed", merged=True, merge_commit_sha=NEXT)
        self.api.product = NEXT
        policy = {"schema_version": 1, "outcome": "historical_product_integration",
                  "archive_index": 0, "archive_digest": session.closure_digest(original),
                  "premerge": {"merge_sha": PROPOSED, "evidence": [RUN]},
                  "review": post_policy(self.state)}
        ledger, handoff = session.reconcile(self.api, self.state, 247, "Owner integrates", policy=policy)
        self.assertEqual(handoff["history"][:2], self.state["handoff"]["history"])
        self.assertEqual(ledger["issues"][0]["state"], "integrated")
        self.assertEqual(session.save(self.api, self.state, ledger, handoff, issue=247,
                                      policy=policy)["status"], "planned")
        self.assertEqual(self.api.writes, [])

    def test_active_head_cannot_disappear_without_disposition(self):
        self.reach_head()
        ledger, handoff = copy.deepcopy((self.state["ledger"], self.state["handoff"]))
        handoff["active"] = None
        ledger["issues"][0]["state"] = "assigned"
        for apply in (False, True):
            with self.assertRaisesRegex(ValueError, "matching Head disposition"):
                session.save(self.api, self.state, ledger, handoff, apply, issue=247)
        self.assertEqual(self.api.writes, [])

    def test_same_fix_deferred_renewal_retains_exact_original_product_proof(self):
        from test_session import PROPOSED, post_policy
        self.reach_head()
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", "Original deferred product proof")
        original = copy.deepcopy(self.state["handoff"]["history"][0])
        old_pr, old_run = copy.deepcopy(self.api.pr), copy.deepcopy(self.api.pre_run)
        self.state["ledger"], self.state["handoff"] = session.claim(
            self.api, self.state, 247, ["test"], "Renew")
        self.api.pr = {**copy.deepcopy(old_pr), "number": 9}
        self.api.pre_run = copy.deepcopy(old_run)
        self.api.pre_run.update(id=125)
        self.api.pre_run["pull_requests"][0]["number"] = 9
        for kwargs in (dict(fix=FIX, candidate=CANDIDATE, pr=9),
                       dict(evidence=[RUN.replace("/123/", "/125/")]), {}):
            self.state["ledger"], self.state["handoff"] = session.advance(
                self.api, self.state, "Renew same fix", **kwargs)
        decision = bounded_deferral(self.state, self.api, 248)
        self.state["ledger"], self.state["handoff"] = session.finish(
            self.api, self.state, "deferred", decision, deferral_approved=True)
        self.assertEqual(session.outstanding_integration_records(self.state)[247],
                         [self.state["handoff"]["history"][1]])
        self.assertEqual(session.claim(self.api, self.state, 248, ["next"], "Approved")[1]["active"]["issue"], 248)
        self.assertTrue(session.renewed_staged_basis(self.state, 247, 0))
        self.api.pr, self.api.pre_run = old_pr, old_run
        self.api.pr.update(state="closed", merged=True, merge_commit_sha=NEXT)
        self.api.product = NEXT
        policy = {"schema_version": 1, "outcome": "historical_product_integration",
                  "archive_index": 0, "archive_digest": session.closure_digest(original),
                  "premerge": {"merge_sha": PROPOSED, "evidence": [RUN]},
                  "review": post_policy(self.state)}
        ledger, handoff = session.reconcile(self.api, self.state, 247, "Owner integrates", policy=policy)
        self.assertEqual(handoff["history"][:-1], self.state["handoff"]["history"])
        self.assertEqual(ledger["issues"][0]["state"], "integrated")
        self.assertEqual(session.save(self.api, self.state, ledger, handoff, issue=247,
                                      policy=policy)["status"], "planned")
        self.assertEqual(self.api.writes, [])

    def test_batch_rechecks_earlier_runs_after_later_proof(self):
        from unittest.mock import patch
        from test_session import FIX2, PROPOSED, post_policy
        self.reach_head()
        self.state["ledger"],self.state["handoff"] = session.finish(
            self.api,self.state,"staged","First stage")
        second = copy.deepcopy(self.state["handoff"]["history"][0])
        second["handoff"]["fix_sha"] = FIX2
        self.state["handoff"]["history"].append(second)
        self.api.pr.update(state="closed",merged=True,merge_commit_sha=NEXT)
        self.api.product = NEXT
        second_run = {**self.api.run, "id": 126}
        second_jobs = [{**job, "id": job["id"] + 1, "run_id": 126} for job in self.api.jobs]
        request = self.api.request
        latest_attempt_changed = False

        def distinct_runs(method, path, body=None):
            if method == "GET" and path.endswith("/actions/runs/124") and latest_attempt_changed:
                return {**self.api.run, "run_attempt": 2}
            if method == "GET" and "/actions/runs/126" in path:
                if path.endswith("/jobs?per_page=100"):
                    return {"total_count": len(second_jobs), "jobs": second_jobs}
                return second_run
            return request(method, path, body)

        self.api.request = distinct_runs
        proofs = []
        for index, fix in enumerate((FIX,FIX2)):
            review = post_policy(self.state)
            review["issues"][0]["fix_sha"] = fix
            if index == 1:
                for criterion in review["issues"][0]["criteria"]:
                    for check in criterion["checks"]:
                        check["run"] = 126
            proofs.append({"schema_version":1,"outcome":"historical_product_integration",
                           "archive_index":index,"archive_digest":session.closure_digest(
                               self.state["handoff"]["history"][index]),
                           "premerge":{"merge_sha":PROPOSED,"evidence":[RUN]},"review":review})
        policy = {"schema_version":1,"outcome":session.HISTORICAL_BATCH,"proofs":proofs}
        original = session.reconcile_historical_integration
        def change_after_second(*args,**kw):
            nonlocal latest_attempt_changed
            result = original(*args,**kw)
            if args[4]["archive_index"] == 1:
                latest_attempt_changed = True
            return result
        with patch.object(session,"reconcile_historical_integration",side_effect=change_after_second):
            with self.assertRaisesRegex(ValueError,"batch post-merge run changed"):
                session.reconcile(self.api,self.state,247,"Owner integrates",policy=policy)
        self.assertEqual(self.api.writes,[])
        # A later attempt change after the post-ticket batch recheck must
        # still prevent the final ref PATCH (unpublished Git objects are OK).
        latest_attempt_changed = False
        ledger, handoff = session.reconcile(self.api, self.state, 247, "Owner integrates", policy=policy)
        ticket_seen = False
        changed_attempt = False
        original_recheck = session.recheck_historical_batch_runs
        def sink(ticket):
            nonlocal ticket_seen
            ticket_seen = True
        def change_after_post_ticket_review(*args, **kwargs):
            nonlocal changed_attempt, latest_attempt_changed
            original_recheck(*args, **kwargs)
            if ticket_seen and not changed_attempt:
                latest_attempt_changed = True
                changed_attempt = True
        with patch.object(session, "recheck_historical_batch_runs", side_effect=change_after_post_ticket_review):
            with self.assertRaisesRegex(ValueError, "batch post-merge run changed"):
                session.save(self.api, self.state, ledger, handoff, True, issue=247,
                             policy=policy, operation_id="a"*64, on_recovery_ticket=sink)
        self.assertTrue(ticket_seen and changed_attempt)
        self.assertEqual([w[0] for w in self.api.writes], ["POST", "POST"])
