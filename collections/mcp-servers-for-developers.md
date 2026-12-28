# MCP servers for software developers

**Question:** Which MCP servers are worth wiring into a coding agent today?

Five entries in the catalogue declare an MCP server for developer workflows: the reference server set (filesystem, Git, fetch), GitHub's own server, Microsoft's Playwright server for browser control, Context7 for current library documentation, and FastMCP for building your own. Only GitHub's server needs a token; the rest run locally over stdio.

**Selection criteria:** Listed in the agent-ecosystem → MCP servers category and declaring the 'mcp-server' capability. Ordered by how directly each serves day-to-day coding tasks.

**Checked:** 2026-12-28 · 5 tools · pricing and licences were read from the sources linked on each tool page.

| Tool | What it does | Pricing | Licence | Self-hosted | No signup | Verified |
|---|---|---|---|---|---|---|
| [Context7](https://context7.com) | MCP server and hosted service that injects up-to-date library documentation into prompts. | open\_source | MIT | unknown | unknown | maintainer_submitted 2026-12-28 |
| [FastMCP](https://gofastmcp.com) | Python framework for building MCP servers and clients with decorators, typed tools and OAuth support. | open\_source | Apache-2.0 | unknown | unknown | verified 2026-12-28 |
| [GitHub MCP Server](https://github.com/github/github-mcp-server) | Official MCP server that exposes GitHub repositories, issues, pull requests and code search to MCP clients. | open\_source | MIT | unknown | unknown | maintainer_submitted 2026-12-28 |
| [MCP reference servers](https://github.com/modelcontextprotocol/servers) | Reference implementations of Model Context Protocol servers (filesystem, Git, fetch, memory and others) maintained by the MCP project. | open\_source | Apache-2.0 | unknown | yes | maintainer_submitted 2026-12-28 |
| [Playwright MCP](https://github.com/microsoft/playwright-mcp) | MCP server that lets an agent drive a real browser through Playwright's accessibility tree instead of screenshots. | open\_source | Apache-2.0 | unknown | unknown | maintainer_submitted 2026-12-28 |

> Pricing and limits change. The `Verified` column is the date a maintainer last confirmed the row; check the vendor page before you rely on it.
