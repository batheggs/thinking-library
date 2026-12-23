"""Offline checks using synthetic data and disposable home directories."""
import json
import os
import runpy
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from datetime import date, timedelta

engine=Path(__file__).resolve().parent/"superpowers-clarity"/"memory"/"memory.py"

def require(test):
    if not test:
        raise RuntimeError("unexpected memory result in isolated test")

def run():
    root=engine.parents[1]
    try:
        counts=runpy.run_path(str(root / "integrity.py"))["verify"](root)
    except (OSError, ImportError, KeyError, SyntaxError, ValueError) as exc:
        detail = str(exc) if type(exc) is ValueError else "无法读取完整性检查程序。"
        sys.exit("自检失败。" + detail + "请用干净副本重试。")
    print("Library verified:", counts)
    with TemporaryDirectory() as temp:
        base=Path(temp).resolve()
        a,b=base/"project A",base/"project B"
        a.mkdir()
        b.mkdir()
        def call(*args, user="one", project=a, error=False):
            person=base/user
            person.mkdir(exist_ok=True)
            env=os.environ.copy()
            env.update(HOME=str(person),USERPROFILE=str(person),PYTHONUTF8="1")
            cmd=[sys.executable,"-I","-B",str(engine),*args]
            test=subprocess.run(cmd,cwd=project,env=env,capture_output=True,timeout=15)
            require(test.returncode==(2 if error else 0))
            return json.loads(test.stdout.decode("utf-8"))
        def get(word,**kw):
            return call("recall",word,**kw)["items"]
        def learn(key,text,source,ref,*extra,kind="method",**kwargs):
            return call("remember",key,"--text",text,"--tags","出图 图解 说明 推演",
                        "--kind",kind,"--evidence",source,"--ref",ref,*extra,**kwargs)
        vault=base/"one"/".thinking-library"/"personal"
        require(not call("status")["initialized"] and not vault.exists())
        for who in ("one","two"):
            require(call("init",user=who)["initialized"])
        require((vault/"00 Start.md").is_file())
        require(not get("出图"))
        entry=("compare", "同一画幅对照两种状态")
        require(learn(*entry,"test","run-a")["item"]["status"]=="candidate")
        require(not get("出图"))
        require(learn(*entry,"test","run-a")["result"]=="unchanged")
        require(call("review")["total"]==1)
        require(learn(*entry,"test","run-b")["item"]["status"]=="active")
        require(len(get("出图"))==1 and not get("出图",project=b) and not get("出图",user="two"))
        require(not get("音乐翻译"))
        (vault/"03 Knowledge"/"个人草稿.md").write_text("普通文稿", encoding="utf-8")
        fresh=call("recall","出图","--startup")
        require(fresh["startup"]["verified"] and fresh["items"][0]["summary"]==entry[1])
        require(call("invalidate","compare","--version","2","--ref","failed-c")["item"]["status"]=="candidate")
        require(not get("图解"))
        call("confirm","compare","--version","3","--ref","approved")
        require(get("图解")[0]["status"]=="active")
        learn("compare","左右并排","user","changed",error=True)
        learn("compare","左右并排","user","changed","--replace","--version","4")
        require(get("说明")[0]["summary"]=="左右并排")
        learn("compare","上下排列","user","stale","--replace","--version","4",error=True)
        learn("pref","示例","observed","one","--personal",error=True)
        learn("pref","默认深色","user","request","--personal",kind="preference")
        require(get("出图",project=b)[0]["scope"]=="personal" and not get("出图",user="two"))
        learn("pref","打印用浅色","user","paper",kind="preference")
        require(len(get("出图"))==2 and all(x["scope"]=="project" for x in get("出图")))
        learn("unsafe","密码：do-not-store","observed","reject",error=True)
        learn("unsafe","不要保存多行\n这是测试","observed","reject",error=True)
        call("forget","pref","--version","1","--personal")
        require(not get("出图",project=b))
        call("forget","pref","--version","1")
        call("pause")
        require(not get("图解") and call("init")["paused"])
        require(learn("extra","示例","observed","new")["result"]=="paused")
        call("resume")
        require(len(get("图解"))==1)
        call("forget","compare","--version","5")
        require(not get("图解"))
        learn(*entry,"observed","initial")
        file=next((vault/"02 Projects").rglob("*.md"))
        file.write_text(file.read_text(encoding="utf-8").replace(str(date.today()+timedelta(days=30)),
                        str(date.today()-timedelta(days=1))),encoding="utf-8")
        require(not call("recall","图解","--candidates")["items"])
        require(call("review")["items"][0]["status"]=="expired")
        for i in range(5):
            learn("topic"+str(i),"简短检验","user","confirmed")
        require(len(get("图解"))==3)
        require("do-not-store" not in "".join(x.read_text(encoding="utf-8") for x in vault.rglob("*.md")))
    print("PASS: persistence, personal/project boundaries, verification, correction, invalidation, expiry, rejection, pause, forgetting, bounded recall.")

if __name__=="__main__":
    run()
