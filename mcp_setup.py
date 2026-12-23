"""只规划本机 Antigravity 的 stdio 接入。文件检查、写入和回滚由调用方负责。"""
import hashlib
import json
import re


NAME = "thinking-library"
SERVERS = "mcpServers"
BOM = b"\xef\xbb\xbf"
SPACE = re.compile(r"[ \t\n\r]*")


def _unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("重复的 JSON 键")
    return obj


def _invalid_constant(_):
    raise ValueError("非标准 JSON 常量")


DECODER = json.JSONDecoder(object_pairs_hook=_unique, parse_constant=_invalid_constant)


def _member(text, opening, key):
    """在已验证的对象中定位值和可移除片段，不重写其他键、数字或转义。"""
    previous = None
    pos = opening + 1
    while True:
        name, end = DECODER.raw_decode(text, SPACE.match(text, pos).end())
        start = SPACE.match(text, SPACE.match(text, end).end() + 1).end()
        _, end = DECODER.raw_decode(text, start)
        after = SPACE.match(text, end).end()
        if name == key:
            if previous is not None:
                return start, end, previous, end
            return start, end, opening + 1, after + 1 if text[after] == "," else end
        previous = end
        pos = after + 1


def _insert(text, opening, obj, key, value):
    pos = opening + 1
    prefix = text[pos:SPACE.match(text, pos).end()] if obj else ""
    field = prefix + json.dumps(key) + ": " + json.dumps(value, ensure_ascii=False)
    return text[:pos] + field + ("," if obj else "") + text[pos:]


def _receipt(origin, value):
    # 只记录自身条目的指纹及容器来源，不复制路径、其他服务器或凭据。
    payload = json.dumps([origin, value], sort_keys=True, separators=(",", ":")).encode()
    return {"version": 1, "origin": origin, "sha256": hashlib.sha256(payload).hexdigest()}


def plan(home, base, dest, executable, read_rule, disconnect=False):
    """返回接入状态、冲突原因和 (路径, 原字节, 新字节) 列表。None 表示文件不存在。"""
    path = home / ".gemini/config/mcp_config.json"
    owner = base / "antigravity-mcp.json"
    try:
        saved = read_rule(owner)
        if disconnect and saved is None:
            return False, "", []
        old = read_rule(path)
        bom = BOM if (old or b"").startswith(BOM) else b""
        text = (old or b"")[len(bom):].decode("utf-8")
        root = SPACE.match(text).end()
        blank = root == len(text)
        if blank:
            text += "{}"
        obj = DECODER.decode(text)
        if not isinstance(obj, dict) or not isinstance(obj.get(SERVERS, {}), dict):
            return False, "MCP 配置或 mcpServers 不是对象，已保留原样。", []
        servers = obj.get(SERVERS, {})
        if saved is None:
            if NAME in servers:
                return False, "已有同名 MCP 服务，未接管。", []
            origin = ("new" if old is None else "blank" if blank else
                      "servers" if SERVERS in obj else "object")
        else:
            record = DECODER.decode(saved.decode("utf-8"))
            origin = record.get("origin") if isinstance(record, dict) else None
            if (origin not in ("new", "blank", "object", "servers")
                    or NAME not in servers or type(record.get("version")) is not int
                    or record != _receipt(origin, servers[NAME])):
                return False, "受管 MCP 条目或归属记录已变动，已保留原样。", []

        if SERVERS in obj:
            container, _, first, last = _member(text, root, SERVERS)
        if saved is not None:
            start, end, left, right = _member(text, container, NAME)

        if disconnect:
            if len(servers) > 1 or origin == "servers":
                text = text[:left] + text[right:]
            elif len(obj) > 1 or origin == "object":
                text = text[:first] + text[last:]
            else:
                # 从空白文件创建时，对象前的原始空白和 BOM 都保留在原位。
                text = text[:root] + text[DECODER.raw_decode(text, root)[1]:]
            new = bom + text.encode("utf-8")
            if origin == "new" and not new:
                new = None
            return False, "", [(path, old, new), (owner, saved, None)]

        value = {"command": str(executable),
                 "args": ["-I", "-S", "-B", "-X", "utf8", str(dest / "memory/bridge.py")],
                 "disabled": False}
        receipt = _receipt(origin, value)
        if saved is not None:
            if record == receipt:
                return True, "", []
            text = text[:start] + json.dumps(value, ensure_ascii=False) + text[end:]
        elif SERVERS in obj:
            text = _insert(text, container, servers, NAME, value)
        else:
            text = _insert(text, root, obj, SERVERS, {NAME: value})
        new = bom + text.encode("utf-8")
        metadata = (json.dumps(receipt) + "\n").encode()
        return True, "", [(path, old, new), (owner, saved, metadata)]
    except (OSError, ValueError, RecursionError):
        return False, "MCP 配置或归属记录无法安全读取或解析，已保留原样。", []


SAVE_RULE = "mcp(thinking-library/remember)"


def _remove_grant(text, opening, index):
    """只切掉数组中的一项和相邻逗号，保留其他规则的原始字节。"""
    pos = opening + 1
    for _ in range(index):
        _, previous = DECODER.raw_decode(text, SPACE.match(text, pos).end())
        pos = SPACE.match(text, previous).end() + 1
    _, end = DECODER.raw_decode(text, SPACE.match(text, pos).end())
    if index:
        return text[:previous] + text[end:]
    after = SPACE.match(text, end).end()
    return text[:pos] + text[after + 1 if text[after] == "," else end:]


def save_permission(home, base, read_rule, disconnect=False):
    """仅在用户明确授权后单独调用。只规划本机 remember 工具的精确许可。"""
    path = home / ".gemini/antigravity-cli/settings.json"
    owner = base / "antigravity-remember.json"
    try:
        saved = read_rule(owner)
        if disconnect and saved is None:
            return False, "", []
        old = read_rule(path)
        bom = BOM if (old or b"").startswith(BOM) else b""
        text = (old or b"")[len(bom):].decode("utf-8")
        root = SPACE.match(text).end()
        blank = root == len(text)
        if blank:
            text += "{}"
        obj = DECODER.decode(text)
        if not isinstance(obj, dict) or not isinstance(obj.get("permissions", {}), dict):
            return False, "CLI 设置或 permissions 不是对象，已保留原样。", []
        permissions = obj.get("permissions", {})
        allow = permissions.get("allow", [])
        if not isinstance(allow, list) or any(not isinstance(item, str) for item in allow):
            return False, "CLI 的 allow 不是规则列表，已保留原样。", []

        if saved is not None:
            record = DECODER.decode(saved.decode("utf-8"))
            origin = record.get("origin") if isinstance(record, dict) else None
            if (origin not in ("new", "blank", "object", "permissions", "allow")
                    or type(record.get("version")) is not int
                    or record != _receipt(origin, SAVE_RULE) or allow.count(SAVE_RULE) != 1):
                return False, "受管保存许可或归属记录已变动，已保留原样。", []

        if "permissions" in obj:
            container, _, first, last = _member(text, root, "permissions")
        if "allow" in permissions:
            opening, _, left, right = _member(text, container, "allow")

        if disconnect:
            # 后续新增的询问、拒绝及其他规则不能因撤销本条许可而消失。
            if len(allow) > 1 or origin == "allow":
                text = _remove_grant(text, opening, allow.index(SAVE_RULE))
            elif len(permissions) > 1 or origin == "permissions":
                text = text[:left] + text[right:]
            elif len(obj) > 1 or origin == "object":
                text = text[:first] + text[last:]
            else:
                text = text[:root] + text[DECODER.raw_decode(text, root)[1]:]
            new = bom + text.encode("utf-8")
            if origin == "new" and not new:
                new = None
            return False, "", [(path, old, new), (owner, saved, None)]

        if any(permissions.get(key, []) != [] for key in ("ask", "deny")):
            return False, "CLI 已设置询问或拒绝规则，未调整保存许可。", []
        if permissions.keys() - {"allow", "ask", "deny"}:
            return False, "CLI 权限含其他设置，未调整保存许可。", []
        if SAVE_RULE in allow:
            # 用户已有的精确许可可直接使用，不能补写归属记录。
            return True, "", []

        if "allow" in permissions:
            origin = "allow"
            pos = opening + 1
            prefix = text[pos:SPACE.match(text, pos).end()] if allow else ""
            text = text[:pos] + prefix + json.dumps(SAVE_RULE) + ("," if allow else "") + text[pos:]
        elif "permissions" in obj:
            origin = "permissions"
            text = _insert(text, container, permissions, "allow", [SAVE_RULE])
        else:
            origin = "new" if old is None else "blank" if blank else "object"
            text = _insert(text, root, obj, "permissions", {"allow": [SAVE_RULE]})
        new = bom + text.encode("utf-8")
        metadata = (json.dumps(_receipt(origin, SAVE_RULE)) + "\n").encode()
        return True, "", [(path, old, new), (owner, saved, metadata)]
    except (OSError, ValueError, RecursionError):
        return False, "CLI 设置或保存许可归属记录无法安全读取或解析，已保留原样。", []
