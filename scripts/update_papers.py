#!/usr/bin/env python3
"""Genera las tres tarjetas científicas del día desde arXiv (sin clave).

- Elige 3 papers recientes de áreas distintas (rotando por fecha).
- Traduce título y resumen al español intentando primero Google
  Translate (deep-translator, sin clave; son solo 3 papers al día) y,
  si Google falla o bloquea por exceso de peticiones, cae a Argos
  Translate offline (ctranslate2 + sentencepiece, gratuito y sin
  clave). Si todo falla, deja el inglés como respaldo y nunca se
  detiene.
- Escribe data/today.json, data/archive/<fecha>.json y data/archive.json.
Los textos de los desplegables se construyen desde el resumen oficial
del paper: qué han descubierto (inicio), cómo llegaron ahí (método) y
para qué sirve (cierre/aplicaciones), en español llano.
"""
import json, os, re, sys, time, urllib.parse, urllib.request, zipfile
import xml.etree.ElementTree as ET
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
UA = {"User-Agent": "tres-papers-al-dia/1.0 (github.com/cienciaentres)"}
NS = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}

# Áreas variadas y entendibles; rotan cada día para dar variedad.
AREAS = [
    ("astro-ph.EP", "Espacio y planetas", "Space and planets"), ("q-bio.NC", "Cerebro y vida", "Brain and life"),
    ("physics.ao-ph", "Clima y atmósfera", "Climate and atmosphere"), ("cs.AI", "Inteligencia artificial", "Artificial intelligence"),
    ("cond-mat.mtrl-sci", "Materiales", "Materials"), ("q-bio.PE", "Naturaleza y evolución", "Nature and evolution"),
    ("astro-ph.GA", "Galaxias", "Galaxies"), ("physics.med-ph", "Salud y medicina", "Health and medicine"),
    ("cs.RO", "Robótica", "Robotics"), ("physics.flu-dyn", "Física de cada día", "Everyday physics"),
    ("q-bio.BM", "Moléculas de la vida", "Molecules of life"), ("eess.SP", "Señales y sonido", "Signals and sound"),
]

# --- Traducción: Google primero, Argos offline de respaldo ---
# (mismo enfoque offline probado en tu-guia-ia)
ARGOS_MODEL_URL = "https://argos-net.com/v1/translate-en_es-1_0.argosmodel"
MODEL_DIR = Path(os.environ.get(
    "ARGOS_MODEL_DIR",
    Path.home() / ".cache" / "tu-guia-ia" / "translate-en_es"))

class Translator:
    def __init__(self):
        self.ok = False          # Argos listo (se carga solo si hace falta)
        self._argos_tried = False
        self.google_ok = True    # se apaga si Google bloquea/falla
        self._google = None
        self.stats = {"google": 0, "argos": 0, "sin_traducir": 0}
        try:
            from deep_translator import GoogleTranslator
            self._google = GoogleTranslator(source="en", target="es")
        except Exception as e:
            self.google_ok = False
            print(f"[aviso] sin Google Translate: {e}", file=sys.stderr)
        self._mymemory = None
        try:
            from deep_translator import MyMemoryTranslator
            self._mymemory = MyMemoryTranslator(source="en-GB",
                                                 target="es-ES")
        except Exception:
            pass

    def _load_argos(self):
        if self._argos_tried:
            return self.ok
        self._argos_tried = True
        try:
            import ctranslate2, sentencepiece as spm
            self._ensure_model()
            inner = next(MODEL_DIR.glob("*/model")).parent
            self.sp = spm.SentencePieceProcessor(
                model_file=str(inner / "sentencepiece.model"))
            self.tr = ctranslate2.Translator(
                str(inner / "model"), device="cpu", inter_threads=1)
            self.ok = True
        except Exception as e:
            print(f"[aviso] sin traducción offline: {e}", file=sys.stderr)
        return self.ok

    def _google_es(self, text):
        """Google Translate; None si falla/bloquea (y se apaga para
        el resto de la ejecución, para no insistir contra un bloqueo)."""
        if not self.google_ok or self._google is None:
            return None
        try:
            # GoogleTranslator admite ~5000 caracteres por petición.
            chunks, cur = [], ""
            for s in sentences(text) or [text]:
                if len(cur) + len(s) + 1 > 4500 and cur:
                    chunks.append(cur); cur = s
                else:
                    cur = f"{cur} {s}".strip()
            if cur:
                chunks.append(cur)
            out = []
            for c in chunks:
                out.append(self._google.translate(c))
                time.sleep(0.5)  # pausa breve: pocas peticiones, sin prisa
            res = " ".join(x.strip() for x in out if x and x.strip())
            if res:
                self.stats["google"] += 1
                return res
            raise ValueError("respuesta vacía de Google")
        except Exception as e:
            self.google_ok = False
            print(f"[aviso] Google Translate falló ({e}); "
                  "sigo con Argos offline.", file=sys.stderr)
            return None

    def _ensure_model(self):
        if list(MODEL_DIR.glob("*/model/model.bin")):
            return
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        zpath = MODEL_DIR / "model.argosmodel"
        req = urllib.request.Request(ARGOS_MODEL_URL, headers=UA)
        with urllib.request.urlopen(req, timeout=120) as r, open(zpath, "wb") as f:
            f.write(r.read())
        with zipfile.ZipFile(zpath) as z:
            z.extractall(MODEL_DIR)
        zpath.unlink(missing_ok=True)

    def _one(self, text):
        toks = self.sp.encode(text, out_type=str)
        out = self.tr.translate_batch([toks], beam_size=4)[0].hypotheses[0]
        return self.sp.decode(out).strip()

    def _mymemory_es(self, text):
        """MyMemory (gratuito) como tercer respaldo; None si falla."""
        if self._mymemory is None or len(text) > 450:
            return None
        try:
            res = self._mymemory.translate(text)
            if res and res.strip() and res.strip() != text:
                return res.strip()
        except Exception:
            pass
        return None

    def es(self, text):
        text = clean(" ".join((text or "").split()))
        if not text:
            return text
        res = self._google_es(text)      # 1º Google
        if res and res != text:
            return res
        if self._load_argos():           # 2º Argos offline
            try:
                res = self._one(text)
                if res == text and ": " in text:  # títulos con dos puntos
                    a, b = text.split(": ", 1)
                    res = f"{self._one(a)}: {self._one(b)}"
                if res == text and len(text) > 40:  # reintento por frases
                    res = " ".join(self._one(x)
                                   for x in sentences(text)) or text
                if res and res != text:
                    self.stats["argos"] += 1
                    return res
            except Exception:
                pass
        # 3º MyMemory y 4º reintento de Google tras una espera:
        # que ningún título salga en inglés sin haberlo intentado todo.
        res = self._mymemory_es(text)
        if res:
            return res
        # Por frases con MyMemory: una frase suelta a veces sí se
        # traduce aunque el texto entero haya fallado en todo.
        partes = sentences(text) or [text]
        if len(partes) > 1 or len(text) > 120:
            trozos = []
            for parte in partes:
                trozo = self._mymemory_es(parte)
                if not trozo and len(parte) > 120:
                    mitad = len(parte) // 2
                    corte = parte.rfind(", ", 0, mitad + 40)
                    if corte > 40:
                        a = self._mymemory_es(parte[:corte + 1])
                        b = self._mymemory_es(parte[corte + 2:])
                        trozo = f"{a} {b}" if a and b else None
                trozos.append(trozo or parte)
            res = " ".join(trozos)
            if res != text:
                return res
        time.sleep(3)
        self.google_ok = True
        res = self._google_es(text)
        if res and res != text:
            return res
        self.stats["sin_traducir"] += 1
        return text

def clean(text):
    # Quita LaTeX de los resúmenes de arXiv ($...$, \\sim, etc.)
    text = re.sub(r"\$([^$]*)\$", lambda m: re.sub(
        r"\\[a-zA-Z]+", " ", m.group(1)).replace("{", "").replace("}", ""), text)
    text = re.sub(r"\\[a-zA-Z]+", " ", text)
    return " ".join(text.replace("$", "").split())

def fetch_area(cat, n=12):
    q = urllib.parse.urlencode({
        "search_query": f"cat:{cat}", "start": 0, "max_results": n,
        "sortBy": "submittedDate", "sortOrder": "descending"})
    req = urllib.request.Request(
        f"https://export.arxiv.org/api/query?{q}", headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        root = ET.fromstring(r.read())
    papers = []
    for e in root.findall("a:entry", NS):
        title = " ".join(e.findtext("a:title", "", NS).split())
        summary = " ".join(e.findtext("a:summary", "", NS).split())
        url = e.findtext("a:id", "", NS).strip()
        authors = [a.findtext("a:name", "", NS)
                   for a in e.findall("a:author", NS)]
        prim = e.find("arxiv:primary_category", NS)
        primary = prim.get("term", "") if prim is not None else ""
        published = e.findtext("a:published", "", NS)[:10]
        # Filtros de legibilidad: resumen con sustancia, título no kilométrico.
        if (len(summary) >= 450 and 25 <= len(title) <= 140 and url
                and primary == cat and summary.count("$") <= 6):
            papers.append(dict(title=title, summary=summary, url=url,
                               authors=authors[:4], published=published))
    return papers

def sentences(text):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", text)
    return [p.strip() for p in parts if len(p.strip()) > 30]

METHOD_WORDS = ("we use", "we present", "we propose", "we show", "we develop",
                "we model", "we measure", "we perform", "we introduce",
                "using", "based on", "experiment", "simulation", "data from",
                "observations", "we find", "we demonstrate", "we report")
USE_WORDS = ("may", "could", "potential", "application", "implication",
             "future", "enable", "important for", "suggest", "highlight",
             "open", "provide", "useful", "advance")

# Frases de relleno de los resúmenes que nunca deben salir como
# parte de una ficha: enlaces, página del proyecto, código
# disponible, agradecimientos o correos (en inglés y en español).
# Pasó el 2026-12-21: «para qué sirve» salió como «Página del
# proyecto: https://…» porque el resumen terminaba así.
BASURA = re.compile(
    r"https?://|www\.|\b[\w.+-]+@[\w-]+\.[\w.]+\b|"
    r"project (page|website|site)|página del proyecto|"
    r"code (is |will be )?(available|released)|"
    r"código (disponible|en)|source code|github\.io|github\.com|"
    r"acknowledg|agradec|we thank|funding|financiado por|"
    r"available at|disponible en|supplementary material|"
    r"material suplementario|correspondence|corresponding author",
    re.IGNORECASE)

def es_basura(frase):
    return bool(BASURA.search(frase or ""))

# La ventanita tiene letra fija y un hueco fijo: cada parte debe
# caber entera sin encoger la letra, sin recortar en pantalla y
# sin scroll interno. El caso más justo es el móvil (forma 3:
# ventanita a ficha entera, 15px, unas 7 líneas de ~38 caracteres
# en un cuadrado de 214px), así que cada parte se limita a 240
# caracteres, recortando por frases completas (y si una sola frase
# se pasa, por la última coma o punto y coma que quepa).
MAX_PARTE = 240

def acortar(text, limite=MAX_PARTE):
    text = " ".join((text or "").split())
    if len(text) <= limite:
        return text
    frases = [x.strip() for x in re.split(r"(?<=[.!?])\s+", text) if x.strip()]
    out = ""
    for f in frases:
        cand = f"{out} {f}".strip()
        if len(cand) <= limite:
            out = cand
        else:
            break
    if out:
        return out
    # Una sola frase demasiado larga: cortar por la última pausa
    # (coma, punto y coma, dos puntos o raya) que quepa, sin romper
    # palabras; si no hay pausa útil, por palabra con puntos suspensivos.
    corte = text[:limite]
    for sep in ("; ", ", ", ": ", " — ", " – "):
        i = corte.rfind(sep)
        if i >= limite * 0.55:
            return corte[:i].rstrip(" ,;:—–") + "."
    i = corte.rfind(" ")
    return (corte[:i] if i > 0 else corte).rstrip(" ,;:") + "…"

def build_card(paper, area_label, tr, area_en=""):
    # Fuera enlaces, página del proyecto, código, agradecimientos
    # y correos antes de elegir las frases de cada parte.
    s = [x for x in sentences(paper["summary"]) if not es_basura(x)]
    if len(s) < 3:
        s = s + [x for x in sentences(paper["summary"])
                 if not es_basura(x)] or [paper["summary"]]
    discovered = " ".join(s[:2])
    method = next((x for x in s[1:] if any(w in x.lower()
                   for w in METHOD_WORDS)), s[len(s) // 2])
    useful = next((x for x in reversed(s) if any(w in x.lower()
                   for w in USE_WORDS)), s[-1])
    return {
        "area": area_label,
        "area_en": area_en,
        "title_en": paper["title"],
        "title_es": tr.es(paper["title"]),
        "title_original": paper["title"],
        "authors": paper["authors"],
        "published": paper["published"],
        "que_han_descubierto": acortar(tr.es(discovered)),
        "como_llegaron_ahi": acortar(tr.es(method)),
        "para_que_sirve": acortar(tr.es(useful)),
        # Inglés llano: el paper ya viene en inglés, solo se
        # limpia y se acorta al mismo límite que el español.
        "que_han_descubierto_en": acortar(clean(discovered)),
        "como_llegaron_ahi_en": acortar(clean(method)),
        "para_que_sirve_en": acortar(clean(useful)),
        "source_name": "arXiv",
        "source_url": paper["url"],
    }

def main():
    today = date.today()
    seed = today.toordinal()
    chosen, used_urls = [], set()
    # Tres áreas distintas según el día; si una falla, se prueba la siguiente.
    order = [AREAS[(seed + i * 4) % len(AREAS)] for i in range(len(AREAS))]
    tr = Translator()
    for cat, label, label_en in order:
        if len(chosen) >= 3:
            break
        try:
            papers = fetch_area(cat)
        except Exception as e:
            print(f"[aviso] {cat}: {e}", file=sys.stderr)
            continue
        for p in papers:
            if p["url"] not in used_urls:
                used_urls.add(p["url"])
                chosen.append(build_card(p, label, tr, label_en))
                break
    if len(chosen) < 3:
        print(f"ERROR: solo {len(chosen)} papers; no se toca nada.",
              file=sys.stderr)
        return 1
    payload = {
        "date": today.isoformat(),
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "papers": chosen,
    }
    (DATA / "archive").mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    (DATA / "today.json").write_text(text, encoding="utf-8")
    (DATA / "archive" / f"{today.isoformat()}.json").write_text(
        text, encoding="utf-8")
    dates = sorted((p.stem for p in (DATA / "archive").glob("*.json")),
                   reverse=True)
    (DATA / "archive.json").write_text(
        json.dumps({"dates": dates}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    from xml.sax.saxutils import escape as _esc
    _items = "".join(
        f"<item><title>{_esc(c.get('title_es',''))}</title>"
        f"<link>{_esc(c.get('url',''))}</link>"
        f"<description>{_esc(c.get('summary_es') or c.get('descubierto',''))}</description>"
        f"<guid>{_esc(c.get('url',''))}</guid></item>\n" for c in chosen)
    (DATA / "feed.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0"><channel><title>Ciencia en tres</title>'
        '<link>https://cienciaentres.github.io/tres-papers-al-dia/</link>'
        '<description>Tres papers al día en español llano</description>\n'
        + _items + "</channel></rss>\n", encoding="utf-8")
    _items_en = "".join(
        f"<item><title>{_esc(c.get('title_en',''))}</title>"
        f"<link>{_esc(c.get('source_url',''))}</link>"
        f"<description>{_esc(c.get('que_han_descubierto_en',''))}</description>"
        f"<guid>{_esc(c.get('source_url',''))}</guid></item>\n" for c in chosen)
    (DATA / "feed-en.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0"><channel><title>Science in Three</title>'
        '<link>https://cienciaentres.github.io/tres-papers-al-dia/</link>'
        '<description>Three discoveries every morning, in plain English</description>\n'
        + _items_en + "</channel></rss>\n", encoding="utf-8")
    print(f"Traducción: Google {tr.stats['google']}, "
          f"Argos {tr.stats['argos']}, "
          f"sin traducir {tr.stats['sin_traducir']}")
    print(f"OK {today}: " + " | ".join(c["title_es"][:60] for c in chosen))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
