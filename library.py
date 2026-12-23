"""Reviewed snapshots for hosts with their own storage. No network or personal data."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys

HERE = Path(__file__).absolute().parent
TARGET = HERE / "superpowers-clarity"
connector = runpy.run_path(str(HERE / "connect.py"))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inventory(root, expected=None):
    path = root / "contents.json"
    require(connector["check_path"](path) == "file", "Missing manifest")
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    require(expected is None or digest == expected, "Manifest changed")
    runpy.run_path(str(TARGET / "integrity.py"))["verify"](root)
    files = json.loads(raw)
    require({"catalog.py", "memory/policy.py", "SKILL.md"} <= files.keys(), "Unsupported core")
    return digest, files


def existing(home, ref):
    if ref is None:
        return {}
    require(isinstance(ref, dict) and set(ref) == {"release", "manifest"}
            and re.fullmatch(r"[0-9a-f]{20}(?:-repair-[0-9]+)?", ref["release"])
            and re.fullmatch(r"[0-9a-f]{64}", ref["manifest"]), "Invalid reference")
    root = home / "releases" / ref["release"] / TARGET.name
    return inventory(root, ref["manifest"])[1]


def manage(home, action, accept=None):
    require(home.is_absolute() and ".." not in home.parts and not home.drive.startswith("\\\\"),
            "Use a local absolute installation path")
    connector["check_path"](home)
    require(not home.resolve().is_relative_to(HERE.resolve())
            and not HERE.resolve().is_relative_to((home / "releases").resolve()),
            "Keep the installation outside the repository")
    path = home / "active.json"
    raw = connector["read_rule"](path)
    state = json.loads(raw) if raw is not None else {"schema": 1, "current": None, "previous": None}
    require(isinstance(state, dict) and set(state) == {"schema", "current", "previous"}
            and state["schema"] == 1, "Invalid profile")
    ref = state["current"]
    if action == "rollback":
        old = state["previous"]
        require(old is not None, "No previous release")
        existing(home, old)
        require(accept == old["manifest"], "Confirm the previous digest shown by status")
        state.update(current=old, previous=ref)
    else:
        prior = existing(home, ref)
        if action == "status":
            return dict(state, active=bool(prior), files=len(prior))
        digest, files = inventory(TARGET)
        changed = sorted(k for k in files.keys() | prior.keys() if files.get(k) != prior.get(k))
        if action == "preview":
            return {"installed": ref, "target": digest, "changed": changed, "changed_count": len(changed)}
        require(action == "install" and digest == accept, "Preview and accept the exact digest")
        if ref and ref["manifest"] == digest:
            return {"changed": False, "current": ref}
        dest, _ = connector["prepare"](False, b"", base=home)
        inventory(dest, digest)
        state.update(current={"release": dest.parent.name, "manifest": digest}, previous=ref)
    data = (json.dumps(state, sort_keys=True, indent=2) + "\n").encode()
    connector["apply_changes"]([(path, raw, data)])
    return dict(state, changed=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("action", choices=("preview", "install", "status", "rollback"))
    cli.add_argument("--home", required=True, type=Path)
    cli.add_argument("--accept")
    args = cli.parse_args()
    try:
        print(json.dumps(manage(args.home.expanduser(), args.action, args.accept), ensure_ascii=True))
    except (ValueError, TypeError, OSError, KeyError, RecursionError) as error:
        sys.exit(str(error) if type(error) is ValueError else "Invalid or inaccessible core")
