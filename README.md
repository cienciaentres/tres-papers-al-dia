# Tres papers al día 📚

Tres descubrimientos científicos al día, en español llano, en tres tarjetas
con tres desplegables: **qué han descubierto**, **cómo llegaron ahí** y
**para qué sirve**. La fuente original (arXiv) va pequeñita al pie de
cada tarjeta, y hay histórico por fechas.

## Cómo funciona solo

- `scripts/update_papers.py` elige cada día 3 papers recientes de arXiv
  de áreas distintas (espacio, cerebro, clima, IA, materiales…), traduce
  título y resumen al español con Argos Translate **offline** (gratis,
  sin clave) y escribe `data/today.json` + `data/archive/<fecha>.json`.
- `.github/workflows/update-papers.yml` lo ejecuta cada mañana en
  GitHub Actions y guarda los datos nuevos. Ese commit diario también
  evita que GitHub desactive el cron por 60 días sin actividad.
- `index.html` es la web: muy ligera, sin dependencias, ámbar/naranja/crema.
  Se publica gratis con GitHub Pages (Settings → Pages → Deploy from a
  branch → `main` / raíz).

## Ejecutar a mano

```bash
pip install "ctranslate2>=4,<5" "sentencepiece>=0.2,<0.3"
python scripts/update_papers.py
```

Sin el traductor instalado también funciona: deja el texto en inglés
como respaldo en vez de fallar.
