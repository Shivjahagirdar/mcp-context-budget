# mcp-context-budget

See what your MCP tool definitions cost the context window, before the first message.

Every MCP server you connect sends its tool names, descriptions and schemas with
every request. `mcp-context-budget` estimates those tokens per server and per tool,
flags the description problems that make agents pick the wrong tool, and fails CI
when a server goes over budget. It is a single Python file with no dependencies,
and it ships as a Claude Skill too.

## Why

- A Notion-only request was measured at 240,600 tokens with 114 tools injected
  ([CNCF](https://www.cncf.io/blog/2025/10/31/tool-descriptions-are-eating-up-all-your-ai-tokens-but-they-dont-have-to/)).
- Past roughly thirty tools, definitions start costing accuracy, not just money
  ([WorkOS](https://workos.com/blog/mcp-server-token-cost)).
- Tool descriptions commonly carry quality smells ([arXiv 2602.14878](https://arxiv.org/html/2602.14878v1)).

Runtime compressors such as Atlassian's mcp-compressor shrink definitions in flight.
This tool is the other half: an audit and a CI gate for the people who write and
choose servers.

## Install

```bash
pip install git+https://github.com/Shivjahagirdar/mcp-context-budget   # or copy mcp_budget.py
```

## Use

```bash
# Saved tools/list results (one file per server, or a folder of them)
mcp-budget tools/github.json tools/notion.json

# A live stdio server you run yourself; saves its tools/list for later
mcp-budget --stdio "notes=python my_server.py" --save tools/

# CI gate: exit 1 on error-level findings or over budget
mcp-budget tools/ --budget 8000 --format json
```

Exit codes: `0` clean, `1` findings at the `--fail-on` level, `2` bad input.

## What it checks

| Code | Level | Check |
|---|---|---|
| B1 | error | Server over the token budget (default 10,000) |
| B2 | warn | More than 30 tools on one server |
| S1 | error | Missing or very short description |
| S2 | warn | Description over ~250 tokens |
| S3 | warn | Parameters without descriptions |
| S4 | warn | Enum with more than 25 values |
| S5 | warn | Schema nested deeper than 4 levels |
| S6 | warn | Near-duplicate tool descriptions |
| S7 | warn | Generic tool name (`run`, `query`) |
| S8 | info | Long embedded examples |

## How accurate are the token counts?

They are estimates. The estimator mimics BPE pre-tokenization and was fitted on half
of a small reference corpus, then checked on the other half (42 samples) against the
BPE tokenizer bundled in `anthropic==0.34.2`, a legacy Claude tokenizer: aggregate
error 0.7%, median 1.5%, 90th percentile 8.2%
([calibration record](tests/fixtures/estimator-calibration.json)). Current models use
different tokenizers, so use the numbers to compare servers and set budgets, not to bill.

## Claude Skill

Copy `skill/mcp-context-budget/` into `~/.claude/skills/`, or upload the zip from
Releases in Claude settings. Then ask: "How much context do my MCP servers use?"

## Tests

```bash
python -m pytest -q
```

The test fixtures are synthetic and labeled as such; the live-mode test runs a
tiny MCP server included in `tests/fixtures/`.

## Roadmap

Diff mode for pull requests, optional exact counts through a provider's
count-tokens endpoint, and reading servers from a client config file.

## License

MIT
