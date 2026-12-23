"""Rehearse two-way upgrades offline using Git and two disposable accounts."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
NAME = "superpowers-clarity"
EDITS = (
    ("card:cue", "可试做法", "先指出读者要作的判断，再只标出会改变结论的那一处。"),
    ("card:recall", "适用边界", "刚看完就答对只说明当下能回忆，隔日换一道题再检查。"),
)


def check(condition, label):
    if not condition:
        raise RuntimeError(label)


def exercise(base):
    owner, friend, source = (base / name for name in ("one", "two", "public"))
    project = friend / "project"
    home = owner / "core"
    for directory in (owner, project, source):
        directory.mkdir(parents=True)

    def call(user, argv, data=None, status=0, cwd=source):
        env = {k: v for k, v in os.environ.items() if k.upper() in
               ("PATH", "PATHEXT", "SYSTEMROOT", "WINDIR", "TEMP", "TMP", "COMSPEC")}
        env.update(USERPROFILE=str(user), HOME=str(user), PYTHONUTF8="1",
                   GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0")
        out = subprocess.run(argv, cwd=cwd, env=env, input=data, capture_output=True, timeout=100)
        check(out.returncode == status, (Path(argv[0]).stem, out.returncode, out.stderr[-280:]))
        return out.stdout

    def cli(user, script, *args, **options):
        return call(user, [sys.executable, "-I", "-S", "-B", "-X", "utf8", source / script, *args],
                    **options)

    def manage(action, *args, **options):
        result = cli(owner, "library.py", action, "--home", home, *args, **options)
        return json.loads(result) if result else None

    def owner_root():
        ref = json.loads((home / "active.json").read_bytes())["current"]
        return home / "releases" / ref["release"] / NAME

    def friend_root():
        profile = friend / ".thinking-library"
        rule = (profile / "manual.md").read_text(encoding="utf-8")
        matches = [path for path in (profile / "releases").glob("*/" + NAME)
                   if path.as_posix() + "/SKILL.md" in rule]
        check(len(matches) == 1, "no unique friend installation")
        return matches[0]

    def snapshot():
        folder = friend / ".thinking-library/personal"
        return {p.relative_to(folder): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in folder.rglob("*") if p.is_file()}

    def content(user, root):
        cue = json.loads(cli(user, root / "catalog.py", "--goal", "图解"))["items"][0]
        recall = json.loads(cli(user, root / "catalog.py", "--get", EDITS[1][0]))["item"]
        return [item["fields"][change[1]] for item, change in zip((cue, recall), EDITS)]

    # No Git history or account configuration enters this disposable source.
    manifest = ROOT / NAME / "contents.json"
    for name in [*json.loads(manifest.read_bytes()), manifest.name]:
        rel = Path(NAME) / name
        check((ROOT / rel).resolve().is_relative_to(ROOT / NAME), "unsafe inventory entry")
        (source / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, source / rel)
    for name in ("connect.py", "library.py", "improve.py"):
        shutil.copyfile(ROOT / name, source / name)
    call(owner, ["git", "init", "-q"])
    call(owner, ["git", "-c", "core.autocrlf=false", "add", "--", NAME])
    marker = "只在本地保留紫色圆点"
    local = owner / "notes.md"
    local.write_text("只在本地保留蓝色方块", encoding="utf-8")
    preview = manage("preview")
    check(not home.exists(), "preview wrote profile")
    manage("install", "--accept", preview["target"])
    # Manual mode produces a local rule without claiming a chat client is attached.
    cli(friend, "connect.py", "--agent", "manual", status=3)
    engine = friend_root() / "memory/memory.py"
    for ref in ("case-a", "case-b"):
        cli(friend, engine, "remember", "dots", "--tags", "圆点", "--text", marker,
            "--kind", "method", "--evidence", "test", "--ref", ref, cwd=project)
    notes = snapshot()
    expected = content(owner, owner_root())
    check(expected == content(friend, friend_root()), "baseline mismatch")
    proposals = [cli(user, "improve.py", "propose", *edit)
                 for user, edit in zip((owner, friend), EDITS)]
    previous = None
    for i, proposal in enumerate(proposals):
        review = json.loads(cli(owner, "improve.py", "preview", data=proposal))
        check(review["before"] == expected[i] and review["after"] == EDITS[i][2], "wrong review")
        cli(owner, "improve.py", "apply", "--accept", "0" * 64, data=proposal, status=2)
        cli(owner, "improve.py", "apply", "--accept", review["digest"], data=proposal)
        cli(owner, NAME + "/integrity.py", "--build")
        cli(owner, "improve.py", "preview", data=proposal, status=2)
        preview = manage("preview")
        check(preview["changed"] == [Path(review["path"]).relative_to(NAME).as_posix()],
              "unexpected release changes")
        manage("install", "--accept", "0" * 64, status=1)
        check(content(owner, owner_root()) == expected == content(friend, friend_root()),
              "unreviewed change reached an installation")
        manage("install", "--accept", preview["target"])
        check(content(friend, friend_root()) == expected, "silent propagation")
        cli(friend, "connect.py", "--agent", "manual", status=3)
        previous = expected[:]
        expected[i] = EDITS[i][2]
        check(content(owner, owner_root()) == expected == content(friend, friend_root()),
              "a change did not reach both installations")
        check(snapshot() == notes, "notes changed")
    state = manage("status")
    manage("rollback", "--accept", state["previous"]["manifest"])
    check(content(owner, owner_root()) == previous and content(friend, friend_root()) == expected,
          "rollback changed another user")
    manage("rollback", "--accept", state["current"]["manifest"])
    check(content(owner, owner_root()) == expected, "restore failed")
    recalled = json.loads(cli(friend, friend_root() / "memory/memory.py", "recall", "圆点", cwd=project))
    check(recalled["items"][0]["summary"] == marker and snapshot() == notes, "lost memory")
    check(not (home / "personal").exists() and local.read_text(encoding="utf-8") == "只在本地保留蓝色方块",
          "existing storage changed")
    ext = owner / "extension"
    ext.mkdir()
    (ext / "shapes.md").write_bytes(b"# Shapes\n\n" + local.read_bytes())
    selector = ("--get", "extension:shapes")
    check(local.read_bytes() in cli(owner, owner_root() / "catalog.py", "--extension", ext, *selector),
          "missing extension")
    for user, root in ((owner, owner_root()), (friend, friend_root())):
        cli(user, root / "catalog.py", *selector, status=2)
    for path in source.rglob("*"):
        if path.is_file() and ".git" not in path.relative_to(source).parts:
            raw = path.read_bytes()
            check(local.read_bytes() not in raw and marker.encode() not in raw, "private fixture escaped")
    return {"reviewed_changes": 2, "both_current": True, "rollback": True,
            "personal_files_unchanged": len(notes), "extension_detached": True}


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        print(json.dumps(exercise(Path(folder).resolve())))
