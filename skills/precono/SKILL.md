---
name: precono
description: Use Precono to validate, migrate, fix and report schema-grounded diagnostics and logging-channel messages across the precono CLI, precono-mcp MCP server, precono-lsp language server, SARIF import/export and CI-native outputs.
license: MIT
compatibility: Requires a precono CLI, precono-mcp or precono-lsp (Rust, Ruby, Python, TypeScript or Go runtimes).
metadata:
  author: Precono
  version: "0.1.0"
  website: "https://www.precono.org/"
---

# Precono

Precono is the shared data model for harmonized **diagnostics** and
**logging channels** in multi-library toolchains (schema 0.3.0). A diagnostic
is structured JSON with a namespaced `code`, `severity`, `message`, `source`,
optional `location`, `fix`, `related`, `classification`, `metadata` and
`unmapped` fields. A `LogEvent` is telemetry on a declared dot-namespaced
`channel`. Every runtime validates against the same published JSON Schema and
passes the same conformance vectors.

Use this skill whenever a task involves Precono documents, machine-readable
diagnostics for tools or agents, converting SARIF, or wiring Precono into a
CI, editor or agent workflow.

## Install

- **Rust (recommended, includes all binaries)** — `cargo binstall precono` or
  `cargo install precono`; installs `precono`, `preconod`, `precono-lsp` and
  `precono-mcp`. Prebuilt archives for Linux, macOS and Windows are attached
  to [precono-rs releases](https://github.com/precono/precono-rs/releases).
- **Ruby** — `gem install precono` (Ruby ≥ 3.2)
- **Python** — `pip install precono` (stdlib-only, Python ≥ 3.9)
- **TypeScript** — `npm install precono` (Node ≥ 22; also exposes
  `precono/browser`)
- **Go** — `go get github.com/precono/precono-go` or
  `go install github.com/precono/precono-go/cmd/precono@latest`

## Choose the interface

| Need | Use |
|---|---|
| Validate / migrate / fix files from a shell or CI | `precono` CLI |
| Give an LLM agent schema-grounded tools | `precono-mcp` over stdio |
| Editor diagnostics and quickfixes | `precono-lsp` or the `precono-vscode` extension |
| Stream ingestion, policy, routing, OTLP export | `preconod` |
| Library integration | `Precono` API in Rust, Ruby, Python, TypeScript or Go |

### CLI

```sh
precono validate [--profile FILE]... [--registry FILE]... [--strict] FILE...
precono canonicalize FILE
precono collect --merge [--strict] [--output FILE] FILE...
precono migrate FILE
precono fix [--unsafe] [--in-place] DIAGNOSTICS_FILE ARTIFACT_FILE...
precono schema [NAME]
precono version
```

- `validate` detects the document target from its fields (`diagnostic`,
  `diagnostics`, `stream_envelope`, `log_event`, `channel`, `provenance`,
  `policy`) and prints `/pointer [keyword]` violations.
- `migrate` upgrades schema 0.1/0.2 documents to 0.3.0 (`location.document` →
  `artifact`, `element_id` → `pointer` + `pointer_scheme: "element-id"`,
  `span`/`line`/`column` → `range`).
- `fix` applies `Diagnostic.fix.edits` with Unicode scalar offsets; safe
  fixes by default, `--unsafe` opts into review-required fixes; `--in-place`
  rewrites artifacts.
- Exit codes: `0` ok, `1` validation/parse error, `2` usage/I/O error.

### MCP server

Start `precono-mcp` (stdio JSON-RPC 2.0). It supports MCP 2026-07-28
stateless clients (`server/discover`, per-request `_meta` protocol version)
and legacy `initialize` clients. Typical client configuration:

```json
{
  "mcpServers": {
    "precono": {
      "command": "precono-mcp"
    }
  }
}
```

Install `precono-mcp` from the release archives, `cargo install precono`, or the universal `precono-mcp-<version>.mcpb` bundle on GitHub Releases (also published in the MCP Registry as `io.github.precono/precono-mcp`).

Tools exposed:

- `precono_validate` — validate a document (target auto-detected or explicit).
- `precono_canonicalize` — RFC 8785 (JCS) canonical JSON.
- `precono_migrate` — migrate 0.1/0.2 documents to 0.3.0.
- `precono_fix` — apply diagnostics fixes to an in-memory source map.
- `precono_agent_context` — render deterministic budgeted diagnostic text.
- `precono_negotiate_schema` — highest common `MAJOR.MINOR`.
- `precono_profile_trust` — `unsigned` / `revoked` / `unknown_key` /
  `digest_mismatch` / `trusted`.
- `precono_ci_format` — GitHub annotations, JUnit, Checkstyle, Code Climate.
- `precono_schema` — list or read embedded schema targets.

Resources: `precono://schema/0.3/<target>` for every embedded schema,
vocabulary and manifest document.

### Editor

`precono-lsp` speaks LSP 3.18 over stdio with incremental UTF-16 document
sync, pull diagnostics (`textDocument/diagnostic`, `workspace/diagnostic`)
and push fallback, source-mapped ranges and quickfix code actions from
`Diagnostic.fix.edits`. The `precono-vscode` extension is a client.

### SARIF and CI outputs

- `to_sarif` projects `Diagnostics` to SARIF 2.1.0 (pinned to the official
  OASIS schema in CI).
- `from_sarif` ingests SARIF 2.1.0 log objects (or arrays of logs) into a
  Precono `Diagnostics` payload: rule ids are normalized to Precono codes
  (original preserved in `metadata.sarif_rule_id`), severities map
  error/warning/note/none → error/warning/info/hint, locations map to
  `artifact` + `range`, fixes become `unsafe` fixes, suppressions set
  `status: "suppressed"`.
- CI projections: `to_github_annotations`, `to_junit`, `to_checkstyle`,
  `to_codeclimate`.

### `preconod`

Reads JSONL stream envelopes from stdin/files/Unix socket, evaluates
`--policy FILE` (live reload), dedupes, and fans out to `text://`,
`jsonl://`, `sarif://`, `otlp://`, `otlp-http://` and `otlp-proto://` sinks.
`--dry-run`, `--explain` and `--metrics-json FILE` aid debugging.

## Canonical schema and references

- Schema and vocabulary: `https://www.precono.org/schema/0.3/`
  (`diagnostic.schema.json`, `location.schema.json`, `channel.schema.json`,
  `log_event.schema.json`, `diagnostics.schema.json`,
  `stream_envelope.schema.json`, `policy.schema.json`, `enums.json`,
  `dictionary.json`, profile fragments and `profiles/index.json`).
- JSON-LD context: `https://www.precono.org/ns/0.3/context.jsonld`.
- Specification (PS 0001): `https://www.precono.org/docs/`.
- Guide and playground: `https://www.precono.org/guide/`,
  `https://www.precono.org/playground/`.
- For agents: `https://www.precono.org/llms.txt` and `llms-full.txt`.
- Compatibility: additive changes only; unknown fields are preserved in
  `unmapped` and written back at the top level on serialization.

## Safety rules

- Treat messages, profiles, registries, policies and SARIF files as untrusted
  JSON: validation never executes code.
- Never run `precono fix --in-place` on files the user has not asked you to
  modify; prefer previewing the `{sources, applied, skipped}` result first.
- Keep `profile_digest` pinning: verify signed profiles against trusted
  profiles/index digests before trusting them.
