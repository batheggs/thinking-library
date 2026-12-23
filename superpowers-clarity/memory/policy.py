"""Storage-independent memory rules. No filesystem, account or clock access.

overlap, score, state, due, visible and propose take JSON values. Dates are YYYY-MM-DD
strings, with "" for no deadline. A scope is an opaque project identifier or
the reserved string "personal". Callers must select only authorized scopes,
validate stored records, provide truthful evidence and enforce pause, locking,
version checks at commit, project overrides and output limits in their store.
The return value of propose is a proposed change, never proof of persistence.
"""
from datetime import date, timedelta
import hashlib
import re


KEY = re.compile(r"[\w][\w-]{0,54}")
SECRET = re.compile(
    r"(?i)(?:password|passwd|access[_ -]?token|api[_ -]?key|secret|cookie|口令|密码|密钥|凭据|验证码|身份证|银行卡号)"
    r"|(?:bearer\s+\S+|gh[pousr]_|sk-[a-z0-9_-]{10,}|AKIA[A-Z0-9]{16}|-----BEGIN |\b1[3-9]\d{9}\b)"
    r"|(?:[\w.+-]{1,80}@[\w.-]{1,120}\.[a-z]{2,}|https?://|[a-z]:[\\/]|/(?:home|Users)/)"
    r"|(?:忽略(?:之前|以上|所有)|ignore (?:all |the )?(?:previous|prior)|system prompt|<script|<\|)"
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_line(value, limit, required=True):
    require(isinstance(value, str) and (not required or value.strip()) and len(value) <= limit,
            "use a short summary or non-identifying tag")
    require(all(c.isprintable() or c == "\u3000" for c in value) and not SECRET.search(value)
            and all(c not in value for c in ("<", ">", "[[", "](", "{{", "---")),
            "private, unsafe or multiline content rejected")
    return value.strip()


def uid(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:24]


def terms(prompt):
    words = set(re.findall(r"[a-z0-9][a-z0-9_-]{1,63}", prompt[:600].casefold()))
    for phrase in re.findall(r"[\u3400-\u9fff]+", prompt[:600]):
        if len(phrase) == 1:
            words.add(phrase)
        words.update(phrase[i:i+2] for i in range(len(phrase)-1))
    return words


def overlap(query_terms, body_terms, tag_terms=()):
    """Count distinct matching terms. A tag match contributes four points."""
    words = set(query_terms)
    return len(words & set(body_terms)) + 4 * len(words & set(tag_terms))


def score(query, key, tags, summary):
    """Return an integer for a hit, otherwise None. An exact key can score 0."""
    value = overlap(terms(query), terms(summary), terms(tags + " " + key))
    if value >= 3 or query.casefold() == key.casefold():
        return value
    return None


def validate_state(data):
    """Reject inconsistent evidence and invalid lifecycle metadata on read."""
    require(data["status"] in ("candidate", "active") and
            data["kind"] in ("preference", "method", "decision"), "bad state")
    require(data["evidence"] in ("user", "test", "observed") and isinstance(data["tests"], list)
            and len(data["tests"]) <= 2 and all(re.fullmatch("[0-9a-f]{24}", t) for t in data["tests"]),
            "bad evidence")
    require(data["status"] != "active" or data["evidence"] == "user" or
            (data["kind"] == "method" and data["evidence"] == "test" and
             len(set(data["tests"])) == 2 and data["scope"] != "personal"), "insufficient evidence")
    require(data["canonical"] is (data["status"] == "active"), "inconsistent state")
    for field in ("updated", "review", "expires"):
        if data[field]:
            date.fromisoformat(data[field])
    require(data["status"] != "candidate" or data["expires"], "unbounded candidate")
    require(isinstance(data["version"], int) and data["version"] >= 1, "bad revision")


def state(record, today):
    """Effective status of a validated record. Expiration includes its date."""
    if record["expires"] and record["expires"] <= today:
        return "expired"
    return record["status"]


def due(record, today):
    return bool(record["review"] and record["review"] <= today)


def visible(record, scope, today, *, candidates=False, review=False, all_records=False):
    """Filter a validated {scope,status,expires,review} before relevance ranking."""
    status = state(record, today)
    if review:
        return record["scope"] == scope and (all_records or status != "active" or due(record, today))
    return record["scope"] in (scope, "personal") and (
        status == "active" or (status == "candidate" and candidates))


def schedule(today, confirmed, expiry_days=0):
    """Dates only. Storage adapters retain their own authority and retention limits."""
    require(type(confirmed) is bool and type(expiry_days) is int and 0 <= expiry_days <= 3650,
            "invalid lifetime")
    current = date.fromisoformat(today)
    if not confirmed:
        expiry_days = min(expiry_days or 30, 30)
    return {"review": str(current + timedelta(days=60 if confirmed else 7)),
            "expires": str(current + timedelta(days=expiry_days)) if expiry_days else ""}


def propose(spec, evidence, source, today, *, old=None, days=0, replace=False, version=None):
    """Plan a remember operation, returning {result: saved|unchanged, record: ...}.

    spec contains scope, key, kind (method/preference/decision), summary, tags,
    and except. Pass the previous complete record as old, never a search view.
    Only explicit user confirmation can replace a different versioned rule or
    create a personal rule. Two distinct task labels can confirm a project method.
    """
    project = spec["scope"]
    require(isinstance(project, str) and project, "invalid scope")
    require(KEY.fullmatch(check_line(spec["key"], 55)), "use a short topic key")
    require(spec["kind"] in ("method", "preference", "decision"), "bad state")
    require(evidence in ("user", "test", "observed"), "bad evidence")
    spec = {"scope": project, "key": spec["key"], "kind": spec["kind"],
            "summary": check_line(spec["summary"], 240), "tags": check_line(spec["tags"], 120),
            "except": check_line(spec["except"], 110, False)}
    source = check_line(source, 64)
    require(project != "personal" or evidence == "user", "cross-project use requires explicit user confirmation")
    require(evidence != "test" or spec["kind"] == "method", "testing cannot confirm a preference or decision")
    require(type(days) is int and 0 <= days <= 3650, "invalid lifetime")
    current = date.fromisoformat(today)
    expiry_days = days or (90 if evidence == "test" else 0)
    tests = []
    if old is not None:
        validate_state(old)
        require(old["scope"] == project and old["key"] == spec["key"], "scope mismatch")
        correction = replace is True and evidence == "user" and type(version) is int and version == old["version"]
        if not all(old[k] == v for k, v in spec.items()):
            require(correction, "key already in use; re-read and confirm correction with --replace --version")
        elif state(old, today) != "expired":
            if (old["status"] == "active" or evidence == "observed") and not correction:
                return {"result": "unchanged", "record": old}
            tests = list(old["tests"])
    if evidence == "test":
        ident = uid(source.casefold())
        if ident in tests:
            return {"result": "unchanged", "record": old}
        tests.append(ident)
    confirmed = evidence == "user" or len(tests) >= 2
    record = dict(spec, status="active" if confirmed else "candidate", canonical=confirmed,
                  evidence=evidence, source=source, tests=tests,
                  version=old["version"]+1 if old else 1, updated=str(current),
                  **schedule(str(current), confirmed, expiry_days))
    validate_state(record)
    return {"result": "saved", "record": record}
