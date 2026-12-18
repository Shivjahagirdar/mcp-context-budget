"""Minimal MCP stdio server used only by tests: initialize + paginated tools/list."""
import json, sys

PAGES = [
    {"tools": [{"name": "read_note", "description": "Read one note by id from the local notes store.",
                "inputSchema": {"type": "object", "properties": {"id": {"type": "string", "description": "Note id"}}, "required": ["id"]}}],
     "nextCursor": "p2"},
    {"tools": [{"name": "run", "description": "x", "inputSchema": {"type": "object", "properties": {"q": {"type": "string"}}}}]},
]

for line in sys.stdin:
    msg = json.loads(line)
    if "id" not in msg:
        continue
    if msg["method"] == "initialize":
        res = {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}}, "serverInfo": {"name": "fixture", "version": "1"}}
    elif msg["method"] == "tools/list":
        res = PAGES[1] if (msg.get("params") or {}).get("cursor") == "p2" else PAGES[0]
    else:
        print(json.dumps({"jsonrpc": "2.0", "id": msg["id"], "error": {"code": -32601, "message": "no"}}), flush=True)
        continue
    print(json.dumps({"jsonrpc": "2.0", "id": msg["id"], "result": res}), flush=True)
