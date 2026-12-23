"""Exercise the public catalog offline, without a user profile or an installed skill."""
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
CORE = HERE / "superpowers-clarity"
SCRIPT = CORE / "catalog.py"


def read(path):
    return path.read_text(encoding="utf-8-sig")


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog_type = runpy.run_path(str(SCRIPT))["Catalog"]
        cls.core = cls.catalog_type()

    def cli(self, *args, error=False):
        run = subprocess.run([sys.executable, "-I", "-S", "-B", str(SCRIPT), *args],
                             cwd=HERE, capture_output=True, timeout=15)
        self.assertEqual(run.returncode, 2 if error else 0, run.stderr or run.stdout)
        self.assertFalse(run.stderr)
        data = json.loads(run.stdout.decode("utf-8"))
        self.assertEqual(data["schema"], 1)
        self.assertEqual("error" in data, error)
        return data

    def test_documents_match_public_files(self):
        entries = self.cli("--list")
        self.assertEqual(entries, self.core.list())
        expected = {"guide:explain-for-transfer": CORE / "explain-for-transfer/guide.md"}
        for path in (CORE / "superpowers-judgment").glob("*.md"):
            expected["judgment:" + path.stem] = path
        for path in (CORE / "knowledge").glob("*.md"):
            if path.name != "index.md":
                expected["card:" + path.stem] = path
        for path in (CORE / ".library").glob("*/SKILL.md"):
            expected["method:" + path.parent.name] = path
        self.assertEqual(len(entries["items"]), 60)
        self.assertCountEqual([item["id"] for item in entries["items"]], expected)
        for entry in entries["items"]:
            key = entry["id"]
            original = read(expected[key])
            item = self.core.get(key)["item"]
            self.assertEqual(item["text"], original)
            self.assertEqual(entry["source"], "core")
            self.assertEqual(entry["kind"], key.split(":")[0])
            self.assertEqual(entry["path"], expected[key].relative_to(CORE).as_posix())
            self.assertEqual(entry, {name: item[name] for name in entry})
            self.assertNotIn("text", entry)
            if key.startswith("card:"):
                self.assertEqual(item["title"], original.splitlines()[0][2:])
                fields = dict(line[2:].split("**　", 1) for line in original.splitlines()
                              if line.startswith("**"))
                self.assertEqual(len(fields), 5)
                self.assertEqual(item["fields"], fields)
        self.assertEqual(self.cli("--get", "card:cue"), self.core.get("card:cue"))

    def test_index_order_and_two_goals(self):
        index = read(CORE / "knowledge/index.md")
        expected = {}
        for row in index.splitlines():
            if row.startswith("|") and "](" in row:
                expected[row.split("|")[1].strip()] = [
                    "card:" + name for name in re.findall(r"\]\(([^)]+)\.md\)", row)]
        self.assertEqual(len(expected), 20)
        self.assertEqual(self.core.list()["goals"], expected)
        for goal, keys in expected.items():
            result = self.core.goal(goal)
            self.assertEqual(result["goals"], [goal])
            self.assertEqual(result["ids"], keys)
            self.assertEqual(len(result["items"]), len(keys))
            for item, key in zip(result["items"], keys):
                full = self.core.get(key)["item"]
                full.pop("text")
                self.assertEqual(item, full)
        for pair, names in [
            (("图解", "过程"), ["cue", "motion", "segment"]),
            (("原理", "图解"), ["cue", "why", "prior"]),
            (("判断", "图解"), ["cue", "alternative", "prior"]),
            (("图解", "教学"), ["cue", "prior", "nearby"]),
            (("图解", "图解"), ["cue", "prior", "nearby"]),
            (("表达", "专注"), ["load", "segment", "prior"]),
            (("比较", "界面"), ["memory", "group", "alternative"]),
        ]:
            self.assertEqual(self.core.goal(*pair)["ids"], ["card:" + n for n in names])
        self.assertEqual(self.cli("--goal", "过程", "图解"), self.core.goal("过程", "图解"))
        for args in [("--goal", "未知"), ("--goal", "入门", "判断", "表达"),
                     ("--get", "../README.md"), ("--list", "--get", "card:cue")]:
            self.cli(*args, error=True)


    def test_no_scan_and_selected_documents_only(self):
        required = {"contents.json", "knowledge/index.md", ".library/index.md",
                    "superpowers-judgment/using-superpowers.md", "explain-for-transfer/guide.md",
                    "knowledge/cue.md", "knowledge/nearby.md", "knowledge/prior.md"}
        expected = self.core.goal("图解")
        with TemporaryDirectory(dir=HERE) as temp:
            root = Path(temp)
            for name in required:
                target = root / name
                target.parent.mkdir(exist_ok=True)
                target.write_bytes((CORE / name).read_bytes())
            with patch.object(Path, "iterdir", side_effect=AssertionError("unexpected scan")):
                catalog = self.catalog_type(root)
                self.assertEqual(catalog.goal("图解"), expected)
            (root / "knowledge/cue.md").write_text("# 篡改", encoding="utf-8")
            with self.assertRaises(ValueError):
                catalog.goal("图解")

    def test_extension_is_explicit_and_reversible(self):
        before = self.cli("--list")
        with TemporaryDirectory(dir=HERE) as temp:
            a, b = Path(temp) / "示例 甲", Path(temp) / "示例 乙"
            a.mkdir()
            b.mkdir()
            text = "# 备选方法\n\n[示例](../missing.md)\n\n~~~python\nraise SystemExit(9)\n~~~"
            (a / "local-1.md").write_text(text, encoding="utf-8")
            (b / "local-2.md").write_text("# 方法二\n", encoding="utf-8-sig")
            flags = ("--extension", a, "--extension", b)
            result = self.cli("--list", *flags)
            self.assertEqual(result["items"][:-2], before["items"])
            self.assertEqual(result["goals"], before["goals"])
            self.assertEqual(result["items"][-1]["source"], "extension:2")
            self.assertNotIn(str(a), str(result))
            extra = self.cli("--get", "extension:local-1", *flags)["item"]
            self.assertEqual(extra, dict(id="extension:local-1", title="备选方法", kind="extension",
                                         source="extension:1", path="local-1.md", text=text))
            self.assertEqual(self.cli("--goal", "图解", *flags), self.core.goal("图解"))
            self.assertEqual(self.cli("--list"), before)
            self.cli("--get", "extension:local-1", error=True)
            self.assertEqual(sorted(p.name for p in a.iterdir()), ["local-1.md"])
            self.assertEqual(read(a / "local-1.md"), text)


    def test_bad_extension_never_shadows_core(self):
        before = self.core.get("card:cue")
        with TemporaryDirectory(dir=HERE) as temp:
            a, b = Path(temp) / "a", Path(temp) / "b"
            a.mkdir()
            b.mkdir()
            (a / "local.md").write_text("# 示例", encoding="utf-8")
            for name, text in [("cue.md", "# 其他标题"), ("local.md", "# 其他标题"),
                               ("one.md", "# 视觉线索与注意引导"), ("one.md", "# 示例"),
                               ("one.md", "没有标题"), ("one.md", "# 标题\x00"),
                               ("plugin.py", "raise SystemExit(9)"), ("demo.MD", "# 标题")]:
                path = b / name
                path.write_text(text, encoding="utf-8")
                with self.assertRaises(ValueError, msg=name):
                    self.catalog_type(extensions=[a, b])
                path.unlink()
            (b / "cue.md").write_text("# 其他标题", encoding="utf-8")
            self.cli("--get", "card:cue", "--extension", b, error=True)
            self.assertEqual(self.cli("--get", "card:cue"), before)

    def test_reject_linked_files_and_directories(self):
        with TemporaryDirectory(dir=HERE) as temp:
            base = Path(temp)
            outside, folder = base / "outside.md", base / "extension"
            folder.mkdir()
            outside.write_text("# 外部", encoding="utf-8")
            link = folder / "local.md"
            os.link(outside, link)
            with self.assertRaises(ValueError):
                self.catalog_type(extensions=[folder])
            link.unlink()
            redirect = base / "redirect"
            try:
                link.symlink_to(outside)
            except OSError:
                if os.name != "nt":
                    raise
                # Windows without developer mode permits junctions, not symlinks.
                import _winapi
                _winapi.CreateJunction(str(folder), str(redirect))
            else:
                with self.assertRaises(ValueError):
                    self.catalog_type(extensions=[folder])
                link.unlink()
                redirect.symlink_to(folder, target_is_directory=True)
            link.write_text("# 本地", encoding="utf-8")
            with self.assertRaises(ValueError):
                self.catalog_type(extensions=[redirect])


if __name__ == "__main__":
    unittest.main()
