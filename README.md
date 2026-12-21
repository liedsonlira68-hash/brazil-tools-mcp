# Brazil Tools MCP

MCP server (stdio, JSON-RPC 2.0) with Brazilian public-data tools for AI agents.
No dependencies and no API key required. Data source: [BrasilAPI](https://brasilapi.com.br) public endpoints.

## Tools

| Tool | Description | Arguments |
|---|---|---|
| `cep_lookup` | Postal code (CEP) → street, neighborhood, city, state | `cep` (e.g. `01310-100`) |
| `cnpj_lookup` | Company by CNPJ → legal name, status, activity, address | `cnpj` |
| `exchange_rate` | Official PTAX rate vs BRL on a date | `currency` (USD, EUR…), `date` (YYYY-MM-DD) |
| `holidays` | Brazilian national holidays for a year | `year` |
| `banks` | Brazilian banks with COMPE/ISPB codes | `query` (optional name filter) |

## Run

```bash
python3 server.py
```

Speaks MCP protocol `2024-11-05` over stdio. Example client config:

```json
{
  "mcpServers": {
    "brazil-tools": { "command": "python3", "args": ["server.py"] }
  }
}
```

## Notes

- Public data only; results depend on upstream BrasilAPI availability.
- No personal data is collected by this server.
- License: MIT (see `LICENSE`).
