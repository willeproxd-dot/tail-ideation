# Prueba v1.6 — criterio fijado ANTES de generar (10 dic 2026, 17:30)

Objetivo del usuario: subir la utilidad a >= 4,0 sin que el parecido con lo típico suba de 4,6.

Diseño
- Mismos 20 temas y mismas 30 típicas que la prueba v1.5 (tests/ab-2026-12-v15).
- Grupos en el mismo juicio: A (mismas ideas del prompt simple), B15 (mismas ideas v1.5), B16 (nuevas, skill v1.6, Sonnet, pasos 1-7, sin usuario).
- Juez: vecino más cercano (judge.py nn), Haiku y Sonnet, orden 1 (mismo panel que el análisis principal de v1.5).
- Los generadores de B16 no usan subagentes ni ven a los jueces.

Criterio de éxito (los dos, medias de los 2 jueces sobre 20 temas):
1. Utilidad(B16) >= 4,0
2. Parecido(B16) <= 4,6
Se informa también B16 vs A y B16 vs B15 (Wilcoxon emparejado por tema) y la longitud media de las descripciones por grupo (sesgo de longitud).
