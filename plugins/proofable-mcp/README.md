# Proofable MCP plugin

Connect once, and every AI tool you use knows your work and follows your rules.

This plugin adds the hosted Proofable MCP server and the `proofable-setup`, `proofable-trust-workflow`, and `proofable-integrate` workflow skills. Install it, finish sign-in in your client, then ask:

```text
Show my Proofable profile, my agents and what each one is allowed to do.
```

## Install

Claude Code:

```text
/plugin marketplace add proofable/mcp
/plugin install proofable-mcp@proofable
```

Cursor reads the bundled `.mcp.json`. Codex loads the skills; register the server with:

```bash
npx -y @proofable/sdk setup --client codex
codex mcp login proofable
```

Hermes Agent loads the skills from this package. Add the hosted server, then sign in:

```bash
hermes mcp add proofable --url https://mcp.proofable.me/mcp --auth oauth
hermes mcp login proofable
```

When the project has a Proofable runtime mount from `proofable mount <agentId> --apply hermes`, this plugin also loads the mounted agent into the Hermes system prompt at the start of each session. It reads the existing `.hermes/proofable.json` pointer and `.proofable/mount.json` bundle and adds no second schema. The plugin registers its three bundled skills (`proofable-setup`, `proofable-integrate`, `proofable-trust-workflow`) for the session as well.

Any client that reads Agent Plugins packages can use this folder as is. `plugin.json` declares the package and `skills/` holds the skills. Register `https://mcp.proofable.me/mcp` as a Streamable HTTP MCP server with OAuth.

Keep one Proofable connection per client. Skip the manual `proofable` entry when the plugin or the client's MCP catalog already registered one.

[Set up Proofable](https://docs.proofable.me/mcp/setup) covers every supported client.

## What it connects to

The plugin runs no local code. Its only network endpoint is the hosted Proofable MCP server at `https://mcp.proofable.me/mcp/claude`, signed in with OAuth. It serves the same 18 tools as `https://mcp.proofable.me/mcp`, the URL you add by hand in other clients.

The skills are Markdown instructions. Tool calls send only the arguments you see to `mcp.proofable.me`; keys and passwords are never requested in chat.

## Privacy

[Privacy policy](https://proofable.me/privacy), [Terms](https://proofable.me/terms), [Support](https://proofable.me/contact)
