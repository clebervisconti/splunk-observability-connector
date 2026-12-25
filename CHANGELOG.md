# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- Skill `description` values are double-quoted so YAML parsers accept text that contains `: `.
- Token guidance now requires an API-scoped organization access token with the `read_only` role, states that API permission alone is not read-only, and tells users to verify access-token versus user-session-token requirements against Splunk MCP Gateway documentation for their organization and realm.
- Gateway URL and realm settings no longer default to `us1` or the `us1`/`us2`/`us3` gateway URL.
- Validator parses `SKILL.md` frontmatter with `yaml.safe_load`, requires `https://` gateway URLs, checks hosts against the realm table, and rejects credentials in URL userinfo or query strings.
- CI pins `actions/checkout` by commit SHA and gitleaks by image digest, runs only on pushes to `main`, pull requests and manual dispatch, and adds job timeouts and concurrency.

### Added

- Negative validator tests for malformed YAML, `http://` URLs, swapped gateway hosts and URL query keys.
- `.github/dependabot.yml` for GitHub Actions and pip updates.
- `NOTICE` for the third-party license limitation, and `docs/PRIVACY.md` linked from `.claude-plugin/plugin.json` as `privacyPolicyUrl`.
- Pagination stop rules and an HTTP 429 "back off, do not retry in a loop" guardrail in the bundled skills.

### Removed

- Internal review notes in `docs/REVIEW-grok-build.md`.

### Fixed

- README link for configuring Splunk Observability tools with Splunk MCP Server.
- `LICENSE` is the MIT text only, so license detectors can identify MIT.

## [0.1.0] - 2026-12-24

### Added

- Plugin manifest `.cursor-plugin/plugin.json` for `splunk-observability` with a `variables` schema (`SPLUNK_O11Y_MCP_URL`, `SPLUNK_O11Y_TOKEN`, `SPLUNK_O11Y_REALM`).
- `mcp.json` remote MCP server entry for `${SPLUNK_O11Y_MCP_URL}` (Splunk-hosted, region-specific) with credentials as `${VAR}` placeholders.
- `splunk-observability-safe-queries` skill for read-only, bounded use and prompt-injection awareness.
- Neutral logo with no vendor marks.
- README, install and usage guides, architecture diagram (SVG, PNG and Mermaid), security policy.
- GitHub Actions workflow: JSON validation, `${VAR}` declaration check, hygiene check and gitleaks secret scan.
- Claude Code support: `.claude-plugin/plugin.json` (same name, version, author, license and unofficial description as the Grok manifest) with `userConfig` options `splunk_o11y_mcp_url`, `splunk_o11y_token` (marked `"sensitive": true`) and `splunk_o11y_realm` (picker), and `.mcp.json` with `"type": "http"` and `${user_config.KEY}` placeholders. Both plugin formats coexist at the repository root and share `skills/` and the logo.
- Client matrix and separate install and configuration steps for Grok Bot, Grok Build, Grok and Claude Code, plus an explanation of why Claude.ai / Claude Desktop custom connectors are not claimed (the gateway needs the custom headers `X-SF-TOKEN` and `X-SF-REALM`).
- Architecture diagram shows both plugin formats and the custom connector limit.
- Validator checks for the Claude manifest and `.mcp.json`: JSON parsing, documented `userConfig` keys, every `${user_config.KEY}` declared and used, secrets marked sensitive with no default, no literal credentials, same name and version as the Grok manifest.
- Tool reference grouped by area, with a one-line description, a read/query/action label, and a note that the list comes from vendor documentation and was not checked against a live server.
- Workflow skills `splunk-observability-investigate-apm`, `splunk-observability-review-alerts` and `splunk-observability-explore-metrics`, linked from the README with the existing safety skill.
- Separate install, configuration and troubleshooting notes for Grok Bot, Grok Build, Grok, Claude Code, and Claude.ai / Claude Desktop custom connectors, plus example prompts per workflow.
- Review of the Claude Code baseline in `docs/REVIEW-grok-build.md`.

### Changed

- Removed the undocumented `pattern` keyword from the Grok `SPLUNK_O11Y_MCP_URL` variable schema. Grok Build documents a fixed set of variable schema keywords that does not include `pattern`.
- Install docs now cite verified public menu names where they exist, and say plainly where a Grok Bot, Grok or custom-header path is unverified.
- Validator now checks every `skills/*/SKILL.md` for `name` and `description` frontmatter, and rejects undocumented Grok variable schema keywords.
- Architecture diagram text now refers to shared skills rather than a single safety skill. `docs/architecture.png` was re-rendered from the SVG.

### Fixed

- Usage guide no longer asks for an unrelated scope such as an index, organization or network.
- Security policy no longer mentions an `examples/` directory that this repository does not contain.
- README no longer claims that no public Grok plugin documentation was verified.

### Notes

- Unofficial; not affiliated with or endorsed by Splunk LLC or Cisco Systems, Inc.
- Not yet tested inside Grok Bot, Grok Build, Grok, Claude Code, Claude.ai or Claude Desktop, and not listed in any plugin store, marketplace or connector directory.
