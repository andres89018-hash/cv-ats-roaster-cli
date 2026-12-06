# cv-ats-roaster-cli

CLI offline en Python (0 dependencias externas) diseñada para juniors y estudiantes buscando su primer empleo. Audita tu CV frente a una oferta laboral (*Job Description*) para:
1. Calcular un **`ats_match_score` (0–100)**.
2. Detectar **keywords críticos** de la oferta que faltan en tu CV.
3. Identificar **bullets débiles** (sin verbo de acción fuerte o sin métrica/resultado numérico).
4. Generar un **prompt auditor estricto** (`cvroast prompt`) para reescribir bullets con impacto real **sin inventar experiencia**.

Keyword: `EMPLEO`

## Instalación

Requiere Python 3.9+ (solo biblioteca estándar).

```bash
pip install -e .
```

O sin instalar, ejecutando desde `src`:

```bash
PYTHONPATH=src python -m cvroast audit --cv examples/cv-junior.md --jd examples/oferta-backend.md
```

## Uso

### 1. Auditar CV contra una oferta (`audit`)

```bash
cvroast audit --cv examples/cv-junior.md --jd examples/oferta-backend.md
```

Con salida JSON y umbral mínimo para CI/scripts (`--fail-below`):

```bash
cvroast audit --cv examples/cv-junior.md --jd examples/oferta-backend.md --json --fail-below 70
```

Si `ats_match_score < fail-below`, el comando imprime el reporte y termina con código de salida `2`.

### 2. Generar prompt auditor anti-invención (`prompt`)

```bash
cvroast prompt --cv examples/cv-junior.md --jd examples/oferta-backend.md
```

Copia el prompt generado y pégalo en tu LLM favorito. Incluye reglas estrictas para mejorar redacción y estructura sin fabricar logros, métricas ni tecnologías falsas.

## Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Licencia

Apache License 2.0 — Copyright 2026 Andrés Valero. Ver [LICENSE](LICENSE).
