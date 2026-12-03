# tail-ideation

Skill para Claude (y otros agentes compatibles con `SKILL.md`) que genera **conceptos originales** evitando la media de la campana de Gauss y trabajando en las colas.

Los LLM alineados sufren *mode collapse*: devuelven siempre las ideas más típicas. Esta skill aplica un procedimiento basado en investigación científica:

1. **Encuadre** con 1–3 restricciones concretas
2. **Mapear la media**: listar y prohibir las ideas obvias
3. **Muestreo verbalizado**: rondas de 5 ideas con probabilidad estimada, quedarse con p < 0,10 (Verbalized Sampling, Zhang et al. 2025)
4. **Variar la fuente**: personas corrientes diversas, transferencia de dominio, estímulos concretos
5. **Más audaz y todo distinto**: cadena de pasos de Meincke, Mollick y Terwiesch (2024)
6. **Reparar la utilidad**: puntuar novedad y utilidad por separado
7. **Entregar** 3–7 ideas con su distancia respecto a la media
8. **Campana**: dibuja una campana de Gauss con cada idea según su probabilidad, para ver cuánto se ha alejado de la media

![Ejemplo de campana](assets/example.png)

```bash
python scripts/bell_curve.py assets/example.json campana.svg
```

La evidencia completa, con citas y qué pasos son inferencia, está en [`references/evidence.md`](references/evidence.md).

## Instalación

**Claude.ai**: descarga el repo como ZIP y súbelo en Ajustes → Capacidades → Skills.

**Claude Code**:
```bash
git clone https://github.com/willeproxd-dot/tail-ideation ~/.claude/skills/tail-ideation
```

## Uso
Pide ideas "originales", "no típicas" o "fuera de la caja", o di que las ideas suenan genéricas.

## Licencia
MIT
