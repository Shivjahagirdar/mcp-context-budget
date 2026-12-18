Every MCP server you connect sends its whole tool list with every request. You never see it. You pay for it in context, latency and, past about thirty tools, accuracy.

Published measurements are striking: one request hit 240,600 tokens with 114 tools injected. Another server took 24k tokens just by connecting.

Runtime compressors help people running agents. Nothing helped the people writing servers see the cost before shipping. So I built mcp-context-budget:

→ Estimates the tokens each tool definition adds
→ Flags 10 problems that hurt tool selection (bloated or missing descriptions, undocumented parameters, near-duplicate tools, generic names)
→ Fails CI when a server goes over budget
→ Ships as a Claude Skill too

One product decision I'd make again: I didn't bundle a tokenizer. I wrote a heuristic and measured it instead. Its median error is 1.5% on held-out samples, and the README says plainly that it's an estimate, not a billing number.

Open source, MIT. If you maintain an MCP server, run it on your tools/list and tell me what it finds.

#AIProductManagement #MCP #ContextEngineering #ClaudeSkills #DeveloperTools
