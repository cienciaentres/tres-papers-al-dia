#!/usr/bin/env python3
"""Envía la newsletter diaria de «Ciencia en tres» por Buttondown (plan gratuito).

Seguro para lanzarlo una vez al día (y también si se repite):
- Lee data/today.json junto a este script, sea cual sea el directorio actual.
- No envía si las fichas no son de hoy (Europe/Madrid): nada de correos viejos.
- No duplica: comprueba data/last_sent.txt y, además, pregunta a Buttondown
  si ya existe un correo enviado/en cola con el asunto de hoy.
- Sin clave (BUTTONDOWN_API_KEY) no envía y lo dice, sin fallar el flujo.
- Si Buttondown rechaza el envío, sale con error para que se vea.

Uso de prueba sin enviar:  NEWSLETTER_DRY_RUN=1 python scripts/send_newsletter.py
"""
import datetime
import json
import os
import pathlib
import sys
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
API = "https://api.buttondown.com/v1/emails"
SITE = "https://cienciaentres.github.io/tres-papers-al-dia/"


def hoy_madrid() -> str:
    return datetime.datetime.now(ZoneInfo("Europe/Madrid")).date().isoformat()


def cuerpo(data: dict) -> str:
    lines = [f"# Ciencia en tres · {data['date']}\n",
             "Tres descubrimientos de hoy, en español llano.\n"]
    for p in data["papers"]:
        lines.append(f"## {p.get('title_es') or p.get('title_original', '')}\n")
        if p.get("area"):
            lines.append(f"*{p['area']}*\n")
        for etiqueta, campo in (("Qué han descubierto", "que_han_descubierto"),
                                ("Cómo llegaron ahí", "como_llegaron_ahi"),
                                ("Para qué sirve", "para_que_sirve")):
            texto = (p.get(campo) or "").strip()
            if texto:
                lines.append(f"**{etiqueta}.** {texto}\n")
        url = p.get("source_url") or p.get("url") or ""
        if url:
            lines.append(f"[Fuente original]({url})\n")
    lines.append(f"\nMás en {SITE}")
    return "\n".join(lines)


def ya_en_buttondown(key: str, subject: str) -> bool:
    """True si Buttondown ya tiene el correo de hoy enviado o en cola."""
    query = urllib.parse.urlencode({"subject": subject})
    req = urllib.request.Request(
        f"{API}?{query}",
        headers={"Authorization": f"Token {key}"}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            payload = json.loads(r.read().decode("utf-8"))
    except Exception as e:  # si no se puede comprobar, manda last_sent.txt
        print(f"No pude comprobar duplicados en Buttondown ({e}); sigo con last_sent.txt")
        return False
    results = payload.get("results", payload if isinstance(payload, list) else [])
    for email in results:
        if email.get("subject") == subject and email.get("status") not in ("draft", "paused"):
            return True
    return False


def main() -> int:
    data = json.loads((DATA / "today.json").read_text(encoding="utf-8"))
    fecha = data.get("date", "")
    if fecha != hoy_madrid():
        print(f"Las fichas son de {fecha or 'fecha desconocida'}, no de hoy; no se envía newsletter vieja.")
        return 0
    if len(data.get("papers", [])) != 3:
        print("today.json no trae tres papers; no se envía.")
        return 1

    subject = f"Ciencia en tres · {fecha}"
    body = cuerpo(data)

    if os.environ.get("NEWSLETTER_DRY_RUN") == "1":
        print(f"[prueba, no se envía] Asunto: {subject}\n")
        print(body)
        return 0

    sent = DATA / "last_sent.txt"
    if sent.exists() and sent.read_text(encoding="utf-8").strip() == fecha:
        print("Ya enviada hoy (last_sent.txt).")
        return 0

    key = os.environ.get("BUTTONDOWN_API_KEY", "").strip()
    if not key:
        print("Sin clave BUTTONDOWN_API_KEY, no se envía. "
              "Hay que guardarla en GitHub Secrets del repo.")
        return 0

    if ya_en_buttondown(key, subject):
        print("Ya enviada hoy (consta en Buttondown).")
        sent.write_text(fecha, encoding="utf-8")
        return 0

    payload = json.dumps({
        "subject": subject,
        "body": body,
        "status": "about_to_send",
    }).encode("utf-8")
    req = urllib.request.Request(
        API, data=payload, method="POST",
        headers={"Authorization": f"Token {key}",
                 "Content-Type": "application/json",
                 "X-Buttondown-Live-Dangerously": "true"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            status = r.status
            r.read()
    except urllib.error.HTTPError as e:
        print("Buttondown dice:", e.code, e.read().decode("utf-8", "replace")[:500])
        return 1
    except Exception as e:
        print("Fallo al enviar la newsletter:", e)
        return 1

    sent.write_text(fecha, encoding="utf-8")
    print("Newsletter enviada", status, subject)
    return 0


if __name__ == "__main__":
    sys.exit(main())
