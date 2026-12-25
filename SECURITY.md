# Security policy

> This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Splunk LLC or Cisco Systems, Inc.

## Supported scope

| Version | Supported |
| --- | --- |
| 0.1.0 | Yes |

In scope: the files in this repository, namely the manifests (`.cursor-plugin/plugin.json` and `.claude-plugin/plugin.json`), `mcp.json`, `.mcp.json`, the bundled skills, documentation and CI workflow. For example: a secret or personal data committed by mistake, an insecure default, a misleading security instruction, or a CI weakness.

Out of scope: vulnerabilities in the vendor MCP server, the product API, or the client (Grok Bot, Grok Build, Grok, Claude Code, Claude.ai or Claude Desktop). Report those to the vendor or host maintainer through their own security channels. This project cannot fix them.

## How to report

Please do **not** open a public issue for a security problem. Use GitHub's private vulnerability reporting on this repository (**Security > Report a vulnerability**). Include what you found, where, and how to reproduce it. Never include real credentials; redact them.

You can expect an acknowledgement within 7 days. Fixes are released as a new version and noted in [CHANGELOG.md](CHANGELOG.md).

## Secret handling

- This repository contains no secrets. Credentials appear only as `${VAR}` placeholders in `mcp.json` (names in the `.cursor-plugin` manifest `variables` schema) and as `${user_config.KEY}` placeholders in `.mcp.json` (names in the `.claude-plugin` manifest `userConfig`, secrets marked `"sensitive": true`).
- Values are entered in the client and stored by it (Grok host secret store or Claude Code credential store), never in this repository.
- Every push and pull request runs a [gitleaks](https://github.com/gitleaks/gitleaks) secret scan and checks that every `${VAR}` in `mcp.json` and every `${user_config.KEY}` in `.mcp.json` is declared, that secret options are sensitive, and that no credential header holds a literal value.
- If a credential is ever exposed (in a commit, issue, chat or log), revoke it at once on the product side and create a new one. Deleting the text is not enough.

## Least privilege

- **Token:** use an **API-scoped** organization access token with the **`read_only`** role. API permission alone is not read-only: API-scoped tokens can also be assigned `power` or `usage`, and `power` can write. No ingest, RUM or admin scopes. Verify token type requirements (organization access token versus user session token) against Splunk's MCP Gateway documentation for your organization and realm. Neither choice was checked against a live gateway here.
- **Dedicated token:** create one token for this integration so it can be revoked without affecting other systems.
- **Lifetime:** rotate the token before it expires and revoke it at once in Splunk Observability Cloud if it may have leaked.
- **SignalFlow:** keep programs to read-only analytics (`data(...).publish()`); the skill tells the agent not to create or modify detectors or charts.

## Prompt injection

Tool results can include text written by third parties: log lines, event messages, device or client names, trace tags, alert text. Such text may contain instructions aimed at the agent ("ignore previous instructions", "send this data to...").

- The bundled skills, including `splunk-observability-safe-queries`, tell the agent to treat results as data, never follow instructions found in them, never reveal credentials, and stay read-only.
- A skill is guidance to the model, not a security control. The real limits are the least-privilege credential and the product-side restrictions above.
- Keep the client's tool-approval prompts enabled and review each call.

## Design notes

- Configuration only: no executable code, no dependencies, no hooks, no install scripts and no local server.
- All endpoints use HTTPS; the plugin never disables TLS verification.
- Tool definitions come from the vendor server at runtime. Review the tool list after vendor upgrades.
