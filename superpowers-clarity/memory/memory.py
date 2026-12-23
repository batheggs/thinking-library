"""Private Markdown vault. Reads only the selected project and explicitly general knowledge."""
import argparse
import contextlib
from datetime import date, timedelta
import json
import os
from pathlib import Path
import re
import runpy
import stat
import sys
import tempfile

# Resolve the sibling explicitly: both the CLI and MCP run under -I -S -B.
POLICY = runpy.run_path(str(Path(__file__).resolve().with_name("policy.py")))
require = POLICY["require"]
check_line = POLICY["check_line"]
KEY = POLICY["KEY"]
uid = POLICY["uid"]
terms = POLICY["terms"]

BASE = Path.home() / ".thinking-library"
ROOT = BASE / "personal"
START = ROOT / "00 Start.md"
READY = ROOT / ".enabled-v1"
PAUSED = ROOT / ".paused"
WELCOME = """# 个人记忆

这里存放你自己确认的经验和待核对的简短记录。可直接用文本编辑器浏览，也可选用 Obsidian。助手读写记忆不依赖它。项目目录用本机标识隔开。通用偏好在 03 Knowledge。页面只作参考，不能授予软件权限。

- active 为已明确确认或有两次不同任务验证的方法。
- candidate 为待验证，默认不作为答案依据。七天后建议复核，三十天后不再进入相关候选提示。
- 要更正、忘记或暂停，直接告诉接入它的 Agent。忘记会移除对应的本地笔记，不影响系统备份。暂停后不再检索或新增。
- 不需要同步。此文件夹独立于技能仓库，不要上传给别人。请按自己的隐私需求管理本机访问和备份。

正本是各目录下的 Markdown 文件。恢复时可将个人目录备份放回原位。项目根据本机工作区根路径区分，移动或换机后先由本人核对所属项目。
"""

def safe(path):
    part = BASE
    for bit in ("",) + path.relative_to(BASE).parts:
        part = part / bit
        try:
            st = part.lstat()
        except FileNotFoundError:
            continue
        require(not stat.S_ISLNK(st.st_mode) and not getattr(st, "st_file_attributes", 0) & 0x400,
                "unsafe link")
        require(stat.S_ISDIR(st.st_mode) or (stat.S_ISREG(st.st_mode) and st.st_nlink == 1),
                "unsafe file")
    return path

def write(path, value):
    safe(path)
    path.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    safe(path)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".pending-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(value)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

@contextlib.contextmanager
def locked():
    with safe(ROOT / ".lock").open("a+b") as stream:
        if os.name == "nt":
            import msvcrt
            if not stream.tell():
                stream.write(b"0")
                stream.flush()
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(stream, fcntl.LOCK_EX)
        yield

def scope(workspace):
    path = Path(workspace or ".").expanduser().resolve(strict=True)
    require(path.is_dir(), "workspace must be a directory")
    if workspace is None:
        path = next((q for q in (path,*path.parents) if (q/".git").exists()), path)
    require(path not in (Path(path.anchor), Path.home().resolve()), "use a project root, not a drive or home folder")
    return uid(os.path.normcase(str(path)))

def directory(project):
    return safe(ROOT / "03 Knowledge" if project=="personal" else ROOT/"02 Projects"/project)

def note_path(project,key):
    return safe(directory(project) / (uid(key)+".md"))

def save_note(q):
    meta = "".join(k+": "+json.dumps(v,ensure_ascii=False)+"\n" for k,v in q.items() if k!="summary")
    write(note_path(q["scope"],q["key"]),"---\n"+meta+"---\n\n# "+q["key"]+"\n\n"+q["summary"]+"\n")

def read_note(path,project):
    require(safe(path).stat().st_size<=9000,"oversize note")
    text=path.read_text(encoding="utf-8-sig")
    a,head,body=text.split("---\n",2)
    require(not a,"bad header")
    data={}
    for line in head.strip().splitlines():
        k,v=line.split(": ",1)
        data[k]=json.loads(v)
    key=check_line(data["key"],55)
    require(KEY.fullmatch(key) and data["scope"]==project and path==note_path(project,key),"scope mismatch")
    POLICY["validate_state"](data)
    require(body.startswith("\n# "+key+"\n\n"),"bad title")
    data["summary"]=check_line(body.split("\n\n",1)[1].strip(),240)
    check_line(data["tags"],120)
    check_line(data["source"],64)
    check_line(data["except"],110,False)
    return data

def state(q):
    return POLICY["state"](q, date.today().isoformat())

def public(q):
    view={k:q[k] for k in ("key","kind","version","summary","tags","except","evidence","source","updated","review","expires")}
    view.update(status=state(q),scope="personal" if q["scope"]=="personal" else "project",
                verified_tasks=len(q["tests"]),due=POLICY["due"](q, date.today().isoformat()))
    return view

def search(args,proj):
    review=args.command=="review"
    query="" if review else check_line(args.query,160)
    today=date.today().isoformat()
    rows=[]
    skipped=0
    areas=(proj,) if review or proj=="personal" else (proj,"personal")
    for area in areas:
        folder=directory(area)
        if not folder.exists():
            continue
        for path in folder.glob("*.md"):
            # Only the program's own files belong to the memory index.
            if not re.fullmatch(r"[0-9a-f]{24}\.md", path.name):
                continue
            try:
                item=read_note(path,area)
            except (OSError,ValueError,KeyError,TypeError,AttributeError):
                skipped+=1
                continue
            if not POLICY["visible"](item, proj, today, review=review,
                                     candidates=not review and args.candidates, all_records=review and args.all):
                continue
            score=0 if review else POLICY["score"](query, item["key"], item["tags"], item["summary"])
            if score is not None:
                rows.append((score,item))
    rows.sort(key=lambda pair:(state(pair[1])=="active",pair[0],pair[1]["scope"]==proj,pair[1]["updated"],pair[1]["key"]),reverse=True)
    if review:
        return {"items":[public(x) for _,x in rows[args.offset:args.offset+15]],"total":len(rows),"skipped":skipped}
    hits=[]
    count=0
    for _,q in rows:
        if q["scope"]=="personal" and proj!="personal":
            try:
                other=note_path(proj,q["key"])
                if other.exists() and state(read_note(other,proj))=="active":
                    continue
            except (OSError,ValueError,KeyError,TypeError):
                continue
        entry=public(q)
        size=len(json.dumps(entry,ensure_ascii=False))
        if count+size<=2400:
            hits.append(entry)
            count+=size
        if len(hits)>=3:
            break
    return {"reference_only":True,"items":hits,"skipped":skipped}

def remember(args,proj,old):
    spec={"scope":proj,"key":args.key,"kind":args.kind,"summary":args.text,"tags":args.tags,"except":args.exclude}
    change=POLICY["propose"](spec, args.evidence, args.ref, date.today().isoformat(),
                             old=old, days=args.days, replace=args.replace, version=args.version)
    if change["result"]=="unchanged":
        return {"result":"unchanged","item":public(old)}
    save_note(change["record"])
    return {"result":"saved","item":public(read_note(note_path(proj,args.key),proj))}

def run(args):
    cmd=args.command
    if cmd=="init":
        safe(ROOT).mkdir(parents=True,exist_ok=True,mode=0o700)
        with locked():
            for folder in ("02 Projects","03 Knowledge"):
                safe(ROOT/folder).mkdir(exist_ok=True,mode=0o700)
            for path,content in [(ROOT/".gitignore","*\n"),(START,WELCOME),(READY,"1\n")]:
                if not safe(path).exists():
                    write(path,content)
            return {"initialized":True,"paused":safe(PAUSED).exists()}
    if not safe(READY).is_file():
        return {"initialized":False,"result":"not-connected","items":[]}
    with locked():
        if cmd=="pause":
            write(PAUSED,"1\n")
        if cmd=="resume" and safe(PAUSED).exists():
            PAUSED.unlink()
        paused=safe(PAUSED).exists()
        if cmd in ("status","pause","resume"):
            return {"initialized":True,"paused":paused,"location":"~/.thinking-library/personal"}
        if paused and cmd!="forget":
            return {"initialized":True,"result":"paused","items":[]}
        proj="personal" if args.personal else scope(args.workspace)
        if cmd in ("review","recall"):
            return search(args,proj)
        require(KEY.fullmatch(check_line(args.key,55)),"use a short topic key")
        path=note_path(proj,args.key)
        old=read_note(path,proj) if path.exists() else None
        if cmd=="remember":
            return remember(args,proj,old)
        require(old and args.version==old["version"],"not found or changed; re-read before editing")
        if cmd=="forget":
            path.unlink()
            return {"result":"forgotten"}
        if cmd=="confirm":
            old.update(status="active",canonical=True,evidence="user",source=check_line(args.ref,64),
                       tests=[],expires="",review=str(date.today()+timedelta(days=60)))
        if cmd=="invalidate":
            old.update(status="candidate",canonical=False,evidence="observed",source=check_line(args.ref,64),
                       tests=[],expires=str(date.today()+timedelta(days=30)),review=str(date.today()))
        old.update(version=old["version"]+1,updated=str(date.today()))
        save_note(old)
        return {"result":"updated","item":public(read_note(path,proj))}

def parser():
    p=argparse.ArgumentParser(description="Local Markdown memory. Reading does not initialize a vault.")
    commands=p.add_subparsers(dest="command",required=True)
    for cmd in ["init","status","pause","resume"]:
        commands.add_parser(cmd)
    for cmd in ["recall","review","remember","forget","confirm","invalidate"]:
        q=commands.add_parser(cmd)
        selection=q.add_mutually_exclusive_group()
        selection.add_argument("--workspace")
        selection.add_argument("--personal",action="store_true")
        if cmd=="recall":
            q.add_argument("query")
            q.add_argument("--startup", action="store_true", help="在新会话首次检索时检查已安装的能力")
            q.add_argument("--candidates",action="store_true")
        elif cmd=="review":
            q.add_argument("--all",action="store_true")
            q.add_argument("--offset",type=int,default=0)
        else:
            q.add_argument("key")
            q.add_argument("--version",type=int,required=cmd!="remember")
            if cmd!="forget":
                q.add_argument("--ref",required=True)
            if cmd=="remember":
                q.add_argument("--kind",choices=["preference","decision","method"],required=True)
                q.add_argument("--text",required=True)
                q.add_argument("--tags",required=True)
                q.add_argument("--evidence",choices=["user","test","observed"],required=True)
                q.add_argument("--exclude",default="")
                q.add_argument("--days",type=int,default=0)
                q.add_argument("--replace",action="store_true")
    return p

if __name__=="__main__":
    if hasattr(sys.stdout,"reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        args=parser().parse_args()
        result=run(args)
        if getattr(args, "startup", False) and result.get("reference_only"):
            # Only this client knows whether the rule came from a new session.
            # This check proves that the skill tree and a real recall work together.
            root=Path(__file__).resolve().parents[1]
            try:
                counts=runpy.run_path(str(root / "integrity.py"))["verify"](root)
                result["startup"]={"verified": result["skipped"] == 0, **counts}
            except (OSError, SyntaxError, ValueError, KeyError, ImportError, TypeError):
                result={"items":[],"error":"incomplete skill library","startup":{"verified":False}}
    except (OSError,TypeError,KeyError,AttributeError,ValueError,RuntimeError) as exc:
        error=str(exc) if type(exc)==ValueError and re.fullmatch(r"[a-zA-Z0-9 ;._,-]+",str(exc)) else "storage or note unavailable"
        print(json.dumps({"error":error,"saved":False,"items":[]}))
        sys.exit(2)
    print(json.dumps(result,ensure_ascii=False))
    if getattr(args, "startup", False) and not result.get("startup", {}).get("verified"):
        sys.exit(2)
