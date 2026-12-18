# Smell reference

| Code | Level | Meaning | Typical fix |
|---|---|---|---|
| B1 | error | Server's tool definitions exceed the token budget | Trim descriptions, split the server, or load tools on demand |
| B2 | warn | More than ~30 tools on one server | Group tools, or expose a search/lookup tool |
| S1 | error | Description missing or under 20 characters | Say what it does and when to use it, in one sentence |
| S2 | warn | Description over ~250 tokens | Keep purpose, inputs, limits; move the rest to docs |
| S3 | warn | Parameters without descriptions | A few words each: format, units, allowed range |
| S4 | warn | Enum with more than 25 values | Accept free text and validate, or add a lookup tool |
| S5 | warn | Input schema nested more than 4 levels | Flatten into top-level fields |
| S6 | warn | Description nearly identical to another tool's | Merge tools or state how they differ |
| S7 | warn | Generic name such as `run` or `query` | Name the object: `query_invoices` |
| S8 | info | Long embedded examples | Keep one short example |
