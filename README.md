# tail-ideation

**[English](#english) · [Castellano](#castellano)**

Skill para Claude que genera **conceptos originales** desde las colas de la campana de Gauss, en vez de las ideas "de la media" que daría cualquier IA. Incluye una campana que muestra cuánto se ha alejado cada idea.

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
8. **Campana**: cada idea colocada según su p (z = Φ⁻¹(1 − p/2))

La evidencia, con citas y qué pasos son inferencia, está en [`references/evidence.md`](references/evidence.md).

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
8. **Bell curve chart** placing each idea by its p

The skill's instructions are in Spanish; Claude follows them in any language and answers in yours.

**Install:** download `tail-ideation.skill` from [`dist/tail-ideation.skill`](https://github.com/willeproxd-dot/tail-ideation/raw/main/dist/tail-ideation.skill) and upload it in Settings → Capabilities → Skills, or clone it into `~/.claude/skills/` for Claude Code.

---

**Límites / Limits:** p is the model's own estimate, not a measurement. Most cited studies use one model and one domain. See `references/evidence.md`.

## Licencia / License
MIT
