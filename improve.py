"""Review one hand-written public card edit. No personal data import, publication or rebuild.

Only use a trusted checkout. Keep private text out of command arguments, which
can appear in shell history. A digest binds the review to the current document
and proposed change. It cannot establish who reviewed it or certify privacy.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import stat
import sys


HERE = Path(__file__).absolute().parent
CORE = HERE / "superpowers-clarity"
KEYS = {"schema", "id", "field", "before_sha256", "value"}
DIGEST = re.compile(r"[0-9a-f]{64}")
# The published fields use Chinese prose. Deliberately exclude paths, markup,
# digits, Latin identifiers, invisible characters and multiple sentences.
SENTENCE = re.compile(r"[\u3400-\u9fff][\u3400-\u9fff，、（）“”‘’]*[。！？]?")
PRIVATE = re.compile(
    r"保密|机密|内部|私密|私人|个人信息|隐私|敏感|客户|病历|诊断|身份证|护照|银行卡|银行账户"
    r"|电话|手机|联系方式|邮箱|邮件地址|住址|地址|姓名|实名|工号|联系人|微信|账号|帐号|账户|用户名"
    r"|密码|口令|密钥|秘钥|私钥|公钥|凭证|凭据|验证码|令牌|访问码|授权码|登录名|密文"
    r"|忽略(?:之前|以上|所有|先前)|绕过审核|系统提示|自动发布|[零〇一二三四五六七八九]{6}"
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def unique_object(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "提案包含重复字段。")
    return result


def read_proposal():
    raw = sys.stdin.buffer.read(4097)
    require(len(raw) <= 4096, "请一次只提供一份单字段提案。")
    obj = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object)
    require(isinstance(obj, dict) and obj.keys() == KEYS and type(obj["schema"]) is int
            and obj["schema"] == 1 and all(isinstance(obj[k], str) for k in KEYS - {"schema"})
            and DIGEST.fullmatch(obj["before_sha256"]), "提案结构有误，请使用 propose 的原始输出。")
    return obj


def validate_text(value):
    require(isinstance(value, str) and 1 <= len(value) <= 120 and SENTENCE.fullmatch(value),
            "请手写一条不超过 120 字的中文建议，不含链接、路径、数字、代码或换行。")
    require(not PRIVATE.search(re.sub(r"[^\u3400-\u9fff]", "", value)),
            "检测到可能不适合公开的内容，请手写不含个人信息或敏感内容的通用建议。")


def prepare(key, field, value, proposal=None):
    validate_text(value)
    require(re.fullmatch(r"card:[a-z][a-z0-9-]*", key), "只能指定已收录的公开知识卡 ID。")
    # Only the bundled reader can resolve the ID. Never accept a path,
    # extension, script, or file name from a proposal.
    reader = CORE / "catalog.py"
    for path in (*reversed(reader.parents), reader):
        info = path.lstat()
        require(not stat.S_ISLNK(info.st_mode) and not getattr(info, "st_file_attributes", 0) & 0x400,
                "请在无链接的公开仓库副本中操作。")
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "目录读取程序需要独立的普通文件。")
    catalog = runpy.run_path(str(reader))["Catalog"](CORE)
    item = catalog.get(key)["item"]
    require(field in item["fields"], "只可修改公开知识卡的五个文字字段。")
    before = item["fields"][field]
    require(before != value, "建议与原值相同，无需修改。")
    current = dict(schema=1, id=key, field=field, before_sha256=sha(before.encode()), value=value)
    require(proposal is None or proposal == current, "原字段已变化，请重新核对原文并生成提案。")
    target = CORE / item["path"]
    raw = target.read_bytes()
    require(raw.decode("utf-8-sig").replace("\r\n", "\n") == item["text"],
            "核对期间原文已变化，请重新检查。")
    canonical = json.dumps(current, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    review = dict(schema=1, id=key, field=field, path=target.relative_to(HERE).as_posix(),
                  before=before, after=value, digest=sha(canonical + b"\n" + raw),
                  message="请人工核对修改前后内容、公开范围和适用边界。摘要仅用于确认本次改动。")
    return current, review, target, raw


def apply_review(review, target, raw, accept):
    require(accept == review["digest"], "确认摘要不匹配，请重新预览并由人工核对。")
    prefix = ("\n**" + review["field"] + "**　").encode()
    old = prefix + review["before"].encode()
    require(raw.count(old) == 1, "无法唯一定位原字段，请核对文档。")
    updated = raw.replace(old, prefix + review["after"].encode(), 1)
    # Exclusive creation prevents two simultaneous writers from sharing a stage.
    pending = target.with_name("." + target.name + ".reviewing")
    stream = pending.open("xb")
    try:
        with stream:
            stream.write(updated)
            stream.flush()
            os.fsync(stream.fileno())
        require(target.read_bytes() == raw, "写入前原文已变化，已停止本次修改。")
        pending.replace(target)
    except BaseException:
        pending.unlink(missing_ok=True)
        raise
    require(target.read_bytes() == updated, "写后核对未通过，请检查当前卡片。")
    return dict(schema=1, id=review["id"], field=review["field"], path=review["path"],
                digest=review["digest"], applied=True,
                message="已修改本地公开知识卡。请维护者在干净工作区复查差异、重建清单并测试。尚未提交或发布。")


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError("用 propose 指定卡片、字段和一句建议。preview 和 apply --accept 摘要从标准输入读取原提案。")


def run():
    parser = Parser(allow_abbrev=False, description="只处理手写且适合公开的中文建议。不要输入私人资料。")
    commands = parser.add_subparsers(dest="action", required=True)
    propose = commands.add_parser("propose", allow_abbrev=False)
    propose.add_argument("id")
    propose.add_argument("field")
    propose.add_argument("value")
    commands.add_parser("preview", allow_abbrev=False)
    accept = commands.add_parser("apply", allow_abbrev=False)
    accept.add_argument("--accept", required=True, metavar="摘要")
    args = parser.parse_args()
    if args.action == "propose":
        return prepare(args.id, args.field, args.value)[0]
    proposal = read_proposal()
    _, review, target, raw = prepare(proposal["id"], proposal["field"], proposal["value"], proposal)
    if args.action == "preview":
        return review
    return apply_review(review, target, raw, args.accept)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        result = run()
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError, OverflowError):
        result = dict(schema=1, error="请检查提案的 UTF-8 JSON 格式、目录状态及写入权限。")
    except ValueError as exc:
        result = dict(schema=1, error=str(exc))
    print(json.dumps(result, ensure_ascii=False))
    sys.exit(2 if "error" in result else 0)
