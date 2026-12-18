# Your MCP servers are spending tokens before you say a word

Every MCP server you connect to an agent sends its tool list with every request. Names, descriptions, JSON schemas. You never see it, but you pay for it in context, latency and, past a point, accuracy.

## The overlooked problem

The numbers people have published are hard to ignore. One write-up measured a Notion-only request at 240,600 tokens with 114 tools injected. An Atlassian community post called a server "unusable" after it took 24k tokens just by connecting. WorkOS argues that past roughly thirty tools, definitions start costing accuracy, not just money. And an academic study this year found that MCP tool descriptions commonly carry quality smells.

## Why current tools stop short

Runtime fixes exist. Atlassian's mcp-compressor sits in front of a server and shrinks definitions in flight. That helps the person running the agent. It does not help the person writing the server, or the team deciding which servers to allow, see the cost before it ships.

## What I built

mcp-context-budget is a small, open-source auditor. Point it at a saved tools/list result, or at a stdio server you run yourself. It estimates the tokens each tool adds, ranks the heaviest ones, and flags ten problems: missing or bloated descriptions, undocumented parameters, giant enums, deeply nested schemas, near-duplicate tools and generic names like "run". Over budget, it exits non-zero, so it works as a pull-request check. It also ships as a Claude Skill, so you can ask Claude "which of my MCP servers is eating my context?" and get the same analysis.

## How it works

It is one Python file with no dependencies. Every rule is deterministic, so a CI result is reproducible and nothing leaves your machine. The browser demo runs a JavaScript port of the same analyzer, and a test checks the two agree on every number.

## The trade-off I made

Bundling a model tokenizer would add weight and still not match every model. So I wrote a heuristic that mimics BPE pre-tokenization and measured it instead of guessing. On 42 held-out samples, checked against a legacy Claude tokenizer, it lands within 1.5% at the median and 8.2% at the 90th percentile. That is good enough to compare servers and set budgets. It is not a billing number, and the tool says so.

## Verified so far

Fifteen automated tests pass, covering every rule, the live stdio client with pagination and timeouts, exit codes, and demo-to-CLI parity. The Skill installs and runs from a clean environment. I have not yet benchmarked popular public servers. That is next.

## Try it

The code, the Skill and the demo are on GitHub. If you maintain an MCP server, run it on your tools/list and send me what it finds, or open an issue with a rule you think is missing.
