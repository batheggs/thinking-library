"""Exercise rule selection with disposable profiles. Never touch a real account."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def require(condition, label):
    if not condition:
        raise RuntimeError(label)


def run():
    with TemporaryDirectory() as temp:
        base = Path(temp).resolve()
        env = os.environ.copy()
        env.update(HOME=str(base), USERPROFILE=str(base), CODEX_HOME=str(base / "codex"),
                   CLAUDE_CONFIG_DIR=str(base / "claude"), PYTHONUTF8="1")

        def connect(agent, *args, error=False):
            proc = subprocess.run(
                [sys.executable, "-I", "-X", "utf8", "-B", str(ROOT / "connect.py"), "--agent", agent, *args],
                cwd=base, env=env, text=True, encoding="utf-8", capture_output=True, timeout=90)
            require(proc.returncode == (1 if error else 0), proc.stderr or agent)
            if not error and "--disconnect" not in args:
                return Path(proc.stdout.splitlines()[-1])

        gemini = base / ".gemini"
        default = gemini / "AGENTS.md"
        rules = gemini / "GEMINI.md"
        original = b"\xef\xbb\xbf# My settings\r\nKeep this line"
        require(connect("antigravity") == default, "wrong target")
        first = default.read_bytes()
        require(first.count(b"thinking-library:begin") == 1, "bad new rule")
        connect("antigravity")
        require(default.read_bytes() == first, "repeat install changed the rule")
        connect("antigravity", "--disconnect")
        require(not default.exists(), "new rule left behind")

        default.write_bytes(original)
        connect("antigravity")
        require(default.read_bytes().startswith(original), "existing data lost")
        connect("antigravity", "--disconnect")
        require(default.read_bytes() == original, "round trip changed existing settings")

        # The previous manual setup could have been pasted into GEMINI.md.
        manual = connect("manual")
        rules.write_bytes(original + b"\r\n" + manual.read_bytes())
        require(connect("antigravity") == rules, "manual setup not found")
        require(default.read_bytes() == original, "duplicate installation")
        intact = rules.read_bytes()
        default.write_bytes(first)
        connect("antigravity", error=True)
        require(rules.read_bytes() == intact and default.read_bytes() == first, "conflict changed rules")
        default.write_bytes(original)
        changed = intact.replace(b"/SKILL.md", b"/edited.md")
        rules.write_bytes(changed)
        connect("antigravity", error=True)
        require(rules.read_bytes() == changed, "local edit overwritten")
        rules.write_bytes(intact)
        connect("antigravity", "--disconnect")
        require(rules.read_bytes() == original + b"\r\n", "manual rule removal")

        for agent, path in [("claude", base / "claude/CLAUDE.md"),
                            ("codex", base / "codex/AGENTS.override.md")]:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(original)
            require(connect(agent) == path, agent)
            connect(agent, "--disconnect")
            require(path.read_bytes() == original, "other agent changed")
        connect("manual", "--disconnect")
        require(not manual.exists(), "manual rule left behind")
        require((base / ".thinking-library/personal/00 Start.md").is_file(), "memory removed")
    print("PASS: agent selection, upgrades, conflicts, repeat setup, disconnect and preservation.")


if __name__ == "__main__":
    run()
