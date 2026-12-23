"""Offline checks of one portable skill tree. Only maintainers run --build."""
import argparse
import hashlib
import json
from pathlib import Path
import posixpath
import re
import stat
import subprocess
import sys
import tempfile


MANIFEST = "contents.json"
GROUPS = {
    "knowledge": "心理学知识库",
    "superpowers-judgment": "判断与执行",
    "explain-for-transfer": "认知心理学",
    ".library": "专业技能库",
    "memory": "个人记忆",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inventory(root):
    """Check directory entries before descending. Never follow a user-supplied link."""
    paths = {}

    def visit(path):
        info = path.lstat()
        require(not stat.S_ISLNK(info.st_mode) and not getattr(info, "st_file_attributes", 0) & 0x400,
                "技能目录包含链接，请重新获取干净副本。")
        if stat.S_ISDIR(info.st_mode):
            for child in path.iterdir():
                visit(child)
        else:
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                    "技能目录包含特殊文件，请重新获取干净副本。")
            paths[path.relative_to(root).as_posix()] = path

    visit(root)
    paths.pop(MANIFEST, None)
    return paths


def read_files(paths, expected=None):
    # Only open files found by traversal, never paths supplied by the manifest.
    missing = set(expected or ()) - paths.keys()
    if missing:
        group = GROUPS.get(min(missing).split("/")[0], "工作流")
        raise ValueError(f"{group}缺少文件，请重新获取完整版本。")
    require(expected is None or paths.keys() == expected.keys(), "技能目录含额外文件，请换用干净副本。")
    files, docs = {}, {}
    for name, path in sorted(paths.items()):
        label = GROUPS.get(name.split("/")[0], "工作流")
        data = path.read_bytes()
        files[name] = [len(data), hashlib.sha256(data).hexdigest()]
        require(data and (expected is None or files[name] == expected[name]),
                f"{label}文件已改变或损坏，请重新获取完整版本。")
        if name.endswith(".md"):
            docs[name] = data.decode("utf-8-sig")
    return files, docs


def check_routes(files, docs):
    def links(page, text=None):
        require(page in docs, "工作流缺少关键说明。")
        targets = []
        for href in re.findall(r"\]\(([^\s)]+)\)", docs[page] if text is None else text):
            if href.startswith(("https://", "http://", "#")):
                continue
            name = posixpath.normpath(posixpath.join(posixpath.dirname(page), href.split("#")[0]))
            require(name in files, "工作流中的本地引用失效，请重新获取完整版本。")
            targets.append(name)
        return targets

    require({"catalog.py", "memory/policy.py", "memory/bridge.py"} <= files.keys(),
            "缺少目录、通用记忆规则或个人记忆工具。")
    judgment = "superpowers-judgment/using-superpowers.md"
    cognition = "explain-for-transfer/guide.md"
    knowledge = "knowledge/index.md"
    methods = ".library/index.md"
    memory = "memory/GUIDE.md"
    require({judgment, cognition, knowledge, methods, memory} <= set(links("SKILL.md")),
            "工作流缺少判断、认知、知识、专业技能或记忆入口。")
    require("memory/memory.py" in files and "memory.py" in docs[memory], "个人记忆入口不完整。")
    require({knowledge, judgment, "explain-for-transfer/references/evidence.md"} <= set(links(cognition)),
            "认知心理学的知识、判断或研究入口不完整。")
    modules = {s for s in docs if s.startswith("superpowers-judgment/")}
    require(len(modules) >= 15 and modules <= set(links(judgment)) | {judgment},
            "判断与执行模块不完整。")
    skills = {s for s in docs if re.fullmatch(r"\.library/[^/]+/SKILL\.md", s)}
    require(len(skills) >= 23 and skills <= set(links(methods)), "专业技能索引不完整。")
    for name in skills:
        require(re.search(r"^name:\s*\S", docs[name], re.M), "专业技能入口缺少名称。")

    routes, cards = {}, set()
    for line in docs[knowledge].splitlines():
        if not line.startswith("|") or "](" not in line:
            continue
        goal = line.split("|")[1].strip()
        targets = links(knowledge, line)
        require(goal and goal not in routes and targets, "知识库任务索引有误。")
        routes[goal] = targets
        cards.update(targets)
    require(len(routes) >= 20 and len(cards) >= 21 and
            cards == {s for s in docs if s.startswith("knowledge/")} - {knowledge},
            "知识卡或任务索引不完整。")
    require(routes.get("图解", [None])[0] == "knowledge/cue.md"
            and "视觉线索" in docs[routes["图解"][0]], "无法通过图解入口找到视觉线索。")
    for card in cards:
        require(all(s in docs[card] for s in ("底层关系", "可试做法", "研究依据")),
                "知识卡内容不完整。")
    return dict(principles=len(cards), routes=len(routes), skills=len(skills),
                modules=len(modules), files=len(files))


def verify(root):
    """Read-only. A missing or changed release is never accepted as a new baseline."""
    root = Path(root)
    try:
        paths = inventory(root)
        require((root / MANIFEST).is_file(), "缺少完整性清单，请重新获取完整版本。")
        expected = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
        require(isinstance(expected, dict) and expected, "完整性清单无效。")
        return check_routes(*read_files(paths, expected))
    except (UnicodeError, json.JSONDecodeError, RecursionError):
        raise ValueError("完整性清单或技能文档已损坏。") from None
    except OSError:
        raise ValueError("技能目录不可读，请核对文件和权限。") from None


def build(root):
    # Check the entire set before reading contents. Untracked files must never enter a release.
    paths = inventory(root)
    tracked = subprocess.check_output(
        ["git", "ls-files", "-z", "--", "."], cwd=root
    ).decode("utf-8").split("\0")
    require(set(tracked) - {"", MANIFEST} == paths.keys(),
            "技能树与 Git 跟踪清单不一致，请先核对新增、删除和未跟踪文件。")
    files, docs = read_files(paths)
    check_routes(files, docs)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        staged = Path(tmp) / MANIFEST
        rows = [json.dumps(k, ensure_ascii=False) + ": " + json.dumps(v) for k, v in files.items()]
        staged.write_bytes(("{\n  " + ",\n  ".join(rows) + "\n}\n").encode("utf-8"))
        staged.replace(root / MANIFEST)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="核验工作流与资料完整性")
    parser.add_argument("--build", action="store_true", help="仅供维护者按 Git 跟踪清单重新生成版本清单")
    args = parser.parse_args()
    directory = Path(__file__).absolute().parent
    try:
        if args.build:
            build(directory)
        print(json.dumps(verify(directory)))
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc) if isinstance(exc, ValueError) else "无法生成或读取清单。")
