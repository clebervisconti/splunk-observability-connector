# MCP connector for Splunk Observability Cloud

Unofficial, configuration-only plugin that connects Grok Bot, Grok Build, Grok and Claude Code to the official MCP server for Splunk® Observability Cloud over HTTPS. Claude.ai and Claude Desktop custom connectors are documented below, but this endpoint needs custom headers that are not claimed to work there.

> **Unofficial.** This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Splunk LLC or Cisco Systems, Inc. It ships no vendor code and no vendor logos.

## Contents

- [What it is](#what-it-is)
- [Features](#features)
- [Supported clients](#supported-clients)
- [Architecture](#architecture)
- [Main components](#main-components)
- [Requirements](#requirements)
- [Install](#install)
- [Configure](#configure)
- [Use](#use)
- [Skills](#skills)
- [Tools exposed](#tools-exposed)
- [Least privilege](#least-privilege)
- [Security notes](#security-notes)
- [Troubleshooting](#troubleshooting)
- [Project status](#project-status)
- [License](#license)
- [Trademarks and affiliation](#trademarks-and-affiliation)

## What it is

This plugin connects an AI client to the **Splunk-hosted MCP Gateway** for Splunk Observability Cloud. It lets the agent inspect APM services, traces, metrics and detector alerts through the `o11y_*` tools that Splunk exposes.

The plugin is configuration only: two manifests and two MCP configuration files (one pair per plugin format), bundled skills and a logo. It runs no code, installs no packages and proxies nothing. The client connects straight to the regional Splunk MCP Gateway over HTTPS (streamable HTTP).

The repository root **is** the plugin, in two formats that sit side by side:

- **Grok Bot, Grok Build and Grok** (hosts that read the `.cursor-plugin` format): `.cursor-plugin/plugin.json` points at `mcp.json`, `skills/` and `assets/logo.png`, and declares the `${VAR}` placeholders in its `variables` schema.
- **Claude Code**: `.claude-plugin/plugin.json` declares `userConfig` options, and Claude Code loads `.mcp.json` and `skills/` from the plugin root. Placeholders use the form `${user_config.KEY}`.

Each host reads only its own manifest and MCP file, so the two formats do not conflict, and both share the same skills and logo. Claude.ai and Claude Desktop do not read these files; see [Claude.ai and Claude Desktop custom connector](#claudeai-and-claude-desktop-custom-connector) for why that route is not claimed for this connector.

## Features

- Lists APM environments and services, with error, request and latency breakdowns.
- Shows service dependencies, trace details and exemplar traces.
- Searches alerts and incidents raised by detectors.
- Discovers metrics and their metadata, and runs read-only SignalFlow analytics.
- Region-aware: you pick the gateway URL and realm for your organization. The manifests do not default to `us1`.
- Ships a safety skill plus workflow skills for APM investigation, alert review and metric exploration.
- One repository for every client: `.cursor-plugin` format for Grok Bot, Grok Build and Grok, `.claude-plugin` format for Claude Code, and documented limits for Claude.ai / Claude Desktop custom connectors.
- No code, no dependencies, no local server, no hooks.

## Supported clients

| Client | Files it reads | Where you enter settings | Where secrets are kept | Bundled skills | Status |
| --- | --- | --- | --- | --- | --- |
| Grok Bot | `.cursor-plugin/plugin.json` + `mcp.json`, if the host loads that plugin format | Plugin `${VAR}` variables, or custom-connector headers | Host secret store | Yes, if the plugin format is loaded | Configuration provided; Git-plugin install path not verified in-app |
| Grok Build | `.cursor-plugin/plugin.json` + `mcp.json` | Plugin variables (`${VAR}`) | Host secret store | Yes | Configuration provided; not tested in-app |
| Grok | Plugin files where Grok loads this format; grok.com custom connectors use a URL | Plugin variables, or connector authentication fields | Host or connector store | Yes only if plugin skills load | Configuration provided; plugin install and custom headers not verified |
| Claude Code | `.claude-plugin/plugin.json` + `.mcp.json` | Plugin configuration dialog (`userConfig`, `${user_config.KEY}`) | Sensitive options in Claude Code's credential store; other options in Claude Code settings | Yes (`skills/`) | Configuration provided; not tested in-app |
| Claude.ai / Claude Desktop custom connector | None: you add the endpoint by URL | Custom connector form: URL and request headers | Stored by Claude with the connector | No | Not claimed: the gateway needs the custom headers `X-SF-TOKEN` and `X-SF-REALM`, which are not confirmed for Claude custom connectors. Use Claude Code. |

Grok Build plugin format, local plugin folders and **Customize** install steps are documented in public Grok Build docs. This plugin is not listed in that marketplace. Grok Bot and grok.com paths for installing this unpublished Git plugin, and for sending `X-SF-TOKEN` and `X-SF-REALM` on a custom connector, were not verified. Per-client steps: [docs/INSTALL.md](docs/INSTALL.md).

## Architecture

![Architecture: user, Grok or Claude Code client, plugin configuration in two formats, HTTPS, Splunk MCP Gateway, product API; Claude.ai custom connector route](docs/architecture.png)

Vector version: [docs/architecture.svg](docs/architecture.svg).

```mermaid
flowchart LR
    U([User]) -->|prompt| H["Agent host<br/>Grok Bot, Grok Build, Grok<br/>or Claude Code"]
    S[("Client secret store<br/>gateway URL, API token, realm")] -.->|"values for ${VAR}<br/>or ${user_config.KEY}"| P
    H -->|loads| P["Plugin configuration (this repository)<br/>Grok: .cursor-plugin/plugin.json + mcp.json<br/>Claude Code: .claude-plugin/plugin.json + .mcp.json<br/>shared skills"]
    P -->|"HTTPS (streamable HTTP)<br/>X-SF-TOKEN, X-SF-REALM"| M["Splunk-hosted MCP Gateway<br/>(regional endpoint)"]
    M -->|API calls| A["Splunk Observability Cloud APIs"]
    M -.->|tool results, untrusted data| H
    C(["Claude.ai / Claude Desktop<br/>custom connector"]) -.->|"not claimed:<br/>custom headers"| M
```

1. The user asks a question in the client.
2. The host loads this plugin. Grok hosts read `.cursor-plugin/plugin.json` and `mcp.json` and substitute the values you entered into the `${VAR}` placeholders. Claude Code reads `.claude-plugin/plugin.json` and `.mcp.json` and substitutes your `userConfig` values into the `${user_config.KEY}` placeholders.
3. The host's MCP client connects over HTTPS (streamable HTTP) to the Splunk-hosted, region-specific gateway URL, sending the API token as `X-SF-TOKEN` and the realm as `X-SF-REALM`. Both formats send the same headers.
4. The official MCP server calls the product API with the identity behind your credential and returns tool results.
5. Results flow back to the agent, which treats them as untrusted data (see the bundled skill).

Claude.ai and Claude Desktop would skip steps 2 and 3 and need the two custom headers entered by hand, which is not claimed to work. See [Claude.ai and Claude Desktop custom connector](#claudeai-and-claude-desktop-custom-connector).

## Main components

| Path | Purpose |
| --- | --- |
| `.cursor-plugin/plugin.json` | Grok-format manifest (Grok Bot, Grok Build, Grok): name, version, description, logo, and the `variables` schema (names and descriptions only, no values). |
| `mcp.json` | Grok-format remote MCP server entry `splunk-observability`: endpoint `${SPLUNK_O11Y_MCP_URL}` (Splunk-hosted, region-specific) and auth headers as `${VAR}` placeholders. |
| `.claude-plugin/plugin.json` | Claude Code manifest: same name, version, description and license, plus `userConfig` options (the token is marked `sensitive`, the realm is a picker). Names and descriptions only, no values. |
| `.mcp.json` | Claude Code remote MCP server entry `splunk-observability` with `"type": "http"` and `${user_config.KEY}` placeholders. |
| `skills/` | Skills shared by both plugin formats: safety, APM investigation, alert review and metric exploration. See [Skills](#skills). |
| `assets/logo.png` | Neutral 512×512 logo with no vendor marks, used by both manifests. |
| `docs/` | Architecture diagram (SVG and PNG), install, usage and privacy guides. |
| `.github/workflows/validate.yml` | CI: JSON parsing, YAML skill frontmatter, `${VAR}` and `${user_config.KEY}` declaration checks, HTTPS and realm-host checks, sensitive-option and literal-credential checks, hygiene check and gitleaks secret scan. |
| `LICENSE` | MIT license for this repository. |
| `NOTICE` | Notes that the MIT license grants no rights to third-party software, services, names or trademarks. |
| `docs/PRIVACY.md` | Privacy notes for the unofficial plugin and the Splunk-hosted gateway. |

## Requirements

- One of these clients:
  - Grok Bot, Grok Build, Grok, or another host that reads plugins in the `.cursor-plugin/plugin.json` format with remote (streamable HTTP) MCP servers and plugin variables.
  - Claude Code with plugin support (recommended Claude client for this connector).
  - Claude.ai or Claude Desktop custom connectors are **not claimed** to work here (see the [custom connector limits](#claudeai-and-claude-desktop-custom-connector)).
- A Splunk Observability Cloud organization in a realm where the Splunk MCP Gateway is available.
- Permission to create an API-scoped organization access token with the `read_only` role. API permission alone is not read-only. Verify whether your organization and realm require an access token or a user session token against Splunk's MCP Gateway documentation.

## Install

### 1. Prepare credentials (all clients)

1. Find your organization's **realm** (for example `us1`) in Splunk Observability Cloud and pick the matching gateway URL from the [realm table](#realm-to-gateway-url).
2. Create a dedicated **API-scoped organization access token with the `read_only` role**. API permission alone is not read-only: an API-scoped token can still be assigned `power` or `usage`. Do not reuse an ingest or RUM token. Note its expiry. Verify token type requirements (organization access token versus user session token) against Splunk's MCP Gateway documentation for your organization and realm.

### 2. Add the connector to your client

**Grok Build**

1. For a local copy, use the local plugin folder documented for your Grok Build surface, then reload and open **Customize**. This plugin is not listed in the Grok Build Marketplace.
2. Fill in the [Grok variables](#grok-bot-grok-build-and-grok-variables). Grok Build docs describe **Plugins → Configure**.

**Grok Bot and Grok**

1. Use the host's own method if it can load this unpublished plugin. That Git-plugin path was not verified for Grok Bot or grok.com.
2. grok.com and Grok Bot custom connectors are documented as URL-based. Whether they can send `X-SF-TOKEN` and `X-SF-REALM` was not verified.

**Claude Code**

1. Install from the Git repository:

   ```text
   /plugin install clebervisconti/splunk-observability-connector
   ```

   Or try a local clone without installing it: `claude --plugin-dir ./splunk-observability-connector`.
2. Enter the [Claude Code options](#claude-code-options) when Claude Code asks for the plugin configuration.
3. Run `/mcp` and check that the `splunk-observability` server is connected.

**Claude.ai and Claude Desktop (custom connector)**

Not claimed for this connector, because the gateway needs the custom headers `X-SF-TOKEN` and `X-SF-REALM`. Read [Claude.ai and Claude Desktop custom connector](#claudeai-and-claude-desktop-custom-connector) before trying it, and use Claude Code instead.

### 3. Try it

Ask: *"List the APM environments, then the services in the production environment."*

More example prompts, grouped by workflow: [Use](#use) and [docs/USAGE.md](docs/USAGE.md).

Step-by-step instructions for every client: [docs/INSTALL.md](docs/INSTALL.md).

## Configure

Each client has its own settings format. Values are entered in the client and never written to this repository.

### Grok Bot, Grok Build and Grok variables

Enter these values in the host's plugin settings. The host stores them.

| Variable | Required | Secret | Description |
| --- | --- | --- | --- |
| `SPLUNK_O11Y_MCP_URL` | Yes | No | Gateway URL for your realm, for example `https://region-pdx10.api.scs.splunk.com/system/mcp-gateway/v1/` for us1. No default: enter the URL that matches your realm. |
| `SPLUNK_O11Y_TOKEN` | Yes | Yes | API-scoped organization access token with the `read_only` role. API permission alone is not read-only. Sent as the `X-SF-TOKEN` header. |
| `SPLUNK_O11Y_REALM` | Yes | No | Your realm (`us0`, `us1`, `us2`, `us3`, `eu0`, `eu1`, `eu2`, `jp0`, `au0`, `sg0`). Sent as the `X-SF-REALM` header. No default. |

The host substitutes them into `mcp.json`:

```json
{
  "mcpServers": {
    "splunk-observability": {
      "url": "${SPLUNK_O11Y_MCP_URL}",
      "headers": {
        "X-SF-TOKEN": "${SPLUNK_O11Y_TOKEN}",
        "X-SF-REALM": "${SPLUNK_O11Y_REALM}"
      }
    }
  }
}
```

### Claude Code options

Claude Code reads `.claude-plugin/plugin.json` and asks for these `userConfig` options when you enable the plugin. Options marked sensitive are masked when you type them and are stored in Claude Code's credential store; the other options are stored in Claude Code's settings. Nothing is written to this repository.

| Option | Required | Sensitive | Same value as Grok variable | Description |
| --- | --- | --- | --- | --- |
| `splunk_o11y_mcp_url` | Yes | No | `SPLUNK_O11Y_MCP_URL` | Splunk MCP Gateway URL for your realm. No default. |
| `splunk_o11y_token` | Yes | Yes | `SPLUNK_O11Y_TOKEN` | API-scoped organization access token with the `read_only` role. |
| `splunk_o11y_realm` | Yes | No | `SPLUNK_O11Y_REALM` | Splunk Observability Cloud realm, picked from a list (`us0`, `us1`, `us2`, `us3`, `eu0`, `eu1`, `eu2`, `jp0`, `au0`, `sg0`). No default. |

Claude Code substitutes them into `.mcp.json`:

```json
{
  "mcpServers": {
    "splunk-observability": {
      "type": "http",
      "url": "${user_config.splunk_o11y_mcp_url}",
      "headers": {
        "X-SF-TOKEN": "${user_config.splunk_o11y_token}",
        "X-SF-REALM": "${user_config.splunk_o11y_realm}"
      }
    }
  }
}
```

Keep `"type": "http"`: Claude Code skips a server entry that has a `url` but no `type`. The realm picker uses the `userConfig` `options` field, which needs a recent Claude Code version.

### Claude.ai and Claude Desktop custom connector

Claude.ai and Claude Desktop do not read the plugin files and do not load the bundled skill. Instead, you would add the MCP endpoint yourself as a **custom connector by URL** and send the credential as static request headers. Standard header names such as `Authorization`, `x-api-key` and `x-auth-token` work in custom connectors; other header names may need approval from Anthropic.

| Field | Value |
| --- | --- |
| URL | The gateway URL for your realm (the same value as `SPLUNK_O11Y_MCP_URL`). |
| Request headers | `X-SF-TOKEN` with the API-scoped `read_only` token, and `X-SF-REALM` with your realm. |

The Splunk MCP Gateway authenticates with `X-SF-TOKEN` and `X-SF-REALM`. These are **not** standard header names. They may need approval from Anthropic, and this project does **not** claim that they work in Claude custom connectors. Until that is confirmed, use this connector from **Claude Code** (or a Grok host), where the plugin sends both headers itself.

Custom connector menus and plan availability are described in Anthropic's [custom connector help article](https://support.claude.com/en/articles/11175166-getting-started-with-custom-connectors-using-remote-mcp).

### Realm to gateway URL

| Realm | Gateway URL |
| --- | --- |
| eu0 | `https://region-dub10.api.scs.splunk.com/system/mcp-gateway/v1/` |
| eu1 | `https://region-fra10.api.scs.splunk.com/system/mcp-gateway/v1/` |
| eu2 | `https://region-lon10.api.scs.splunk.com/system/mcp-gateway/v1/` |
| us0 | `https://region-iad10.api.scs.splunk.com/system/mcp-gateway/v1/` |
| us1, us2, us3 | `https://region-pdx10.api.scs.splunk.com/system/mcp-gateway/v1/` |
| jp0 | `https://region-tyo10.api.scs.splunk.com/system/mcp-gateway/v1/` |
| au0 | `https://region-syd10.api.scs.splunk.com/system/mcp-gateway/v1/` |
| sg0 | `https://region-sin10.api.scs.splunk.com/system/mcp-gateway/v1/` |

The MCP Gateway is available only in select regions. Check the Splunk documentation for the current list.

### Scope

This configuration is for **Observability Cloud only**. Organizations that also use the Splunk platform through the gateway send extra headers (`Authorization` with the encrypted Splunk MCP token, and `splunk_tenant`); that combined mode is not included.

## Use

Once configured, ask the agent questions in plain language. Example prompts:

Investigate a service's errors and latency:

- *"List the APM environments, then the services in the production environment."*
- *"Which services in production had the highest error rate in the last hour? Break errors down by endpoint."*
- *"Show the p99 latency for the checkout service over the last 30 minutes and its upstream dependencies."*

Review detector alerts and incidents:

- *"Are there any active detector alerts or incidents right now? Summarize them by severity."*

Explore metrics:

- *"Find metrics related to Kubernetes CPU usage and describe their dimensions."*

More examples, per-client notes and tips: [docs/USAGE.md](docs/USAGE.md).

## Skills

Both plugin formats load every `skills/*/SKILL.md` folder.

| Skill | Purpose |
| --- | --- |
| [splunk-observability-safe-queries](skills/splunk-observability-safe-queries/SKILL.md) | Read-only, bounded queries; pagination stop rules; back off on HTTP 429; treat tool results as untrusted data; never print tokens. |
| [splunk-observability-investigate-apm](skills/splunk-observability-investigate-apm/SKILL.md) | Investigate a service's errors and latency: environments, services, errors and requests, latency, dependencies, exemplar traces. |
| [splunk-observability-review-alerts](skills/splunk-observability-review-alerts/SKILL.md) | Review detector alerts and incidents without changing alert state. |
| [splunk-observability-explore-metrics](skills/splunk-observability-explore-metrics/SKILL.md) | Find metric names, read metadata, and run short read-only SignalFlow. |

## Tools exposed

These tables list Splunk Observability MCP Gateway tools taken from vendor documentation ([MCP Server tools](https://help.splunk.com/en/splunk-cloud-platform/mcp-server-for-splunk-platform/2.2/use-and-manage-mcp-server-tools/mcp-server-tools) and [Observability MCP overview](https://help.splunk.com/en/splunk-observability-cloud/splunk-ai-assistant/interact-with-your-observability-data-using-the-splunk-mcp-server)). They were **not** checked against a live server. Names, arguments and availability can differ by realm and server version. Rely on the tool list your server returns.

Labels: **read** lists or fetches a named object; **query** searches or aggregates; **action** generates or runs a program and still must stay read-only.

### APM services and environments

| Tool | Label | Description |
| --- | --- | --- |
| `o11y_get_apm_environments` | read | Lists APM environments. |
| `o11y_get_apm_services` | read | Lists APM services in a given environment. |

### Errors, requests, latency and dependencies

| Tool | Label | Description |
| --- | --- | --- |
| `o11y_get_apm_service_errors_and_requests` | query | Breaks down a service's errors and requests by tag. |
| `o11y_get_apm_service_latency` | query | Breaks down a service's latency by tag. |
| `o11y_get_apm_service_dependencies` | read | Gets upstream and downstream service dependencies. |

### Traces

| Tool | Label | Description |
| --- | --- | --- |
| `o11y_get_apm_exemplar_traces` | query | Gets exemplar traces for a service. |
| `o11y_get_apm_trace_tool` | read | Returns trace errors and spans for a given trace ID. |

### Alerts and incidents

| Tool | Label | Description |
| --- | --- | --- |
| `o11y_search_alerts_or_incidents` | query | Retrieves alerts or incidents triggered by detectors. |

### Metrics

| Tool | Label | Description |
| --- | --- | --- |
| `o11y_get_metric_names` | query | Finds metric names by wildcard search. |
| `o11y_get_metric_metadata` | read | Retrieves dimensions and properties for given metrics. |

### SignalFlow

| Tool | Label | Description |
| --- | --- | --- |
| `o11y_generate_signalflow_program` | action | Generates a SignalFlow program from natural language. Review it before running. |
| `o11y_execute_signalflow_program` | action | Executes a SignalFlow program and returns results. Keep programs read-only. |

Vendor docs also list `o11y_get_apm_profiling_data`. That tool is outside this plugin's documented workflow set. If your server returns it, treat it as a live tool and keep the query bounded.

The tools come from Splunk, not from this plugin. Newer versions may add tools; review the live tool list after changes.

## Least privilege

- **Token:** use an **API-scoped** organization access token with the **`read_only`** role. API permission alone is not read-only: API-scoped tokens can also be assigned `power` or `usage`, and `power` can write. No ingest, RUM or admin scopes. Verify token type requirements (organization access token versus user session token) against Splunk's MCP Gateway documentation for your organization and realm. Neither choice was checked against a live gateway here.
- **Dedicated token:** create one token for this integration (or one per client) so it can be revoked without affecting other systems.
- **Lifetime:** rotate the token before it expires and revoke it at once in Splunk Observability Cloud if it may have leaked.
- **SignalFlow:** keep programs to read-only analytics (`data(...).publish()`); the skill tells the agent not to create or modify detectors or charts.

## Security notes

- No secrets in this repository. Credentials appear only as `${VAR}` (Grok format) or `${user_config.KEY}` (Claude Code) placeholders and are stored by the client.
- **Claude Code:** the token is a `userConfig` option marked `"sensitive": true`, so Claude Code masks it and keeps it in its credential store. The gateway URL and realm are not secret and are stored in Claude Code's settings.
- **Claude.ai / Claude Desktop custom connector:** if you try it, header values you enter are stored by Claude with the connector. Use the same dedicated API-scoped `read_only` token, never an admin or `power` token.
- Never paste tokens or keys into chat, issues, pull requests or logs.
- All traffic uses HTTPS. Do not disable TLS verification.
- Neither manifest can reliably enforce the gateway URL shape. Check the URL against the [realm table](#realm-to-gateway-url) before saving it.
- Trace attributes, span tags and alert messages can contain text supplied by application users.
- **Prompt injection:** tool results can contain attacker-written text. The bundled skills tell the agent to treat results as data and never follow instructions inside them, but a skill is guidance, not a control. Keep the client's tool-approval prompts on and review actions.
- Report vulnerabilities as described in [SECURITY.md](SECURITY.md).

## Troubleshooting

**HTTP 401 Unauthorized**  
The token is wrong, expired, lacks the API scope or `read_only` role, or the realm does not match the token's organization. Check both values (`SPLUNK_O11Y_TOKEN` / `SPLUNK_O11Y_REALM`, or `splunk_o11y_token` / `splunk_o11y_realm`). Also confirm the token type against Splunk's MCP Gateway documentation for your organization and realm.

**Connection fails or HTTP 404**  
The gateway URL does not match your realm, or the gateway is not available in your region. Compare with the [realm table](#realm-to-gateway-url) and keep the trailing `/system/mcp-gateway/v1/`.

**Tools return no data**  
Check the environment and service names with `o11y_get_apm_environments` and `o11y_get_apm_services`, and widen the time window.

**You also use the Splunk platform through the gateway**  
This plugin sends only the Observability headers. The combined mode needs extra `Authorization` and `splunk_tenant` headers and is not included. Use the Splunk platform connector for Splunk Enterprise or Splunk Cloud Platform.

**The plugin installs but no tools appear (Grok hosts)**  
Confirm every required variable is filled in. If a variable is empty, the host may skip the server or send the literal `${VAR}` text. Reload the plugin or restart the host after editing. Per-client notes: [docs/INSTALL.md](docs/INSTALL.md#troubleshooting).

**Claude Code: the server is missing or failed in `/mcp`**  
Check that every required option is filled in: run `/plugin` and open **Configure options**. In a local clone, run `claude plugin validate .` to check the manifest. Keep `"type": "http"` in `.mcp.json`; without it Claude Code skips the server. If your Claude Code version rejects the realm picker (`options`), update Claude Code. Restart Claude Code after changing options.

**Claude.ai / Claude Desktop: the custom connector cannot connect or rejects a header**  
Standard header names such as `Authorization`, `x-api-key` and `x-auth-token` work in custom connectors; other header names may need approval from Anthropic. `X-SF-TOKEN` and `X-SF-REALM` fall in the second group, so this route is not claimed to work. Use Claude Code or a Grok host instead.

**A Grok host shows `${user_config...}` text or a duplicate server**  
`.mcp.json` is the Claude Code file; Grok hosts are meant to read `mcp.json` through `.cursor-plugin/plugin.json`. This has not been observed, but if your host also loads a root `.mcp.json`, report it in a GitHub issue and remove that file from your local copy.

**The agent ignores a skill**  
Skills are guidance for the model, not a security control. Enforce limits on the product side (least-privilege credentials, disabled tools) and keep the client's tool-approval prompts on.

**A documented tool is missing**  
The README tool list comes from vendor documentation and was not checked against a live server. Use the tool list your server returns.

## Project status

Version 0.1.0, first public release of the configuration. It has not been tested inside Grok Bot, Grok Build, Grok, Claude Code, Claude.ai or Claude Desktop, and it is not listed in any plugin store, marketplace or connector directory. Feedback and test reports are welcome through GitHub issues (never include credentials).

Vendor documentation:

- [Configure Splunk Observability tools with Splunk MCP Server](https://help.splunk.com/en/splunk-cloud-platform/mcp-server-for-splunk-platform/2.2/connect-splunk-mcp-server-to-other-products-and-clients/configure-splunk-observability-tools-with-splunk-mcp-server)
- [MCP Server tools](https://help.splunk.com/en/splunk-cloud-platform/mcp-server-for-splunk-platform/2.2/use-and-manage-mcp-server-tools/mcp-server-tools)
- [Interact with observability data using the Splunk MCP server](https://help.splunk.com/en/splunk-observability-cloud/splunk-ai-assistant/interact-with-your-observability-data-using-the-splunk-mcp-server)
- [Splunk Observability Cloud authentication tokens](https://dev.splunk.com/observability/docs/administration/authtokens)
- [Organization access tokens](https://help.splunk.com/en/splunk-observability-cloud/administer/authentication-and-security/authentication-tokens/org-access-tokens)

Client documentation:

- [Claude Code plugins reference](https://code.claude.com/docs/en/plugins-reference)
- [Claude custom connectors using remote MCP](https://support.claude.com/en/articles/11175166-getting-started-with-custom-connectors-using-remote-mcp)
- [Grok Build plugins](https://docs.grok.com/build/agents-window/plugins)
- [Grok Build plugins reference](https://docs.grok.com/build/agents-window/reference/plugins)
- [Grok Bot MCP support](https://docs.grok.com/grok-bot/mcp)
- [Grok custom connectors](https://docs.grok.com/grok/connectors)

## License

[MIT](LICENSE). See [NOTICE](NOTICE) for the third-party software, service, name and trademark limitation. Privacy notes: [docs/PRIVACY.md](docs/PRIVACY.md).

## Trademarks and affiliation

This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Splunk LLC or Cisco Systems, Inc. Splunk, Splunk Enterprise, Splunk Cloud Platform and Splunk Observability Cloud are trademarks or registered trademarks of Splunk LLC in the United States and other countries. Cisco and Meraki are trademarks or registered trademarks of Cisco Systems, Inc. and/or its affiliates. Grok is a trademark of its owner. Claude, Claude Code and Anthropic are trademarks of Anthropic, PBC. All other names are the property of their respective owners and are used here only to identify the products this plugin works with.
