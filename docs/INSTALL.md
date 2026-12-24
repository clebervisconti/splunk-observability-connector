# Install: MCP connector for Splunk Observability Cloud

> This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Splunk LLC or Cisco Systems, Inc.

This guide installs the connector in Grok Bot, Grok Build, Grok or Claude Code, and explains why Claude.ai and Claude Desktop custom connectors are not claimed for it. It has not been tested inside any of these clients and is not listed in any plugin store, marketplace or connector directory; install it from this repository.

| Client | Files it reads | Where you enter settings | Where secrets are kept | Bundled skill | Status |
| --- | --- | --- | --- | --- | --- |
| Grok Bot | `.cursor-plugin/plugin.json` + `mcp.json` | Host plugin variables (`${VAR}`) | Host secret store | Yes | Configuration provided; not tested in-app |
| Grok Build | `.cursor-plugin/plugin.json` + `mcp.json` | Host plugin variables (`${VAR}`) | Host secret store | Yes | Configuration provided; not tested in-app |
| Grok | `.cursor-plugin/plugin.json` + `mcp.json`, where Grok offers plugins in this format | Host plugin variables (`${VAR}`) | Host secret store | Yes | Configuration provided; not tested in-app |
| Claude Code | `.claude-plugin/plugin.json` + `.mcp.json` | Plugin configuration dialog (`userConfig`, `${user_config.KEY}`) | Sensitive options in Claude Code's credential store; other options in Claude Code settings | Yes (`skills/`) | Configuration provided; not tested in-app |
| Claude.ai / Claude Desktop custom connector | None: you add the endpoint by URL | Custom connector form: URL and request headers | Stored by Claude with the connector | No | Not claimed: the gateway needs the custom headers `X-SF-TOKEN` and `X-SF-REALM`, which may need Anthropic approval. Use Claude Code. |

No public Grok documentation for installing plugins was verified for this release. The Grok Bot, Grok Build and Grok steps apply to any plugin host that reads the `.cursor-plugin` format; use your host's own documentation for menu names.

## 1. Check the requirements

- One of these clients:
  - Grok Bot, Grok Build, Grok, or another host that reads plugins in the `.cursor-plugin/plugin.json` format with remote (streamable HTTP) MCP servers and plugin variables.
  - Claude Code with plugin support (recommended Claude client for this connector).
  - Claude.ai or Claude Desktop custom connectors are **not claimed** to work here (see [4C](#4c-claudeai-and-claude-desktop-custom-connector)).
- A Splunk Observability Cloud organization in a realm where the Splunk MCP Gateway is available.
- Permission to create an organization access token with the API permission.

## 2. Prepare credentials on the product side

These steps are the same for every client.

1. Find your organization's **realm** (for example `us1`) in Splunk Observability Cloud and pick the matching gateway URL from the [realm table](#realm-to-gateway-url).
2. Create a dedicated **organization access token with the API permission only**. Do not reuse an ingest or RUM token. Note its expiry; organization tokens last up to one year.

Keep the credential somewhere safe until you configure the client in step 4. Do not save it in a file inside this repository.

## 3. Add the connector to your client

### 3A. Grok Bot, Grok Build and Grok

These steps apply to any plugin host that reads the `.cursor-plugin` format. The repository root is the plugin (`.cursor-plugin/plugin.json` at the root). Use whichever method your host supports, with the menu names from your host's documentation.

**Option A: from the Git repository.** If your host can add a plugin from a Git repository URL, use `https://github.com/clebervisconti/splunk-observability-connector` and confirm the plugin name `splunk-observability` and version `0.1.0`.

**Option B: from a local clone.**

```sh
git clone https://github.com/clebervisconti/splunk-observability-connector.git
```

Then point the host at the cloned folder, or copy it into the host's local plugin directory, as your host's documentation describes.

Before enabling the plugin, review `mcp.json` and `.cursor-plugin/plugin.json`. They are short and contain no code.

### 3B. Claude Code

**Option A: from the Git repository.**

```text
/plugin install clebervisconti/splunk-observability-connector
```

Installing straight from a Git address needs a recent Claude Code version. If yours does not support it, use Option B. The [Claude Code plugins reference](https://code.claude.com/docs/en/plugins-reference) describes the current install commands, including marketplaces.

**Option B: from a local clone.**

```sh
git clone https://github.com/clebervisconti/splunk-observability-connector.git
claude --plugin-dir ./splunk-observability-connector
```

Optional check: `claude plugin validate ./splunk-observability-connector`.

Before enabling the plugin, review `.claude-plugin/plugin.json` and `.mcp.json`. They are short and contain no code.

### 3C. Claude.ai and Claude Desktop (custom connector)

Not claimed for this connector. Claude.ai and Claude Desktop do not install this repository; you would add the gateway URL as a custom connector by URL, as described in Anthropic's [custom connector help article](https://support.claude.com/en/articles/11175166-getting-started-with-custom-connectors-using-remote-mcp). The gateway needs two custom headers, and [4C](#4c-claudeai-and-claude-desktop-custom-connector) explains why that is not claimed to work. Use Claude Code instead.

## 4. Configure

### 4A. Grok Bot, Grok Build and Grok variables

Open the plugin settings in the host and enter:

| Variable | Required | Secret | Description |
| --- | --- | --- | --- |
| `SPLUNK_O11Y_MCP_URL` | Yes | No | Gateway URL for your realm, for example `https://region-pdx10.api.scs.splunk.com/system/mcp-gateway/v1/` for us1. Default: the us1/us2/us3 URL. |
| `SPLUNK_O11Y_TOKEN` | Yes | Yes | Organization access token with the **API** permission only. Sent as the `X-SF-TOKEN` header. |
| `SPLUNK_O11Y_REALM` | Yes | No | Your realm (`us0`, `us1`, `us2`, `us3`, `eu0`, `eu1`, `eu2`, `jp0`, `au0`, `sg0`). Sent as the `X-SF-REALM` header. Default: `us1`. |

The host stores the values and substitutes them into the `${VAR}` placeholders in `mcp.json` at connection time.

### 4B. Claude Code options

Claude Code reads `.claude-plugin/plugin.json` and asks for these `userConfig` options when you enable the plugin. Options marked sensitive are masked when you type them and are stored in Claude Code's credential store; the other options are stored in Claude Code's settings. Nothing is written to this repository.

| Option | Required | Sensitive | Same value as Grok variable | Description |
| --- | --- | --- | --- | --- |
| `splunk_o11y_mcp_url` | Yes | No | `SPLUNK_O11Y_MCP_URL` | Splunk MCP Gateway URL. Default: `https://region-pdx10.api.scs.splunk.com/system/mcp-gateway/v1/`. |
| `splunk_o11y_token` | Yes | Yes | `SPLUNK_O11Y_TOKEN` | Splunk Observability Cloud API access token. |
| `splunk_o11y_realm` | Yes | No | `SPLUNK_O11Y_REALM` | Splunk Observability Cloud realm, picked from a list (`us0`, `us1`, `us2`, `us3`, `eu0`, `eu1`, `eu2`, `jp0`, `au0`, `sg0`). Default: `us1`. |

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

Keep `"type": "http"`: Claude Code skips a server entry that has a `url` but no `type`. The realm picker uses the `userConfig` `options` field, which needs a recent Claude Code version. To change the values later, use the `/plugin` command to manage the plugin and its configuration, then restart Claude Code.

### 4C. Claude.ai and Claude Desktop custom connector

Claude.ai and Claude Desktop do not read the plugin files and do not load the bundled skill. A custom connector is added by URL and sends static request headers. Standard header names such as `Authorization`, `x-api-key` and `x-auth-token` work in custom connectors; other header names may need approval from Anthropic.

| Field | Value |
| --- | --- |
| URL | The gateway URL for your realm (the same value as `SPLUNK_O11Y_MCP_URL`). |
| Request headers | `X-SF-TOKEN` with the API access token, and `X-SF-REALM` with your realm. |

The Splunk MCP Gateway authenticates with `X-SF-TOKEN` and `X-SF-REALM`. These are **not** standard header names. They may need approval from Anthropic, and this project does **not** claim that they work in Claude custom connectors. Until that is confirmed, use this connector from **Claude Code** (or a Grok host), where the plugin sends both headers itself.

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
   - Grok hosts: reload the plugin or restart the host.
   - Claude Code: restart Claude Code, then run `/mcp` and check that the `splunk-observability` server is connected.
2. Check that the client lists the tools from the `splunk-observability` server (see [Tools exposed](../README.md#tools-exposed)).
3. Ask a harmless read-only question, for example: *"List the APM environments, then the services in the production environment."*
4. If the client shows a tool-approval prompt, check the tool name and arguments before approving.

If something fails, see [Troubleshooting](../README.md#troubleshooting).

## Update

- **Grok hosts:** pull the latest version (or update it in the host).
- **Claude Code:** update the plugin with the `/plugin` command, or `git pull` in a local clone.

Review [CHANGELOG.md](../CHANGELOG.md) after every update. Re-check the tool list after vendor upgrades, because tools come from the vendor server at runtime.

## Uninstall

1. Remove or disable the plugin in each client: in a Grok host, or in Claude Code (`/plugin`). If you tried a Claude custom connector, remove it in Claude's connector settings.
2. Revoke or delete the credential you created for it on the product side.
