"""Exercise rule selection with disposable profiles. Never touch a real account."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def require(condition, label):
    if not condition:
        raise RuntimeError(label)


def check_bridge(config, base, env):
    server = json.loads(config.read_bytes())["mcpServers"]["thinking-library"]
    # Never run an executable selected by a user config file.
    bridge = next((base / ".thinking-library/releases").glob("*/superpowers-clarity/memory/bridge.py"))
    flags = ["-I", "-S", "-B", "-X", "utf8", str(bridge)]
    require(server == {"command": sys.executable, "args": flags, "disabled": False}, "unexpected server")
    project = base / "First"
    other = base / "Second"
    project.mkdir()
    other.mkdir()

    def call(*rows):
        messages = [
            {"id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
            {"method": "notifications/initialized"},
            {"id": 2, "method": "tools/list"},
        ]
        for name, args in rows:
            messages.append({"id": len(messages), "method": "tools/call",
                             "params": {"name": name, "arguments": args}})
        data = "".join(json.dumps(dict(msg, jsonrpc="2.0")) + "\n" for msg in messages)
        proc = subprocess.run([sys.executable, *flags], cwd=project, env=env, input=data,
                              text=True, encoding="utf-8", capture_output=True, timeout=30, check=True)
        responses = [json.loads(line)["result"] for line in proc.stdout.splitlines()]
        require({t["name"] for t in responses[1]["tools"]} == {"recall", "remember"}, "extra tools")
        return [json.loads(result["content"][0]["text"]) for result in responses[2:]]

    args = {"workspace": str(project), "query": "dispatch"}
    fresh, saved = call(("recall", args), ("remember", {
        "workspace": str(project), "key": "brief", "text": "Start each report with the route",
        "tags": "dispatch route", "kind": "preference", "evidence": "user",
        "ref": "example", "check_query": "route"}))
    require(fresh["items"] == [] and fresh["startup"]["verified"] and fresh["workflow"], "startup")
    require(fresh["startup"]["first_card"]["path"] == "knowledge/cue.md", "first card")
    require(saved["verified"] and saved["result"] == "saved", "read after save")
    hit, miss, denied = call(("recall", args), ("recall", dict(args, workspace=str(other))),
                             ("recall", dict(args, workspace="..")))
    require(hit["items"] == [saved["item"]] and not miss["items"] and "error" in denied, "MCP scope")


def run():
    with TemporaryDirectory() as temp:
        base = Path(temp).resolve()
        env = os.environ.copy()
        env.update(HOME=str(base), USERPROFILE=str(base), CODEX_HOME=str(base / "codex"),
                   CLAUDE_CONFIG_DIR=str(base / "claude"), PYTHONUTF8="1")

        def connect(agent, *args, error=False, consent=True):
            if agent == "antigravity" and consent and not args:
                args = ("--allow-remember",)
            proc = subprocess.run(
                [sys.executable, "-I", "-X", "utf8", "-B", str(ROOT / "connect.py"), "--agent", agent, *args],
                cwd=base, env=env, text=True, encoding="utf-8", capture_output=True, timeout=90)
            if error:
                require(proc.returncode == 1, proc.stderr or agent)
            elif "--disconnect" in args:
                require(proc.returncode == 0, proc.stderr or agent)
            else:
                require(proc.returncode in ((0, 3) if agent == "codex" else (3,)), proc.stderr or agent)
                require(("部分接入" in proc.stdout) == (proc.returncode == 3), "incorrect status")
            if not error and "--disconnect" not in args:
                return Path(proc.stdout.splitlines()[-1])

        gemini = base / ".gemini"
        default = gemini / "AGENTS.md"
        rules = gemini / "GEMINI.md"
        original = b"\xef\xbb\xbf# My settings\r\nKeep this line"
        settings = gemini / "antigravity-cli/settings.json"
        mcp = gemini / "config/mcp_config.json"
        connect("antigravity", consent=False)
        require(not settings.exists() and not mcp.exists(), "implicit permission")
        connect("antigravity", "--disconnect")
        require(connect("antigravity") == default, "wrong target")
        require(json.loads(settings.read_bytes()) == {
            "permissions": {"allow": ["mcp(thinking-library/remember)"]}}, "unexpected permission")
        first = default.read_bytes()
        config = gemini / "config/mcp_config.json"
        check_bridge(config, base, env)
        registered = config.read_bytes()
        require(first.count(b"thinking-library:begin") == 1, "bad new rule")
        connect("antigravity")
        require(default.read_bytes() == first, "repeat install changed the rule")
        connect("antigravity", "--disconnect")
        require(not default.exists() and not config.exists() and not settings.exists(), "new settings left behind")
        denied = b'{"permissions": {"deny":["mcp(*)"]}}'
        settings.write_bytes(denied)
        connect("antigravity")
        require(settings.read_bytes() == denied and not config.exists(), "bypassed denial")
        connect("antigravity", "--disconnect")
        original_settings = b'{"permissions":{"allow":["read_file(Example)"]}}'
        settings.write_bytes(original_settings)
        existing = b'{\r\n  "mcpServers": {"other": {"command": "original"}}\r\n}\r\n'
        config.write_bytes(existing)

        default.write_bytes(original)
        connect("antigravity")
        require(default.read_bytes().startswith(original), "existing data lost")
        connect("antigravity", "--disconnect")
        require(default.read_bytes() == original and config.read_bytes() == existing,
                "round trip changed existing settings")
        require(settings.read_bytes() == original_settings, "existing permission changed")
        config.write_bytes(registered)
        connect("antigravity")
        require(config.read_bytes() == registered and b"thinking-library:begin" in default.read_bytes(),
                "unmanaged MCP config")
        connect("antigravity", "--disconnect")
        require(config.read_bytes() == registered and default.read_bytes() == original,
                "unmanaged server removed")
        config.write_bytes(existing)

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
        # A modified installation must fail verification and be repaired separately.
        connect("antigravity")
        store = base / ".thinking-library"
        card = next((store / "releases").glob("*/superpowers-clarity/knowledge/cue.md"))
        original_card = card.read_bytes()
        card.write_bytes(b"local edit")
        note = store / "personal/03 Knowledge/notes.md"
        note.write_bytes(b"private notes")
        before = default.read_bytes()
        connect("antigravity", "--verify", error=True)
        require(default.read_bytes() == before, "verification changed rules")
        connect("antigravity")
        fixed = next((store / "releases").glob("*-repair-*/superpowers-clarity/knowledge/cue.md"))
        require(fixed.read_bytes() == original_card and card.read_bytes() == b"local edit", "unsafe repair")
        require(note.read_bytes() == b"private notes" and default.read_bytes() != before, "incorrect repair")
        connect("antigravity", "--verify")
        connect("antigravity", "--disconnect")
        require(default.read_bytes() == original, "disconnect after repair")
    print("PASS: agent selection, upgrades, conflicts, repeat setup, repair, disconnect and preservation.")


if __name__ == "__main__":
    run()
