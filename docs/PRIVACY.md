# Privacy

This is an unofficial, configuration-only plugin. It is not affiliated with, sponsored by or endorsed by Splunk LLC or Cisco Systems, Inc.

## What this plugin does not collect

This repository ships manifests, MCP configuration, skills and documentation. It runs no code, has no backend, and does not collect, store or transmit personal data on its own.

## What you enter in the client

You enter a gateway URL, realm and token in Grok or Claude Code. Those values are stored by the client (host secret store or Claude Code credential store), not by this repository.

## What is sent to Splunk

When the connector is enabled, the client sends MCP requests over HTTPS to the Splunk-hosted MCP Gateway for your realm, including the `X-SF-TOKEN` and `X-SF-REALM` headers. Splunk processes that traffic under Splunk's own terms and privacy policy. This project does not operate the gateway.

## Contact

Report security issues as described in [SECURITY.md](../SECURITY.md). Do not include credentials in issues or reports.
