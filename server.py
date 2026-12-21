#!/usr/bin/env python3
"""Brazil Tools MCP server (stdio, JSON-RPC 2.0, no dependencies).
Tools use public BrasilAPI endpoints; no API key required.
"""
import json, re, sys, urllib.request, urllib.error

API = "https://brasilapi.com.br/api"
TOOLS = [
 {"name":"cep_lookup","description":"Look up a Brazilian postal code (CEP) and return street, neighborhood, city and state.","inputSchema":{"type":"object","properties":{"cep":{"type":"string","description":"CEP, e.g. 01310-100"}},"required":["cep"]}},
 {"name":"cnpj_lookup","description":"Look up a Brazilian company by CNPJ and return legal name, status, activity and address.","inputSchema":{"type":"object","properties":{"cnpj":{"type":"string","description":"CNPJ, digits or formatted"}},"required":["cnpj"]}},
 {"name":"exchange_rate","description":"Get the official PTAX exchange rate for a currency against BRL on a date (YYYY-MM-DD).","inputSchema":{"type":"object","properties":{"currency":{"type":"string","description":"ISO code, e.g. USD, EUR"},"date":{"type":"string","description":"YYYY-MM-DD"}},"required":["currency","date"]}},
 {"name":"holidays","description":"List Brazilian national holidays for a year.","inputSchema":{"type":"object","properties":{"year":{"type":"integer"}},"required":["year"]}},
 {"name":"banks","description":"List Brazilian banks with COMPE/ISPB codes (optional name filter).","inputSchema":{"type":"object","properties":{"query":{"type":"string"}}}},
]

def fetch(path):
    req = urllib.request.Request(API + path, headers={"User-Agent":"brazil-tools-mcp/1.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode())

def digits(s): return re.sub(r"\D", "", str(s))

def call(name, args):
    if name == "cep_lookup":
        cep = digits(args["cep"])
        if len(cep) != 8: raise ValueError("CEP must have 8 digits")
        return fetch(f"/cep/v2/{cep}")
    if name == "cnpj_lookup":
        cnpj = digits(args["cnpj"])
        if len(cnpj) != 14: raise ValueError("CNPJ must have 14 digits")
        return fetch(f"/cnpj/v1/{cnpj}")
    if name == "exchange_rate":
        cur = str(args["currency"]).upper()[:3]
        date = str(args["date"])
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date): raise ValueError("date must be YYYY-MM-DD")
        return fetch(f"/cambio/v1/cotacao/{cur}/{date}")
    if name == "holidays":
        return fetch(f"/feriados/v1/{int(args['year'])}")
    if name == "banks":
        data = fetch("/banks/v1")
        q = str(args.get("query","")).lower()
        return [b for b in data if q in str(b.get("name","")).lower()] if q else data
    raise ValueError(f"unknown tool {name}")

def handle(msg):
    method, mid = msg.get("method"), msg.get("id")
    if method == "initialize":
        return {"jsonrpc":"2.0","id":mid,"result":{"protocolVersion":"2024-11-05","capabilities":{"tools":{}},"serverInfo":{"name":"brazil-tools","version":"1.0.0"}}}
    if method == "notifications/initialized":
        return None
    if method == "tools/list":
        return {"jsonrpc":"2.0","id":mid,"result":{"tools":TOOLS}}
    if method == "tools/call":
        p = msg.get("params", {})
        try:
            result = call(p.get("name"), p.get("arguments") or {})
            text = json.dumps(result, ensure_ascii=False)
            return {"jsonrpc":"2.0","id":mid,"result":{"content":[{"type":"text","text":text}],"isError":False}}
        except Exception as e:
            return {"jsonrpc":"2.0","id":mid,"result":{"content":[{"type":"text","text":f"Error: {e}"}],"isError":True}}
    if mid is not None:
        return {"jsonrpc":"2.0","id":mid,"error":{"code":-32601,"message":"method not found"}}
    return None

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line: continue
        try: msg = json.loads(line)
        except Exception: continue
        resp = handle(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n"); sys.stdout.flush()

if __name__ == "__main__":
    main()
