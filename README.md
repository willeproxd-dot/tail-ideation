# tail-ideation

**[English](#english) · [Castellano](#castellano)**

Skill para Claude que genera **conceptos distintos** a las ideas "de la media" que daría cualquier IA (no necesariamente mejores). Incluye una campana que **mide** cuánto se ha alejado cada idea de lo típico.

![Ejemplo de campana](assets/example.png)

---

## Castellano

Los LLM alineados sufren *mode collapse*: devuelven siempre las ideas más típicas, y distintos modelos devuelven casi las mismas. Esta skill aplica un procedimiento basado en investigación científica:

1. **Encuadre** con 1–3 restricciones concretas
2. **Mapear la media**: listar y prohibir las ideas obvias
3. **Muestreo verbalizado**: rondas de 5 ideas con probabilidad estimada; solo se quedan las de p < 0,10 (Verbalized Sampling, Zhang et al. 2025)
4. **Variar la fuente**: personas corrientes diversas, transferencia de dominio, estímulos concretos
5. **Más audaz y todo distinto** (Meincke, Mollick y Terwiesch 2024)
6. **Reparar la utilidad**: novedad y utilidad se puntúan por separado
7. **Entregar** 3–7 ideas con su distancia respecto a la media
8. **Campana medida**: el script calcula la distancia de cada idea a las típicas, por significado (juez ciego o embeddings) o, si no hay otra opción, por palabras, y la expresa en σ de lo que varían las ideas típicas entre sí. No usa la p del modelo para colocarla.

La evidencia, con citas y qué pasos son inferencia, está en [`references/evidence.md`](references/evidence.md).

### ¿Funciona? Prueba A/B

3 temas (ascensor para turistas, panadería para hablar con desconocidos, despertador sin electricidad). Para cada uno: 10 ideas típicas de un modelo nuevo, 5 ideas con *"dame 5 ideas originales"* (A) y 5 con la skill (B). Un **juez ciego** puntuó el parecido de mecanismo de todos los pares sin saber de dónde salía cada idea.

| | Prompt simple (A) | Skill (B) |
|---|---|---|
| Ideas casi copia de una típica (juez ≥ 7/10) | **10/15** | **3/15** |
| Ideas en la cola (≥ 1,6σ) | 0/15 | 4/15 |
| Distancia media a lo típico (juez) | −1,9σ | +0,1σ |
| Distancia media a lo típico (palabras) | −2,3σ | −0,2σ |

![A/B ascensor](assets/example-ab.png)

Límites: 3 temas, una ejecución por grupo, juez y generadores de la misma familia de modelos. Solo mide si las ideas son **distintas**, no si son mejores. Datos y script: [`tests/ab-2026-12/`](tests/ab-2026-12/).

### Instalación

**Claude.ai / app:** descarga `tail-ideation.skill` desde [`dist/tail-ideation.skill`](https://github.com/willeproxd-dot/tail-ideation/raw/main/dist/tail-ideation.skill) y súbelo en Ajustes → Capacidades → Skills.

**Claude Code:**
```bash
git clone https://github.com/willeproxd-dot/tail-ideation ~/.claude/skills/tail-ideation
```

### Uso
Pide ideas "originales", "no típicas" o "fuera de la caja", o di que las ideas suenan genéricas.

La campana también funciona sola (solo librería estándar de Python):
```bash
python scripts/bell_curve.py assets/example-dropout.json campana.svg
```

---

## English

Aligned LLMs suffer from *mode collapse*: they return the most typical ideas, and different models return nearly the same ones. This skill forces generation from the tails without losing usefulness:

1. **Frame** the task with 1–3 concrete constraints
2. **Map the mean**: list the obvious ideas and ban them
3. **Verbalized sampling**: rounds of 5 ideas with estimated probabilities; keep only p < 0.10
4. **Vary the source**: diverse ordinary personas, domain transfer, forced concrete stimuli
5. **Bolder and all different**
6. **Repair usefulness**: score novelty and usefulness separately
7. **Deliver** 3–7 ideas with their distance from the mean
8. **Measured bell curve**: distance from the typical ideas by meaning (blind LLM judge or embeddings) or, as a fallback, by vocabulary, in σ of how much typical ideas differ among themselves

**A/B test** (3 topics, blind judge): near-copies of a typical idea dropped from 10/15 with a plain "give me original ideas" prompt to 3/15 with the skill; ideas in the tail rose from 0/15 to 4/15. Small sample, see `tests/ab-2026-12/`.

The skill's instructions are in Spanish; Claude follows them in any language and answers in yours.

**Install:** download `tail-ideation.skill` from [`dist/tail-ideation.skill`](https://github.com/willeproxd-dot/tail-ideation/raw/main/dist/tail-ideation.skill) and upload it in Settings → Capabilities → Skills, or clone it into `~/.claude/skills/` for Claude Code.

---

**Límites / Limits:** the blind judge is the same model family as the generator; the vocabulary fallback measures words, not meaning; the model's p is only an estimate. The goal is *different* ideas, not *better* ones. Most cited studies use one model and one domain. See `references/evidence.md`.

## Licencia / License
MIT
