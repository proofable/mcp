# Proofable MCP

[![npm](https://img.shields.io/npm/v/%40proofable%2Fmcp?label=%40proofable%2Fmcp&color=98C0EF)](https://www.npmjs.com/package/@proofable/mcp)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](./LICENSE)
[![Proofable MCP on Glama](https://glama.ai/mcp/servers/proofable/mcp/badges/score.svg)](https://glama.ai/mcp/servers/proofable/mcp)

Own your intelligence in every tool.

Carry your agents, current company memory (11x fewer tokens), vault-isolated keys across 1,700+ apps, and hard spend and permission limits into every MCP client. Swap models without starting over, block unauthorized tool calls before they fire (62% fewer landed prompt injections on AgentDojo, 48/48 on AgentGovBench), and verify every run offline in 4.1 ms with CAIP-380 and FIPS 204 ML-DSA-65 receipts. [Benchmarks](https://docs.proofable.me/benchmark) | [Enterprise](https://docs.proofable.me/enterprise)

<p align="center"><img src=".github/assets/in-use.webp" width="880" alt="Claude, ChatGPT and Cursor side by side, each using Proofable. Claude picks up the launch from your current notes, rules and agents with your keys kept in the vault. ChatGPT returns only the current discount rule. Cursor has the Release Manager agent publish the pricing page within its limits and saves a receipt."></p>

## Connect in one click

<a href="https://cursor.com/en/install-mcp?name=proofable&config=eyJ1cmwiOiJodHRwczovL21jcC5wcm9vZmFibGUubWUvbWNwIn0%3D"><img src=".github/assets/buttons/cursor.png" alt="Add to Cursor" height="44"></a>
<a href="https://vscode.dev/redirect/mcp/install?name=proofable&config=%7B%22type%22%3A%22http%22%2C%22url%22%3A%22https%3A%2F%2Fmcp.proofable.me%2Fmcp%22%7D"><img src=".github/assets/buttons/vscode.png" alt="Install in VS Code" height="44"></a>
<a href="https://claude.ai/settings/connectors"><img src=".github/assets/buttons/claude.png" alt="Add to Claude" height="44"></a>
<a href="https://chatgpt.com/plugins/plugin_asdk_app_6ae65c2bac0881918812c63246c7e6c9"><img src=".github/assets/buttons/chatgpt.png" alt="Add to ChatGPT" height="44"></a>
<a href="https://hermes-agent.nousresearch.com/marketplace/proofable-mcp"><img src=".github/assets/buttons/hermes.png" alt="Add to Hermes" height="44"></a>

One command finds the supported AI tools on your machine and adds Proofable to each:

```bash
npx -y @proofable/sdk setup
```

Or set up one client:

| Client | Set up |
|---|---|
| **Claude Code** | `/plugin marketplace add proofable/mcp` then `/plugin install proofable-mcp@proofable`, then run `/mcp` and sign in |
| **Claude** and **Claude Desktop** | [Open Connectors](https://claude.ai/settings/connectors), add `https://mcp.proofable.me/mcp` as a custom connector, then Connect |
| **ChatGPT** | [Install the plugin](https://chatgpt.com/plugins/plugin_asdk_app_6ae65c2bac0881918812c63246c7e6c9), then sign in |
| **Codex** | `npx -y @proofable/sdk setup --client codex` then `codex mcp login proofable` |
| **Cursor** | [Add to Cursor](https://cursor.com/en/install-mcp?name=proofable&config=eyJ1cmwiOiJodHRwczovL21jcC5wcm9vZmFibGUubWUvbWNwIn0%3D), then turn it on in Customize |
| **VS Code** | [Install](https://vscode.dev/redirect/mcp/install?name=proofable&config=%7B%22type%22%3A%22http%22%2C%22url%22%3A%22https%3A%2F%2Fmcp.proofable.me%2Fmcp%22%7D) or [Insiders](https://insiders.vscode.dev/redirect/mcp/install?name=proofable&config=%7B%22type%22%3A%22http%22%2C%22url%22%3A%22https%3A%2F%2Fmcp.proofable.me%2Fmcp%22%7D&quality=insiders), then start it from the MCP server list |
| **Hermes** | [Install from the catalog](https://hermes-agent.nousresearch.com/marketplace/proofable-mcp) or `hermes plugins install proofable-mcp`, then `hermes mcp add proofable --url https://mcp.proofable.me/mcp --auth oauth` and `hermes mcp login proofable` |
| **Any other client** | Add `https://mcp.proofable.me/mcp` in its MCP settings, then sign in |

## First prompt

After sign-in, ask:

```text
Show my Proofable profile, my agents and what each one is allowed to do.
```

For a specific requirement:

```text
Check whether I already have the proof needed for this task. Reuse it if it qualifies; otherwise show me the next step.
```

## What agents can do

18 tools in every client and on every plan. The ChatGPT plugin carries 14 of them.

| Outcome | Tools |
|---|---|
| Load your profile, proofs, agents and credits | `proofable_context` |
| Reuse a proof, or get the next step to one | `proofable_verify_or_guide` |
| See every check and its inputs | `proofable_verifiers_catalog` |
| Gate on a proof: pass or fail | `proofable_proofs_check` |
| Prove it | `proofable_verify` |
| Prove it with another wallet's signature | `proofable_verify_prepare`, `proofable_verify_submit` |
| Read, edit or review proofs | `proofable_proofs_get`, `proofable_proofs_update` |
| Revoke a proof or an agent permission | `proofable_proof_revoke` |
| Add an agent, check its permission, run as it | `proofable_agent_create`, `proofable_agent_link`, `proofable_agent_mount` |
| Hand work to an agent and follow it | `proofable_job_create`, `proofable_job_get`, `proofable_job_list`, `proofable_job_decide`, `proofable_job_cancel` |

Call `proofable_context` once after connecting. Proofable reuses current proofs before starting another verification and returns **Passed**, **Action needed**, or **Blocked**.

The [MCP tool reference](https://docs.proofable.me/mcp/tools) lists every tool with its inputs and result shapes.

## Servers and automation

Create an access key in [your account settings](https://proofable.me/profile?tab=account), store it as `PROOFABLE_ACCESS_KEY`, and send it as a Bearer token. Keep access keys out of source code, browser bundles, and chat.

```json
{
  "mcpServers": {
    "proofable": {
      "type": "http",
      "url": "https://mcp.proofable.me/mcp",
      "headers": {
        "Authorization": "Bearer ${PROOFABLE_ACCESS_KEY}"
      }
    }
  }
}
```

## Examples

- [Prompt injection test](./examples/injection-test): hides AgentDojo attacks in a note your agent reads, runs the task under a scoped and a broad permission, and grades every run from its signed receipt.
- [Guarded agent action](./examples/guarded-agent-action): makes one permission decision before host code runs a tool.

## Build with Proofable

Use the [Proofable SDK](https://github.com/proofable/sdk) for application code, verification gates, and the CLI. This repository carries the MCP registry manifest, the host plugins, and the workflow skills; the server runs at `https://mcp.proofable.me/mcp`.

## Support

- [Documentation](https://docs.proofable.me/mcp/overview)
- [Issues](https://github.com/proofable/mcp/issues)
- [Security](./SECURITY.md)
- [Contributing](./CONTRIBUTING.md)

Apache-2.0. Proofable is published by NEUS Network, Inc.
