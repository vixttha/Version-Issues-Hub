"""Exercise lifecycle operations against real disposable Git objects, with a simulated GitHub API."""
import copy
import contextlib
import io
import sys
import json
import os
import re
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from tools import install, lifecycle, session

REPO="example/product"
PREFIX="/repos/"+REPO
OLD="a"*40
NEW="b"*40
OLD_FILES={"README.md":"old guide\n","tools/install.py":"old installer\n","tools/session.py":"old session\n"}
NEW_FILES={**OLD_FILES,"README.md":"new guide\n","tools/lifecycle.py":"new lifecycle\n","LIFECYCLE.md":"guide\n"}

class GitApi:
    def __init__(self, path):
        self.path=path
        self.writes=[]
        self.immutable_cache={}
        self.written_blobs=set()
        self.git_processes=0
        self.git("init","--bare","-q")
        assert Path(self.git("rev-parse","--absolute-git-dir")).resolve() == Path(path).resolve()
        self.meta={"full_name":REPO,"id":42,"default_branch":"main","private":False}
        self.product=self.commit(self.tree({"product.txt":"unchanged\n"}),[])
        self.ref("main",self.product)
        self.manifest={"schema_version":1,"package":install.BRANCH,"source_repository":install.SOURCE,
            "source_sha":OLD,"target_repository":REPO,"target_repository_id":42,"product_branch":"main",
            "product_baseline_sha":self.product,"install_branch":install.BRANCH,"baseline_version":"v1.0.6",
            "target_version":"v1.0.7","enforcement":"disabled","package_files_sha256":lifecycle.digest_files(OLD_FILES)}
        self.ledger='{"schema_version":1,"repository":"example/product","issues":[{"issue":7,"version":"v1.0.6.1","state":"integrated","acceptance":["test"]}]}\n'
        self.handoff=install.render({"schema_version":1,"active":None,"history":[{"handoff":{
            "issue":7,"version":"v1.0.6.1","phase":"Head","next_action":"done","fix_sha":self.product,
            "candidate_sha":self.product,"pull_request":8,"evidence":["https://github.com/example/product/actions/runs/1/attempts/1"]},
            "disposition":"integrated","decision":"owner accepted","merged_sha":self.product}]})
        self.initial={**OLD_FILES,"vib-install.json":install.render(self.manifest),
                      session.LEDGER:self.ledger,session.HANDOFF:self.handoff,"notes/custom.md":"keep me\n"}
        self.old=self.commit(self.tree(self.initial),[self.product])
        self.ref(install.BRANCH,self.old)
        self.ahead=True
    def git_env(self):
        env = dict(os.environ)
        for key in ("GIT_DIR","GIT_WORK_TREE","GIT_COMMON_DIR","GIT_INDEX_FILE",
                    "GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES",
                    "GIT_NAMESPACE","GIT_GRAFT_FILE","GIT_REPLACE_REF_BASE","GIT_SHALLOW_FILE"):
            env.pop(key,None)
        return {**env,"GIT_AUTHOR_NAME":"VIB test","GIT_AUTHOR_EMAIL":"vib@example.invalid",
                "GIT_COMMITTER_NAME":"VIB test","GIT_COMMITTER_EMAIL":"vib@example.invalid",
                "GIT_NO_REPLACE_OBJECTS":"1","GIT_INDEX_FILE":str(Path(self.path)/"fixture-index")}

    def git_raw(self,*args,data=None):
        self.git_processes += 1
        return subprocess.check_output(["git","-C",self.path,*args],
            input=data.encode("utf-8") if data is not None else None,
            env=self.git_env()).decode("utf-8")

    def git(self,*args,data=None):
        # Only cache successful reads of immutable exact objects in this
        # disposable repository. Never cache ref observations or API results.
        sha = lambda value: bool(re.fullmatch(r"[0-9a-f]{40}",value))
        immutable = data is None and (
            (len(args)==2 and args[0]=="rev-parse" and re.fullmatch(r"[0-9a-f]{40}\^\{tree\}",args[1]))
            or (len(args)==4 and args[:3]==("ls-tree","-r","-t") and sha(args[3]))
            or (len(args)==5 and args[:4]==("rev-list","--parents","-n","1") and sha(args[4]))
            or (len(args)==3 and args[0]=="merge-base" and sha(args[1]) and sha(args[2])))
        if immutable and args in self.immutable_cache:
            return self.immutable_cache[args]
        value = self.git_raw(*args,data=data).strip()
        if immutable:
            self.immutable_cache[args] = value
        return value

    def tree(self,files,base=None):
        self.git("read-tree",base or "--empty")
        entries = []
        for p,s in files.items():
            blob = lifecycle.blob_id(s)
            if blob not in self.written_blobs:
                assert self.git("hash-object","-w","--stdin",data=s) == blob
                self.written_blobs.add(blob)
            entries.append(f"100644 {blob}\t{p}\n")
        if entries:
            self.git("update-index","--add","--index-info",data="".join(entries))
        return self.git("write-tree")

    def commit(self,tree,parents,message="fixture\n"):
        args=["commit-tree",tree]
        for p in parents: args.extend(["-p",p])
        return self.git(*args,data=message)

    def ref(self,name,sha=None):
        if sha:
            self.git("update-ref","refs/heads/"+name,sha)
        else:
            # Read the ordinary loose fixture ref fresh; symbolic, packed
            # or missing refs fall back to Git. Writes retain the real CAS.
            if name in ("main",install.BRANCH):
                path = Path(self.path)/"refs"/"heads"/name
                try:
                    value = path.read_text(encoding="ascii").strip()
                except FileNotFoundError:
                    pass
                else:
                    if re.fullmatch(r"[0-9a-f]{40}",value):
                        return value
            return self.git("rev-parse","--verify","refs/heads/"+name)

    def read(self,sha,path):
        if re.fullmatch(r"[0-9a-f]{40}",sha):
            tree = self.git("rev-parse",sha+"^{tree}")
            for line in self.git("ls-tree","-r","-t",tree).splitlines():
                meta,p = line.split("\t",1)
                mode,kind,blob = meta.split()
                if p == path and kind == "blob":
                    key = ("blob-read",blob)
                    if key not in self.immutable_cache:
                        self.immutable_cache[key] = self.git_raw("cat-file","blob",blob)
                    return self.immutable_cache[key]
        return self.git_raw("show",sha+":"+path)
    def request(self,method,path,body=None):
        if method!="GET": self.writes.append((method,path,body))
        if path==PREFIX: return self.meta
        if path.startswith("/repos/"+install.SOURCE+"/compare/"):
            return {"status":"ahead" if self.ahead else "diverged","merge_base_commit":{"sha":OLD}}
        if method=="GET" and path.startswith(PREFIX+"/git/ref/heads/"):
            name=path.split("/heads/",1)[1]
            try: sha=self.ref(name)
            except subprocess.CalledProcessError: raise install.ApiError(404) from None
            return {"ref":"refs/heads/"+name,"object":{"type":"commit","sha":sha}}
        if method=="GET" and path.startswith(PREFIX+"/git/commits/"):
            sha=path.rsplit("/",1)[1]
            return {"sha":sha,"tree":{"sha":self.git("rev-parse",sha+"^{tree}")}}
        if method=="GET" and path.startswith(PREFIX+"/git/trees/"):
            sha=path.rsplit("/",1)[1].split("?")[0]
            rows=[]
            for line in self.git("ls-tree","-r","-t",sha).splitlines():
                meta,p=line.split("\t",1); mode,kind,blob=meta.split()
                rows.append({"path":p,"type":kind,"mode":mode,"sha":blob})
            return {"sha":sha,"tree":rows,"truncated":False}
        if method=="POST" and path==PREFIX+"/git/trees":
            return {"sha":self.tree({r["path"]:r["content"] for r in body["tree"]},body.get("base_tree"))}
        if method=="POST" and path==PREFIX+"/git/commits":
            return {"sha":self.commit(body["tree"],body["parents"],body["message"])}
        if method=="PATCH" and path==PREFIX+"/git/refs/heads/"+install.BRANCH:
            assert body["force"] is False
            old=self.ref(install.BRANCH)
            try: self.git("merge-base","--is-ancestor",old,body["sha"])
            except subprocess.CalledProcessError: raise install.ApiError(422) from None
            self.git("update-ref","refs/heads/"+install.BRANCH,body["sha"],old)
            return {}
        if method=="POST" and path==PREFIX+"/git/refs":
            self.git("update-ref",body["ref"],body["sha"],"0"*40)
            return {}
        raise AssertionError((method,path))

class LifecycleTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.api=GitApi(tmp.name)
        self.addCleanup(patch.stopall)
        patch.object(install,"source_files",side_effect=lambda api,sha: dict({OLD:OLD_FILES,NEW:NEW_FILES}[sha])).start()
        patch.object(install,"read_text",side_effect=lambda api,prefix,path,ref:api.read(ref,path)).start()

    def change(self,path,value):
        api=self.api
        old=api.ref(install.BRANCH)
        tree=api.tree({path:value},api.git("rev-parse",old+"^{tree}"))
        new=api.commit(tree,[old]);api.ref(install.BRANCH,new)
        return new

    def test_upgrade_preserves_real_git_state_and_product(self):
        api=self.api
        plan=lifecycle.upgrade(api,REPO,api.old,NEW)
        self.assertEqual(plan["status"],"planned")
        self.assertEqual(api.writes,[])
        result=lifecycle.upgrade(api,REPO,api.old,NEW,apply=True,owner_approved=True)
        self.assertEqual(result["status"],"upgraded")
        new=result["installed_sha"]
        self.assertEqual(api.git("rev-parse",new+"^"),api.old)
        self.assertEqual(api.ref("main"),api.product)
        for p in (session.LEDGER,session.HANDOFF,"notes/custom.md"):
            self.assertEqual(api.git("rev-parse",api.old+":"+p),api.git("rev-parse",new+":"+p))
        self.assertEqual(session.load(api,REPO,new)["manifest"]["source_sha"],NEW)

    def test_legal_review_upgrade_is_plan_only_and_preserves_adopter_license(self):
        api = self.api
        pin = self.change("LICENSE", "adopter-owned license\n")
        candidate = {**NEW_FILES, "VIB-LICENSE.md": "reference only\n",
                     "VIB-NOTICE.md": "REVIEW_ONLY_NOT_A_GRANT\n"}
        with patch.object(install, "source_files", side_effect=lambda api, sha:
                          dict({OLD: OLD_FILES, NEW: candidate}[sha])):
            plan = lifecycle.upgrade(api, REPO, pin, NEW)
            self.assertIn("VIB-LICENSE.md", plan["changed_paths"])
            self.assertIn("VIB-NOTICE.md", plan["changed_paths"])
            self.assertNotIn("LICENSE", plan["changed_paths"])
            for prepare in (False, True):
                with self.assertRaisesRegex(ValueError, "not authorized"):
                    lifecycle.upgrade(api, REPO, pin, NEW, apply=True,
                                      owner_approved=True, prepare_only=prepare)
            self.assertEqual(api.writes, [])
            self.assertEqual(api.ref(install.BRANCH), pin)
            self.assertEqual(api.ref("main"), api.product)
            self.assertEqual(api.read(pin, "LICENSE"), "adopter-owned license\n")
            for p in (session.LEDGER, session.HANDOFF, "notes/custom.md"):
                self.assertEqual(api.read(pin, p), api.read(api.old, p))
            collided = self.change("VIB-NOTICE.md", "adopter-owned\n")
            with self.assertRaisesRegex(ValueError, "collides"):
                lifecycle.upgrade(api, REPO, collided, NEW)
            self.assertEqual(api.writes, [])

    def test_approved_notice_preserves_shared_law_exclusions_and_mit_text(self):
        root = Path(__file__).resolve().parents[1]
        notice = (root / "VIB-NOTICE.md").read_text(encoding="utf-8")
        self.assertIn("VIB_LICENSE_TERMS_APPROVED", notice)
        self.assertIn("excluded from the restrictive grant", notice)
        self.assertIn("Prior licensed revisions", notice)
        self.assertIn("Ownership and separate lawful permission", notice)
        # Verify embedded, verbatim MIT texts against immutable upstream Git blob IDs.
        import re
        notices = re.findall(r"```text\n(.*?)\n```", notice, re.DOTALL)
        self.assertEqual(len(notices), 3)
        self.assertEqual([lifecycle.blob_id(value + "\n") for value in notices],
                         ["1466aeaa07d9f7fd502ca697353b5feace5f4e5a","2fca5f35039b9b1eb3c3d193219411a9cf0765f1","30e65839065c0ea88ca00a2de47d65de4313e154"])
        laws = (root / "ENGINEERING-LAWS.md").read_text(encoding="utf-8")
        start, end = "<!-- engineering-laws:start -->", "<!-- engineering-laws:end -->"
        shared = laws[laws.index(start):laws.index(end) + len(end)]
        for name in ("README.md", "AGENTS.md"):
            self.assertIn(shared, (root / "install/branch" / name).read_text(encoding="utf-8"))

    def test_approved_legal_package_fresh_install_and_upgrade(self):
        # Real installer and lifecycle with disposable Git objects; no live GitHub writes.
        api = self.api
        root = Path(__file__).resolve().parents[1]
        package = {dest: (root / src).read_text(encoding="utf-8")
                   for src, dest in install.PACKAGE.items()}
        self.assertEqual(len(package), 14)
        self.assertIn("VIB_LICENSE_TERMS_APPROVED", package["VIB-NOTICE.md"])
        self.assertNotIn("LICENSE", package)
        with patch.object(install, "source_files", side_effect=lambda api, sha:
                          dict({OLD: OLD_FILES, NEW: package}[sha])):
            pin = self.change("LICENSE", "adopter-owned license\n")
            before = {p: api.read(pin, p) for p in
                      ("LICENSE", session.LEDGER, session.HANDOFF, "notes/custom.md")}
            upgraded = lifecycle.upgrade(api, REPO, pin, NEW, apply=True,
                                         owner_approved=True)["installed_sha"]
            self.assertEqual(api.ref("main"), api.product)
            self.assertEqual({p: api.read(upgraded, p) for p in before}, before)
            self.assertEqual(session.load(api, REPO, upgraded)["manifest"]
                             ["package_files_sha256"], lifecycle.digest_files(package))
            for path, content in package.items():
                self.assertEqual(api.read(upgraded, path), content)
            # Fresh-install path in the disposable fixture only.
            api.git("update-ref", "-d", "refs/heads/" + install.BRANCH, upgraded)
            fresh = install.install(api, REPO, NEW, "v1.0.6", True)["installed_sha"]
            self.assertEqual(api.ref("main"), api.product)
            self.assertEqual(api.git("rev-parse", fresh + "^"), api.product)
            observed = session.load(api, REPO, fresh)
            self.assertEqual(observed["manifest"]["package_files_sha256"],
                             lifecycle.digest_files(package))
            self.assertEqual(observed["ledger"]["issues"], [])
            for path, content in package.items():
                self.assertEqual(api.read(fresh, path), content)
        install.require_publishable_package(package)

    def test_compatible_upgrade_preserves_bounded_residuals_and_git_blobs(self):
        from test_session import BoundedAcceptanceLifecycleTests
        fixture = BoundedAcceptanceLifecycleTests()
        fixture.setUp()
        policy = fixture.post()
        ledger, handoff = session.reconcile(fixture.api, fixture.state, 247,
                                             policy["approval"]["owner_decision"], policy=policy)
        api = self.api
        ledger["repository"] = REPO
        staged, bounded = handoff["history"]
        for archive in (staged, bounded):
            archive["handoff"]["evidence"] = [link.replace("example/existing", REPO)
                                               for link in archive["handoff"]["evidence"]]
        earlier = copy.deepcopy(staged)
        for key in session.PIN_KEYS:
            earlier["handoff"].pop(key)
        handoff["history"].insert(0, earlier)
        pre = fixture.approve({**policy["premerge"], "repository": REPO, "product_branch": "main",
                               "archive_index": 1, "archive_sha256": session.closure_digest(staged)})
        policy["merged_at"] = pre["approval"]["approved_at"]
        policy["premerge"], policy["premerge_sha256"] = pre, session.closure_digest(pre)
        policy["actual_merge_sha"] = bounded["merged_sha"] = api.product
        for group in [policy["required_checks"], *policy["exclusion_checks"].values()]:
            for check in group:
                check["checkout_sha"] = api.product
        policy = fixture.approve(policy)
        bounded["bounded_receipt"].update(policy=policy, policy_sha256=session.closure_digest(policy))
        reader = {f"tools/{name}.py": (Path(session.__file__).parent / f"{name}.py").read_text(encoding="utf-8")
                  for name in ("checkpoint", "session", "standard")}
        old_package = {**OLD_FILES, **reader}
        root = Path(__file__).resolve().parents[1]
        replacement = {dest: (root / src).read_text(encoding="utf-8")
                       for src, dest in install.PACKAGE.items()}
        manifest = {**api.manifest, "package_files_sha256": lifecycle.digest_files(old_package)}
        previous = api.ref(install.BRANCH)
        tree = api.tree({**old_package, "vib-install.json": install.render(manifest),
                         session.LEDGER: install.render(ledger), session.HANDOFF: install.render(handoff)},
                        api.git("rev-parse", previous + "^{tree}"))
        pin = api.commit(tree, [previous])
        api.ref(install.BRANCH, pin)
        marker_only = {**replacement, "tools/session.py": replacement["tools/session.py"]
                       .replace("def validate_handoff(handoff, ledger):",
                                "def validate_handoff(handoff, ledger):\n    raise ValueError('incompatible replacement')")}
        self.assertNotEqual(marker_only, replacement)
        self.assertTrue(session.supports_bounded_receipts(marker_only))
        with patch.object(install, "source_files", side_effect=lambda _, sha: {OLD: old_package, NEW: marker_only}[sha]):
            with self.assertRaisesRegex(ValueError, "exact replacement reader"):
                lifecycle.upgrade(api, REPO, pin, NEW, apply=True, owner_approved=True)
        self.assertEqual(api.writes, [])
        self.assertEqual(api.ref(install.BRANCH), pin)
        with patch.object(install, "source_files", side_effect=lambda _, sha: {OLD: old_package, NEW: replacement}[sha]):
            prepared = lifecycle.upgrade(api, REPO, pin, NEW, apply=True,
                                         owner_approved=True, prepare_only=True)
            self.assertFalse(prepared["ref_moved"])
            self.assertEqual(api.ref(install.BRANCH), pin)
            with tempfile.TemporaryDirectory() as sandbox:
                sandbox = Path(sandbox)
                paths = [*replacement, "vib-install.json", session.LEDGER, session.HANDOFF]
                original = {}
                for path in paths:
                    raw = api.read(prepared["prepared_sha"], path).encode("utf-8")
                    if path in replacement:
                        self.assertEqual(raw, replacement[path].encode("utf-8"))
                    original[path] = raw
                    destination = sandbox / path
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    destination.write_bytes(raw)
                # The import starts in an isolated interpreter and resolves
                # only the package actually present in the proposed tree.
                script = """
import hashlib
from pathlib import Path
import sys
sys.path.insert(0, str(Path.cwd()))
from tools import checkpoint, session
assert Path(session.__file__).resolve() == Path("tools/session.py").resolve()
def read(path):
    return checkpoint.parse_json(Path(path).read_bytes().decode("utf-8"))
manifest = read("vib-install.json")
for path, digest in manifest["package_files_sha256"].items():
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == digest
ledger, handoff = read(session.LEDGER), read(session.HANDOFF)
session.validate_handoff(handoff, ledger)
assert handoff["history"][0]["disposition"] == "staged"
assert ledger["issues"][0]["state"] == "bounded_integrated"
assert len(session.bounded_archive_receipt(handoff["history"][-1], ledger, handoff["history"], 2)) == 1
handoff["history"][-1]["bounded_receipt"]["schema_version"] = 99
try:
    session.validate_handoff(handoff, ledger)
except ValueError:
    pass
else:
    raise AssertionError("Unsupported receipt version was accepted")
"""
                for _ in range(2):
                    completed = subprocess.run([sys.executable, "-I", "-B", "-c", script], cwd=sandbox,
                                               capture_output=True, text=True, timeout=30)
                    self.assertEqual(completed.returncode, 0, completed.stderr)
                    self.assertEqual({p: (sandbox / p).read_bytes() for p in paths}, original)
                self.assertEqual(api.ref(install.BRANCH), pin)
            request = api.request

            def fail_publication(method, path, body=None):
                if method == "PATCH":
                    raise install.ApiError(503, method, "upgrade ref")
                return request(method, path, body)

            with patch.object(api, "request", side_effect=fail_publication):
                with self.assertRaises(install.ApiError):
                    lifecycle.upgrade(api, REPO, pin, NEW, apply=True, owner_approved=True)
            self.assertEqual(api.ref(install.BRANCH), pin)
            self.assertEqual(session.load(api, REPO, pin)["handoff"], handoff)
            result = lifecycle.upgrade(api, REPO, pin, NEW, apply=True, owner_approved=True)
            self.assertEqual(result["tree_sha"], prepared["tree_sha"])
            fresh = session.load(api, REPO, result["installed_sha"])
            self.assertEqual(fresh["ledger"], ledger)
            self.assertEqual(fresh["handoff"], handoff)
            self.assertFalse(result["integration_debt_resolved"])
            self.assertEqual(session.unresolved_integration_debt(fresh)[0]["issue"], 247)
            for path in (session.LEDGER, session.HANDOFF):
                self.assertEqual(api.git("rev-parse", pin + ":" + path),
                                 api.git("rev-parse", result["installed_sha"] + ":" + path))
            with self.assertRaisesRegex(ValueError, "advanced"):
                lifecycle.upgrade(api, REPO, pin, NEW, apply=True, owner_approved=True)
            self.assertEqual(api.ref(install.BRANCH), result["installed_sha"])

    def test_replacement_reader_without_bounded_support_refuses_before_writes(self):
        from test_session import BoundedAcceptanceLifecycleTests
        fixture = BoundedAcceptanceLifecycleTests()
        fixture.setUp()
        policy = fixture.post()
        ledger, handoff = session.reconcile(fixture.api, fixture.state, 247,
                                             policy["approval"]["owner_decision"], policy=policy)
        bounded = {**fixture.state, "ledger": ledger, "handoff": handoff}
        session.validate_handoff(handoff, ledger)
        fixture.api.writes.clear()
        with patch.object(lifecycle, "idle_state", return_value=bounded), \
             patch.object(lifecycle.install, "source_files", side_effect=[
                 OLD_FILES, {**NEW_FILES, "tools/session.py": "BOUNDED_READER_V1 = True\n"}]), \
             patch.object(fixture.api, "request", wraps=lambda *_: {
                 "status": "ahead", "merge_base_commit": {"sha": "a" * 40}}):
            with self.assertRaisesRegex(ValueError, "cannot read bounded"):
                lifecycle.upgrade(fixture.api, "example/existing", bounded["ref"], NEW, apply=True, owner_approved=True)
        self.assertEqual(fixture.api.writes, [])

    def test_upgrade_requires_owner_and_current_revision(self):
        api=self.api
        with self.assertRaisesRegex(ValueError,"owner approval"):
            lifecycle.upgrade(api,REPO,api.old,NEW,apply=True)
        self.change("notes/custom.md","changed")
        with self.assertRaisesRegex(ValueError,"advanced"):
            lifecycle.upgrade(api,REPO,api.old,NEW)
        self.assertEqual(api.writes,[])

    def test_non_descendant_and_collision_refused(self):
        api=self.api;api.ahead=False
        with self.assertRaisesRegex(ValueError,"advance"):
            lifecycle.upgrade(api,REPO,api.old,NEW)
        api.ahead=True
        new=self.change("LIFECYCLE.md","adopter-owned")
        with self.assertRaisesRegex(ValueError,"collides"):
            lifecycle.upgrade(api,REPO,new,NEW,apply=True,owner_approved=True)
        self.assertEqual(api.writes,[])

    def test_active_or_staged_and_enabled_refused(self):
        api=self.api
        ledger=json.loads(api.ledger);ledger["issues"][0]["state"]="staged"
        new=self.change(session.LEDGER,install.render(ledger))
        with self.assertRaisesRegex(ValueError,"active work"):
            lifecycle.prepare_retirement(api,REPO,new)
        api.ref(install.BRANCH,api.old)
        new=self.change("vib-install.json",install.render({**api.manifest,"enforcement":"enabled"}))
        with self.assertRaisesRegex(ValueError,"enforced mode"):
            lifecycle.upgrade(api,REPO,new,NEW)
        self.assertEqual(api.writes,[])

    def test_upgrade_and_retirement_refuse_unverified_legacy_debt(self):
        api = self.api
        ledger, handoff = json.loads(api.ledger), json.loads(api.handoff)
        ledger["issues"][0]["state"] = "deferred"
        archive = handoff["history"][0]
        archive.update(disposition="deferred", merged_sha=None, decision="Legacy deferral")
        self.change(session.LEDGER, install.render(ledger))
        pin = self.change(session.HANDOFF, install.render(handoff))
        original = api.read(pin, session.HANDOFF)

        plan = lifecycle.upgrade(api, REPO, pin, NEW)
        self.assertEqual(plan["integration_debt_upgrade_blockers"], [7])
        self.assertFalse(plan["integration_debt_resolved"])
        with self.assertRaisesRegex(ValueError, "Reconcile unverified integration debt"):
            lifecycle.upgrade(api, REPO, pin, NEW, apply=True, owner_approved=True)
        with self.assertRaisesRegex(ValueError, "integration debt before retirement"):
            lifecycle.prepare_retirement(api, REPO, pin)
        self.assertEqual(api.writes, [])
        self.assertEqual(api.ref(install.BRANCH), pin)
        self.assertEqual(api.read(pin, session.HANDOFF), original)
        self.assertEqual(api.ref("main"), api.product)

    def test_active_head_upgrade_refuses_without_touching_staged_or_deferred_records(self):
        api = self.api
        ledger, handoff = json.loads(api.ledger), json.loads(api.handoff)
        ledger["issues"][0]["state"] = "deferred"
        original = handoff["history"][0]
        original.update(disposition="deferred", merged_sha=None, decision="Unresolved original fix")
        staged = copy.deepcopy(original)
        staged.update(disposition="staged", decision="Separately staged fix")
        staged["handoff"].update(issue=8, version="v1.0.6.2", pull_request=9)
        handoff["history"].append(staged)
        handoff["active"] = {**staged["handoff"], "issue": 120, "version": "v1.0.6.3",
                             "pull_request": 124}
        ledger["issues"].extend([
            {"issue": 8, "version": "v1.0.6.2", "state": "staged", "acceptance": ["Staged work"]},
            {"issue": 120, "version": "v1.0.6.3", "state": "in_progress", "acceptance": ["Active work"]},
        ])
        session.validate_handoff(handoff, ledger)
        self.change(session.LEDGER, install.render(ledger))
        pin = self.change(session.HANDOFF, install.render(handoff))
        for flags, reason in (
                ({}, "Finish active work"),
                ({"preserve_staged": True}, "Finish active work"),
                ({"preserve_deferred": True}, "Finish active work"),
                ({"preserve_staged": True, "preserve_deferred": True}, "separate explicit mode")):
            with self.subTest(flags=flags), self.assertRaisesRegex(ValueError, reason):
                lifecycle.upgrade(api, REPO, pin, NEW, apply=True, owner_approved=True, **flags)
        self.assertEqual(api.writes, [])
        self.assertEqual(api.ref(install.BRANCH), pin)
        self.assertEqual(api.read(pin, session.HANDOFF), install.render(handoff))
        self.assertEqual(api.read(pin, session.LEDGER), install.render(ledger))

    def test_deferred_package_preservation_binding_is_exact_and_idle_only(self):
        import time
        api = self.api
        ledger,handoff = json.loads(api.ledger),json.loads(api.handoff)
        ledger["issues"][0]["state"] = "deferred"
        handoff["history"][0].update(disposition="deferred",merged_sha=None,decision="Owner holds this fix")
        self.change(session.LEDGER,install.render(ledger))
        pin = self.change(session.HANDOFF,install.render(handoff))
        state = session.load(api,REPO,pin)
        tree,_ = lifecycle.tree_entries(api,PREFIX,pin)
        binding = lifecycle.deferred_package_binding(state,NEW,tree,OLD_FILES,NEW_FILES)
        self.assertEqual(len(binding["obligations"]),1)
        self.assertEqual(binding["obligations"][0]["archive_sha256"],
                         session.closure_digest(handoff["history"][0]))
        now = int(time.time())
        policy = {"binding":binding,"owner_decision":"Fixture preserves debt only",
                  "reasons":[{"archive_index":0,"reason":"Held pending owner review"}],
                  "approved_at":now,"expires_at":now+3600}
        lifecycle.check_deferred_package_policy(policy,binding)
        mixed = copy.deepcopy(state)
        staged = copy.deepcopy(mixed["handoff"]["history"][0])
        staged["disposition"] = "staged"
        mixed["handoff"]["history"].insert(0,staged)
        with self.assertRaisesRegex(ValueError,"retained staged debt"):
            lifecycle.deferred_package_binding(mixed,NEW,tree,OLD_FILES,NEW_FILES)
        for changed in ({**policy,"reasons":[]},{**policy,"expires_at":now},
                        {**policy,"binding":{**binding,"new_source":"0"*40}}):
            with self.assertRaises(ValueError):
                lifecycle.check_deferred_package_policy(changed,binding)
        with self.assertRaisesRegex(ValueError,"restricted to VIB self-use"):
            lifecycle.upgrade(api,REPO,pin,NEW,preserve_deferred=True)
        self.assertEqual(api.writes,[])
        self.assertEqual(api.read(pin,session.HANDOFF),install.render(handoff))
        # Exercise the self-use path against disposable Git. The product
        # object is the new source identity; no real installation is written.
        root = Path(__file__).resolve().parents[1]
        package = {**NEW_FILES, **{name:(root/name).read_text(encoding="utf-8")
                   for name in ("tools/install.py","tools/session.py","tools/lifecycle.py")}}
        with patch.object(install,"SOURCE",REPO):
            pin = self.change("vib-install.json",install.render({**api.manifest,"source_repository":REPO}))
            source = api.product
            request = api.request
            def scoped(method,path,body=None):
                if method == "GET" and path == PREFIX+"/compare/"+source+"..."+source:
                    return {"status":"identical","merge_base_commit":{"sha":source}}
                return request(method,path,body)
            with patch.object(api,"request",side_effect=scoped), patch.object(install,"source_files",
                    side_effect=lambda _,sha:dict({OLD:OLD_FILES,source:package}[sha])):
                plan = lifecycle.upgrade(api,REPO,pin,source,preserve_deferred=True)
                binding = plan["deferred_package_binding"]
                approval = {**policy,"binding":binding}
                for invalid in (None,{**approval,"reasons":[]}):
                    with self.assertRaises(ValueError):
                        lifecycle.upgrade(api,REPO,pin,source,preserve_deferred=True,
                                          deferred_policy=invalid,apply=True,owner_approved=True)
                self.assertEqual(api.writes,[])
                result = lifecycle.upgrade(api,REPO,pin,source,preserve_deferred=True,
                                deferred_policy=approval,apply=True,owner_approved=True)
                upgraded = result["installed_sha"]
                self.assertFalse(result["deferred_integration_verified"])
                self.assertEqual(result["deferred_policy_sha256"],session.closure_digest(approval))
                for path in (session.LEDGER,session.HANDOFF,"notes/custom.md"):
                    self.assertEqual(api.read(upgraded,path),api.read(pin,path))
                observed = session.load(api,REPO,upgraded)
                self.assertEqual(observed["ledger"]["issues"][0]["state"],"deferred")
                self.assertEqual(api.ref("main"),source)

    def test_upgrade_refuses_terminal_integrated_distinct_historical_fix(self):
        api = self.api
        handoff = json.loads(api.handoff)
        earlier = copy.deepcopy(handoff["history"][0])
        fix = api.commit(api.tree({"product.txt": "unintegrated older fix\n"}), [api.product])
        earlier["handoff"].update(fix_sha=fix, candidate_sha=fix)
        earlier.update(disposition="staged", merged_sha=None, decision="Earlier distinct fix staged")
        handoff["history"].insert(0, earlier)
        pin = self.change(session.HANDOFF, install.render(handoff))
        plan = lifecycle.upgrade(api, REPO, pin, NEW)
        self.assertEqual(plan["integration_debt_upgrade_blockers"], [7])
        self.assertEqual(plan["integration_debt_archive_blockers"], [{"issue": 7,
            "archive_sha256": session.closure_digest(earlier), "fix_sha": fix}])
        for prepare in (False, True):
            with self.assertRaisesRegex(ValueError, "Reconcile unverified integration debt"):
                lifecycle.upgrade(api, REPO, pin, NEW, apply=True, owner_approved=True,
                                  prepare_only=prepare)
        self.assertEqual(api.writes, [])
        self.assertEqual(api.ref(install.BRANCH), pin)
        self.assertEqual(api.ref("main"), api.product)
        self.assertEqual(api.read(pin, session.HANDOFF), install.render(handoff))

    def staged_upgrade_fixture(self):
        api = self.api
        ledger = json.loads(api.ledger)
        ledger["issues"][0]["state"] = "staged"
        history = json.loads(api.handoff)
        history["history"][0].update(disposition="staged", merged_sha=None)
        self.change(session.LEDGER, install.render(ledger))
        pin = self.change(session.HANDOFF, install.render(history))
        head = api.commit(api.tree({"product.txt":"later engineering work\\n"}), [api.product])
        pr = {"number":8, "state":"open", "merged":False,
              "base":{"ref":"main", "sha":api.product, "repo":{"id":42}},
              "head":{"sha":head, "repo":{"id":42}}}
        request = api.request
        def scoped(method, path, body=None):
            if method == "GET" and path == PREFIX + "/pulls/8":
                return copy.deepcopy(pr)
            if method == "GET" and path.startswith(PREFIX + "/compare/"):
                old, new = path.rsplit("/",1)[1].split("...")
                merge_base = api.git("merge-base", old, new)
                return {"status":"identical" if old == new else "ahead" if merge_base == old else "diverged",
                        "merge_base_commit":{"sha":merge_base}}
            return request(method, path, body)
        patch.object(api, "request", side_effect=scoped).start()
        actual_session = (Path(__file__).resolve().parents[1]/"tools/session.py").read_text(encoding="utf-8")
        patch.object(install, "source_files", side_effect=lambda api,sha:
                     dict({OLD:OLD_FILES, NEW:{**NEW_FILES,"tools/session.py":actual_session}}[sha])).start()
        return pin, pr

    def test_staged_preserving_upgrade_requires_exact_scope_and_preserves_bytes(self):
        api = self.api
        pin, pr = self.staged_upgrade_fixture()
        with self.assertRaisesRegex(ValueError,"active work"):
            lifecycle.upgrade(api,REPO,pin,NEW)
        with self.assertRaisesRegex(ValueError,"active work"):
            lifecycle.prepare_retirement(api,REPO,pin)
        plan = lifecycle.upgrade(api,REPO,pin,NEW,preserve_staged=True)
        self.assertFalse(plan["staged_integration_verified"])
        self.assertEqual(plan["staged_scope"]["staged"][0]["candidate_sha"],api.product)
        self.assertEqual(plan["staged_scope"]["staged"][0]["current_head"],pr["head"]["sha"])
        self.assertEqual(api.writes,[])
        digest = plan["staged_scope_sha256"]
        for scope in (None,"0"*64):
            with self.assertRaisesRegex(ValueError,"scope digest"):
                lifecycle.upgrade(api,REPO,pin,NEW,apply=True,owner_approved=True,
                                  preserve_staged=True,staged_scope_sha256=scope)
        with self.assertRaisesRegex(ValueError,"owner approval"):
            lifecycle.upgrade(api,REPO,pin,NEW,apply=True,preserve_staged=True,staged_scope_sha256=digest)
        self.assertEqual(api.writes,[])
        prepared = lifecycle.upgrade(api,REPO,pin,NEW,apply=True,owner_approved=True,
                                     prepare_only=True,preserve_staged=True,staged_scope_sha256=digest)
        self.assertEqual(api.ref(install.BRANCH),pin)
        self.assertFalse(prepared["ref_moved"])
        new = lifecycle.upgrade(api,REPO,pin,NEW,apply=True,owner_approved=True,
                                preserve_staged=True,staged_scope_sha256=digest)["installed_sha"]
        self.assertEqual(api.ref("main"),api.product)
        for path in (session.LEDGER,session.HANDOFF,"notes/custom.md"):
            self.assertEqual(api.git("rev-parse",pin+":"+path),api.git("rev-parse",new+":"+path))
        state = session.load(api,REPO,new)
        self.assertTrue(state["closure_supported"])
        self.assertEqual(state["ledger"]["issues"][0]["state"],"staged")
        self.assertEqual(state["handoff"]["schema_version"],1)

    def test_staged_preserving_upgrade_refuses_changed_pr_or_missing_capability(self):
        api = self.api
        pin, pr = self.staged_upgrade_fixture()
        plan = lifecycle.upgrade(api,REPO,pin,NEW,preserve_staged=True)
        digest = plan["staged_scope_sha256"]
        original = copy.deepcopy(pr)
        for changes in ({"merged":True}, {"state":"closed"}, {"base":{**pr["base"],"ref":"other"}},
                        {"head":{**pr["head"],"repo":{"id":43}}}):
            pr.update(changes)
            with self.assertRaisesRegex(ValueError,"PR identity"):
                lifecycle.upgrade(api,REPO,pin,NEW,apply=True,owner_approved=True,
                                  preserve_staged=True,staged_scope_sha256=digest)
            pr.clear(); pr.update(copy.deepcopy(original))
        pr["head"]["sha"] = api.commit(api.tree({"other":"unrelated"}), [])
        with self.assertRaises((ValueError,subprocess.CalledProcessError)):
            lifecycle.upgrade(api,REPO,pin,NEW,preserve_staged=True)
        pr.clear(); pr.update(copy.deepcopy(original))
        with patch.object(install,"source_files",side_effect=lambda api,sha:dict({OLD:OLD_FILES,NEW:NEW_FILES}[sha])):
            with self.assertRaisesRegex(ValueError,"closure capability"):
                lifecycle.upgrade(api,REPO,pin,NEW,preserve_staged=True)
        self.assertEqual(api.writes,[])
        self.assertEqual(api.ref(install.BRANCH),pin)

    def test_archive_preserves_exact_history_without_deletion(self):
        api=self.api
        plan=lifecycle.prepare_retirement(api,REPO,api.old)
        self.assertEqual(api.writes,[])
        result=lifecycle.prepare_retirement(api,REPO,api.old,apply=True,owner_approved=True)
        self.assertEqual(result["status"],"archive_verified")
        self.assertFalse(result["installation_removed"])
        self.assertEqual(api.ref(result["archive_branch"]),api.old)
        self.assertEqual(api.ref(install.BRANCH),api.old)
        self.assertEqual(api.ref("main"),api.product)
        lifecycle.prepare_retirement(api,REPO,api.old,apply=True,owner_approved=True)
        self.assertEqual(len(api.writes),1)

    def test_archive_collision_refused(self):
        api=self.api;api.ref("archive/vib/"+api.old,api.product)
        with self.assertRaisesRegex(ValueError,"occupied"):
            lifecycle.prepare_retirement(api,REPO,api.old,apply=True,owner_approved=True)
        self.assertEqual(api.writes,[])


    def test_fresh_cli_install_upgrade_archive_remove_restore(self):
        api=self.api
        # Only a disposable fixture ref is deleted. The initialized product is retained.
        api.git("update-ref","-d","refs/heads/"+install.BRANCH,api.old)
        def cli(entry, args):
            stdout=io.StringIO()
            with patch.object(install,"GitHub",return_value=api), \
                 patch.object(sys,"argv",["vib"]+args), \
                 patch.dict(os.environ,{"GH_TOKEN":"fixture-only"}), \
                 contextlib.redirect_stdout(stdout):
                entry()
            return json.loads(stdout.getvalue())
        args=["--target",REPO,"--source-sha",OLD,"--baseline","v1.0.6"]
        plan=cli(install.main,args)
        self.assertEqual(plan["status"],"planned")
        self.assertEqual(api.writes,[])
        installed=cli(install.main,args+["--apply"])
        first=installed["installed_sha"]
        self.assertEqual(api.ref(install.BRANCH),first)
        self.assertEqual(api.git("rev-parse",first+"^"),api.product)
        self.assertEqual(session.load(api,REPO,first)["ledger"]["issues"],[])
        before={p:api.git("rev-parse",first+":"+p) for p in (session.LEDGER,session.HANDOFF)}
        new=cli(lifecycle.main,["--target",REPO,"--expected-sha",first,"upgrade",
                    "--source-sha",NEW,"--apply","--owner-approved"])["installed_sha"]
        archive=cli(lifecycle.main,["--target",REPO,"--expected-sha",new,"prepare-retirement",
                    "--apply","--owner-approved"])
        self.assertEqual(api.ref(archive["archive_branch"]),new)
        self.assertEqual(api.ref(install.BRANCH),new)
        # Simulate separate owner-authorized removal with Git's exact expected-old ref.
        api.git("update-ref","-d","refs/heads/"+install.BRANCH,new)
        with self.assertRaisesRegex(ValueError,"not installed"):
            session.load(api,REPO)
        self.assertEqual(api.ref(archive["archive_branch"]),new)
        api.git("update-ref","refs/heads/"+install.BRANCH,new,"0"*40)
        self.assertEqual(session.load(api,REPO,new)["manifest"]["source_sha"],NEW)
        self.assertEqual(before,{p:api.git("rev-parse",new+":"+p) for p in before})
        self.assertEqual(api.ref("main"),api.product)

    def test_competing_writer_during_upgrade_cannot_be_overwritten(self):
        api=self.api
        original=api.request
        competing=[]
        def race(method,path,body=None):
            if method=="PATCH":
                competing.append(self.change("notes/custom.md","concurrent work\n"))
            return original(method,path,body)
        api.request=race
        with self.assertRaises(install.ApiError):
            lifecycle.upgrade(api,REPO,api.old,NEW,apply=True,owner_approved=True)
        self.assertEqual(api.ref(install.BRANCH),competing[0])
        self.assertEqual(api.read(competing[0],"notes/custom.md"),"concurrent work\n")
        self.assertEqual(api.ref("main"),api.product)


    def test_prepared_upgrade_moves_no_ref_and_can_be_confirmed_after_external_advance(self):
        api=self.api
        result=lifecycle.upgrade(api,REPO,api.old,NEW,apply=True,owner_approved=True,prepare_only=True)
        self.assertEqual(result["status"],"prepared")
        self.assertFalse(result["ref_moved"])
        self.assertEqual(api.ref(install.BRANCH),api.old)
        self.assertEqual(api.ref("main"),api.product)
        self.assertEqual([w[0] for w in api.writes],["POST","POST"])
        new=result["prepared_sha"]
        self.assertEqual(api.git("rev-parse",new+"^"),api.old)
        for p in (session.LEDGER,session.HANDOFF,"notes/custom.md"):
            self.assertEqual(api.git("rev-parse",api.old+":"+p),api.git("rev-parse",new+":"+p))
        api.request("PATCH",PREFIX+"/git/refs/heads/"+install.BRANCH,{"sha":new,"force":False})
        self.assertEqual(session.load(api,REPO,new)["manifest"]["source_sha"],NEW)
        archive=lifecycle.prepare_retirement(api,REPO,new,apply=True,owner_approved=True)
        self.assertEqual(api.ref(archive["archive_branch"]),new)

    def test_prepare_requires_explicit_apply_and_owner(self):
        with self.assertRaisesRegex(ValueError,"Prepare-only requires"):
            lifecycle.upgrade(self.api,REPO,self.api.old,NEW,prepare_only=True)
        with self.assertRaisesRegex(ValueError,"owner approval"):
            lifecycle.upgrade(self.api,REPO,self.api.old,NEW,apply=True,prepare_only=True)
        self.assertEqual(self.api.writes,[])

    def test_fixture_preserves_exact_utf8_and_line_endings(self):
        value = "é\nsecond\r\nlast\n"
        tree = self.api.tree({"byte-probe.txt": value})
        commit = self.api.commit(tree, [])
        self.assertEqual(self.api.read(commit, "byte-probe.txt"), value)
        self.assertEqual(self.api.git("rev-parse", commit + ":byte-probe.txt"),
                         lifecycle.blob_id(value))

    def test_upgrade_rejects_actual_package_byte_or_mode_tampering(self):
        api = self.api
        path = "README.md"
        for kind in ("bytes", "mode"):
            with self.subTest(kind=kind):
                api.ref(install.BRANCH, api.old)
                tree = api.git("rev-parse", api.old + "^{tree}")
                if kind == "bytes":
                    tree = api.tree({path: OLD_FILES[path].replace("\n", "\r\n")}, tree)
                else:
                    api.git("read-tree", tree)
                    blob = api.git("rev-parse", api.old + ":" + path)
                    api.git("update-index", "--cacheinfo", "100755", blob, path)
                    tree = api.git("write-tree")
                pin = api.commit(tree, [api.old])
                api.ref(install.BRANCH, pin)
                with self.assertRaises(ValueError):
                    lifecycle.upgrade(api, REPO, pin, NEW, apply=True, owner_approved=True)
                self.assertEqual(api.writes, [])
                self.assertEqual(api.ref(install.BRANCH), pin)
                self.assertEqual(api.ref("main"), api.product)

    def test_hcr_exact_canonical_and_projected_archive_snapshots(self):
        # Read immutable, owner-reviewed snapshots; no API mutations or new
        # qualification workflow. The ordinary public runner fetches only
        # these exact commits if they are missing from its checkout.
        root = Path(__file__).resolve().parents[1]
        pins = ("ed19a4257d66464af4ef64f7a7fb8fa3bdbc3fc7",
                "fe26398b367566b98dc49f9d2ee03a7a1e91abe5")
        env = {**os.environ, "GIT_NO_REPLACE_OBJECTS": "1"}
        def git(*args, **kwargs):
            return subprocess.check_output(["git", "-C", str(root), *args], env=env, **kwargs)
        for pin in pins:
            available = subprocess.run(
                ["git", "-C", str(root), "cat-file", "-e", pin+"^{commit}"],
                env=env, capture_output=True).returncode == 0
            if not available:
                if (os.environ.get("GITHUB_ACTIONS") != "true"
                        or os.environ.get("GITHUB_REPOSITORY") != install.SOURCE):
                    self.skipTest("Exact historical compatibility snapshots not present in checkout")
                subprocess.run(["git", "-C", str(root), "fetch", "--depth=1",
                                "--no-tags", "--no-write-fetch-head",
                                "https://github.com/"+install.SOURCE+".git", pin],
                               env=env, check=True, timeout=60)
        def blob(pin, path):
            return git("show", pin+":"+path).decode("utf-8")
        snapshots = [(json.loads(blob(pin, session.LEDGER)),
                      json.loads(blob(pin, session.HANDOFF))) for pin in pins]
        ledger, handoff = snapshots[0]
        projected_ledger, projected = snapshots[1]
        self.assertEqual((len(handoff["history"]), len(projected["history"])), (98, 99))
        self.assertEqual(handoff["history"], projected["history"][:98])
        self.assertEqual(len(ledger["issues"]), 43)
        self.assertEqual(sum(len(row["acceptance"]) for row in ledger["issues"]), 144)
        self.assertEqual([(row["issue"], row["version"], row["acceptance"]) for row in ledger["issues"]],
                         [(row["issue"], row["version"], row["acceptance"]) for row in projected_ledger["issues"]])
        self.assertEqual([row["issue"] for row in ledger["issues"] if row["state"] == "deferred"
                          and row["issue"] != 96],
                         [row["issue"] for row in projected_ledger["issues"] if row["state"] == "deferred"])
        self.assertEqual(session.closure_digest(handoff["history"][97]),
                         "39434c15a4d1919a68c5021f4ef81fc309d31a08d2fd39f95e09e49ee6c75c43")
        self.assertEqual(session.closure_digest(projected["history"][98]),
                         "ac88ff42522a5a631e39253409bc55b9466fa89e9dee8403dad3bd652bf67937")
        repo = ledger["repository"]
        foreign = []
        for index, digest in session._HISTORICAL_ARCHIVE_DIGESTS.items():
            record = handoff["history"][index]
            self.assertEqual(session.closure_digest(record), digest)
            local = session._archive_operational_handoff(repo, index, record)["evidence"]
            foreign.extend(link for link in record["handoff"]["evidence"] if link not in local)
            self.assertTrue(local)
            self.assertEqual(session._archive_run_ids(repo, index, record),
                             {session.evidence_run(repo, link)[0] for link in local})
            with self.assertRaisesRegex(ValueError, "exact repository"):
                session.validate_active(record["handoff"], ledger)
            altered = copy.deepcopy(handoff)
            altered["history"][index]["decision"] += " changed"
            with self.assertRaisesRegex(ValueError, "exact repository"):
                session.validate_handoff(altered, ledger)
        self.assertEqual(len(foreign), 6)
        self.assertEqual(len(set(foreign)), 4)
        # A historical failed pilot stays a reference, not proof of success.
        self.assertIn("https://github.com/vixttha/clouds/actions/runs/45339505842/attempts/1", foreign)
        self.assertIn("failed", handoff["history"][78]["decision"].lower())
        for snap_ledger, snap_handoff in snapshots:
            before = install.render(snap_handoff)
            session.validate_handoff(snap_handoff, snap_ledger)
            self.assertEqual(install.render(snap_handoff), before)
        manifest = json.loads(blob(pins[0], "vib-install.json"))
        package = {path: blob(pins[0], path) for path in manifest["package_files_sha256"]}
        self.assertEqual(lifecycle.digest_files(package), manifest["package_files_sha256"])
        self.assertEqual(len(package), 14)
        # Confirm the original reader rejects the exact snapshot, then run the
        # corrected package in a fresh, isolated process against both snapshots.
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            for path, content in package.items():
                dest = folder/path
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(content.encode("utf-8"))
            (folder/"tools"/"__init__.py").write_text("", encoding="utf-8")
            code = ("import json,sys; from tools import session; "
                    "assert session.__file__.startswith(sys.argv[1]); "
                    "data=json.load(sys.stdin); session.validate_handoff(data['handoff'],data['ledger'])")
            def read_fresh(pair):
                return subprocess.run([sys.executable, "-B", "-c", code, str(folder)],
                                      cwd=folder, text=True, capture_output=True, timeout=60,
                                      input=json.dumps({"ledger": pair[0], "handoff": pair[1]}))
            old = read_fresh(snapshots[0])
            self.assertNotEqual(old.returncode, 0)
            self.assertIn("Use exact repository GitHub Actions run-attempt URLs", old.stderr)
            (folder/"tools"/"session.py").write_bytes((root/"tools"/"session.py").read_bytes())
            for pair in snapshots:
                result = read_fresh(pair)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_exact_043_incident_snapshot_refuses_unqualified_transition(self):
        # Read the actual immutable incident snapshot; never simulate owner
        # approval or manufacture product integration receipts for its rows.
        root = Path(__file__).resolve().parents[1]
        pin = "77b8d09d2471b20fe517bea35c6efc0bd047ddeb"
        env = {**os.environ, "GIT_NO_REPLACE_OBJECTS":"1"}
        def git(*args,**kwargs):
            return subprocess.check_output(["git","-C",str(root),*args],env=env,**kwargs)
        available = subprocess.run(["git","-C",str(root),"cat-file","-e",pin+"^{commit}"],
                                   env=env,capture_output=True).returncode == 0
        if not available:
            if (os.environ.get("GITHUB_ACTIONS") != "true"
                    or os.environ.get("GITHUB_REPOSITORY") != install.SOURCE):
                self.skipTest("Exact incident snapshot not present in checkout")
            subprocess.run(["git","-C",str(root),"fetch","--depth=1","--no-tags","--no-write-fetch-head",
                            "https://github.com/"+install.SOURCE+".git",pin],env=env,check=True,timeout=60)
        def blob(path):
            return git("show",pin+":"+path).decode("utf-8")
        manifest = json.loads(blob("vib-install.json"))
        ledger = json.loads(blob(session.LEDGER))
        handoff = json.loads(blob(session.HANDOFF))
        self.assertEqual(manifest["source_sha"],"c7a4995c99fed8d1e87970a744c4cde378ebed1e")
        package = {path:blob(path) for path in manifest["package_files_sha256"]}
        self.assertEqual(lifecycle.digest_files(package),manifest["package_files_sha256"])
        self.assertEqual(len(ledger["issues"]),43)
        self.assertEqual(len(handoff["history"]),65)
        self.assertEqual(handoff["active"]["issue"],96)
        self.assertEqual(handoff["active"]["phase"],"Worker")
        self.assertIsNone(handoff["active"]["fix_sha"])
        session.validate_handoff(handoff,ledger)
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            for path,content in package.items():
                dest = folder/path
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(content.encode("utf-8"))
            (folder/"tools"/"__init__.py").write_text("",encoding="utf-8")
            code = ("import json,sys; from tools import session; "
                    "assert session.__file__.startswith(sys.argv[1]); "
                    "data=json.load(sys.stdin); session.validate_handoff(data['handoff'],data['ledger'])")
            subprocess.run([sys.executable,"-B","-c",code,str(folder)],cwd=folder,
                input=json.dumps({"ledger":ledger,"handoff":handoff}),text=True,
                check=True,capture_output=True,timeout=60)
        state = {"ref":pin,"manifest":manifest,"ledger":ledger,"handoff":handoff,
                 "product_sha":"1b11865f79464ae7db9a648467e8c2c1cb898a02"}
        debt = session.unresolved_integration_debt(state)
        self.assertEqual(len(debt),42)
        self.assertEqual(sum(row["state"]=="staged" for row in debt),32)
        self.assertEqual(sum(row["state"]=="deferred" for row in debt),10)
        records = session.outstanding_integration_records(state,proof_basis=True)
        self.assertTrue({"6e428f222c7aa7a35a8d398bde2846ac0e3b9657",
                         "f82633832749574920a73ddd25ec51ab0b57e023"}.issubset(
            {r["handoff"]["fix_sha"] for r in records[40]}))
        before = copy.deepcopy(state)
        with patch.object(session,"load",return_value=state):
            for preserve in (False, True):
                with self.assertRaisesRegex(ValueError,"active work"):
                    lifecycle.idle_state(self.api,manifest["target_repository"],pin,preserve_staged=preserve)
        with self.assertRaisesRegex(ValueError,"idle singleton"):
            lifecycle.deferred_package_binding(state,NEW,"0"*40,package,package)
        self.assertEqual(state,before)
        self.assertEqual(self.api.writes,[])

        # Full structural rehearsal: use the original ledger and all 65 archives
        # in disposable Git. All remote PR, approval and run receipts below are
        # explicitly simulated, not assertions of real owner decisions or CI.
        # The actual historical content/ancestry mapping still needs review.
        import time
        started = time.perf_counter()
        processes_before = self.api.git_processes
        api = self.api
        repo = manifest["target_repository"]
        repo_id = manifest["target_repository_id"]
        prefix = "/repos/"+repo
        old_source = manifest["source_sha"]
        new_package = {dest:git("show","HEAD:"+src).decode("utf-8")
                       for src,dest in install.PACKAGE.items()}
        base = api.product
        product_tree = api.tree(new_package)
        candidate = api.commit(product_tree,[base])
        preview = api.commit(product_tree,[base,candidate])
        merged = api.git("commit-tree",product_tree,"-p",base,"-p",candidate,
                         data="SIMULATED product merge for #96 rehearsal\n")
        api.meta.update(full_name=repo,id=repo_id)
        start = api.commit(api.tree({**package,"vib-install.json":blob("vib-install.json"),
                    session.LEDGER:blob(session.LEDGER),session.HANDOFF:blob(session.HANDOFF),
                    "notes/custom.md":"preserve fixture bytes\n"}),[api.old])
        api.ref(install.BRANCH,start)
        staged = [row for row in ledger["issues"] if row["state"] == "staged"]
        staged_fixes = {r["handoff"]["fix_sha"] for row in staged
                        for r in records[row["issue"]]}
        # A distinct PR and run identity avoids recycling historical receipts.
        pre_id, post_id, workflow = 991000001, 991000002, 991000003
        run_link = f"https://github.com/{repo}/actions/runs/{pre_id}/attempts/1"
        pr = {"number":103,"state":"open","merged":False,"merge_commit_sha":preview,
              "head":{"sha":candidate,"repo":{"id":repo_id}},
              "base":{"sha":base,"ref":"main","repo":{"id":repo_id}}}
        pre = {"id":pre_id,"run_attempt":1,"repository":{"id":repo_id},
               "event":"pull_request","head_sha":preview,"status":"completed","conclusion":"success",
               "pull_requests":[{"number":103,"head":{"sha":candidate},"base":{"sha":base}}]}
        post = {"id":post_id,"run_attempt":1,"repository":{"id":repo_id},
                "head_repository":{"id":repo_id},"workflow_id":workflow,"event":"push",
                "head_branch":"main","head_sha":merged,"status":"completed","conclusion":"success"}
        checks = {row["issue"]:[{"text":criterion,"checks":[{"run":post_id,"attempt":1,
                    "workflow_id":workflow,"job_name":"simulated criterion mapping",
                    "steps":[f"SIMULATED {row['issue']} criterion {i}"]}]}
                    for i,criterion in enumerate(row["acceptance"])] for row in ledger["issues"]}
        jobs = [{"id":991000004,"name":"simulated criterion mapping","run_id":post_id,
                 "run_attempt":1,"head_sha":merged,"status":"completed","conclusion":"success",
                 "steps":[{"name":check["checks"][0]["steps"][0],"status":"completed",
                           "conclusion":"success"} for entries in checks.values() for check in entries]}]
        request = api.request
        def simulated(method,path,body=None):
            if method == "GET" and path.startswith(prefix+"/compare/"):
                a,b = path.rsplit("/",1)[1].split("...")
                # Historical source/PR ancestry is an explicit simulator input.
                # Local synthetic product and installed ancestry uses real Git.
                if (a==old_source and b==candidate) or (a in staged_fixes and b==candidate):
                    ancestor = a
                elif a==manifest["product_baseline_sha"] and b==merged:
                    ancestor = a
                else:
                    ancestor = api.git("merge-base",a,b)
                return {"status":"identical" if a==b else "ahead" if ancestor==a else "diverged",
                        "merge_base_commit":{"sha":ancestor}}
            if method == "GET" and path == prefix+"/pulls/103":
                return copy.deepcopy(pr)
            if method == "GET" and path.startswith(prefix+"/issues/"):
                return {"number":int(path.rsplit("/",1)[1]),"state":"open"}
            if method == "GET" and path.endswith("/attempts/1/jobs?per_page=100"):
                return {"total_count":len(jobs),"jobs":copy.deepcopy(jobs)}
            if method == "GET" and "/actions/runs/" in path:
                number = int(path.split("/actions/runs/",1)[1].split("/")[0])
                return copy.deepcopy({pre_id:pre,post_id:post}[number])
            result = request(method,PREFIX+path[len(prefix):],body)
            if method == "GET" and path.startswith(prefix+"/git/commits/"):
                sha = path.rsplit("/",1)[1]
                result["parents"] = [{"sha":v} for v in api.git("rev-list","--parents","-n","1",sha).split()[1:]]
            return result
        def review(current,row,fix):
            return {"schema_version":1,"repository":repo,"repository_id":repo_id,"product_branch":"main",
                    "source_sha":current["manifest"]["source_sha"],"installed_sha":current["ref"],
                    "pull_request":103,"head_sha":candidate,"base_sha":base,"merge_sha":merged,
                    "issues":[{"issue":row["issue"],"version":row["version"],"fix_sha":fix,
                               "criteria":checks[row["issue"]]}]}
        def replay_old_reader(current):
            with tempfile.TemporaryDirectory() as directory:
                folder = Path(directory)
                for name,value in package.items():
                    dest = folder/name
                    dest.parent.mkdir(parents=True,exist_ok=True)
                    dest.write_bytes(value.encode("utf-8"))
                (folder/"tools"/"__init__.py").write_text("",encoding="utf-8")
                code = ("import json,sys; from tools import session; "
                        "assert session.__file__.startswith(sys.argv[1]); "
                        "data=json.load(sys.stdin); session.validate_handoff(data['handoff'],data['ledger'])")
                subprocess.run([sys.executable,"-B","-c",code,str(folder)],cwd=folder,
                    input=json.dumps({"ledger":current["ledger"],"handoff":current["handoff"]}),
                    text=True,check=True,capture_output=True,timeout=60)
        with patch.object(api,"request",side_effect=simulated), patch.object(install,"source_files",
                side_effect=lambda _,sha:dict({old_source:package,candidate:new_package,merged:new_package}[sha])):
            current = session.load(api,repo,start)
            def publish(l,h,number,policy=None):
                self.assertEqual(h["history"][:65],handoff["history"])
                self.assertEqual(session.save(api,current,l,h,issue=number,policy=policy)["status"],"planned")
                new = session.save(api,current,l,h,True,issue=number,policy=policy)["installed_sha"]
                return session.load(api,repo,new)
            for expected,opts in (("Validate",{"fix":candidate,"candidate":candidate,"pr":103}),
                                  ("Internal Auditor",{"evidence":[run_link]}),("Head",{})):
                l,h = session.advance(api,current,"SIMULATED normal phase",**opts)
                current = publish(l,h,96)
                self.assertEqual(current["handoff"]["active"]["phase"],expected)
            replay_old_reader(current)
            api.ref("main",merged)
            pr.update(state="closed",merged=True,merge_commit_sha=merged)
            current = session.load(api,repo,current["ref"])
            original_active = copy.deepcopy(current["handoff"]["active"])
            for row in staged:
                number = row["issue"]
                # All actual staged rows have one distinct fix, sometimes
                # multiple historical occurrences. Keep all original occurrences.
                occurrences = [(i,r) for i,r in enumerate(current["handoff"]["history"])
                               if r["handoff"]["issue"]==number and r["disposition"]=="staged"]
                self.assertEqual(len({r["handoff"]["fix_sha"] for _,r in occurrences}),1)
                index,archive = occurrences[-1]
                fix = archive["handoff"]["fix_sha"]
                policy = {"schema_version":1,"outcome":"historical_product_integration",
                          "archive_index":index,"archive_digest":session.closure_digest(archive),
                          "premerge":{"merge_sha":preview,"evidence":[run_link]},
                          "review":review(current,row,fix)}
                decision = "SIMULATED reviewed replacement PR; not owner authority"
                now = int(time.time())
                policy["replacement"] = {"policy_sha256":session.closure_digest(policy),
                    "preview_tree_sha":product_tree,"owner_decision":decision,
                    "content_review":"SIMULATED retained content and criterion review, not live evidence",
                    "approved_at":now,"expires_at":now+3600}
                l,h = session.reconcile(api,current,number,decision,policy=policy)
                current = publish(l,h,number,policy)
                self.assertEqual(current["handoff"]["active"],original_active)
            self.assertEqual(len(session.unresolved_integration_debt(current)),10)
            replay_old_reader(current)
            # Only simulated criterion proof is supplied here. In production,
            # no actual #96 acceptance/closure is inferred from this replay.
            active_row = next(row for row in ledger["issues"] if row["issue"]==96)
            policy = review(current,active_row,candidate)
            l,h = session.finish(api,current,"integrated","SIMULATED product integration only",policy=policy)
            current = publish(l,h,96,policy)
            self.assertIsNone(current["handoff"]["active"])
            self.assertEqual(len(current["handoff"]["history"]),98)
            replay_old_reader(current)
            deferred = {row["issue"]:row for row in ledger["issues"] if row["state"]=="deferred"}
            self.assertEqual({row["issue"]:row for row in current["ledger"]["issues"]
                              if row["state"]=="deferred"},deferred)
            plan = lifecycle.upgrade(api,repo,current["ref"],candidate,preserve_deferred=True)
            binding = plan["deferred_package_binding"]
            self.assertEqual({item["issue"] for item in binding["obligations"]},set(deferred))
            self.assertEqual({item["archive_index"] for item in binding["obligations"] if item["issue"]==34},{11,39})
            self.assertEqual({item["archive_index"] for item in binding["obligations"] if item["issue"]==40},{6,50})
            now = int(time.time())
            approval = {"binding":binding,"owner_decision":"SIMULATED package maintenance only",
                        "reasons":[{"archive_index":item["archive_index"],"reason":"Retain actual historical debt"}
                                   for item in binding["obligations"]],
                        "approved_at":now,"expires_at":now+3600}
            prior_pin = current["ref"]
            upgraded = lifecycle.upgrade(api,repo,prior_pin,candidate,preserve_deferred=True,
                deferred_policy=approval,apply=True,owner_approved=True)["installed_sha"]
            observed = session.load(api,repo,upgraded)
            self.assertEqual(observed["ledger"],current["ledger"])
            self.assertEqual(observed["handoff"],current["handoff"])
            self.assertEqual(observed["handoff"]["history"][:65],handoff["history"])
            self.assertEqual(api.ref("main"),merged)
            for name in (session.LEDGER,session.HANDOFF,"notes/custom.md"):
                self.assertEqual(api.read(prior_pin,name),api.read(upgraded,name))
            with self.assertRaisesRegex(ValueError,"integration debt"):
                session.require_integration_debt_clear(api,observed,999)
            self.assertEqual(len(session.unresolved_integration_debt(observed)),10)
            self.assertIn("VIB-Deferred-Package-Policy: "+session.closure_digest(approval),
                          api.git("show","-s","--format=%B",upgraded))
            duplicate = copy.deepcopy(current)
            duplicate["handoff"]["history"].append(copy.deepcopy(handoff["history"][11]))
            with self.assertRaisesRegex(ValueError,"retained staged debt"):
                lifecycle.deferred_package_binding(duplicate,candidate,product_tree,package,new_package)
        print(f"VIB actual-state simulated rehearsal: {time.perf_counter()-started:.2f}s; "
              f"{self.api.git_processes-processes_before} fixture Git processes",flush=True)

    def test_exact_041_package_reconciliation_then_idle_upgrade(self):
        # Disposable Git objects only; the real installed branch is never written.
        root = Path(__file__).resolve().parents[1]
        old_pin = "c7a4995c99fed8d1e87970a744c4cde378ebed1e"
        def git_blob(pin, path):
            return subprocess.check_output(["git","-C",str(root),"show",pin+":"+path]).decode("utf-8")
        available = subprocess.run(["git","-C",str(root),"cat-file","-e",old_pin+"^{commit}"],
                                   capture_output=True).returncode == 0
        if not available:
            if (os.environ.get("GITHUB_ACTIONS") != "true"
                    or os.environ.get("GITHUB_REPOSITORY") != install.SOURCE):
                self.skipTest("Exact historical source not present in shallow checkout")
            # Windows public CI uses a shallow checkout. Fetch only the immutable
            # historical pin, no branch/tag update or user-owned host dependency.
            subprocess.run(["git","-C",str(root),"fetch","--depth=1","--no-tags",
                            "--no-write-fetch-head","https://github.com/"+install.SOURCE+".git",old_pin],
                           check=True,timeout=60)
        old_map = install.pinned_package(git_blob(old_pin,"tools/install.py"))
        old_package = {dest:git_blob(old_pin,src) for src,dest in old_map.items()}
        new_pin = subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()
        new_package = {dest:git_blob(new_pin,src) for src,dest in install.PACKAGE.items()}
        self.assertEqual(len(old_package),14)
        self.assertEqual(set(old_package),set(new_package))
        api = self.api
        base = api.product
        tree = api.tree({"product.txt":"reviewed product\n"})
        candidate = api.commit(tree,[base])
        preview = api.commit(tree,[base,candidate])
        merged = api.git("commit-tree",tree,"-p",base,"-p",candidate,data="actual product merge\n")
        run_link = "https://github.com/"+REPO+"/actions/runs/123/attempts/1"
        prior = json.loads(api.handoff)["history"][0]
        prior["handoff"].update(fix_sha=candidate,candidate_sha=candidate,evidence=[run_link])
        prior.update(disposition="staged",merged_sha=None)
        active = {**copy.deepcopy(prior["handoff"]),"issue":8,"version":"v1.0.6.2",
                  "integration_base_sha":base,"integration_merge_sha":preview}
        ledger = json.loads(api.ledger)
        ledger["issues"][0]["state"] = "staged"
        ledger["issues"].append({"issue":8,"version":"v1.0.6.2","state":"in_progress","acceptance":["test"]})
        handoff = {"schema_version":1,"active":active,"history":[prior]}
        manifest = {**api.manifest,"source_sha":old_pin,"package_files_sha256":lifecycle.digest_files(old_package)}
        pin = api.commit(api.tree({**old_package,"vib-install.json":install.render(manifest),
                    session.LEDGER:install.render(ledger),session.HANDOFF:install.render(handoff),
                    "notes/custom.md":"keep me\n"}),[api.old])
        api.ref(install.BRANCH,pin)
        pr = {"number":8,"state":"closed","merged":True,"merge_commit_sha":merged,
              "head":{"sha":candidate,"repo":{"id":42}},
              "base":{"sha":base,"ref":"main","repo":{"id":42}}}
        pre = {"id":123,"run_attempt":1,"repository":{"id":42},"event":"pull_request",
               "head_sha":preview,"status":"completed","conclusion":"success",
               "pull_requests":[{"number":8,"head":{"sha":candidate},"base":{"sha":base}}]}
        post = {"id":124,"run_attempt":1,"repository":{"id":42},"head_repository":{"id":42},
                "workflow_id":52,"event":"push","head_branch":"main","head_sha":merged,
                "status":"completed","conclusion":"success"}
        jobs = [{"id":987,"name":"test","run_id":124,"run_attempt":1,"head_sha":merged,
                 "status":"completed","conclusion":"success",
                 "steps":[{"name":"Run acceptance","status":"completed","conclusion":"success"}]}]
        original = api.request
        def scoped(method,path,body=None):
            if method == "GET" and path == "/repos/"+install.SOURCE+"/compare/"+old_pin+"..."+new_pin:
                return {"status":"ahead","merge_base_commit":{"sha":old_pin}}
            if method == "GET" and path.startswith(PREFIX+"/compare/"):
                a,b = path.rsplit("/",1)[1].split("...")
                ancestor = api.git("merge-base",a,b)
                return {"status":"identical" if a == b else "ahead" if ancestor == a else "diverged",
                        "merge_base_commit":{"sha":ancestor}}
            if method == "GET" and path == PREFIX+"/pulls/8":
                return copy.deepcopy(pr)
            if method == "GET" and path.endswith("/attempts/1/jobs?per_page=100"):
                return {"total_count":len(jobs),"jobs":copy.deepcopy(jobs)}
            if method == "GET" and "/actions/runs/" in path:
                run = int(path.split("/actions/runs/",1)[1].split("/")[0])
                return copy.deepcopy({123:pre,124:post}[run])
            result = original(method,path,body)
            if method == "GET" and path.startswith(PREFIX+"/git/commits/"):
                sha = path.rsplit("/",1)[1]
                result["parents"] = [{"sha":p} for p in api.git("rev-list","--parents","-n","1",sha).split()[1:]]
            return result
        def review(s, number, version):
            return {"schema_version":1,"repository":REPO,"repository_id":42,"product_branch":"main",
                    "source_sha":old_pin,"installed_sha":s["ref"],"pull_request":8,
                    "head_sha":candidate,"base_sha":base,"merge_sha":merged,
                    "issues":[{"issue":number,"version":version,"fix_sha":candidate,
                        "criteria":[{"text":"test","checks":[{"run":124,"attempt":1,"workflow_id":52,
                                        "job_name":"test","steps":["Run acceptance"]}]}]}]}
        def old_reader(s):
            # Run the exact .41 validator in an isolated import root, not the
            # candidate module. The subprocess has no API or credential use.
            with tempfile.TemporaryDirectory() as directory:
                folder = Path(directory)
                for path, content in old_package.items():
                    dest = folder/path
                    dest.parent.mkdir(parents=True,exist_ok=True)
                    dest.write_bytes(content.encode("utf-8"))
                (folder/"tools"/"__init__.py").write_text("",encoding="utf-8")
                code = ("import json,sys; from tools import session; "
                        "assert session.__file__.startswith(sys.argv[1]); "
                        "data=json.load(sys.stdin); session.validate_handoff(data['handoff'],data['ledger'])")
                subprocess.run([sys.executable,"-B","-c",code,str(folder)],cwd=folder,
                    input=json.dumps({"ledger":s["ledger"],"handoff":s["handoff"]}),
                    text=True,check=True,capture_output=True,timeout=60)
        with patch.object(api,"request",side_effect=scoped), patch.object(install,"source_files",
                side_effect=lambda _,sha:dict({old_pin:old_package,new_pin:new_package}[sha])):
            before = session.load(api,REPO,pin)
            old_reader(before)
            with self.assertRaisesRegex(ValueError,"active work"):
                lifecycle.upgrade(api,REPO,pin,new_pin)
            self.assertEqual(api.writes,[])
            api.ref("main",merged)  # simulate a separately approved product merge
            state = session.load(api,REPO,pin)
            policy = {"schema_version":1,"outcome":"historical_product_integration",
                      "archive_index":0,"archive_digest":session.closure_digest(prior),
                      "premerge":{"merge_sha":preview,"evidence":[run_link]},
                      "review":review(state,7,"v1.0.6.1")}
            l,h = session.reconcile(api,state,7,"Fixture owner reconciliation",policy=policy)
            self.assertEqual(h["active"],active)
            self.assertEqual(h["history"][0],prior)
            reconciled = session.save(api,state,l,h,True,issue=7,policy=policy)["installed_sha"]
            state = session.load(api,REPO,reconciled)
            self.assertEqual(state["handoff"]["active"],active)
            self.assertEqual(state["manifest"],manifest)
            for p,value in old_package.items():
                self.assertEqual(api.read(reconciled,p),value)
            old_reader(state)
            with self.assertRaisesRegex(ValueError,"active work"):
                lifecycle.upgrade(api,REPO,reconciled,new_pin)
            p = review(state,8,"v1.0.6.2")
            l,h = session.finish(api,state,"integrated","Fixture owner integrates",policy=p)
            idle = session.save(api,state,l,h,True,issue=8,policy=p)["installed_sha"]
            finished = session.load(api,REPO,idle)
            self.assertIsNone(finished["handoff"]["active"])
            self.assertEqual([row["state"] for row in finished["ledger"]["issues"]],["integrated","integrated"])
            old_reader(finished)
            plan = lifecycle.upgrade(api,REPO,idle,new_pin)
            self.assertEqual(plan["status"],"planned")
            self.assertNotIn("integration_debt",plan)
            upgraded = lifecycle.upgrade(api,REPO,idle,new_pin,apply=True,owner_approved=True)["installed_sha"]
            self.assertEqual(api.ref("main"),merged)
            for path in (session.LEDGER,session.HANDOFF,"notes/custom.md"):
                self.assertEqual(api.read(upgraded,path),api.read(idle,path))
            for path,value in new_package.items():
                self.assertEqual(api.read(upgraded,path),value)
            observed = session.load(api,REPO,upgraded)
            self.assertEqual(observed["manifest"]["source_sha"],new_pin)
            self.assertEqual(observed["handoff"],finished["handoff"])
