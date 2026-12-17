"""Client minimo per dcc-mcp-blender (MCP HTTP dentro Blender).
Uso: python -I _tools/blender/dcc.py <porta> list [filtro]
     python -I _tools/blender/dcc.py <porta> call <tool> '<json argomenti>'
     python -I _tools/blender/dcc.py <porta> load <skill>
La porta la stampa Blender all'avvio ("Server started — http://127.0.0.1:<porta>/mcp")."""
import json, sys, urllib.request


def _post(url, corpo, sess=None):
    h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if sess: h["Mcp-Session-Id"] = sess
    req = urllib.request.Request(url, data=json.dumps(corpo).encode(), headers=h, method="POST")
    with urllib.request.urlopen(req, timeout=600) as r:
        testo = r.read().decode("utf-8"); s = r.headers.get("Mcp-Session-Id") or sess
    if testo.lstrip().startswith("{"): return (json.loads(testo) if testo.strip() else None), s
    dati = [l[5:].strip() for l in testo.splitlines() if l.startswith("data:")]
    return (json.loads(dati[-1]) if dati else None), s


def sessione(porta):
    url = f"http://127.0.0.1:{porta}/mcp"
    _, s = _post(url, {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "giochi", "version": "1"}}})
    _post(url, {"jsonrpc": "2.0", "method": "notifications/initialized"}, s)
    return url, s


def chiama(url, s, metodo, params, i=[10]):
    i[0] += 1
    r, _ = _post(url, {"jsonrpc": "2.0", "id": i[0], "method": metodo, "params": params}, s)
    return r


if __name__ == "__main__":
    porta, cmd = sys.argv[1], sys.argv[2]
    url, s = sessione(porta)
    if cmd == "list":
        filtro = sys.argv[3] if len(sys.argv) > 3 else ""
        cur, nomi = None, []
        while True:
            r = chiama(url, s, "tools/list", {"cursor": cur} if cur else {})["result"]
            nomi += [t["name"] for t in r["tools"]]
            cur = r.get("nextCursor")
            if not cur: break
        print(len(nomi)); print("\n".join(n for n in nomi if filtro in n))
    elif cmd == "load":
        print(json.dumps(chiama(url, s, "tools/call", {"name": "load_skill", "arguments": {"skill_name": sys.argv[3]}}), indent=1)[:3000])
    elif cmd == "call":
        args = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
        print(json.dumps(chiama(url, s, "tools/call", {"name": sys.argv[3], "arguments": args}), indent=1, ensure_ascii=False)[:6000])
    elif cmd == "schema":
        cur = None
        while True:
            r = chiama(url, s, "tools/list", {"cursor": cur} if cur else {})["result"]
            for t in r["tools"]:
                if t["name"] == sys.argv[3]: print(json.dumps(t, indent=1)[:4000])
            cur = r.get("nextCursor")
            if not cur: break
