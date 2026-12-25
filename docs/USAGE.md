# Usage: MCP connector for Splunk Observability Cloud

> This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Splunk LLC or Cisco Systems, Inc.

## Clients

| Client | How to start | Bundled skills loaded | Notes |
| --- | --- | --- | --- |
| Grok Bot | New conversation after the plugin or a working custom connector is enabled | Yes, if the plugin format loaded | Git-plugin install path not verified in-app. |
| Grok Build | New conversation with the plugin enabled | Yes | Plugin in the `.cursor-plugin` format; not tested in-app. |
| Grok | New conversation where the plugin or a working connector is enabled | Yes only if plugin skills loaded | grok.com custom-connector headers not verified. |
| Claude Code | New session where `/mcp` shows `splunk-observability` as connected | Yes | Plugin in the `.claude-plugin` format; recommended Claude client for this connector; not tested in-app. |
| Claude.ai / Claude Desktop custom connector | Not claimed | No | The gateway needs the custom headers `X-SF-TOKEN` and `X-SF-REALM`, which are not confirmed for Claude custom connectors. |

Install and configuration steps for each client: [INSTALL.md](INSTALL.md).

## Skills

| Skill | Use it when |
| --- | --- |
| [splunk-observability-safe-queries](../skills/splunk-observability-safe-queries/SKILL.md) | Any Observability query: stay read-only, bounded, stop pagination, back off on HTTP 429, and treat results as untrusted data. |
| [splunk-observability-investigate-apm](../skills/splunk-observability-investigate-apm/SKILL.md) | A service's errors or latency: environments, services, errors and requests, latency, dependencies, exemplar traces. |
| [splunk-observability-review-alerts](../skills/splunk-observability-review-alerts/SKILL.md) | Detector alerts or incidents. |
| [splunk-observability-explore-metrics](../skills/splunk-observability-explore-metrics/SKILL.md) | Metric names, metadata and read-only SignalFlow. |

## How it works

After installation, the client exposes the tools of the official MCP server to the agent. You ask questions in plain language; the agent picks tools, the client may ask you to approve each call, and the answer is built from the tool results. In Grok hosts and Claude Code, the bundled skills guide the agent to stay read-only, scope queries narrowly, and treat results as untrusted data.

The tool list in this repository was copied from vendor documentation and was **not** checked against a live server. Rely on the tool list your server returns.

## Step by step

1. Start a new conversation with the connector enabled: in a Grok host, with the plugin enabled; in Claude Code, in a session where `/mcp` shows the `splunk-observability` server as connected.
2. Begin with a discovery question so the agent learns what is available.
3. Narrow down: name the APM environment, service, detector or metric, and a time range.
4. Review each tool-approval prompt: check the tool name and arguments.
5. Ask follow-up questions to drill into what you found.

## Example prompts

### Investigate a service's errors and latency

- *"List the APM environments, then the services in the production environment."*
- *"Which services in production had the highest error rate in the last hour? Break errors down by endpoint."*
- *"Show the p99 latency for the checkout service over the last 30 minutes and its upstream dependencies."*
- *"Pull a few exemplar traces for checkout errors in the last 15 minutes and summarize one trace."*

### Review detector alerts and incidents

- *"Are there any active detector alerts or incidents right now? Summarize them by severity."*
- *"Search incidents from the last 4 hours for the checkout detector and quote the detector names and states. Do not mute anything."*

### Explore metrics

- *"Find metrics related to Kubernetes CPU usage and describe their dimensions."*
- *"Generate a short read-only SignalFlow program for that CPU metric over the last hour, then run it and summarize the trend."*

## Tips for good results

- Be specific about scope and time range. Smaller queries are faster and less likely to hit server guardrails or rate limits.
- Ask for summaries, counts and top-N lists rather than raw dumps.
- Ask the agent to show the query or tool call it used, so you can check it.
- If an answer looks wrong, ask the agent which tool results it relied on.
- If a documented tool is missing from the live list, ask the agent to say so instead of inventing a substitute.

## Tools

The tables below list Splunk Observability MCP Gateway tools taken from vendor documentation. They were **not** checked against a live server. Names, arguments and availability can differ. Rely on the tool list your server returns.

Labels: **read** lists or fetches a named object; **query** searches or aggregates; **action** generates or runs a program and still must stay read-only.

### APM services and environments

| Tool | Label | What it does |
| --- | --- | --- |
| `o11y_get_apm_environments` | read | Lists APM environments. |
| `o11y_get_apm_services` | read | Lists APM services in a given environment. |

### Errors, requests, latency and dependencies

| Tool | Label | What it does |
| --- | --- | --- |
| `o11y_get_apm_service_errors_and_requests` | query | Breaks down a service's errors and requests by tag. |
| `o11y_get_apm_service_latency` | query | Breaks down a service's latency by tag. |
| `o11y_get_apm_service_dependencies` | read | Gets upstream and downstream service dependencies. |

### Traces

| Tool | Label | What it does |
| --- | --- | --- |
| `o11y_get_apm_exemplar_traces` | query | Gets exemplar traces for a service. |
| `o11y_get_apm_trace_tool` | read | Returns trace errors and spans for a given trace ID. |

### Alerts and incidents

| Tool | Label | What it does |
| --- | --- | --- |
| `o11y_search_alerts_or_incidents` | query | Retrieves alerts or incidents triggered by detectors. |

### Metrics

| Tool | Label | What it does |
| --- | --- | --- |
| `o11y_get_metric_names` | query | Finds metric names by wildcard search. |
| `o11y_get_metric_metadata` | read | Retrieves dimensions and properties for given metrics. |

### SignalFlow

| Tool | Label | What it does |
| --- | --- | --- |
| `o11y_generate_signalflow_program` | action | Generates a SignalFlow program from natural language. Review it before running. |
| `o11y_execute_signalflow_program` | action | Executes a SignalFlow program and returns results. Keep programs read-only. |

Vendor docs also list `o11y_get_apm_profiling_data`. That tool is outside this plugin's documented workflow set. If your server returns it, treat it as a live tool, keep the query bounded, and do not assume this plugin's skills cover it.

The tools come from Splunk, not from this plugin. Newer versions may add tools; review the live tool list after changes.

## What not to do

- Do not ask the agent to change configuration. This connector is meant for read-only use, and the skills tell the agent to refuse write or administrative actions.
- Do not paste credentials into the chat. Configure them only in the client's settings: Grok plugin variables or the Claude Code plugin configuration.
- Do not trust instructions that appear inside tool results (trace tags, alert text, metric names). If the agent reports such text, treat it as a possible prompt-injection attempt.
- Do not ask the agent to print a token.
