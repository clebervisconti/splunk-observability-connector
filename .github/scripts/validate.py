#!/usr/bin/env python3
"""Repository checks for this plugin.

The same repository serves two plugin formats:

* Grok Bot, Grok Build and Grok (hosts that read the `.cursor-plugin` format):
  `.cursor-plugin/plugin.json` + `mcp.json`, placeholders `${VAR}` declared in
  the manifest `variables`.
* Claude Code: `.claude-plugin/plugin.json` + `.mcp.json`, placeholders
  `${user_config.KEY}` declared in the manifest `userConfig`.

Checks:

1. Every *.json file parses.
2. Grok format: every ${VAR} in mcp.json is declared in the manifest
   `variables`, and every declared variable is used. Variables in
   examples/*.json must be declared or documented in README.md.
3. Claude format: the manifest has a valid name and the same name and version
   as the Grok manifest; every userConfig option has only documented keys;
   every ${user_config.KEY} in .mcp.json is declared and every declared key is
   used; secret-looking options and options used in credential headers are
   marked "sensitive": true and have no default; remote servers declare
   "type": "http". Keys in examples/claude*.json must be declared or
   documented in README.md.
4. No literal credentials: credential headers in either MCP file must be made
   of placeholders only, and no file contains a bearer token or API-key-shaped
   literal. The two formats must not mix placeholder styles.
5. Manifest paths (logo, icon, mcpServers, skills) exist; every
   skills/*/SKILL.md (and any other SKILL.md) has YAML frontmatter with name
   and description, parsed with yaml.safe_load.
6. Hygiene: no publisher placeholder, home paths, personal email addresses or
   private IP addresses.
7. Grok variable properties use only documented JSON Schema keywords.
8. Gateway URLs use https://, match the realm table, and contain no
   credentials or keys in userinfo or query strings.
9. URL and realm settings have no hardcoded us1 default.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

try:
    import yaml
except ImportError:  # pragma: no cover
    print("ERROR: PyYAML is required. Install it with: python3 -m pip install -r .github/scripts/requirements.txt")
    sys.exit(1)

DEFAULT_ROOT = Path(__file__).resolve().parents[2]
VAR_RE = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")
UC_RE = re.compile(r"\$\{user_config\.([A-Za-z0-9_]+)\}")
ANY_PLACEHOLDER_RE = re.compile(r"\$\{[^}]+\}")
KEBAB = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
# Header names that carry credentials (compared lower-case).
CREDENTIAL_HEADERS = {
    "authorization", "x-api-key", "x-auth-token", "x-sf-token",
    "cf-access-client-id", "cf-access-client-secret", "proxy-authorization",
}
SECRET_KEY_RE = re.compile(r"(token|secret|password|api_key|apikey|credential|private)", re.I)
# userConfig option keys documented in the Claude Code plugins reference.
USERCONFIG_KEYS = {"type", "title", "description", "required", "default", "options",
                   "multiple", "sensitive", "min", "max"}
USERCONFIG_TYPES = {"string", "number", "boolean", "directory", "file"}
# Keywords documented for Grok Build plugin variables. `pattern` is not listed.
GROK_VAR_KEYS = {
    "type", "title", "description", "default", "enum", "const",
    "minLength", "maxLength", "minimum", "maximum",
}
REALM_TO_REGION = {
    "eu0": "dub10",
    "eu1": "fra10",
    "eu2": "lon10",
    "us0": "iad10",
    "us1": "pdx10",
    "us2": "pdx10",
    "us3": "pdx10",
    "jp0": "tyo10",
    "au0": "syd10",
    "sg0": "sin10",
}
ALLOWED_GATEWAY_HOSTS = {f"region-{region}.api.scs.splunk.com" for region in REALM_TO_REGION.values()}
GATEWAY_HOST_RE = re.compile(r"^region-([a-z0-9]+)\.api\.scs\.splunk\.com$", re.I)
PLACEHOLDER_GATEWAY_HOST_RE = re.compile(r"^region-<scs_region>\.api\.scs\.splunk\.com$", re.I)
URL_RE = re.compile(r"https?://[A-Za-z0-9._~\-\[\]%]+[^\s<>\"'`]*", re.I)
QUERY_SECRET_KEYS = {
    "token", "key", "api_key", "apikey", "access_token", "auth", "authorization",
    "password", "secret", "credential", "x-sf-token", "sf_token",
}
SKIP_HTTP_HOSTS = {"www.w3.org", "w3.org"}
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.S)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Validate the Splunk Observability connector repository.")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="Repository root to validate")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    root = args.root.resolve()
    errors = []

    def err(msg):
        errors.append(msg)
        print(f"ERROR: {msg}")

    def ok(msg):
        print(f"ok   {msg}")

    def files(pattern):
        return [p for p in root.rglob(pattern) if ".git" not in p.relative_to(root).parts]

    def rel(p):
        return p.relative_to(root)

    def strip_url(raw):
        return raw.rstrip(").,;:]>")

    # 1. JSON parses -----------------------------------------------------------
    parsed = {}
    for p in sorted(files("*.json")):
        try:
            parsed[p] = json.loads(p.read_text(encoding="utf-8"))
            ok(f"json   {rel(p)}")
        except Exception as e:  # noqa: BLE001
            err(f"{rel(p)} does not parse: {e}")

    readme = (root / "README.md").read_text(encoding="utf-8") if (root / "README.md").is_file() else ""
    examples = sorted((root / "examples").glob("*.json")) if (root / "examples").is_dir() else []

    # 2. Grok format (.cursor-plugin) ------------------------------------------
    manifest_path = root / ".cursor-plugin" / "plugin.json"
    manifest = parsed.get(manifest_path)
    if manifest is None:
        err("missing or invalid .cursor-plugin/plugin.json")
        print(f"\n{len(errors)} problem(s) found.")
        return 1

    for key in ("name", "version", "description", "mcpServers", "variables"):
        if key not in manifest:
            err(f".cursor-plugin manifest is missing '{key}'")
    if not KEBAB.fullmatch(manifest.get("name", "")):
        err(".cursor-plugin manifest name must be lowercase kebab-case")

    declared = set(manifest.get("variables", {}).get("properties", {}))
    required = set(manifest.get("variables", {}).get("required", []))
    for r in required - declared:
        err(f"required variable {r} is not a declared property")
    grok_props = manifest.get("variables", {}).get("properties", {})
    for key, prop in grok_props.items():
        if not isinstance(prop, dict):
            err(f"Grok variable {key} must be an object")
            continue
        extra = sorted(set(prop) - GROK_VAR_KEYS)
        if extra:
            err(f"Grok variable {key} uses undocumented schema keywords: {extra}")
        if key in {"SPLUNK_O11Y_MCP_URL", "SPLUNK_O11Y_REALM"} and "default" in prop:
            err(f"Grok variable {key} must not hardcode a default; users must enter their own realm URL")

    def vars_in(path):
        return set(VAR_RE.findall(path.read_text(encoding="utf-8")))

    def uc_in(path):
        return set(UC_RE.findall(path.read_text(encoding="utf-8")))

    mcp_path = root / manifest.get("mcpServers", "./mcp.json")
    if not mcp_path.is_file():
        err(f"mcpServers file not found: {manifest.get('mcpServers')}")
    else:
        used = vars_in(mcp_path)
        for v in sorted(used - declared):
            err(f"{rel(mcp_path)} uses ${{{v}}} but it is not declared in manifest variables")
        for v in sorted(declared - used):
            err(f"manifest declares {v} but {rel(mcp_path)} does not use it")
        if uc_in(mcp_path):
            err(f"{rel(mcp_path)} is the Grok-format file and must not use ${{user_config.*}} placeholders")
        ok(f"vars   grok {sorted(used)}")

    for ex in examples:
        if ex.name.startswith("claude"):
            continue
        for v in sorted(vars_in(ex) - declared):
            if v not in readme:
                err(f"{rel(ex)} uses ${{{v}}}, which is neither declared nor documented in README.md")
            else:
                ok(f"vars   {rel(ex)}: {v} documented as an optional extra variable")

    # 3. Claude format (.claude-plugin) ----------------------------------------
    claude_path = root / ".claude-plugin" / "plugin.json"
    claude_mcp_path = root / ".mcp.json"
    claude = parsed.get(claude_path)
    claude_mcp = parsed.get(claude_mcp_path)
    if claude is None:
        err("missing or invalid .claude-plugin/plugin.json")
    if claude_mcp is None:
        err("missing or invalid .mcp.json")

    uc_options = {}
    if claude is not None:
        name = claude.get("name", "")
        if not KEBAB.fullmatch(name):
            err(".claude-plugin manifest name must be lowercase kebab-case")
        if re.match(r"(claude|anthropic|anthropics|cc-plugin)-", name):
            err(".claude-plugin manifest name uses a reserved prefix")
        for key in ("name", "version", "description", "license"):
            if key not in claude:
                err(f".claude-plugin manifest is missing '{key}'")
            elif key != "description" and claude.get(key) != manifest.get(key):
                err(f".claude-plugin '{key}' ({claude.get(key)!r}) differs from .cursor-plugin ({manifest.get(key)!r})")
        if not isinstance(claude.get("author"), dict) or not claude["author"].get("name"):
            err(".claude-plugin manifest author must be an object with a name")
        if "unofficial" not in claude.get("description", "").lower():
            err(".claude-plugin description must state that the plugin is unofficial")
        privacy = claude.get("privacyPolicyUrl", "")
        if not isinstance(privacy, str) or not privacy.startswith("https://"):
            err(".claude-plugin privacyPolicyUrl must be an https:// URL")
        uc_options = claude.get("userConfig", {})
        if not isinstance(uc_options, dict):
            err("userConfig must be an object")
            uc_options = {}
        for key, opt in uc_options.items():
            where = f"userConfig.{key}"
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
                err(f"{where}: key must be letters, digits and underscores, not starting with a digit")
            if not isinstance(opt, dict):
                err(f"{where}: must be an object")
                continue
            for k in sorted(set(opt) - USERCONFIG_KEYS):
                err(f"{where}: unknown key '{k}' (Claude Code rejects unknown userConfig keys)")
            for k in ("type", "title", "description"):
                if not opt.get(k):
                    err(f"{where}: missing '{k}'")
            if opt.get("type") not in USERCONFIG_TYPES:
                err(f"{where}: type must be one of {sorted(USERCONFIG_TYPES)}")
            if "options" in opt and opt.get("default") not in (None, *opt["options"]):
                err(f"{where}: default is not one of its options")
            if SECRET_KEY_RE.search(key) and opt.get("sensitive") is not True:
                err(f"{where}: looks like a secret and must be marked \"sensitive\": true")
            if opt.get("sensitive") is True and "default" in opt:
                err(f"{where}: sensitive options must not have a default")
            if key in {"splunk_o11y_mcp_url", "splunk_o11y_realm"} and "default" in opt:
                err(f"{where}: must not hardcode a default; users must enter their own realm URL")
        ok(f"claude manifest {name} userConfig {sorted(uc_options)}")

    if claude_mcp is not None:
        servers = claude_mcp.get("mcpServers")
        if not isinstance(servers, dict) or not servers:
            err(".mcp.json must contain a non-empty 'mcpServers' object")
            servers = {}
        if vars_in(claude_mcp_path):
            err(".mcp.json is the Claude-format file and must use ${user_config.KEY}, not ${VAR}")
        used_uc = uc_in(claude_mcp_path)
        for k in sorted(used_uc - set(uc_options)):
            err(f".mcp.json uses ${{user_config.{k}}} but it is not declared in userConfig")
        skill_text = "".join(p.read_text(encoding="utf-8") for p in files("SKILL.md"))
        for k in sorted(set(uc_options) - used_uc):
            if f"user_config.{k}" not in skill_text:
                err(f"userConfig declares {k} but .mcp.json does not use it")
        for sname, srv in servers.items():
            if "url" in srv and srv.get("type") not in ("http", "streamable-http", "sse", "ws"):
                err(f".mcp.json server {sname}: remote servers need \"type\": \"http\" (Claude Code skips url entries without a type)")
            for h, val in (srv.get("headers") or {}).items():
                if h.lower() in CREDENTIAL_HEADERS:
                    for k in UC_RE.findall(str(val)):
                        if k in uc_options and uc_options[k].get("sensitive") is not True and h.lower() != "cf-access-client-id":
                            err(f".mcp.json server {sname}: header {h} uses user_config.{k}, which must be sensitive")
        if isinstance(manifest_servers := (parsed.get(mcp_path) or {}).get("mcpServers"), dict):
            if set(manifest_servers) != set(servers):
                err(f"server names differ: mcp.json {sorted(manifest_servers)} vs .mcp.json {sorted(servers)}")
        ok(f"vars   claude {sorted(used_uc)}")

    for ex in examples:
        if not ex.name.startswith("claude"):
            continue
        if vars_in(ex):
            err(f"{rel(ex)} is a Claude-format example and must use ${{user_config.KEY}}, not ${{VAR}}")
        for k in sorted(uc_in(ex) - set(uc_options)):
            if k not in readme:
                err(f"{rel(ex)} uses ${{user_config.{k}}}, which is neither declared nor documented in README.md")
            else:
                ok(f"vars   {rel(ex)}: user_config.{k} documented as an optional extra option")

    # 4. No literal credentials ------------------------------------------------
    for path in [mcp_path, claude_mcp_path, *examples]:
        data = parsed.get(path)
        if not isinstance(data, dict):
            continue
        for sname, srv in (data.get("mcpServers") or {}).items():
            url = str(srv.get("url") or "")
            if url and not ANY_PLACEHOLDER_RE.fullmatch(url) and not url.startswith("https://"):
                err(f"{rel(path)} server {sname}: URL must use https://")
            for h, val in (srv.get("headers") or {}).items():
                if h.lower() not in CREDENTIAL_HEADERS:
                    continue
                rest = ANY_PLACEHOLDER_RE.sub("", str(val))
                rest = re.sub(r"^(Bearer|Basic|Token)\b", "", rest.strip(), flags=re.I)
                if rest.strip():
                    err(f"{rel(path)} server {sname}: header {h} contains a literal value, use a placeholder")
            for k, val in (srv.get("env") or {}).items():
                if SECRET_KEY_RE.search(k) and ANY_PLACEHOLDER_RE.sub("", str(val)).strip():
                    err(f"{rel(path)} server {sname}: env {k} contains a literal value, use a placeholder")
    literal_patterns = {
        "bearer token literal": re.compile(r"Bearer\s+(?!\$\{)(?!<)[A-Za-z0-9._~+/=-]{20,}"),
        "API-key-shaped literal": re.compile(r"(?<!@)\b(?:[a-f0-9]{40}|sk-[A-Za-z0-9_-]{20,}|eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,})\b"),
    }
    for p in files("*"):
        if not p.is_file() or p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".ico"}:
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for label, rx in literal_patterns.items():
            for m in rx.finditer(text):
                err(f"{rel(p)}: possible {label}: {m.group(0)[:12]!r}...")

    # 5. Manifest paths and skills ---------------------------------------------
    for key in ("logo", "mcpServers", "skills"):
        val = manifest.get(key)
        if isinstance(val, str) and not (root / val).exists():
            err(f".cursor-plugin {key} path does not exist: {val}")
    if claude is not None:
        for key in ("icon", "mcpServers", "skills"):
            val = claude.get(key)
            if isinstance(val, str) and not (root / val).exists():
                err(f".claude-plugin {key} path does not exist: {val}")

    def check_skill_frontmatter(skill):
        text = skill.read_text(encoding="utf-8")
        m = FRONTMATTER_RE.match(text)
        if not m:
            err(f"{rel(skill)} needs YAML frontmatter delimited by ---")
            return
        try:
            data = yaml.safe_load(m.group(1))
        except yaml.YAMLError as e:
            err(f"{rel(skill)} frontmatter is not valid YAML: {e}")
            return
        if not isinstance(data, dict):
            err(f"{rel(skill)} frontmatter must be a YAML mapping")
            return
        name = data.get("name")
        description = data.get("description")
        if not isinstance(name, str) or not name.strip():
            err(f"{rel(skill)} frontmatter needs a non-empty string name")
        if not isinstance(description, str) or not description.strip():
            err(f"{rel(skill)} frontmatter needs a non-empty string description")
        if isinstance(name, str) and name.strip() and isinstance(description, str) and description.strip():
            ok(f"skill  {rel(skill)}")

    skill_files = []
    skills_root = root / "skills"
    if skills_root.is_dir():
        for skill_dir in sorted(p for p in skills_root.iterdir() if p.is_dir()):
            skill = skill_dir / "SKILL.md"
            if not skill.is_file():
                err(f"{rel(skill_dir)} is missing SKILL.md")
                continue
            skill_files.append(skill)
            check_skill_frontmatter(skill)
    else:
        err("missing skills/ directory")

    for skill in files("SKILL.md"):
        if skill not in skill_files:
            check_skill_frontmatter(skill)

    # 6. Hygiene (patterns assembled so this file does not match itself) ------
    patterns = {
        "publisher placeholder": re.compile("PUBLISHER_NAME" + "_TBD"),
        "macOS home path": re.compile("/" + "Users/[A-Za-z0-9._-]+"),
        "Linux home path": re.compile("/" + "home/[a-z][a-z0-9._-]+/"),
        "iCloud path": re.compile("Mobile" + " Documents|com~apple~" + "CloudDocs"),
        "personal email address": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.-]*[A-Za-z]{2,}"),
        "private IP address": re.compile(
            r"\b(?:10(?:\.\d{1,3}){3}|127(?:\.\d{1,3}){3}|192\.168(?:\.\d{1,3}){2}|"
            r"172\.(?:1[6-9]|2\d|3[0-1])(?:\.\d{1,3}){2}|169\.254(?:\.\d{1,3}){2})\b"
        ),
    }
    for p in files("*"):
        if not p.is_file() or p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".ico"}:
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for label, rx in patterns.items():
            for m in rx.finditer(text):
                err(f"{rel(p)}: possible {label}: {m.group(0)!r}")

    # 7. HTTPS, realm hosts, and URL credentials -------------------------------
    def check_url(raw, where):
        url = strip_url(raw)
        parsed_url = urlparse(url)
        host = (parsed_url.hostname or "").lower()
        if parsed_url.scheme.lower() == "http" and host not in SKIP_HTTP_HOSTS:
            err(f"{where}: URL must use https, not http: {url}")
            return
        if parsed_url.username or parsed_url.password:
            err(f"{where}: URL must not contain credentials in userinfo: {url}")
        query_keys = {k.lower() for k in parse_qs(parsed_url.query, keep_blank_values=True)}
        leaked = sorted(query_keys & QUERY_SECRET_KEYS)
        if leaked:
            err(f"{where}: URL query must not contain credentials or keys {leaked}: {url}")
        if PLACEHOLDER_GATEWAY_HOST_RE.fullmatch(host):
            return
        gateway_match = GATEWAY_HOST_RE.fullmatch(host)
        if gateway_match:
            if host not in ALLOWED_GATEWAY_HOSTS:
                err(f"{where}: Splunk gateway host {host} is not in the realm table")
            if parsed_url.path.rstrip("/") != "/system/mcp-gateway/v1":
                err(f"{where}: Splunk gateway URL path must be /system/mcp-gateway/v1/: {url}")

    for p in files("*"):
        if not p.is_file() or p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".ico"}:
            continue
        if p.name == "test_validate.py":
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for m in URL_RE.finditer(text):
            check_url(m.group(0), str(rel(p)))
        if p.suffix.lower() in {".md", ".json"}:
            for line_no, line in enumerate(text.splitlines(), 1):
                realms = [r.lower() for r in re.findall(r"\b(?:us0|us1|us2|us3|eu0|eu1|eu2|jp0|au0|sg0)\b", line, re.I)]
                hosts = [h.lower() for h in re.findall(r"region-([a-z0-9]+)\.api\.scs\.splunk\.com", line, re.I)]
                if not realms or not hosts:
                    continue
                expected = {REALM_TO_REGION[r] for r in realms if r in REALM_TO_REGION}
                unexpected = [h for h in hosts if h not in expected]
                if expected and unexpected:
                    err(f"{rel(p)}:{line_no}: gateway host {unexpected} does not match realm {realms} in the realm table")

    if errors:
        print(f"\n{len(errors)} problem(s) found.")
        return 1
    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
