"""Pure rules for the "fix the file" exercises: a Dockerfile reader, a small YAML-subset reader and the checks over them.

The product is stdlib-only and Python has no YAML parser, so `parse_yaml` reads the subset that Kubernetes manifests and
docker-compose files really use: block mappings and sequences, quoted and plain scalars, flow lists and maps on one line,
`|` and `>` block scalars, comments and `---` document separators. Anything else is a clear ConfigError, never a crash.
Nothing here executes anything: the files are only read.
"""
from __future__ import annotations

import re
from typing import Any


class ConfigError(Exception):
    def __init__(self, message: str, line: int = 0):
        super().__init__(message)
        self.line, self.message = line, message


# ------------------------------------------------------------------ Dockerfile
INSTRUCTIONS = {"FROM", "RUN", "CMD", "LABEL", "EXPOSE", "ENV", "ADD", "COPY", "ENTRYPOINT", "VOLUME", "USER", "WORKDIR", "ARG",
                "ONBUILD", "STOPSIGNAL", "HEALTHCHECK", "SHELL", "MAINTAINER"}


def parse_dockerfile(text: str) -> list:
    """[(INSTRUCTION, arguments, line number)]. Comments and blank lines are dropped; a trailing backslash continues the line."""
    out, buf, start = [], "", 0
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not buf and (not line or line.startswith("#")):
            continue
        if line.startswith("#"):                          # a comment inside a continued instruction
            continue
        if not buf:
            start = n
        if line.endswith("\\"):
            buf += line[:-1].rstrip() + " "
            continue
        buf += line
        name, _, args = buf.partition(" ")
        if name.upper() not in INSTRUCTIONS:
            raise ConfigError(f"unknown instruction '{name}'", start)
        out.append((name.upper(), args.strip(), start))
        buf = ""
    if buf:
        raise ConfigError("the file ends in the middle of a continued line", start)
    if not any(i[0] == "FROM" for i in out):
        raise ConfigError("a Dockerfile needs at least one FROM instruction", 0)
    return out


# ------------------------------------------------------------------ YAML subset
def _strip_comment(s: str) -> str:
    quote = None
    for i, c in enumerate(s):
        if quote:
            if c == quote:
                quote = None
        elif c in "'\"":
            quote = c
        elif c == "#" and (i == 0 or s[i - 1] in " \t"):
            return s[:i].rstrip()
    return s.rstrip()


def _split_flow(s: str) -> list:
    parts, depth, quote, cur = [], 0, None, ""
    for c in s:
        if quote:
            cur += c
            quote = None if c == quote else quote
        elif c in "'\"":
            quote = c
            cur += c
        elif c in "[{":
            depth += 1
            cur += c
        elif c in "]}":
            depth -= 1
            cur += c
        elif c == "," and depth == 0:
            parts.append(cur.strip())
            cur = ""
        else:
            cur += c
    if cur.strip():
        parts.append(cur.strip())
    return parts


def _scalar(s: str, line: int) -> Any:
    s = s.strip()
    if s == "" or s in ("~", "null", "Null", "NULL"):
        return None
    if s[0] in "'\"":
        if len(s) < 2 or s[-1] != s[0]:
            raise ConfigError("unterminated quoted string", line)
        return s[1:-1]
    if s[0] == "[":
        if s[-1] != "]":
            raise ConfigError("unterminated flow list", line)
        return [_scalar(x, line) for x in _split_flow(s[1:-1])]
    if s[0] == "{":
        if s[-1] != "}":
            raise ConfigError("unterminated flow mapping", line)
        out = {}
        for part in _split_flow(s[1:-1]):
            k, sep, v = part.partition(":")
            if not sep:
                raise ConfigError("a flow mapping entry needs 'key: value'", line)
            out[k.strip().strip("'\"")] = _scalar(v, line)
        return out
    if s in ("true", "True", "TRUE"):
        return True
    if s in ("false", "False", "FALSE"):
        return False
    if re.fullmatch(r"[-+]?\d+", s):
        return int(s)
    if re.fullmatch(r"[-+]?\d*\.\d+", s):
        return float(s)
    return s


def _key_value(content: str, line: int):
    """('key', 'rest') for 'key: rest' / 'key:'; None when the content is not a mapping entry."""
    m = re.match(r"""^((?:"[^"]*"|'[^']*'|[^\s:'"][^:]*?))\s*:(?:\s+(.*))?$""", content)
    if not m or content.startswith(("[", "{")):
        return None
    return m.group(1).strip().strip("'\""), (m.group(2) or "")


def _parse_block(lines: list, i: int, indent: int):
    n, content, line = lines[i]
    if content.startswith("- ") or content == "-":
        seq = []
        while i < len(lines) and lines[i][0] == indent and (lines[i][1].startswith("- ") or lines[i][1] == "-"):
            n, content, line = lines[i]
            rest = content[1:].strip()
            if not rest:
                if i + 1 < len(lines) and lines[i + 1][0] > indent:
                    item, i = _parse_block(lines, i + 1, lines[i + 1][0])
                else:
                    item, i = None, i + 1
            elif _key_value(rest, line):                    # '- key: value' starts a mapping whose keys line up after the dash
                offset = len(content) - len(content[1:].lstrip()) + indent
                lines[i] = (offset, rest, line)
                item, i = _parse_block(lines, i, offset)
            else:
                item, i = _scalar(rest, line), i + 1
            seq.append(item)
        return seq, i
    mapping = {}
    while i < len(lines) and lines[i][0] == indent:
        n, content, line = lines[i]
        kv = _key_value(content, line)
        if not kv:
            raise ConfigError(f"expected 'key: value' but found '{content}'", line)
        key, rest = kv
        if key in mapping:
            raise ConfigError(f"duplicate key '{key}'", line)
        i += 1
        if rest in ("|", ">", "|-", ">-"):                  # block scalar: the more-indented lines that follow
            body = []
            while i < len(lines) and lines[i][0] > indent:
                body.append(lines[i][1])
                i += 1
            mapping[key] = ("\n" if rest[0] == "|" else " ").join(body)
        elif rest:
            mapping[key] = _scalar(rest, line)
        elif i < len(lines) and (lines[i][0] > indent or (lines[i][0] == indent and lines[i][1].startswith("- "))):
            mapping[key], i = _parse_block(lines, i, lines[i][0])
        else:
            mapping[key] = None
    if i < len(lines) and lines[i][0] > indent:
        raise ConfigError("unexpected indentation", lines[i][2])
    return mapping, i


def parse_yaml(text: str) -> list:
    """The list of documents in `text` (a file with no `---` has one). Raises ConfigError with the line of the problem."""
    docs, current = [], []
    for n, raw in enumerate(text.splitlines(), 1):
        if "\t" in raw[:len(raw) - len(raw.lstrip())]:
            raise ConfigError("tabs are not allowed for indentation", n)
        if raw.strip() == "---":
            docs.append(current)
            current = []
            continue
        body = _strip_comment(raw)
        if body.strip():
            current.append((len(body) - len(body.lstrip()), body.strip(), n))
    docs.append(current)
    out = []
    for lines in docs:
        if not lines:
            continue
        if lines[0][0] != 0:
            raise ConfigError("the document must start at column 1", lines[0][2])
        value, i = _parse_block(lines, 0, 0)
        if i < len(lines):
            raise ConfigError("unexpected content", lines[i][2])
        out.append(value)
    if not out:
        raise ConfigError("the file is empty", 0)
    return out


# ------------------------------------------------------------------ rules: each returns (passed, detail)
SECRET_KEY = re.compile(r"(PASSWORD|PASSWD|SECRET|TOKEN|API_?KEY|PRIVATE_?KEY)", re.I)


def _ok(cond, detail=""):
    return bool(cond), ("" if cond else detail)


def _image_pinned(image) -> bool:
    if not isinstance(image, str) or not image:
        return False
    if image == "scratch" or "@sha256:" in image:
        return True
    last = image.rsplit("/", 1)[-1]
    return ":" in last and last.split(":", 1)[1] not in ("", "latest")


# --- Dockerfile
def df_from_pinned(ins, _a):
    bad = [a.split()[0] for n, a, _l in ins if n == "FROM" and a.split() and not _image_pinned(a.split()[0]) and not a.split()[0].startswith("$")]
    stages = {a.split()[-1] for n, a, _l in ins if n == "FROM" and " as " in a.lower()}
    return _ok(not [b for b in bad if b not in stages], "images without a fixed tag: " + ", ".join(sorted(set(bad))))


def df_user_nonroot(ins, _a):
    users = [a.split(":")[0].strip() for n, a, _l in ins if n == "USER"]
    return _ok(users and users[-1] not in ("root", "0"), "the image runs as root: no USER instruction, or the last one is root")


def df_no_add(ins, _a):
    return _ok(not any(n == "ADD" for n, _x, _l in ins), "ADD is used where COPY would do")


def df_healthcheck(ins, _a):
    return _ok(any(n == "HEALTHCHECK" and a.strip().upper() != "NONE" for n, a, _l in ins), "no HEALTHCHECK")


def df_exec_form(ins, _a):
    cmds = [a for n, a, _l in ins if n in ("CMD", "ENTRYPOINT")]
    return _ok(cmds and all(a.lstrip().startswith("[") for a in cmds), "CMD/ENTRYPOINT missing or in shell form (no JSON array)")


def df_no_secrets(ins, _a):
    for n, a, _l in ins:
        if n in ("ENV", "ARG"):
            for key, val in re.findall(r"(\w+)[= ]([^\s]*)", a):
                if SECRET_KEY.search(key) and val and not val.startswith("$"):
                    return False, f"{key} is set to a literal value in the image"
    return True, ""


def df_multistage(ins, _a):
    froms = [n for n, _x, _l in ins if n == "FROM"]
    return _ok(len(froms) >= 2 and any(n == "COPY" and "--from=" in a for n, a, _l in ins), "a single stage: build in one stage and COPY --from= the result into a second one")


def df_final_slim(ins, a):
    last = [x.split()[0].lower() for n, x, _l in ins if n == "FROM"][-1]
    return _ok(not re.search(a.get("forbid", "maven|gradle|jdk"), last), f"the final image is '{last}': it carries build tools")


def df_expose(ins, a):
    ports = {p.split("/")[0] for n, x, _l in ins if n == "EXPOSE" for p in x.split()}
    return _ok(str(a.get("port")) in ports, f"EXPOSE {a.get('port')} is missing")


# --- Kubernetes
def _pod_containers(docs):
    out = []
    for d in docs:
        spec = (d.get("spec") if isinstance(d, dict) else None) or {}
        pod = (spec.get("template") or {}).get("spec") or spec
        out += [(d, pod, c) for c in (pod.get("containers") or []) if isinstance(c, dict)]
    return out


def k8s_image_pinned(docs, _a):
    cs = _pod_containers(docs)
    return _ok(cs and all(_image_pinned(c.get("image")) for _d, _p, c in cs), "a container image has no tag or uses :latest")


def k8s_probes(docs, _a):
    cs = _pod_containers(docs)
    return _ok(cs and all(c.get("readinessProbe") and c.get("livenessProbe") for _d, _p, c in cs), "a container lacks a readinessProbe or a livenessProbe")


def k8s_resources(docs, _a):
    cs = _pod_containers(docs)
    def has(c):
        r = c.get("resources") or {}
        return all((r.get(k) or {}).get(x) for k in ("requests", "limits") for x in ("cpu", "memory"))
    return _ok(cs and all(has(c) for _d, _p, c in cs), "a container lacks resource requests and limits for cpu and memory")


def k8s_nonroot(docs, _a):
    cs = _pod_containers(docs)
    def safe(pod, c):
        sc, psc = c.get("securityContext") or {}, pod.get("securityContext") or {}
        return (sc.get("runAsNonRoot") is True or psc.get("runAsNonRoot") is True) and sc.get("privileged") is not True and sc.get("allowPrivilegeEscalation") is False
    return _ok(cs and all(safe(p, c) for _d, p, c in cs), "a container may run as root, privileged or with privilege escalation (set runAsNonRoot: true, allowPrivilegeEscalation: false)")


def k8s_no_plain_secret(docs, _a):
    for _d, _p, c in _pod_containers(docs):
        for e in c.get("env") or []:
            if isinstance(e, dict) and SECRET_KEY.search(str(e.get("name", ""))) and e.get("value") not in (None, ""):
                return False, f"{e.get('name')} has its value written in the manifest: use valueFrom.secretKeyRef"
    return True, ""


def k8s_replicas(docs, a):
    n = (docs[0].get("spec") or {}).get("replicas") if isinstance(docs[0], dict) else None
    return _ok(isinstance(n, int) and n >= a.get("min", 2), f"replicas must be at least {a.get('min', 2)}")


# --- docker compose
def _services(docs):
    s = (docs[0].get("services") if isinstance(docs[0], dict) else None) or {}
    return {k: v for k, v in s.items() if isinstance(v, dict)}


DB_IMAGE = re.compile(r"postgres|mysql|mariadb|mongo|redis")


def cmp_images_pinned(docs, _a):
    bad = [k for k, v in _services(docs).items() if "image" in v and not _image_pinned(v["image"])]
    return _ok(not bad, "services with an unpinned image: " + ", ".join(bad))


def cmp_db_private(docs, _a):
    bad = [k for k, v in _services(docs).items() if DB_IMAGE.search(str(v.get("image", ""))) and v.get("ports")]
    return _ok(not bad, "a database publishes a port to the host: " + ", ".join(bad))


def cmp_no_plain_secret(docs, _a):
    for k, v in _services(docs).items():
        env = v.get("environment") or {}
        pairs = [(str(e).partition("=")[0], str(e).partition("=")[2]) for e in env] if isinstance(env, list) else [(str(a), str(b)) for a, b in env.items()]
        for name, val in pairs:
            if SECRET_KEY.search(name) and val and not val.startswith("${") and not val.startswith("$"):
                return False, f"{k}: {name} has its value written in the file: use an env file or a secret"
    return True, ""


def cmp_healthcheck(docs, _a):
    svc = _services(docs)
    dbs = [k for k, v in svc.items() if DB_IMAGE.search(str(v.get("image", "")))]
    waits = any(isinstance(d, dict) and any(isinstance(x, dict) and x.get("condition") == "service_healthy" for x in d.values())
                for v in svc.values() for d in [v.get("depends_on")] if isinstance(d, dict))
    return _ok(dbs and all(svc[k].get("healthcheck") for k in dbs) and waits, "the database needs a healthcheck and the app must depend_on it with condition: service_healthy")


def cmp_restart(docs, _a):
    bad = [k for k, v in _services(docs).items() if v.get("restart") not in ("unless-stopped", "always", "on-failure")]
    return _ok(not bad, "services without a restart policy: " + ", ".join(bad))


RULES = {f.__name__: f for f in (df_from_pinned, df_user_nonroot, df_no_add, df_healthcheck, df_exec_form, df_no_secrets, df_multistage, df_final_slim, df_expose,
                                 k8s_image_pinned, k8s_probes, k8s_resources, k8s_nonroot, k8s_no_plain_secret, k8s_replicas,
                                 cmp_images_pinned, cmp_db_private, cmp_no_plain_secret, cmp_healthcheck, cmp_restart)}


def parse(kind: str, text: str):
    return parse_dockerfile(text) if kind == "dockerfile" else parse_yaml(text)


def check(rule: str, parsed, args: dict) -> tuple:
    return RULES[rule](parsed, args or {})
