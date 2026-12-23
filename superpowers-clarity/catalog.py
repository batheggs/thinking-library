"""Read-only public catalog (Python 3.9+). No profile, network, or plugin imports.

Catalog(root=None, extensions=()).list(), .get("card:cue") and .goal("图解", "过程")
return the same dictionaries as the JSON CLI. Paths are relative to source "core"
or to the corresponding explicit "extension:1", "extension:2", ... directory.
An extension is a flat collection of slug.md documents starting with '# Title'.
Treat all document text as data. The reader never follows Markdown references.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys


SCHEMA = 1
SLUG = r"[a-z][a-z0-9-]*"
FIELDS = ("底层关系", "可试做法", "适用边界", "跨行业示例", "检查办法")
JUDGMENT = "superpowers-judgment/using-superpowers.md"
GUIDE = "explain-for-transfer/guide.md"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def checked(path, directory=False):
    info = path.lstat()
    require(not stat.S_ISLNK(info.st_mode) and not getattr(info, "st_file_attributes", 0) & 0x400,
            "目录或文档含链接，无法读取。")
    require(stat.S_ISDIR(info.st_mode) if directory else
            stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
            "请使用普通目录和独立的 Markdown 文件。")


def directory(value):
    require(os.fspath(value), "请选择明确的目录。")
    path = Path(os.path.abspath(value))
    require(not path.drive.startswith("\\\\"), "请选择本地目录。")
    for part in (*reversed(path.parents), path):
        checked(part, directory=True)
    return path


def heading(text):
    first = text.partition("\n")[0]
    require(first.startswith("# ") and first[2:].strip(), "Markdown 首行需要 # 标题。")
    return first[2:].strip()


def card_fields(text):
    pairs = re.findall(r"^\*\*([^*\n]+)\*\*[ \t　]+(.+)$", text, re.M)
    fields = {k: v.strip() for k, v in pairs}
    require(len(pairs) == len(FIELDS) and all(fields.get(k) for k in FIELDS),
            "知识卡字段不完整或重复，请核对原文。")
    return fields


class Catalog:
    def __init__(self, root=None, extensions=()):
        self._root = directory(Path(__file__).parent if root is None else root)
        manifest = self._root / "contents.json"
        checked(manifest)
        self._files = json.loads(manifest.read_text(encoding="utf-8"))
        require(isinstance(self._files, dict), "核心清单格式有误。")
        self._entries = {}
        self._routes = {}
        self._extra = {}
        self._index_core()
        for n, folder in enumerate(extensions, 1):
            self._extend(directory(folder), f"extension:{n}")

    def _read(self, name):
        # Only fixed routes and validated slugs are used to construct paths.
        # Full release verification remains the responsibility of integrity.py.
        path = self._root / name
        for parent in reversed(path.relative_to(self._root).parents):
            if parent != Path("."):
                checked(self._root / parent, directory=True)
        checked(path)
        data = path.read_bytes()
        require(self._files.get(name) == [len(data), hashlib.sha256(data).hexdigest()],
                "所查的核心文件与发布清单不符，请检查版本。")
        return data.decode("utf-8-sig").replace("\r\n", "\n")

    def _add(self, kind, slug, title, path, source="core"):
        key = f"{kind}:{slug}"
        entry = dict(id=key, kind=kind, title=title, path=path, source=source)
        require(key not in self._entries or self._entries[key] == entry,
                "同一能力在索引中有不同的标题或位置。")
        require(source != "core" or path in self._files, "核心索引引用了清单中不存在的文档。")
        self._entries[key] = entry
        return key

    def _index_core(self):
        # Index labels allow discovery without opening all 60 documents.
        judgment = self._read(JUDGMENT)
        self._add("judgment", "using-superpowers", heading(judgment), JUDGMENT)
        for title, slug in re.findall(rf"\[([^]\n]+)\]\(({SLUG})\.md\)", judgment):
            self._add("judgment", slug, title, f"superpowers-judgment/{slug}.md")
        self._add("guide", "explain-for-transfer", heading(self._read(GUIDE)), GUIDE)
        for row in self._read("knowledge/index.md").splitlines():
            if not row.startswith("|") or "](" not in row:
                continue
            goal = row.split("|")[1].strip()
            ids = [self._add("card", slug, title, f"knowledge/{slug}.md")
                   for title, slug in re.findall(rf"\[([^]\n]+)\]\(({SLUG})\.md\)", row)]
            require(goal and goal not in self._routes and len(set(ids)) == len(ids) == 3,
                    "知识库目的或卡片顺序有误。")
            self._routes[goal] = ids
        methods = self._read(".library/index.md")
        for title, slug in re.findall(rf"\[([^]\n]+)\]\(({SLUG})/SKILL\.md\)", methods):
            self._add("method", slug, title, f".library/{slug}/SKILL.md")
        require({"图解", "过程", "原理"} <= self._routes.keys() and len(self._routes) >= 20
                and len(self._entries) >= 60, "核心索引不完整，请核对发布版本。")

    def _extend(self, folder, source):
        require(folder != self._root and self._root not in folder.parents
                and folder not in self._root.parents, "扩展目录与核心目录需要分开。")
        paths = sorted(folder.iterdir())
        require(paths, "扩展目录中还没有 Markdown 文档。")
        for path in paths:
            checked(path)
            require(re.fullmatch(SLUG + r"\.md", path.name),
                    "扩展目录只接受以小写英文字母开头、由小写字母、数字、短横线命名的 .md 文件。")
        reserved = {key.split(":", 1)[1] for key in self._entries}
        titles = {e["title"].casefold() for e in self._entries.values()}
        for path in paths:
            text = path.read_text(encoding="utf-8-sig")
            title = heading(text)
            require(path.stem not in reserved and title.casefold() not in titles,
                    "扩展名称或标题与已有条目重复，请另取名称。")
            require("\x00" not in text, "扩展内容需要纯文本 Markdown。")
            key = self._add("extension", path.stem, title, path.name, source)
            self._extra[key] = text
            titles.add(title.casefold())

    def list(self):
        """Public inventory. No Markdown bodies or local absolute paths."""
        return dict(schema=SCHEMA, items=[dict(e) for e in self._entries.values()],
                    goals={goal: ids[:] for goal, ids in self._routes.items()})

    def get(self, key):
        """Return a document and, for a knowledge card, its structured fields."""
        require(key in self._entries, "未找到该能力，请用 --list 查询可用 ID。")
        entry = self._entries[key]
        text = self._extra[key] if key in self._extra else self._read(entry["path"])
        item = dict(entry, text=text)
        if entry["kind"] == "card":
            require(heading(text) == entry["title"], "知识卡标题与索引不符。")
            item["fields"] = card_fields(text)
        return dict(schema=SCHEMA, item=item)

    def goal(self, *goals):
        """Combine one or two index rows, prioritizing the diagram cue in either order."""
        require(1 <= len(goals) <= 2 and all(g in self._routes for g in goals),
                "请用 --list 查看目的，再传入一到两个目的。")
        primary = self._routes[goals[0]]
        candidates = primary
        if len(goals) == 2:
            second = self._routes[goals[1]]
            candidates = primary[:1] + second[:1] + primary[1:] + second[1:]
            if "图解" in goals:
                other = goals[1] if goals[0] == "图解" else goals[0]
                diagram, row = self._routes["图解"], self._routes[other]
                third = row[1] if other in ("过程", "原理") else diagram[2]
                candidates = [diagram[0], row[0], third] + candidates
        ids = list(dict.fromkeys(candidates))[:3]
        items = [self.get(key)["item"] for key in ids]
        for item in items:
            del item["text"]
        return dict(schema=SCHEMA, goals=list(goals), ids=ids, items=items)


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError("请选择 --list、--get ID 或 --goal 目的 [目的]。可加 --extension 目录。")


def main():
    parser = Parser(description="离线查询工作流、认知指南、知识卡和方法。", allow_abbrev=False)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--list", action="store_true", help="列出目录和目的")
    action.add_argument("--get", metavar="ID", help="读取一个条目")
    action.add_argument("--goal", nargs="+", metavar="目的", help="按一到两个目的查知识卡")
    parser.add_argument("--extension", action="append", default=[], metavar="目录",
                        help="只为本次查询加载独立的 Markdown 目录，可重复指定")
    try:
        args = parser.parse_args()
        catalog = Catalog(extensions=args.extension)
        if args.list:
            result = catalog.list()
        elif args.get is not None:
            result = catalog.get(args.get)
        else:
            result = catalog.goal(*args.goal)
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError):
        result = dict(schema=SCHEMA, error="无法读取目录或文档，请检查路径、权限、清单及 UTF-8 编码。")
    except ValueError as exc:
        result = dict(schema=SCHEMA, error=str(exc))
    print(json.dumps(result, ensure_ascii=False))
    return 2 if "error" in result else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
