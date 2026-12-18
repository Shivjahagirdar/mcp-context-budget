# mcp-context-budget: product package

Owner: Shivani Jahagirdar · Studio week 2026-W48 · Opportunity rank 1 of 12 (risk-adjusted 63.1, scoring 1.1.0)

## Thesis
Every connected MCP server adds its tool definitions to every request. Users and
authors see the cost only as a slower, less accurate agent. A pre-ship audit that
puts a number on each tool, names the smells that hurt selection, and fails CI over
a budget turns an invisible tax into a reviewable diff.

## Evidence (sources read 2026-11-24)
- A Notion-only request consumed 240,600 tokens with 114 tools injected (CNCF blog).
- Atlassian community report: an MCP server consumed 24k tokens on connect, "unusable".
- WorkOS (Sep 2026): past roughly thirty tools, definitions cost accuracy, not just money.
- Academic study (arXiv 2602.14878): MCP tool descriptions commonly contain smells.
- Atlassian Labs measured the GitHub MCP server at 94 tools and about 17.6k tokens.

## Users and jobs
- MCP server author: "Before I publish, tell me if my tools are bloated or confusing."
- Agent power user: "Which of my servers is eating my context, and what do I drop?"
- Platform team: "Block a server update that doubles its context cost."

## Goals
- Per-server and per-tool token estimate with documented error.
- Ten deterministic rules (B1-B2, S1-S8) with fixes.
- CI gate with stable exit codes; JSON output for automation.
- Claude Skill that runs the same code.

## Non-goals (v0.1)
- Exact token counts for a specific model (no vendor tokenizer bundled).
- Rewriting descriptions automatically (the Skill suggests, the author decides).
- Runtime compression or proxying (mcp-compressor covers that).

## Acceptance criteria (all covered by tests)
1. Accepts `{"tools": [...]}`, a JSON-RPC response, or a bare list.
2. A clean two-tool server produces zero findings.
3. The bloated fixture triggers every rule B1-B2 and S1-S8.
4. S6 reports at most once per tool.
5. Live `--stdio` handles initialize, pagination via nextCursor and timeouts.
6. Exit codes: 0 clean, 1 findings at the fail level, 2 bad input.
7. Estimator held-out aggregate error under 5% and p90 under 15% against the reference tokenizer.

## Architecture
Single stdlib-only Python module so the Skill can ship the same file.
`load_files | fetch_stdio -> normalize -> analyze_server (estimate, smells) -> analyze -> to_markdown | json`.

## Decisions
- ADR-1 Deterministic rules over an LLM judge: reproducible in CI, free, no data leaves the machine.
- ADR-2 Calibrated heuristic over bundling a tokenizer: zero dependencies; error measured and published.
- ADR-3 `--stdio` runs only the command the user passes; no discovery of installed servers.

## Threat model
Inputs are untrusted JSON; parsed with `json` only, never evaluated. `--stdio`
executes a user-supplied command, documented in SECURITY.md. No network access.

## Instrumentation
Distribution metrics only (GitHub stars, clones, release downloads), read by the
studio's performance analyst from the GitHub API once the repository exists.

## Roadmap
- Optional exact counts through a provider's count-tokens endpoint.
- Diff mode: compare two tools/list snapshots and fail on growth over N%.
- Client config import (read servers from a Claude or Cursor config the user points to).
