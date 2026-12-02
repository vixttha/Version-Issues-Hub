"""Exact .43 production AST snapshots, separate from all historical scopes."""
import hashlib, importlib.metadata, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path.cwd()
ROWS = json.loads((ROOT / "tools/production-graphs-43.json").read_bytes())
REPO = "vixttha/Version-Issues-Hub"
VERSION = "v0.0.0.43"
REL = Path("production-code-graphs") / VERSION
OUT = Path(os.environ["RUNNER_TEMP"]) / "production-graphs-43"
DEST = ROOT / "archives" / REL
assert len(ROWS) == 2 and [r["pr"] for r in ROWS] == [107, 118]
assert all(r["repository"] == REPO and r["version"] == VERSION and r["issue"] == 96 for r in ROWS)
def read(path):
    return json.loads(path.read_bytes())
def dump(path, value):
    path.write_bytes((json.dumps(value, indent=2, ensure_ascii=True)+"\n").encode())
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()
def native(archive, r, command, good=True):
    p = subprocess.run(["node","veraphifiy.mjs",command,"--archive",str(archive),
        "--project",r["repository"],"--version",r["version"],"--scope","production",
        "--source",r["source"],"--graph-sha256",r["graph_sha256"]],capture_output=True,text=True,encoding="utf-8")
    assert (p.returncode==0)==good, p.stderr
    return json.loads(p.stdout) if good else None
def verify(folder, current_run=True):
    assert folder.is_dir() and not folder.is_symlink()
    assert {p.name for p in folder.iterdir()} == {r["source"] for r in ROWS}
    for row in ROWS:
        d=folder/row["source"]
        assert d.is_dir() and not d.is_symlink()
        assert {p.name for p in d.iterdir()}=={"graph.json","receipt.json"}
        assert all(p.is_file() and not p.is_symlink() for p in d.iterdir())
        r=read(d/"receipt.json")
        assert all(r[k]==v for k,v in row.items())
        assert r["schema"]==1 and r["production_integrated"] is True and r["historical_test_claim"] is False
        assert r["graphify_version"]=="0.9.109" and r["mode"]=="code-only AST"
        assert (d/"graph.json").stat().st_size <= 8*1024*1024 and digest(d/"graph.json")==r["graph_sha256"]
        if current_run:
            assert r["run"]==os.environ["GITHUB_RUN_ID"] and r["attempt"]==os.environ["GITHUB_RUN_ATTEMPT"]
        with tempfile.TemporaryDirectory() as tmp:
            archive=Path(tmp); target=archive/REL/row["source"]
            target.parent.mkdir(parents=True)
            shutil.copytree(d,target)
            assert native(archive,r,"code-verify")==r
            assert native(archive,r,"code-graph")=={"receipt":r,"graph":read(target/"graph.json")}
            for k,v in [("source","0"*40),("graph_sha256","0"*64),("repository","other/repo"),("version","v0.0.0.44")]:
                native(archive,{**r,k:v},"code-verify",False)
            raw=target/"graph.json"; saved=raw.read_bytes()
            raw.write_bytes(saved+b" "); native(archive,r,"code-verify",False); raw.write_bytes(saved)
            for k,v in [("production_integrated",False),("tree","0"*40),("canonical","0"*40),("pr",999),("source_kind","development_snapshot"),("historical_test_claim",True)]:
                dump(target/"receipt.json",{**r,k:v}); native(archive,r,"code-verify",False)
        print("Verified",r["source"],r["nodes"],r["edges"],r["graph_sha256"],flush=True)
def build():
    workspace=Path(os.environ["GITHUB_WORKSPACE"])
    source=workspace/"source"; canonical=workspace/"canonical"
    assert git(source,"rev-parse","HEAD")==ROWS[-1]["source"]
    assert git(canonical,"rev-parse","HEAD")==ROWS[-1]["canonical"]
    ledger=read(canonical/"ledger/issue-versions.json")
    assert ledger["repository"]==REPO
    found=[x for x in ledger["issues"] if x["issue"]==96 or x["version"]==VERSION]
    assert len(found)==1 and found[0]["issue"]==96 and found[0]["version"]==VERSION and found[0]["state"]=="integrated"
    assert importlib.metadata.version("graphifyy")=="0.9.109"
    OUT.mkdir()
    for row in ROWS:
        assert git(source,"rev-parse",row["source"]+"^{tree}")==row["tree"]
        git(source,"merge-base","--is-ancestor",row["source"],"HEAD")
        with tempfile.TemporaryDirectory() as tmp:
            work=Path(tmp)/"snapshot"
            git(source,"worktree","add","--detach",str(work),row["source"])
            try:
                assert git(work,"rev-parse","HEAD")==row["source"]
                assert not (work/"graphify-out").exists()
                subprocess.run(["graphify","extract",".","--code-only"],cwd=work,check=True,timeout=240)
                d=OUT/row["source"]; d.mkdir()
                shutil.copyfile(work/"graphify-out/graph.json",d/"graph.json")
                g=read(d/"graph.json")
                dump(d/"receipt.json",{**row,"schema":1,"production_integrated":True,"historical_test_claim":False,
                     "graphify_version":"0.9.109","mode":"code-only AST","nodes":len(g["nodes"]),"edges":len(g["links"]),
                     "graph_sha256":digest(d/"graph.json"),"run":os.environ["GITHUB_RUN_ID"],"attempt":os.environ["GITHUB_RUN_ATTEMPT"]})
            finally:
                git(source,"worktree","remove","--force",str(work))
    verify(OUT)
def retain():
    verify(OUT)
    if DEST.exists() or DEST.is_symlink():
        raise ValueError("Existing production snapshots: replay, never overwrite")
    for parent in (DEST.parent,DEST.parent.parent):
        assert not parent.is_symlink()
    DEST.parent.mkdir(parents=True,exist_ok=True)
    shutil.copytree(OUT,DEST)
    verify(DEST)
    assert all((DEST/r["source"]/p).read_bytes()==(OUT/r["source"]/p).read_bytes() for r in ROWS for p in ("graph.json","receipt.json"))
if __name__=="__main__":
    {"build":build,"verify":lambda:verify(OUT),"retain":retain,"existing":lambda:verify(DEST,False)}[sys.argv[1]]()
