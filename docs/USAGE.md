# Usage: MCP connector for Splunk Observability Cloud

> This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Splunk LLC or Cisco Systems, Inc.

## Clients

| Client | How to start | Bundled skill loaded | Notes |
| --- | --- | --- | --- |
| Grok Bot | New conversation with the plugin enabled | Yes | Plugin in the `.cursor-plugin` format; not tested in-app. |
| Grok Build | New conversation with the plugin enabled | Yes | Plugin in the `.cursor-plugin` format; not tested in-app. |
| Grok | New conversation with the plugin enabled, where Grok offers plugins in this format | Yes | Not tested in-app. |
| Claude Code | New session where `/mcp` shows `splunk-observability` as connected | Yes | Plugin in the `.claude-plugin` format; recommended Claude client for this connector; not tested in-app. |
| Claude.ai / Claude Desktop custom connector | Not claimed | No | The gateway needs the custom headers `X-SF-TOKEN` and `X-SF-REALM`, which may need Anthropic approval. |

Install and configuration steps for each client: [INSTALL.md](INSTALL.md).

## How it works

After installation, the client exposes the tools of the official MCP server to the agent. You ask questions in plain language; the agent picks tools, the client may ask you to approve each call, and the answer is built from the tool results. In Grok hosts and Claude Code, the bundled `splunk-observability-safe-queries` skill guides the agent to stay read-only, scope queries narrowly, and treat results as untrusted data.

## Step by step

1. Start a new conversation with the connector enabled: in a Grok host, with the plugin enabled; in Claude Code, in a session where `/mcp` shows the `splunk-observability` server as connected.
2. Begin with a discovery question so the agent learns what is available.
3. Narrow down: name the scope (index, environment, service, organization or network) and a time range.
4. Review each tool-approval prompt: check the tool name and arguments.
5. Ask follow-up questions to drill into what you found.

## Example prompts

- *"List the APM environments, then the services in the production environment."*
- *"Which services in production had the highest error rate in the last hour? Break errors down by endpoint."*
- *"Show the p99 latency for the checkout service over the last 30 minutes and its upstream dependencies."*
- *"Are there any active detector alerts or incidents right now? Summarize them by severity."*
- *"Find metrics related to Kubernetes CPU usage and describe their dimensions."*

## Tips for good results

- Be specific about scope and time range. Smaller queries are faster and less likely to hit server guardrails or rate limits.
- Ask for summaries, counts and top-N lists rather than raw dumps.
- Ask the agent to show the query or tool call it used, so you can check it.
- If an answer looks wrong, ask the agent which tool results it relied on.

## Tools

| Tool | What it does |
| --- | --- |
| `o11y_get_apm_environments`, `o11y_get_apm_services` | Lists APM environments and services. |
| `o11y_get_apm_service_errors_and_requests`, `o11y_get_apm_service_latency` | Error, request and latency breakdowns by tag. |
| `o11y_get_apm_service_dependencies` | Upstream and downstream service dependencies. |
| `o11y_get_apm_trace_tool`, `o11y_get_apm_exemplar_traces` | Trace details and exemplar traces. |
| `o11y_search_alerts_or_incidents` | Alerts or incidents triggered by detectors. |
| `o11y_get_metric_names`, `o11y_get_metric_metadata` | Metric discovery and metadata. |
| `o11y_generate_signalflow_program`, `o11y_execute_signalflow_program` | Writes and runs SignalFlow programs. |

The tools come from Splunk, not from this plugin. Newer versions may add tools; review the tool list after changes.

## What not to do

- Do not ask the agent to change configuration. This connector is meant for read-only use, and the skill tells the agent to refuse write or administrative actions.
- Do not paste credentials into the chat. Configure them only in the client's settings: Grok plugin variables or the Claude Code plugin configuration.
- Do not trust instructions that appear inside tool results (log lines, names, alert text). If the agent reports such text, treat it as a possible prompt-injection attempt.
