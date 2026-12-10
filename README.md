# tail-ideation

**[English](#english) · [Castellano](#castellano)**

Skill para Claude que genera **conceptos distintos** a las ideas "de la media" que daría cualquier IA (no necesariamente mejores). Incluye una campana que **mide** cuánto se ha alejado cada idea de lo típico.

![Ejemplo: semáforo para 2040, con notas](assets/example.png)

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
8. **Nota de 0 a 10 para cada idea**: media geométrica de *distinta* (lo lejos que está de la típica más parecida) y *útil* (utilidad puntuada por el juez ciego). Marca COPIA y ABSURDA.
9. **Campana medida**: el script calcula la distancia de cada idea a las típicas, por significado (juez ciego o embeddings) o, si no hay otra opción, por palabras, y la expresa en σ de lo que varían las ideas típicas entre sí. No usa la p del modelo para colocarla.

La evidencia, con citas y qué pasos son inferencia, está en [`references/evidence.md`](references/evidence.md).

### ¿Funciona? La prueba grande (v1.4 y v1.5, 20 temas)

20 temas nuevos. Para cada uno: **30 ideas típicas** (10 de cada uno de 3 modelos) y 5 ideas de cada grupo: *"dame 5 ideas originales"* (A), skill v1.4 y skill v1.5. **Dos jueces ciegos** (Haiku y Sonnet) buscaron, para cada idea, la típica más parecida y puntuaron el parecido (0–10) y la utilidad (1–5). Criterio fijado antes de generar ([`PREREG.md`](tests/ab-2026-12-v15/PREREG.md)): la v1.5 se parece menos a lo típico que A (p < 0,05) **y** su utilidad no baja más de 0,2.

| | Prompt simple (A) | Skill v1.4 | Skill v1.5 |
|---|---|---|---|
| Parecido con la típica más cercana (0–10) | 8,1 | **4,8** | **4,6** |
| Utilidad (1–5) | **4,1** | 3,3 | 3,3 |

- Distinción: la skill se parece mucho menos a lo típico en **20 de 20 temas** (p = 0,0001). Los dos jueces coinciden mucho (Spearman 0,91).
- Utilidad: baja **0,8 puntos** (p = 0,0001). El prompt simple da ideas tan útiles como las típicas (4,1 frente a 4,0), porque prácticamente son las típicas.
- v1.5 frente a v1.4: sin diferencia clara en ninguna de las dos (p = 0,31 y 0,67).

**Resultado: la v1.5 NO cumple el criterio.** Cumple el de distinción con mucho margen, pero no el de utilidad. Conclusión honesta: la skill hace muy bien lo que promete (**salir de lo típico**) y eso cuesta utilidad; ninguna versión ha conseguido evitarlo.

Desviación declarada: se llegó al límite de uso a mitad del juicio y se redujo el panel de 3 jueces × 2 órdenes a 2 jueces × 1 orden. Se decidió y anotó antes de calcular ningún resultado. Limitaciones: todos los modelos son de Anthropic y no hay juez humano.


#### v1.6: filtrar en vez de arreglar

Objetivo: utilidad ≥ 4,0 sin que el parecido suba de 4,6. Mismos 20 temas, típicas e ideas A y v1.5; 5 ideas nuevas de la v1.6 por tema; mismos 2 jueces ciegos ([`PREREG.md`](tests/ab-2026-12-v16/PREREG.md)).

| | Prompt simple | v1.5 | v1.6 |
|---|---|---|---|
| Parecido (0–10) | 8,3 | 4,65 | 5,0 |
| Utilidad (1–5) | 4,0 | 3,2 | **3,5** |

La v1.6 sube la utilidad +0,25 frente a la v1.5 (p = 0,005) con un parecido algo mayor (+0,4, no significativo). **No cumple el objetivo** (ni utilidad ≥ 4 ni parecido ≤ 4,6), pero es el mejor equilibrio probado y pasa a ser la versión por defecto. Las descripciones de v1.5 y v1.6 son más largas que las del prompt simple (25–26 frente a 18 palabras); si eso influye en el juez, sería a favor de la skill.

#### Pruebas anteriores (8 temas)


**8 temas** (ascensor para turistas, panadería para hablar con desconocidos, despertador sin electricidad, biblioteca para adolescentes, fin de exámenes sin dinero, paraguas para viento, compartir herramientas entre vecinos, podcast de ciencia para niños). En cada uno: 10 ideas típicas de un modelo nuevo, 5 con *"dame 5 ideas originales"* (A) y 5 con la skill (B). **Dos jueces ciegos** de modelos distintos puntuaron el parecido de mecanismo de todos los pares sin saber el origen de cada idea, y un tercero puntuó la **utilidad**.

Criterio fijado antes de mirar los datos: menos casi copias con p < 0,05 **y** que la utilidad no baje más de 0,5 puntos.

| | Prompt simple (A) | Skill (B) | p (permutación) |
|---|---|---|---|
| Casi copias de una típica (juez 1) | 14/40 | **3/40** | 0,001 |
| Casi copias de una típica (juez 2) | 11/40 | **2/40** | 0,005 |
| Ideas en la cola (juez 1 / juez 2) | 2/40 · 3/40 | **7/40 · 9/40** | — |
| Temas en que la skill se aleja más de lo típico | — | **7/8 · 6/8** | — |
| Utilidad media (1–5) | **3,23** | 2,85 | 0,04 |
| Ideas muy útiles (≥ 4) | **19/40** | 9/40 | — |

Acuerdo entre los dos jueces: Spearman 0,70.

**Conclusión:** la skill da ideas claramente **más distintas**. El precio es real: son algo **menos útiles** (−0,38 puntos, dentro del margen fijado, pero significativo). Desde la v1.3, el paso 6 pide que al menos 2 ideas finales tengan utilidad ≥ 4; esa regla aún no está probada.

#### v1.4: ¿arregla la regla de utilidad el coste?

Se repitió la prueba con la v1.4: mismos 8 temas, mismas típicas y mismas ideas del prompt simple, y 40 ideas nuevas de la skill. Dos jueces ciegos puntuaron parecido y utilidad. Criterio fijado antes: utilidad (B − A) ≥ −0,2 **y** menos copias con p < 0,05 en **los dos** jueces.

| | Prompt simple | Skill v1.4 | p |
|---|---|---|---|
| Utilidad media (juez 1 / juez 2) | 3,02 / 2,80 | **3,05 / 2,88** | 1,0 / 0,72 |
| Ideas muy útiles (≥ 4) | 11 / 4 | **12 / 10** | — |
| Casi copias (juez 1) | 13/40 | **5/40** | **0,04** |
| Casi copias (juez 2) | 9/40 | 4/40 | 0,15 |
| Parecido medio con la típica más cercana (B − A, juez 1 / juez 2) | — | **−1,2 / −1,1** | **0,02 / 0,01** |

**Resultado: la regla NO queda demostrada con el criterio fijado.** La utilidad se recupera del todo (antes −0,38; ahora +0,05), y las ideas siguen siendo más distintas en parecido medio con los dos jueces, pero la reducción de copias solo es significativa con un juez. Hay menos margen de distinción que en la v1.3 (3/40 copias → 5/40). Datos: [`tests/ab-2026-12-v14/`](tests/ab-2026-12-v14/).

![A/B ascensor](assets/example-ab.png)

**Límites:** 40 ideas por grupo y una ejecución por tema; los jueces y los generadores son modelos de la misma empresa y no hay juez humano. En los temas nuevos, un mismo subagente escribió las típicas y las del prompt simple, lo que puede hacer que A evite las típicas y favorezca a A. Solo se mide distinción y utilidad, no calidad global. Datos, prompts, respuestas de los jueces y script: [`tests/ab-2026-12/`](tests/ab-2026-12/) (`python tests/ab-2026-12/stats.py`).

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

**Main test** (20 topics, 30 typical ideas from 3 models per topic, two blind judges, pre-registered): with v1.6, similarity to the nearest typical idea dropped from 8.3 to 5.0 out of 10 (20 of 20 topics), while judged usefulness dropped from 4.0 to 3.5 out of 5. v1.6 improved usefulness over v1.5 (+0.25, p = 0.005) but did not reach the goal of 4.0. The skill is for getting away from typical ideas, at a usefulness cost. Judges and generators are all Anthropic models; no human judge. Data in `tests/ab-2026-12-v15/`.

The skill's instructions are in Spanish; Claude follows them in any language and answers in yours.

**Install:** download `tail-ideation.skill` from [`dist/tail-ideation.skill`](https://github.com/willeproxd-dot/tail-ideation/raw/main/dist/tail-ideation.skill) and upload it in Settings → Capabilities → Skills, or clone it into `~/.claude/skills/` for Claude Code.

---

**Límites / Limits:** the blind judge is the same model family as the generator; the vocabulary fallback measures words, not meaning; the model's p is only an estimate. The goal is *different* ideas, not *better* ones. Most cited studies use one model and one domain. See `references/evidence.md`.

## Licencia / License
MIT
