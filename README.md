# TenderDispatch MCP Server

A free remote MCP server (Streamable HTTP) for open EU and UK public IT tenders. No account and no API key.

- **Endpoint:** `https://tenderdispatch.com/mcp`
- **Docs:** https://tenderdispatch.com/mcp/
- **Interactive finder:** https://huggingface.co/spaces/tenderdispatch/eu-uk-it-tender-finder
- **Open dataset:** https://huggingface.co/datasets/tenderdispatch/eu-uk-it-tenders
- **Registry name:** `com.tenderdispatch/tenders` (official MCP Registry, v1.0.0)

Ask your assistant to find tenders, read one notice, or decide whether to bid. On 18 December 2026 the server covered **2,373 open IT tenders across 36 countries**, and **93%** of them were published in a language other than English. The data is refreshed every weekday from the official portals: TED (EU/EEA), UK Find a Tender, UK Contracts Finder and France's BOAMP. Notices that appear on more than one portal are counted once, and every result links to the official notice.

The server is read-only and limited to 30 tool calls per minute per IP address.

## Connect

### Claude (web and Claude Desktop)

Open **Settings → Connectors → Add custom connector**, name it `TenderDispatch`, and paste `https://tenderdispatch.com/mcp`. No authentication is needed. Custom connectors are available on Claude Free, Pro, Max, Team and Enterprise plans (Free is limited to one custom connector).

If you configure `claude_desktop_config.json` directly instead, bridge the remote server with [`mcp-remote`](https://github.com/geelen/mcp-remote), because the desktop config file starts local stdio servers:

```json
{
  "mcpServers": {
    "tenderdispatch": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://tenderdispatch.com/mcp"]
    }
  }
}
```

The file is at `~/Library/Application Support/Claude/claude_desktop_config.json` on macOS and `%APPDATA%\Claude\claude_desktop_config.json` on Windows. Restart Claude Desktop after saving.

### Claude Code

```bash
claude mcp add --transport http tenderdispatch https://tenderdispatch.com/mcp
```

Or add it to `.mcp.json` in a project:

```json
{
  "mcpServers": {
    "tenderdispatch": {
      "type": "http",
      "url": "https://tenderdispatch.com/mcp"
    }
  }
}
```

### Cursor

Add to `~/.cursor/mcp.json` (global) or `.cursor/mcp.json` (project):

```json
{
  "mcpServers": {
    "tenderdispatch": {
      "url": "https://tenderdispatch.com/mcp"
    }
  }
}
```

### VS Code (GitHub Copilot)

Add to `.vscode/mcp.json`, or run **MCP: Add Server** from the Command Palette and choose **HTTP**:

```json
{
  "servers": {
    "tenderdispatch": {
      "type": "http",
      "url": "https://tenderdispatch.com/mcp"
    }
  }
}
```

### Windsurf

Open Cascade's MCP configuration (`mcp_config.json`) and add:

```json
{
  "mcpServers": {
    "tenderdispatch": {
      "serverUrl": "https://tenderdispatch.com/mcp"
    }
  }
}
```

### ChatGPT

Open **Settings → Apps & Connectors → Advanced**, turn on **Developer mode**, then create a connector with the server URL and no authentication.

## Tools

| Tool | Parameters | What it returns |
|---|---|---|
| `search_tenders` | `country`, `cpv`, `keyword`, `min_value_eur`, `max_value_eur`, `closing_within_days`, `min_days_left`, `language`, `sort` (`deadline`, `newest`, `value`), `limit` (1–25, default 10). All optional. | Open tenders matching the filters: id, title, buyer, country, CPV, value, deadline and official notice URL. `keyword` is matched in the original-language text, and comma-separated alternatives match any of them. |
| `get_tender` | `id` (required), e.g. `ted:864458-2026`, `fts:116914-2026`, `boamp:26-120157` | One notice: buyer, CPV codes, procedure, value, deadline, lots, a description excerpt in the original language, official URL, document and submission links, licence. |
| `triage_tender` | `id` (required); `profile` (required): `capabilities` (required, list of strings), `countries`, `size` (`micro`, `small`, `medium`, `large`), `value_min_eur`, `value_max_eur` | **BID**, **WATCH** or **SKIP** with a score, reasons, risks and detected requirements (accessibility standards, certifications, turnover, references, frameworks, lots). A deterministic rules engine reads the notice in its original language. It is not bid advice. |
| `stats` | none | Live totals: open tenders, closing within 7 and 14 days, share with a published value, median stated value, counts by source and by language, data timestamp. |
| `list_countries` | none | Buyer countries with their open IT tender counts (ISO2, ISO3, name), largest first. |

A typical flow is `search_tenders`, then `get_tender`, then `triage_tender` with the user's company profile.

### Example prompts

- "Find open website tenders in France closing in the next 30 days."
- "Should a 15-person Drupal agency in Belgium bid on `boamp:26-120157`?"
- "How many IT tenders are open in Germany right now?"
- "List cybersecurity tenders (CPV 725) worth more than €200,000 with at least 14 days left."
- "Which countries have the most open IT tenders today?"

Example `triage_tender` input:

```json
{
  "id": "boamp:26-120157",
  "profile": {
    "capabilities": ["web development", "angular"],
    "countries": ["FR"],
    "size": "small"
  }
}
```

## Examples without an MCP client

The endpoint speaks JSON-RPC 2.0 over HTTP POST, so `curl` is enough:

```bash
curl -s https://tenderdispatch.com/mcp \
  -H 'content-type: application/json' \
  -H 'accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"stats","arguments":{}}}'
```

- [`examples/curl_examples.sh`](examples/curl_examples.sh): `tools/list`, `stats` and `search_tenders`.
- [`examples/python_example.py`](examples/python_example.py): `search_tenders` followed by `triage_tender`, using only the Python 3 standard library.

## Daily shortlist by email

If you would rather receive the matching tenders than ask for them, [TenderDispatch](https://tenderdispatch.com) sends a daily email shortlist of open EU and UK IT tenders matched to your company, each already marked Bid, Watch or Skip. A [free sample brief](https://tenderdispatch.com/sample-brief/) shows the format.

## Data sources and attribution

- **TED (Tenders Electronic Daily):** © European Union, https://ted.europa.eu. Reused under the European Commission's reuse policy (Decision 2011/833/EU).
- **UK Find a Tender and Contracts Finder:** contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
- **France BOAMP:** DILA, [Licence Ouverte / Etalab 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/).

Classifications and fit scores are TenderDispatch's own and are not endorsed by the EU or any government. Always check the official notice before bidding. See the [methodology](https://tenderdispatch.com/methodology/) for collection, de-duplication and scoring rules.

## Registry metadata

[`server.json`](server.json) is the descriptor published to the official MCP Registry as `com.tenderdispatch/tenders`.

## License

The files in this repository are released under the [MIT License](LICENSE). The tender data itself stays under the source licences listed above.
