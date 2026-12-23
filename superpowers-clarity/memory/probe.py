"""Offline memory smoke test. Each invocation gets a disposable home."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


# Check the child's actual home before loading the engine, even for init.
_RUN = """
import os, runpy, sys
from pathlib import Path
home = Path(sys.argv[1])
if Path.home().resolve() != home or any(os.environ.get(k) != str(home) for k in ("HOME", "USERPROFILE")):
    sys.exit(73)
sys.argv = sys.argv[2:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""


def probe(engine):
    """Return True after independent write, recall and isolation checks."""
    try:
        engine = Path(engine).resolve(strict=True)
        with TemporaryDirectory(prefix="thinking-probe-") as temp:
            base = Path(temp).resolve()
            first, second, project, other = (base / p for p in ("one", "two", "A", "B"))
            for path in (first, second, project, other):
                path.mkdir()

            def call(user, *args):
                env = {k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR") if k in os.environ}
                env.update(HOME=str(user), USERPROFILE=str(user), TEMP=temp, TMP=temp, TMPDIR=temp)
                proc = subprocess.run(
                    [sys.executable, "-I", "-S", "-B", "-X", "utf8", "-c", _RUN,
                     str(user), str(engine), *args],
                    env=env, cwd=base, stdin=subprocess.DEVNULL, capture_output=True, timeout=15)
                if proc.returncode == 73:
                    raise ValueError("无法隔离测试账户，已停止记忆测试。")
                if proc.returncode:
                    raise ValueError("记忆测试进程运行失败，请检查 Python 和临时目录权限。")
                data = json.loads(proc.stdout.decode("utf-8"))
                if not isinstance(data, dict):
                    raise ValueError("记忆测试返回格式异常。")
                return data

            def recall(user, workspace):
                data = call(user, "recall", "周报", "--workspace", str(workspace))
                if data.get("reference_only") is not True or data.get("skipped") != 0:
                    raise ValueError("测试记忆库无法正常检索。")
                return data.get("items")

            for user in (first, second):
                if call(user, "init").get("initialized") is not True:
                    raise ValueError("无法初始化临时记忆库。")
            summary = "测试周报第一行列出待确认事项"
            saved = call(first, "remember", "weekly", "--workspace", str(project),
                         "--kind", "preference", "--text", summary, "--tags", "周报",
                         "--evidence", "user", "--ref", "isolated-test")
            if saved.get("result") != "saved":
                raise ValueError("无法写入临时测试记忆。")
            hits = recall(first, project)
            if not (isinstance(hits, list) and len(hits) == 1 and isinstance(hits[0], dict)
                    and hits[0].get("summary") == summary and hits[0].get("scope") == "project"):
                raise ValueError("新进程未能找回测试记忆。")
            if recall(first, other) != [] or recall(second, project) != []:
                raise ValueError("项目或账户隔离未通过，请暂停使用个人记忆。")
    except (OSError, subprocess.SubprocessError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("记忆验收未完成，请检查脚本、Python 和临时目录权限。") from exc
    return True
