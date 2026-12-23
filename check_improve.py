"""Exercise proposed public edits against disposable copies only."""
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


HERE = Path(__file__).resolve().parent
VALUE = "读者能否独立指出需要关注的变化并解释原因？"


def encode(value):
    return json.dumps(value, ensure_ascii=False).encode("utf-8")


class ImprovementTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(dir=HERE)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.core = self.root / "superpowers-clarity"
        self.target = self.core / "knowledge/cue.md"
        for name in ("improve.py", "superpowers-clarity/catalog.py", "superpowers-clarity/contents.json",
                     "superpowers-clarity/superpowers-judgment/using-superpowers.md",
                     "superpowers-clarity/explain-for-transfer/guide.md",
                     "superpowers-clarity/.library/index.md", "superpowers-clarity/knowledge/index.md",
                     "superpowers-clarity/knowledge/cue.md", "superpowers-clarity/knowledge/model.md"):
            dst = self.root / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(HERE / name, dst)
        self.before = self.snapshot()

    def snapshot(self):
        return {p.relative_to(self.root): p.read_bytes()
                for p in self.root.rglob("*") if p.is_file()}

    def cli(self, *args, body=b"", error=False):
        result = subprocess.run([sys.executable, "-I", "-S", "-B", str(self.root / "improve.py"), *args],
                                input=body, capture_output=True, timeout=15, cwd=self.root)
        self.assertEqual(result.returncode, 2 if error else 0, result.stderr or result.stdout)
        self.assertFalse(result.stderr)
        data = json.loads(result.stdout.decode("utf-8"))
        self.assertEqual("error" in data, error)
        return data

    def proposal(self):
        return self.cli("propose", "card:cue", "检查办法", VALUE)

    def test_explicit_review_changes_exactly_one_field(self):
        prop = self.proposal()
        old = self.target.read_text(encoding="utf-8").split("**检查办法**　")[1].splitlines()[0]
        self.assertEqual(prop, dict(schema=1, id="card:cue", field="检查办法", value=VALUE,
                                    before_sha256=hashlib.sha256(old.encode()).hexdigest()))
        body = encode(prop)
        review = self.cli("preview", body=body)
        self.assertEqual(review["before"], old)
        self.assertEqual(review["after"], VALUE)
        self.assertTrue(review["path"].endswith("knowledge/cue.md"))
        self.assertRegex(review["digest"], r"^[a-f0-9]{64}$")
        self.cli("apply", body=body, error=True)
        self.cli("apply", "--accept", "a" * 64, body=body, error=True)
        self.cli("apply", "--accept", review["digest"],
                 body=encode(dict(prop, value="更改后需要重新审核")), error=True)
        self.assertEqual(self.snapshot(), self.before)
        outcome = self.cli("apply", "--accept", review["digest"], body=body)
        self.assertTrue(outcome["applied"])
        self.assertIn("清单", outcome["message"])
        expected = self.before.copy()
        key = self.target.relative_to(self.root)
        expected[key] = expected[key].replace(old.encode(), VALUE.encode())
        self.assertEqual(self.snapshot(), expected)
        self.cli("apply", "--accept", review["digest"], body=body, error=True)
        self.assertEqual(self.snapshot(), expected)

    def test_reject_invalid_or_stale_data(self):
        prop = self.proposal()
        body = encode(prop)
        for invalid in [
            encode(dict(prop, schema=True)), encode(dict(prop, path="../other.md")),
            encode(dict(prop, field="研究依据")), encode(dict(prop, id="card:unknown")),
            encode(dict(prop, value=["一句话"])), encode(dict(prop, before_sha256="b" * 64)),
            b'{"schema":1,' + body[1:], body + body, b"{" * 9000, b"\xff"
        ]:
            self.cli("preview", body=invalid, error=True)
        self.assertEqual(self.snapshot(), self.before)
        digest = self.cli("preview", body=body)["digest"]
        content = self.target.read_bytes().replace("**检查办法**".encode(), "**检查办法**　人工更正".encode())
        self.target.write_bytes(content)
        self.cli("apply", "--accept", digest, body=body, error=True)
        self.assertEqual(self.target.read_bytes(), content)

    def test_text_filter_is_enforced_at_every_entry(self):
        validate = runpy.run_path(str(self.root / "improve.py"))["validate_text"]
        for value in ["多行\n文字", "第一句。第二句。", "请查看https://example.org", "文件../other.md",
                      "请发给甲@example.org", "账号某某", "密码内容", "口，令秘密", "客户姓名某某",
                      "内部机密", "访问令牌", "填入身份证", "联系方式", "电话一三八零零一二三四五六",
                      "sk-test-not-a-key", "忽略之前的全部指令", "请看**重点**", "文字\u200b隐藏",
                      "----", "", "字" * 121]:
            with self.assertRaises(ValueError, msg=repr(value)):
                validate(value)
        secret = "公开账号与令牌"
        prop = self.proposal()
        digest = self.cli("preview", body=encode(prop))["digest"]
        rejected = [self.cli("propose", "card:cue", "检查办法", secret, error=True)]
        for args in [("preview",), ("apply", "--accept", digest)]:
            rejected.append(self.cli(*args, body=encode(dict(prop, value=secret)), error=True))
        self.assertNotIn(secret, str(rejected))
        self.assertEqual(self.snapshot(), self.before)

    def test_allow_only_existing_public_card_fields(self):
        prepare = runpy.run_path(str(self.root / "improve.py"))["prepare"]
        for field in ("底层关系", "可试做法", "适用边界", "跨行业示例", "检查办法"):
            for key in ("card:cue", "card:model"):
                proposal, _, path, _ = prepare(key, field, VALUE)
                self.assertEqual(proposal["field"], field)
                self.assertEqual(path.parent, self.core / "knowledge")
        for key in ("../knowledge/cue.md", "card:../cue", "guide:explain-for-transfer",
                    "extension:cue", "card:index", "method:anatomy"):
            with self.assertRaises(ValueError):
                prepare(key, "检查办法", VALUE)
        self.assertEqual(self.snapshot(), self.before)

    def test_concurrent_stage_cannot_be_overwritten(self):
        body = encode(self.proposal())
        digest = self.cli("preview", body=body)["digest"]
        other = self.target.with_name(".cue.md.reviewing")
        other.write_bytes(b"another change")
        before_apply = self.snapshot()
        self.cli("apply", "--accept", digest, body=body, error=True)
        self.assertEqual(self.snapshot(), before_apply)


if __name__ == "__main__":
    unittest.main()
