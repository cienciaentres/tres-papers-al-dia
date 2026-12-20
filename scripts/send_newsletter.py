import json, os, pathlib, urllib.request, urllib.error
key=os.environ.get("BUTTONDOWN_API_KEY","").strip()
if not key:
    print("Sin clave, no se envía"); raise SystemExit(0)
data=json.loads(pathlib.Path("data/today.json").read_text(encoding="utf-8"))
sent=pathlib.Path("data/last_sent.txt")
if sent.exists() and sent.read_text().strip()==data["date"]:
    print("Ya enviada hoy"); raise SystemExit(0)
lines=[f"# Ciencia en tres · {data['date']}\n"]
for p in data["papers"]:
    lines.append(f"## {p.get('title_es','')}\n")
    lines.append(f"*{p.get('area','')}*\n")
    lines.append((p.get('descubierto') or p.get('summary_es') or '')+"\n")
    lines.append(f"[Fuente original]({p.get('url','')})\n")
lines.append("\nMás en https://cienciaentres.github.io/tres-papers-al-dia/")
payload=json.dumps({"subject":f"Ciencia en tres · {data['date']}","body":"\n".join(lines),"status":"about_to_send"}).encode()
req=urllib.request.Request("https://api.buttondown.com/v1/emails",data=payload,headers={"Authorization":f"Token {key}","Content-Type":"application/json","X-Buttondown-Live-Dangerously":"true"},method="POST")
try:
    r=urllib.request.urlopen(req,timeout=30)
except urllib.error.HTTPError as e:
    print("Buttondown dice:",e.code,e.read().decode()[:500]); raise SystemExit(0)
with r:
    sent.write_text(data["date"])
    print("Newsletter enviada",r.status)
