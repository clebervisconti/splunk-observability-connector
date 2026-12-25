# Install: MCP connector for Splunk Observability Cloud

> This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Splunk LLC or Cisco Systems, Inc.

This guide installs the connector in Grok Bot, Grok Build, Grok or Claude Code, and explains why Claude.ai and Claude Desktop custom connectors are not claimed for it. It has not been tested inside any of these clients and is not listed in any plugin store, marketplace or connector directory; install it from this repository.

| Client | Files it reads | Where you enter settings | Where secrets are kept | Bundled skills | Status |
| --- | --- | --- | --- | --- | --- |
| Grok Bot | `.cursor-plugin/plugin.json` + `mcp.json`, if the host loads that plugin format | Plugin `${VAR}` variables, or custom-connector headers | Host secret store | Yes, if the plugin format is loaded | Configuration provided; Git-plugin install path not verified in-app |
| Grok Build | `.cursor-plugin/plugin.json` + `mcp.json` | Plugin variables (`${VAR}`); docs describe Plugins → Configure | Host secret store | Yes | Configuration provided; not tested in-app |
| Grok | Plugin files only where Grok loads the `.cursor-plugin` format; grok.com custom connectors use a URL instead | Plugin variables, or connector authentication fields | Host or connector store | Yes only if plugin skills load | Configuration provided; plugin install and custom headers not verified |
| Claude Code | `.claude-plugin/plugin.json` + `.mcp.json` | Plugin configuration dialog (`userConfig`, `${user_config.KEY}`) | Sensitive options in Claude Code's credential store; other options in Claude Code settings | Yes (`skills/`) | Configuration provided; not tested in-app |
| Claude.ai / Claude Desktop custom connector | None: you add the endpoint by URL | Custom connector form: URL and request headers | Stored by Claude with the connector | No | Not claimed: the gateway needs the custom headers `X-SF-TOKEN` and `X-SF-REALM`, which are not confirmed for Claude custom connectors. Use Claude Code. |

Menu names below are taken from public client documentation where that documentation was checked. Where a path was not verified, the guide says so and does not invent a menu name.

## 1. Check the requirements

- One of these clients:
  - Grok Build, which documents the `.cursor-plugin/plugin.json` format, remote MCP servers and plugin variables.
  - Grok Bot or Grok, where plugin-format support for an unpublished Git repository is not fully documented; see the per-client sections.
  - Claude Code with plugin support (recommended Claude client for this connector).
  - Claude.ai or Claude Desktop custom connectors are **not claimed** to work here (see [4E](#4e-claudeai-and-claude-desktop-custom-connector)).
- A Splunk Observability Cloud organization in a realm where the Splunk MCP Gateway is available.
- Permission to create a credential the gateway accepts. This plugin documents a dedicated **API-scoped** organization access token with the **`read_only`** role. API permission alone is not read-only. Verify token type requirements (organization access token versus user session token) against Splunk's MCP Gateway documentation for your organization and realm. Neither choice was checked against a live gateway for this release.

## 2. Prepare credentials on the product side

These steps are the same for every client.

1. Find your organization's **realm** (for example `us1`) in Splunk Observability Cloud and pick the matching gateway URL from the [realm table](#realm-to-gateway-url).
2. Create a dedicated **API-scoped organization access token with the `read_only` role**. API permission alone is not read-only: an API-scoped token can still be assigned `power` or `usage`. Do not reuse an ingest or RUM token. Note its expiry. Verify token type requirements (organization access token versus user session token) against Splunk's MCP Gateway documentation for your organization and realm.

Keep the credential somewhere safe until you configure the client in step 4. Do not save it in a file inside this repository.

## 3. Add the connector to your client

### 3A. Grok Bot

Public Grok Bot documentation describes **Connect apps** in the sidebar, adding a listed plugin, and **Add a custom connector** with a remote HTTPS URL and optional HTTP headers. It also says plugin `${VAR}` variables can supply static headers. This repository has **not** verified a documented path for installing an unpublished Git plugin into Grok Bot.

1. If your Grok Bot build can add a plugin from this Git repository or from a local folder, use `https://github.com/clebervisconti/splunk-observability-connector` or a local clone, and confirm the plugin name `splunk-observability`. That Git-plugin path is unverified here.
2. If you instead add a custom connector by URL, enter the gateway URL for your realm. Custom headers `X-SF-TOKEN` and `X-SF-REALM` are required by the gateway. Grok Bot documents optional HTTP headers, but this project has **not** confirmed that those two header names work on a Grok Bot custom connector.
3. Do not paste the token into chat.

### 3B. Grok Build

Grok Build documents Grok Build Plugins with a `.cursor-plugin/plugin.json` manifest. This plugin is **not** listed in the Grok Build Marketplace.

**Local plugin (documented for testing).** Copy or clone the repository into the local plugins folder Grok Build documents, then reload:

```sh
git clone https://github.com/clebervisconti/splunk-observability-connector.git
```

The Agents Window docs describe `~/.cursor/plugins/local/<plugin-folder>` with `.cursor-plugin/plugin.json` at the plugin root, then restart Grok Build or run **Developer: Reload Window**, then open **Customize** and confirm the plugin components. On Enterprise, local plugin imports can be disabled by an admin.

The Terminal UI docs describe plugins under `~/.grok/plugins/` or `--plugin-dir <PATH>`. Use the path that matches the Grok Build surface you are running.

**Marketplace install.** **Customize** → find the plugin → **Install** applies to plugins that are already in a marketplace. This repository is not listed there.

**Team marketplace.** A team admin can import a Git repository as a team marketplace from **Dashboard → Plugins & MCPs**. That path is for team distribution, not a personal one-click install of an unlisted plugin.

Before enabling the plugin, review `mcp.json` and `.cursor-plugin/plugin.json`. They are short and contain no code.

### 3C. Grok

Two different Grok surfaces are easy to mix up. Neither path was tested for this release.

**Grok Terminal UI / plugin host.** Public docs say Grok loads plugins from `~/.grok/plugins/`, marketplace installs, configured plugin paths, or `--plugin-dir <PATH>`, and that Grok can also read Claude Code plugin files. If you use that surface, point it at this repository root.

**grok.com custom connector.** Public docs say: go to grok.com/connectors, click **New Connector**, select **Custom**, enter the MCP server URL, and complete any required authentication. Those pages do **not** document the custom headers `X-SF-TOKEN` and `X-SF-REALM`. Treat that route as unverified. Prefer a plugin host that can send both headers.

### 3D. Claude Code

**Option A: from the Git repository.**

```text
/plugin install clebervisconti/splunk-observability-connector
```

Installing straight from a Git address needs a recent Claude Code version (public docs cite v2.1.337 or later). If yours does not support it, use Option B. The [Claude Code plugins reference](https://code.claude.com/docs/en/plugins-reference) describes the current install commands, including marketplaces.

**Option B: from a local clone.**

```sh
git clone https://github.com/clebervisconti/splunk-observability-connector.git
claude --plugin-dir ./splunk-observability-connector
```

Optional check: `claude plugin validate ./splunk-observability-connector`.

Before enabling the plugin, review `.claude-plugin/plugin.json` and `.mcp.json`. They are short and contain no code.

### 3E. Claude.ai and Claude Desktop (custom connector)

Not claimed for this connector. Claude.ai and Claude Desktop do not install this repository; you would add the gateway URL as a custom connector by URL, as described in Anthropic's [custom connector help article](https://support.claude.com/en/articles/11175166-getting-started-with-custom-connectors-using-remote-mcp). The gateway needs two custom headers, and [4E](#4e-claudeai-and-claude-desktop-custom-connector) explains why that is not claimed to work. Use Claude Code instead.

## 4. Configure

### 4A. Grok Bot, Grok Build and Grok variables

If the host loaded the plugin, enter these values in the host's plugin variable settings. Grok Build docs describe setting plugin variables in the dashboard under **Plugins → Configure**, and team admins can use **Configure variables**. Grok Bot and grok.com variable screens for this unpublished plugin were not verified.

| Variable | Required | Secret | Description |
| --- | --- | --- | --- |
| `SPLUNK_O11Y_MCP_URL` | Yes | No | Gateway URL for your realm, for example `https://region-pdx10.api.scs.splunk.com/system/mcp-gateway/v1/` for us1. No default: enter the URL that matches your realm. |
| `SPLUNK_O11Y_TOKEN` | Yes | Yes | API-scoped organization access token with the `read_only` role. API permission alone is not read-only. Sent as the `X-SF-TOKEN` header. |
| `SPLUNK_O11Y_REALM` | Yes | No | Your realm (`us0`, `us1`, `us2`, `us3`, `eu0`, `eu1`, `eu2`, `jp0`, `au0`, `sg0`). Sent as the `X-SF-REALM` header. No default. |

The host stores the values and substitutes them into the `${VAR}` placeholders in `mcp.json` at connection time.

### 4B. Claude Code options

Claude Code reads `.claude-plugin/plugin.json` and asks for these `userConfig` options when you enable the plugin. Options marked sensitive are masked when you type them and are stored in Claude Code's credential store; the other options are stored in Claude Code's settings. Nothing is written to this repository.

| Option | Required | Sensitive | Same value as Grok variable | Description |
| --- | --- | --- | --- | --- |
| `splunk_o11y_mcp_url` | Yes | No | `SPLUNK_O11Y_MCP_URL` | Splunk MCP Gateway URL for your realm. No default. |
| `splunk_o11y_token` | Yes | Yes | `SPLUNK_O11Y_TOKEN` | API-scoped organization access token with the `read_only` role. |
| `splunk_o11y_realm` | Yes | No | `SPLUNK_O11Y_REALM` | Splunk Observability Cloud realm, picked from a list (`us0`, `us1`, `us2`, `us3`, `eu0`, `eu1`, `eu2`, `jp0`, `au0`, `sg0`). No default. |

Claude Code substitutes them into the `${user_config.KEY}` placeholders in `.mcp.json`:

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

Keep `"type": "http"`: Claude Code skips a server entry that has a `url` but no `type`. The realm picker uses the `userConfig` `options` field, which needs a recent Claude Code version. To change the values later, use the `/plugin` command and **Configure options**, then restart Claude Code if it asks.

### 4C. Grok Bot custom connector headers (unverified)

If you added a Grok Bot custom connector instead of the plugin, the gateway still needs:

| Field | Value |
| --- | --- |
| URL | The gateway URL for your realm. |
| Request headers | `X-SF-TOKEN` with the API-scoped `read_only` token, and `X-SF-REALM` with your realm. |

Grok Bot documents optional HTTP headers on a custom connector. This project has not confirmed that `X-SF-TOKEN` and `X-SF-REALM` are accepted there.

### 4D. Grok custom connector (unverified)

grok.com custom-connector docs describe a URL and authentication. They do not document `X-SF-TOKEN` or `X-SF-REALM`. Do not assume those headers can be set.

### 4E. Claude.ai and Claude Desktop custom connector

Claude.ai and Claude Desktop do not read the plugin files and do not load the bundled skills. A custom connector is added by URL and sends static request headers. Standard header names such as `Authorization`, `x-api-key` and `x-auth-token` work in custom connectors; other header names may need approval from Anthropic.

| Field | Value |
| --- | --- |
| URL | The gateway URL for your realm (the same value as `SPLUNK_O11Y_MCP_URL`). |
| Request headers | `X-SF-TOKEN` with the API-scoped `read_only` token, and `X-SF-REALM` with your realm. |

The Splunk MCP Gateway authenticates with `X-SF-TOKEN` and `X-SF-REALM`. These are **not** standard header names. They are **not confirmed** for Claude custom connectors, may need approval from Anthropic, and this project does **not** claim that they work there. Until that is confirmed, use this connector from **Claude Code** (or a Grok host that can send both headers).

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

## 5. Verify

1. Reload the connector:
   - Grok Build: restart, or run **Developer: Reload Window**, then open **Customize**.
   - Grok Bot or Grok: reload using the host's own method; a specific menu path was not verified for this plugin.
   - Claude Code: restart Claude Code if asked, then run `/mcp` and check that the `splunk-observability` server is connected.
2. Check that the client lists the tools from the `splunk-observability` server. Rely on that live list, not only the table in the README.
3. Ask a harmless read-only question, for example: *"List the APM environments, then the services in the production environment."*
4. If the client shows a tool-approval prompt, check the tool name and arguments before approving.

If something fails, see [Troubleshooting](#troubleshooting).

## Example prompts

Investigate a service's errors and latency:

- *"List the APM environments, then the services in production. For checkout, break down errors and p99 latency over the last 30 minutes, show dependencies, and pull a few exemplar traces."*

Review detector alerts and incidents:

- *"Search active detector alerts and incidents from the last 4 hours and summarize them by severity. Do not mute or edit anything."*

Explore metrics:

- *"Find metrics related to Kubernetes CPU usage, describe their dimensions, and run a short read-only SignalFlow summary for the last hour."*

More examples: [USAGE.md](USAGE.md).

## Troubleshooting

### All clients

**HTTP 401 Unauthorized**  
The token is wrong, expired, lacks the API scope or `read_only` role, or the realm does not match the token's organization. Check both values (`SPLUNK_O11Y_TOKEN` / `SPLUNK_O11Y_REALM`, or `splunk_o11y_token` / `splunk_o11y_realm`). Also confirm the token type against Splunk's MCP Gateway documentation for your organization and realm.

**Connection fails or HTTP 404**  
The gateway URL does not match your realm, or the gateway is not available in your region. Compare with the [realm table](#realm-to-gateway-url) and keep the trailing `/system/mcp-gateway/v1/`.

**Tools return no data**  
Check the environment and service names with `o11y_get_apm_environments` and `o11y_get_apm_services`, and widen the time window. Rely on the live tool list if a documented tool is missing.

**You also use the Splunk platform through the gateway**  
This plugin sends only the Observability headers. The combined mode needs extra `Authorization` and `splunk_tenant` headers and is not included.

### Grok Bot

- If the plugin never appears, this release has not verified a Git-plugin install path for Grok Bot. Use a host with a documented plugin load path, or a custom connector only after you confirm the two gateway headers can be set.
- If a custom connector connects but tools fail with an auth error, the gateway likely did not receive `X-SF-TOKEN` and `X-SF-REALM`.
- If a variable is empty, the host may skip the server or send the literal `${VAR}` text.

### Grok Build

- Confirm the plugin folder contains `.cursor-plugin/plugin.json` at its root.
- For a local copy, use the local plugins folder for your surface, then reload and open **Customize**.
- If tools are missing, confirm every required variable is filled in under the plugin variable settings.
- Marketplace search will not find this plugin until it is listed, which this project does not claim.

### Grok

- Terminal UI: confirm the plugin is on a documented plugin path or was loaded with `--plugin-dir`.
- grok.com custom connector: URL-only setup is documented; the two gateway headers are not. Prefer a plugin host if the connector cannot send those headers.

### Claude Code

- Run `/mcp` and check `splunk-observability`.
- If the server is missing, run `/plugin` and open **Configure options**. Every required option must be filled in.
- Keep `"type": "http"` in `.mcp.json`.
- If the realm picker (`options`) is rejected, update Claude Code.
- Optional: `claude plugin validate .` in a local clone.

### Claude.ai / Claude Desktop

- Custom connectors are not claimed for this gateway.
- If you tried one and a header was rejected, that matches the unconfirmed `X-SF-TOKEN` / `X-SF-REALM` limit. Use Claude Code instead.
- Bundled skills do not load on this route.

## Update

- **Grok Build:** replace the local plugin folder or refresh the team marketplace, then reload.
- **Grok Bot / Grok:** use the host's own update method; a specific menu path was not verified.
- **Claude Code:** update the plugin with the `/plugin` command, or `git pull` in a local clone.

Review [CHANGELOG.md](../CHANGELOG.md) after every update. Re-check the live tool list after vendor upgrades, because tools come from the vendor server at runtime.

## Uninstall

1. Remove or disable the plugin in each client. In Claude Code, use `/plugin`. In Grok Build, use **Customize**. For other Grok surfaces, use the host's own remove action. If you tried a custom connector, remove it in that client's connector settings.
2. Revoke or delete the credential you created for it on the product side.
