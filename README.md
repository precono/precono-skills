# precono-skills

Agent Skills for [Precono](https://www.precono.org/) — the shared diagnostics
and logging-channel contract.

## Contents

- [`skills/precono/SKILL.md`](skills/precono/SKILL.md) — teaches coding agents
  to use the `precono` CLI (including `run`, `collect --from`, `report`,
  baseline/delta scoping, classification redaction, `fix --diff/--verify` and
  `profile`), the `precono-mcp` MCP server (including workspace checks,
  budgeted context and consent-gated safe repair), the `precono-lsp` language
  server, `preconod`, SARIF import/export and CI-native outputs.

## Install

Install with your agent's skill manager (for example
`npx skills add precono/precono-skills`), or copy `skills/precono/SKILL.md`
into your agent's skills directory.

For the MCP server, install `precono-mcp` from
[precono-rs releases](https://github.com/precono/precono-rs/releases)
(`precono-mcp-<version>.mcpb` bundle or platform archives; on macOS/Linux
`curl -fsSL https://github.com/precono/precono-rs/releases/latest/download/install.sh | sh`
is checksum-verified), `cargo binstall precono`, or the MCP Registry entry
`io.github.precono/precono-mcp`, and point your MCP client at it:

```json
{
  "mcpServers": {
    "precono": {
      "command": "precono-mcp",
      "args": ["--workspace", ".", "--config", ".precono/config.json"]
    }
  }
}
```

Rust 0.1.7+ also provides `precono init` to detect project checks into a
validated `.precono/config.json` and `precono doctor` to verify the config,
check commands and baseline status; 0.1.8+ adds
`precono completions bash|zsh|fish|powershell`. Install with Homebrew
(`brew install precono/tap/precono`), Scoop (bucket
`https://github.com/precono/scoop-bucket`) or the release installer.

Add `--allow-write` only when the agent should be able to apply safe fixes
after user confirmation; preview tools stay read-only. Add `--allow-exec`
only after reviewing `.precono/config.json`: configured check execution is
refused by default. Optionally pin the config with
`--trusted-config-sha256 HASH`. Workspace tools run only named checks from
`.precono/config.json` (argv arrays, no shell, scrubbed environment) and are
confined to the workspace root. For remote use, `precono-mcp --http ADDR`
serves stateless `POST /mcp` with bearer auth from `PRECONO_MCP_TOKEN` (or
`--http-token-env`), `GET /healthz` and OAuth protected-resource metadata;
terminate TLS at a reverse proxy. Workflow CLI commands and MCP workspace
tools require the Rust reference runtime 0.1.6+.

## Validation

```sh
python3 scripts/check_skill.py
```

## License

MIT
