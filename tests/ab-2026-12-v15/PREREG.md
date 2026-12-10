# Prueba v1.5 — criterio fijado ANTES de generar ideas (10 dic 2026)

Diseño
- 20 temas nuevos (topics.json). Nadie de este diseño los ha visto antes.
- Típicas: 30 por tema = 10 de cada uno de 3 modelos (Haiku, Sonnet, Opus) con un prompt normal.
- Grupos (5 ideas cada uno, mismo modelo generador, Sonnet):
  A = "dame 5 ideas originales"; B14 = skill v1.4 (pasos 1-7); B15 = skill v1.5 (pasos 1-7; paso 0 sin usuario).
- Juez: vecino más cercano (judge.py nn), 3 modelos (Haiku, Sonnet, Opus) x 2 órdenes = 6 respuestas por tema.
  Ciego: los jueces no saben qué ideas son de qué grupo; típicas e ideas mezcladas.
- Limitación conocida: todos los modelos son de Anthropic.

Métrica principal
- Parecido con la típica más cercana (0-10), media de las 6 respuestas, media por tema y grupo.
- Prueba: Wilcoxon de rangos con signo, emparejada por tema (n = 20), bilateral.

Criterio de éxito de la v1.5 (los dos):
1. Parecido(B15) < Parecido(A) con p < 0,05.
2. Utilidad(B15) - Utilidad(A) >= -0,2 (escala 1-5, media de jueces).
Secundario (se informa, no decide): B15 vs B14 en parecido y utilidad; B14 vs A; fiabilidad entre jueces (Spearman) y entre órdenes.

## Desviación declarada (10 dic 2026, 17:12, ANTES de ver ningún resultado)
Se alcanzó el límite de uso de la cuenta a mitad del juicio. Se reduce el panel a 2 jueces
(Haiku y Sonnet) y a 1 orden (orden 1). No se ha calculado ninguna métrica antes de esta
decisión. Las respuestas ya completas de Opus y del orden 2 se guardan y se informan aparte
como análisis secundario, sin cambiar el criterio principal.
