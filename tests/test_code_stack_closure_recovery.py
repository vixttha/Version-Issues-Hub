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

# Public original ledger/handoff/manifest and issue receipt captured at the
# pinned installation. Run metadata is a synthetic replay of observed identities.
import json
FIXTURE = json.loads("{\"ledger\":{\"issues\":[{\"acceptance\":[\"AC-01 — All three historical branches remain unchanged.\",\"AC-02 — Original license grants and evidence remain preserved.\",\"AC-03 — Existing v0.0.3 engine behavior passes applicable regression tests.\",\"AC-04 — Historical evidence remains distinct from new verification.\",\"AC-05 — Installation identity and source revision are recoverable.\",\"AC-06 — Technology records have identifiable canonical authority.\",\"AC-07 — Owner decisions remain distinct from generated recommendations.\",\"AC-08 — Project state is isolated from reusable template source.\",\"AC-09 — No mandatory external engineering tool is introduced.\",\"AC-10 — Stack has a discoverable functional specialist identity.\",\"AC-11 — Permitted operations and owner-reserved decisions are explicit.\",\"AC-12 — A new session can locate its instructions and durable project context.\",\"AC-13 — The five sequential development responsibilities are preserved.\",\"AC-14 — Technology recommendations cannot authorize implementation.\",\"AC-15 — The primary skill follows the Agent Skills format.\",\"AC-16 — Skill instructions resolve the correct installation and revision.\",\"AC-17 — Unavailable capabilities produce an explicit limitation.\",\"AC-18 — No mandatory CLI, MCP server or host-specific dependency is introduced.\",\"AC-19 — Provenistem package identity and catalog state are verified.\",\"AC-20 — VIB baseline and checkpoint assignment are correctly reconciled.\",\"AC-21 — Applicable free public-runner checks pass.\",\"AC-22 — Candidate, tests and evidence are revision-bound.\",\"AC-23 — Owner authorization precedes integration.\",\"AC-24 — Actual production state is verified before closure.\"],\"issue\":1,\"state\":\"in_progress\",\"version\":\"v0.0.3.1\"}],\"repository\":\"vixttha/Code-Stack\",\"schema_version\":1},\"handoff\":{\"active\":{\"candidate_sha\":\"86cafad017cf54ef8ef8bf7b4da3b94d62928269\",\"evidence\":[\"https://github.com/vixttha/Code-Stack/actions/runs/46560590856/attempts/1\"],\"fix_sha\":\"86cafad017cf54ef8ef8bf7b4da3b94d62928269\",\"integration_base_sha\":\"802e352157a7e5a25a70f69fca265efbe5dae76d\",\"integration_merge_sha\":\"fd78bd10f1bb1b2c94f01f9d5b443386e6057d65\",\"issue\":1,\"next_action\":\"Same-agent audit: exact 20-path envelope and seven protected blobs verified, historical and Provenistem refs unchanged; actual PR checkout and all required jobs passed. Foundation contracts only; no live adopter or advanced qualification. Supplemental license permission requires approval. Await exact owner integration decision.\",\"phase\":\"Head\",\"pull_request\":2,\"version\":\"v0.0.3.1\"},\"history\":[{\"decision\":\"Correct only the inherited relative migration link; failed checks https://github.com/vixttha/Code-Stack/actions/runs/46560288501 and https://github.com/vixttha/Code-Stack/actions/runs/46560297250; preserve history and all protected files\",\"disposition\":\"rework\",\"handoff\":{\"candidate_sha\":\"e83eeb42481d7e73c4bf3f5852d14e2ce03d7ced\",\"evidence\":[],\"fix_sha\":\"e83eeb42481d7e73c4bf3f5852d14e2ce03d7ced\",\"integration_base_sha\":\"802e352157a7e5a25a70f69fca265efbe5dae76d\",\"integration_merge_sha\":\"146e317f96cce80fb7d33819872e33b09b1f353d\",\"issue\":1,\"next_action\":\"Exact 20-path candidate; verify ordinary regression and structural checks\",\"phase\":\"Validate\",\"pull_request\":2,\"version\":\"v0.0.3.1\"},\"merged_sha\":null}],\"schema_version\":1},\"manifest\":{\"baseline_version\":\"v0.0.3\",\"enforcement\":\"disabled\",\"install_branch\":\"Version-Issues-Hub\",\"package\":\"Version-Issues-Hub\",\"package_files_sha256\":{\"AGENTS.md\":\"0c094a1d3f20fd499adff2c33559f6d90ffd309775e903a06017fed094d15d69\",\"GATE.md\":\"8e0d65502b505ae021efdc0ca52a8c304395532d1ba907a07275f5ccb4675f7c\",\"LIFECYCLE.md\":\"417c421f0188cb7fb36081956ed2150f80d955c26b0f2a0acae8567f75521ce7\",\"README.md\":\"9da27f29fef66e28e94090422ee1c5c6dbef74bbefc77ffdff3d34cd83c4f563\",\"STANDARD.md\":\"b44150fb55ae858e7e92299704e203e242e3284610309c40825f960164855d2b\",\"VIB-LICENSE.md\":\"9eb48619fbc193ab7bb327b090cfcc703000265b83e670f81f231d0b1c43c56e\",\"VIB-NOTICE.md\":\"77c1cdba73b23125222e5f8a2cf4ea9c0e51922035ec8059227000d18fe27ce1\",\"WORKFLOW.md\":\"f2297dc125143c7f617904b5fc4c6dae22b11111a535675e4dbc5258a55ea791\",\"tools/checkpoint.py\":\"6536bb064dacce49dd33516420c578cf0d3e0ab6d21a67891fdd2b792a764f6f\",\"tools/gate.py\":\"da834dc653fdeb2993d56ac2e6a8f79f55bedc5bd0bc10a925bcfb5479bd898d\",\"tools/install.py\":\"4f7e5576b04a208ade0e16aa3535e35f4ecb35bbb1b9735b4ec3b82566e05351\",\"tools/lifecycle.py\":\"13507ed2a3c1666d8acbee01434ea30371e6974b7ba9376b86a235a5cbcea0ff\",\"tools/session.py\":\"05fd008fcd9d690fd017a85b774b342deffd47e0800a271e5c6253224d8ebbd9\",\"tools/standard.py\":\"43ef5fbe9000a8d10f43f1616b9513e366a79e204da88b75d48821c322833e19\"},\"product_baseline_sha\":\"802e352157a7e5a25a70f69fca265efbe5dae76d\",\"product_branch\":\"main\",\"schema_version\":1,\"source_repository\":\"vixttha/Version-Issues-Hub\",\"source_sha\":\"c8d14165a832ea21085338a15aa4950b16f850c9\",\"target_repository\":\"vixttha/Code-Stack\",\"target_repository_id\":1478643543,\"target_version\":\"v0.0.4\"},\"comment\":{\"id\":7298730475,\"issue_url\":\"https://api.github.com/repos/vixttha/Code-Stack/issues/1\",\"body\":\"## Frozen production evidence map — CS-TAF-001 r1 / issue #1\\n\\nProduction remains frozen at da61fb92b41f024481b739709757954bdd56ded1, tree 0eba85cd4f567db29403946ecfedd607703f84d3. Candidate 86cafad017cf54ef8ef8bf7b4da3b94d62928269; VIB Head 35fbde94148d445d218bb7d10ba915501bef1fd0. No product, archive, package, ledger, or acceptance-criteria edits authorized by this evidence mapping.\\n\\n### Evidence classes\\nP = actual-main run https://github.com/vixttha/Code-Stack/actions/runs/46561146915/attempts/1, workflow 436431169, regression (ubuntu-latest) job 142348637002 and regression (windows-latest) job 142348636456. Both exact checkout, Historical regression and foundation structural checks, and Unchanged checkout succeeded; 22 tests per OS.\\nR = direct repository/commit/tree/issue readback and same-agent content review (not a P workflow step).\\nN = prior native tool executions bound to their own exact revisions (not actual-main P runs).\\nD = documented foundation contract, not live adopter or behavioral qualification.\\n\\n| Criterion | Reviewed evidence | Disposition/limitation |\\n| --- | --- | --- |\\n| AC-01 | R: three original archive refs and all 42 source blob/mode pairs compared against BART archive ba2ce5c3c9d07602593078d4c97f89b6cdc6643b | Preservation confirmed separately; no relevant P assertion. |\\n| AC-02 | P: test_historical_engine_and_notices; R: original archive receipts and MIT grant | Local notice/engine verified; archive preservation separate. |\\n| AC-03 | P: original 19 regressions, both OS | Directly exercised. |\\n| AC-04 | R/D: README, AUDIT, state contract and distinct historical/fresh receipts | Content review, not a direct P semantic assertion. |\\n| AC-05 | P: test_example_is_not_a_live_installation; D: LIFECYCLE and manifest example | Shape verified; actual live binding not exercised. |\\n| AC-06 | R/D: state/README.md canonical authority, inherited registry | Documented, not a live state operation. |\\n| AC-07 | P: test_refresh_preserves_approvals_and_flags_evidence_changes; D: state/README.md and STACK.md | Inherited decision preservation exercised; authority boundaries reviewed. |\\n| AC-08 | P: test_example_is_not_a_live_installation | Empty source distribution and absent live manifest verified. |\\n| AC-09 | R/D: 27-file tree, existing Python imports, README and skill | No new mandatory engineering tool in approved scope; not a dedicated P check. |\\n| AC-10 | P: test_contract_entry_and_skill_links; D: AGENTS.md and STACK.md | Entry/links checked; specialist identity content reviewed. |\\n| AC-11 | P: read-only entry assertion; R/D: STACK.md, WORKFLOW.md, AGENTS.md | Explicit authority reviewed; behavior not independently qualified. |\\n| AC-12 | P: entry and skill links, example isolation; D: LIFECYCLE and STACK_MEMORY | Recovery instructions available; no live fresh-session exercise. |\\n| AC-13 | P: five-phase sequence assertion; N: actual VIB transition run 46560804650 | Sequence directly asserted, actual development handoff separately observed. |\\n| AC-14 | R/D: AGENTS, STACK, WORKFLOW and PROPOSAL | Explicit prohibition reviewed; not a dedicated behavioral P assertion. |\\n| AC-15 | P: test_contract_entry_and_skill_links | Basic skill metadata and local links checked; no host certification. |\\n| AC-16 | D: skill and lifecycle pin resolution instructions | Contract only; no live adopter execution. |\\n| AC-17 | D: skill and role specify limitations | Contract only; no live capability-failure exercise. |\\n| AC-18 | R/D: tree and dependency review; scope and skill | No new CLI/MCP product or mandatory host dependency; not direct P assertion. |\\n| AC-19 | R/N: package pin comparison and native Provenistem run https://github.com/vixttha/Code-Stack/actions/runs/46556330287 | Separate tool branch verified; no P check. |\\n| AC-20 | R/N: baseline run 46559647173, claim run 46559790792, audit transition 46560804650 and merged inspection 46561315619 | Actual assignment established; no P check; final native integration disposition still pending. |\\n| AC-21 | P: both hosted jobs, actual output 22/22 each | Directly verified. |\\n| AC-22 | P: exact checkout; R: candidate, preview tree, parents, main and run readback | Revision binding verified. |\\n| AC-23 | R: explicit owner approval recorded in actual merge message and prior issue comment | Authorization precedes merge; not a P check. |\\n| AC-24 | P: exact actual merge checkout, regressions and clean tree; R: actual main readback | Production verified; issue not closed. |\\n\\n### Native policy compatibility finding\\nThe installed tools/standard.py validate_policy requires nonempty checks for every immutable criterion; check_test(post_merge=True) requires push or workflow_dispatch, actual merge SHA, main branch, exact successful job and step identity. verify_merged_destination requires the entire original criteria sequence. Actual merged SHA has only the existing production run. There is no supported manual/readback evidence alternative in this installed Standard policy. Separate verification branches cannot satisfy the actual-main run identity guard. Repeating the current run cannot add missing assertions; modifying main would violate the production freeze. The existing special issue-closure path does not replace integrated acceptance. Do not use fabricated mappings or direct ledger edits.\\n\\n**Disposition:** evidence inventory reconciled; formal native policy remains blocked by representability, not a failed production test. No final integrated/closed claim. Keep #1 active at Head. Any upstream VIB compatibility correction must be explicitly scoped and separately approved; it would need to preserve existing exact-revision test checks, immutable criteria and receipt provenance while supporting separately verified documentary/repository/native-tool evidence. Do not claim or implement .3.2 while this lane is unresolved.\"}}")
PREFIX = "/repos/" + standard.INCIDENT_REPOSITORY
NEW = "a"*40
SOURCE = "b"*40
OLD_TREE = "c"*40
NEW_TREE = "d"*40
UPGRADE_DIGEST = "e"*64

class Replay:
    def __init__(self):
        s=standard
        self.responses={}
        self.writes=[]
        self.state={"prefix":PREFIX,"ref":NEW,"product_sha":s.INCIDENT_MERGE,
                    "ledger":copy.deepcopy(FIXTURE["ledger"]),"handoff":copy.deepcopy(FIXTURE["handoff"]),
                    "manifest":{**copy.deepcopy(FIXTURE["manifest"]),"source_sha":SOURCE}}
        self.old_entries={p:("blob","100644","1"*40) for p in s.INCIDENT_PACKAGE_PATHS|
                          {"vib-install.json",session.LEDGER,session.HANDOFF,"tools/install.py","notes/custom.md"}}
        self.new_entries=dict(self.old_entries)
        for p in s.INCIDENT_PACKAGE_PATHS|{"vib-install.json"}:
            self.new_entries[p]=("blob","100644","f"*40)
        self.refs={**s.INCIDENT_ARCHIVES,"main":s.INCIDENT_MERGE,install.BRANCH:NEW}
        self.responses[PREFIX]={"id":s.INCIDENT_ID,"full_name":s.INCIDENT_REPOSITORY,
                                "private":False,"default_branch":"main"}
        self.responses[PREFIX+"/pulls/2"]={"number":2,"state":"closed","merged":True,
            "merge_commit_sha":s.INCIDENT_MERGE,"base":{"ref":"main","sha":s.INCIDENT_BASE,"repo":{"id":s.INCIDENT_ID}},
            "head":{"ref":"development/v0.0.3.1","sha":s.INCIDENT_HEAD,"repo":{"id":s.INCIDENT_ID}}}
        self.responses[PREFIX+"/issues/comments/7298730475"]=copy.deepcopy(FIXTURE["comment"])
        for sha in (s.INCIDENT_MERGE,s.INCIDENT_HEAD,s.INCIDENT_PREVIEW):
            self.responses[PREFIX+"/git/commits/"+sha]={"sha":sha,"tree":{"sha":s.INCIDENT_TREE},
                "parents":[{"sha":s.INCIDENT_BASE},{"sha":s.INCIDENT_HEAD}] if sha!=s.INCIDENT_HEAD else []}
        self.responses[PREFIX+"/git/commits/"+NEW]={"sha":NEW,"tree":{"sha":NEW_TREE},
                "parents":[{"sha":s.INCIDENT_OLD}],
                "message":"Simulated package upgrade\n\nVIB-Active-Head-Policy: "+UPGRADE_DIGEST}
        self.add_run(s.INCIDENT_PRE,s.INCIDENT_HEAD,"development/v0.0.3.1",s.INCIDENT_WORKFLOW,
                     [(name,id,s.INCIDENT_STEPS) for name,id in s.INCIDENT_JOBS.items()],"pull_request")
        self.add_run(s.INCIDENT_POST,s.INCIDENT_MERGE,"main",s.INCIDENT_WORKFLOW,
                     [("regression (ubuntu-latest)",142348637002,s.INCIDENT_STEPS),
                      ("regression (windows-latest)",142348636456,s.INCIDENT_STEPS)],"push")
        for run,sha,branch,wf,job,step in s.INCIDENT_NATIVE:
            self.add_run(run,sha,branch,wf,[(job,run,[step])],"push")
        self.pr=self.responses[PREFIX+"/pulls/2"]

    def add_run(self,run,sha,branch,wf,job_rows,event):
        root=PREFIX+"/actions/runs/"+str(run)
        data={"id":run,"run_attempt":1,"workflow_id":wf,"event":event,"head_sha":sha,"head_branch":branch,
              "status":"completed","conclusion":"success","pull_requests":[],
              "repository":{"id":standard.INCIDENT_ID},"head_repository":{"id":standard.INCIDENT_ID}}
        self.responses[root]=data
        self.responses[root+"/attempts/1"]=copy.deepcopy(data)
        self.responses[root+"/attempts/1/jobs?per_page=100"]={"total_count":len(job_rows),"jobs":[
            {"name":name,"id":id,"run_id":run,"run_attempt":1,"head_sha":sha,"status":"completed",
             "conclusion":"success","steps":[{"name":step,"status":"completed","conclusion":"success"} for step in steps]}
            for name,id,steps in job_rows]}

    def request(self,method,path,body=None):
        if method!="GET":
            self.writes.append((method,path))
            raise AssertionError("read-only replay")
        if path.startswith(PREFIX+"/git/ref/heads/"):
            branch=path.split("/heads/",1)[1]
            return {"ref":"refs/heads/"+branch,"object":{"type":"commit","sha":self.refs[branch]}}
        if path==install.repo_path(install.SOURCE)+"/git/ref/heads/main":
            return {"ref":"refs/heads/main","object":{"type":"commit","sha":SOURCE}}
        if "/compare/" in path:
            fix,target=path.rsplit("/",1)[1].split("...")
            allowed={(standard.INCIDENT_SOURCE,SOURCE),(standard.INCIDENT_HEAD,standard.INCIDENT_HEAD),
                     (standard.INCIDENT_MERGE,standard.INCIDENT_MERGE)}
            if (fix,target) not in allowed:
                raise AssertionError(("unexpected ancestry",fix,target))
            return {"status":"identical" if fix==target else "ahead","merge_base_commit":{"sha":fix}}
        return copy.deepcopy(self.responses[path])

    def read(self,api,prefix,path,ref):
        assert api is self and prefix==PREFIX and ref==standard.INCIDENT_OLD
        return install.render({session.LEDGER:FIXTURE["ledger"],session.HANDOFF:FIXTURE["handoff"],
                               "vib-install.json":FIXTURE["manifest"]}[path])

    def trees(self,api,prefix,sha,**kwargs):
        assert api is self and prefix==PREFIX
        return (OLD_TREE,dict(self.old_entries)) if sha==standard.INCIDENT_OLD else (NEW_TREE,dict(self.new_entries))

    def policy(self):
        s=standard
        body=self.responses[PREFIX+"/issues/comments/7298730475"]["body"]
        rows=[line for line in body.splitlines() if line.startswith("| AC-")]
        p={"schema_version":1,"outcome":s.CODE_STACK_RECOVERY,
           "head_digest":session.closure_digest(self.state["handoff"]["active"]),"matrix_sha256":session.closure_digest(body),
           "upgrade_policy_sha256":UPGRADE_DIGEST,
           "review_records":[{"criterion":c,"kind":k,"receipt_row":r} for c,k,r in zip(s.INCIDENT_CRITERIA,s.INCIDENT_TYPES,rows)],
           "premerge":{"run":s.INCIDENT_PRE,"attempt":1,"preview_sha":s.INCIDENT_PREVIEW,
                       "jobs":[{"job_id":id,"checkout_sha":s.INCIDENT_PREVIEW,"log_sha256":digest}
                               for id,digest in s.INCIDENT_LOG_DIGESTS.items()]},
           "review":{"schema_version":1,"repository":s.INCIDENT_REPOSITORY,"repository_id":s.INCIDENT_ID,
                     "product_branch":"main","source_sha":SOURCE,"installed_sha":NEW,"pull_request":2,
                     "head_sha":s.INCIDENT_HEAD,"base_sha":s.INCIDENT_BASE,"merge_sha":s.INCIDENT_MERGE,
                     "issues":[{"issue":1,"version":"v0.0.3.1","fix_sha":s.INCIDENT_HEAD,
                                "criteria":[{"text":c,"checks":s.incident_required_checks(n)}
                                            for n,c in enumerate(s.INCIDENT_CRITERIA,1)]}]}}
        self.approve(p)
        return p

    def approve(self,p):
        now=int(time.time())
        p["approval"]={"policy_sha256":session.closure_digest({k:v for k,v in p.items() if k!="approval"}),
                       "owner_decision":"Reviewed simulated fixture only","approved_at":now-1,"expires_at":now+60}

class IncidentReplayTests(unittest.TestCase):
    def setUp(self):
        self.api=Replay()
        self.addCleanup(patch.stopall)
        patch.object(install,"read_text",side_effect=self.api.read).start()
        patch.object(lifecycle,"tree_entries",side_effect=self.api.trees).start()

    def integrate(self,p):
        return session.finish(self.api,self.api.state,"integrated",p["approval"]["owner_decision"],policy=p,issue=1)

    def test_actual_incident_fixture_mixed_evidence_plans_native_integration(self):
        api=self.api
        p=api.policy()
        self.assertEqual(p["matrix_sha256"],standard.INCIDENT_MATRIX_SHA256)
        before=copy.deepcopy(api.state)
        ledger,handoff=self.integrate(p)
        self.assertEqual(ledger["issues"][0]["state"],"integrated")
        self.assertEqual(ledger["issues"][0]["acceptance"],standard.INCIDENT_CRITERIA)
        self.assertEqual(handoff["history"][:-1],before["handoff"]["history"])
        self.assertIsNone(handoff["active"])
        self.assertEqual(handoff["history"][-1]["merged_sha"],standard.INCIDENT_MERGE)
        self.assertEqual(handoff["history"][-1]["handoff"]["evidence"],before["handoff"]["active"]["evidence"]+
                         [f"https://github.com/{standard.INCIDENT_REPOSITORY}/actions/runs/{standard.INCIDENT_POST}/attempts/1"])
        self.assertEqual(session.save(api,api.state,ledger,handoff,policy=p,issue=1)["status"],"planned")
        self.assertEqual(api.state,before)
        self.assertEqual(api.writes,[])

    def test_reject_malformed_or_weakened_approved_policy(self):
        for kind in ("missing criterion","reordered","empty automated","invented manual","wrong log",
                     "wrong digest","wrong source","wrong upgrade receipt","wrong checkout","expired"):
            with self.subTest(kind=kind):
                p=self.api.policy()
                if kind=="missing criterion": p["review"]["issues"][0]["criteria"].pop()
                if kind=="reordered": p["review_records"].reverse()
                if kind=="empty automated": p["review"]["issues"][0]["criteria"][2]["checks"]=[]
                if kind=="invented manual": p["review_records"][0]["receipt_row"]="invented"
                if kind=="wrong log": p["premerge"]["jobs"][0]["log_sha256"]="0"*64
                if kind=="wrong digest": p["head_digest"]="0"*64
                if kind=="wrong source": p["review"]["source_sha"]="0"*40
                if kind=="wrong upgrade receipt": p["upgrade_policy_sha256"]="0"*64
                if kind=="wrong checkout": p["premerge"]["jobs"][0]["checkout_sha"]=standard.INCIDENT_HEAD
                self.api.approve(p)
                if kind=="expired": p["approval"]["expires_at"]=0
                with self.assertRaises(ValueError):
                    self.integrate(p)
        self.assertEqual(self.api.writes,[])

    def test_remote_stale_or_changed_evidence_refuses(self):
        api=self.api
        original=copy.deepcopy(api.responses)
        cases=[(PREFIX+"/actions/runs/"+str(standard.INCIDENT_PRE),"run_attempt",2),
               (PREFIX+"/actions/runs/"+str(standard.INCIDENT_POST),"conclusion","failure"),
               (PREFIX+"/actions/runs/46556330287","conclusion","failure"),
               (PREFIX+"/git/commits/"+standard.INCIDENT_PREVIEW,"tree",{"sha":"0"*40}),
               (PREFIX+"/issues/comments/7298730475","body","changed receipt"),
               (PREFIX+"/pulls/2","merged",False)]
        for path,key,value in cases:
            with self.subTest(path=path,key=key):
                api.responses=copy.deepcopy(original)
                p=api.policy()
                api.responses[path][key]=value
                with self.assertRaises(ValueError):
                    self.integrate(p)
        api.responses=copy.deepcopy(original)
        p=api.policy()
        api.new_entries[session.LEDGER]=("blob","100644","0"*40)
        with self.assertRaisesRegex(ValueError,"preservation tree"):
            self.integrate(p)
        self.assertEqual(api.writes,[])

    def test_ordinary_premerge_still_refuses_missing_association(self):
        api=self.api
        p={"repository_id":standard.INCIDENT_ID,"pull_request":2,"head_sha":standard.INCIDENT_HEAD,
           "base_sha":standard.INCIDENT_BASE,"merge_sha":standard.INCIDENT_PREVIEW}
        with self.assertRaisesRegex(ValueError,"Run PR association"):
            standard.check_pr_run(api.responses[PREFIX+"/actions/runs/"+str(standard.INCIDENT_PRE)],p,
                                  standard.INCIDENT_PRE,1,api=api,prefix=PREFIX)

    def test_incident_upgrade_binding_requires_exact_active_state_and_package_scope(self):
        api=self.api
        old=copy.deepcopy(api.state)
        old["ref"]=standard.INCIDENT_OLD
        old["manifest"]=copy.deepcopy(FIXTURE["manifest"])
        api.refs[install.BRANCH]=old["ref"]
        files={p:"old" for p in standard.INCIDENT_PACKAGE_PATHS|{"tools/install.py"}}
        new={**files,**{p:"new" for p in standard.INCIDENT_PACKAGE_PATHS}}
        new["tools/lifecycle.py"]="PRESERVE_CODE_STACK_HEAD_V1 = True"
        new["tools/standard.py"]='CODE_STACK_RECOVERY = "code_stack_1_mixed_evidence_v1"'
        with patch.object(session,"load",return_value=old):
            self.assertEqual(lifecycle.code_stack_head_state(api,standard.INCIDENT_REPOSITORY,old["ref"]),old)
        b=lifecycle.code_stack_head_binding(api,old,SOURCE,OLD_TREE,files,new)
        self.assertEqual(b["handoff_sha256"],session.closure_digest(old["handoff"]))
        self.assertEqual(b["ledger_sha256"],session.closure_digest(old["ledger"]))
        self.assertEqual(b["installed_sha"],standard.INCIDENT_OLD)
        p={"binding":b}
        api.approve(p)
        lifecycle.check_code_stack_head_policy(p,b)
        with self.assertRaises(ValueError):
            lifecycle.code_stack_head_binding(api,old,SOURCE,OLD_TREE,files,{**new,"unrelated":"new"})
        old["handoff"]["active"]["phase"]="Worker"
        with self.assertRaises(ValueError):
            lifecycle.code_stack_head_binding(api,old,SOURCE,OLD_TREE,files,new)
        self.assertEqual(api.writes,[])

    def test_apply_requires_explicit_incident_owner_flag(self):
        p=self.api.policy()
        ledger,handoff=self.integrate(p)
        with self.assertRaisesRegex(ValueError,"Explicit owner-approved incident publication"):
            session.save(self.api,self.api.state,ledger,handoff,apply=True,policy=p,issue=1)
        self.assertEqual(self.api.writes,[])
