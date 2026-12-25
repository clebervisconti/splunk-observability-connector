# Review of the Claude Code baseline

This review covers the repository as it stood on `main` after the initial Claude Code commit (`884e3e6`, version 0.1.0). It was written before later documentation and skill work, then updated with what this pull request fixed and what remains unverified.

The plugin is unofficial, configuration-only, and was not tested inside Grok Bot, Grok Build, Grok, Claude Code, Claude.ai or Claude Desktop.

## Baseline checks

### Plugin manifests and MCP configs

| Check | Result on `main` |
| --- | --- |
| `.cursor-plugin/plugin.json`, `mcp.json`, `.claude-plugin/plugin.json`, `.mcp.json` parse as JSON | Pass |
| Same `name` (`splunk-observability`) and `version` (`0.1.0`) | Pass |
| Every `${VAR}` in `mcp.json` declared in Grok `variables`, and every declared variable used | Pass |
| Every `${user_config.KEY}` in `.mcp.json` declared in Claude `userConfig`, and every declared key used | Pass |
| Claude token option marked `"sensitive": true` with no default | Pass |
| Credential headers contain placeholders only; no literal tokens | Pass |
| Claude remote server declares `"type": "http"` | Pass |
| Formats do not mix `${VAR}` and `${user_config.KEY}` | Pass |

The two formats can sit in one repository: each host reads its own manifest and MCP file.

### Validator and CI on `main`

`python3 .github/scripts/validate.py` passed on the baseline tree.

The script does check what its docstring claims: JSON parse, Grok and Claude placeholder declaration, Claude `userConfig` keys, sensitive secrets, literal credentials, manifest paths, `SKILL.md` frontmatter, and hygiene patterns for publisher placeholders, home paths and email addresses.

CI uses `actions/checkout@v4.2.2` (tag pin, not a commit SHA) and `ghcr.io/gitleaks/gitleaks:v8.30.1`. Workflow permissions are `contents: read`. Checkout sets `persist-credentials: false`.

A local gitleaks 8.30.1 scan of the baseline working tree and git history found no leaks.

### Security and public-repo hygiene on `main`

- No personal emails, local usernames, macOS or Linux home-directory paths, or real tokens.
- Publisher name `clebervisconti` appears in manifests, README clone URLs and LICENSE. That is allowed.
- Gateway hostnames are vendor regional endpoints from public Splunk docs, not private hosts.
- `.gitignore` excludes `.env`, `*.secret`, `*.pem` and `*.key`.

### Architecture diagram on `main`

`docs/architecture.svg` and `docs/architecture.png` matched each other and the README: user, agent host, two plugin formats, HTTPS to the Splunk MCP Gateway, product API, untrusted tool results, and the Claude custom-connector limit. The diagram named a single safe-queries skill, which was accurate for the baseline.

## Findings by severity

### High

None. Manifests, placeholders, secret marking and the baseline validator were sound. No credentials were committed.

### Medium

1. **Grok variable schema used `pattern`.**  
   `.cursor-plugin/plugin.json` set `"pattern"` on `SPLUNK_O11Y_MCP_URL`. Public Grok Build plugin docs list a fixed set of variable schema keywords (`type`, `title`, `description`, `default`, `enum`, `const`, `properties`, `required`, `items`, and common length or numeric constraints). `pattern` is not in that list. If the host rejects unknown keywords, the plugin may fail to load. The README already said host enforcement of the pattern was undocumented.

2. **Tool list was incomplete and unlabeled.**  
   The README and usage guide listed tools in compact rows, with no read/query/action labels, no grouping by area, and no statement that the list came from vendor docs and was not checked against a live server. Vendor docs also list `o11y_get_apm_profiling_data`, which the baseline omitted without saying so.

3. **Install docs treated Grok clients as undocumented.**  
   The README said no public Grok plugin documentation was verified. Public Grok Build docs now describe `.cursor-plugin/plugin.json`, local plugin folders, **Customize**, and plugin variables. Leaving that unstated made the Grok Build path weaker than it needed to be. Grok Bot and grok.com still lack a verified Git-plugin install path for this unpublished repository.

4. **Only one skill.**  
   Comparable connector plugins are expected to ship workflow skills. The baseline had only `splunk-observability-safe-queries`.

### Low

5. **Usage guide copy-paste.**  
   `docs/USAGE.md` told the user to name the scope as "index, environment, service, organization or network". Index, organization and network belong to other products, not this Observability connector.

6. **Security policy mentioned `examples/`.**  
   `SECURITY.md` listed examples as in-scope files. This repository has no `examples/` directory. The validator already skips that directory when it is absent.

7. **Validator skill check was implicit.**  
   The script already scanned every `SKILL.md` for frontmatter, but it did not say it checked `skills/*/SKILL.md`, and it did not fail a skill directory that lacked `SKILL.md`.

8. **CI action pin is a tag, not a SHA.**  
   `actions/checkout@v4.2.2` is pinned to a version tag. A commit SHA would be stricter. This is a hardening gap, not a broken workflow.

9. **Token type is documented more narrowly than vendor pages.**  
   This plugin recommends an organization access token with the API permission. Splunk Observability MCP pages also mention a user session token. Neither choice was live-tested.

10. **Claude custom-connector headers remain unconfirmed.**  
    The baseline correctly refused to claim that `X-SF-TOKEN` and `X-SF-REALM` work in Claude.ai or Claude Desktop custom connectors. That limit still stands.

11. **No in-app test evidence.**  
    Every client row correctly said the configuration was not tested in-app. That remains true.

12. **Repository visibility.**  
    The GitHub repository is private, so a public clone URL in the docs will not work for outside readers until visibility changes. This review does not change visibility.

## What this pull request fixed

- Removed `pattern` from the Grok URL variable and told users to check the realm table.
- Rewrote the tool reference with vendor-source labeling, one-line descriptions, read/query/action labels, and grouping by area. Users are told to rely on the live tool list. Profiling is mentioned as a vendor-listed tool outside the documented workflow set.
- Added workflow skills for APM investigation, alert review and metric exploration, kept the safety skill, and linked every skill from the README.
- Split install, configuration and troubleshooting by client. Used verified public menu names where docs exist. Said plainly where Grok Bot, Grok, or custom-header support is unverified. Kept the Claude custom-header note.
- Added example prompts per workflow.
- Fixed the usage-guide scope sentence and the stale `examples/` mention.
- Extended the validator to check every `skills/*/SKILL.md` for `name` and `description`, and to reject undocumented Grok variable keywords.
- Updated the architecture SVG skill label and re-rendered `docs/architecture.png`.
- Recorded the work in `CHANGELOG.md` under version 0.1.0.

Working parts were left in place: both plugin formats, placeholder style, Claude `userConfig`, realm table, least-privilege guidance, and the safety skill body.

## What remains

- No live check of the MCP Gateway, tool list, token type, or any client install path.
- Grok Bot install of this unpublished Git plugin is unverified.
- grok.com custom-connector support for `X-SF-TOKEN` and `X-SF-REALM` is unverified.
- Claude.ai / Claude Desktop custom connectors remain unclaimed for those headers.
- Grok Build `pattern` rejection was inferred from published schema keywords, not from loading the plugin in Grok Build.
- `actions/checkout` is still tag-pinned.
- The repository remains private; visibility was not changed.
- This plugin is not listed in any plugin store, marketplace or connector directory, and no vendor endorsement is claimed.
