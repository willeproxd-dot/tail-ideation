---
name: tail-ideation
description: Generate concepts that are different from the typical "average" ideas any LLM would give (anti mode-collapse), not necessarily better, with a procedure inspired by research (Verbalized Sampling, serial order effect, constraints, domain transfer) and a bell-curve chart that measures (by meaning, with a blind judge or embeddings) how far each idea is from the typical ones; A/B-tested on 8 topics against a plain prompt (fewer near-copies of typical ideas, at a modest usefulness cost). Use for original, non-obvious, out-of-the-box ideas, concepts, names or brainstorming, or when ideas feel generic or AI-like. También en castellano: ideas distintas, originales, fuera de la caja, que no sean lo de siempre.
---

# Tail Ideation: conceptos desde las colas de la distribución

Los LLM alineados tienden a la moda de la distribución (*mode collapse*): devuelven
siempre las ideas más típicas, y distintos modelos devuelven casi las mismas.
Esta skill fuerza a generar desde las **colas**: el objetivo es que las ideas sean
**distintas** a lo típico, no necesariamente mejores, sin caer en lo absurdo.
La evidencia de cada paso está en `references/evidence.md`.

## Principios

- **"Sé creativo" no basta.** Pedirlo apenas cambia el resultado; hace falta procedimiento.
- **Las primeras ideas son las típicas.** La originalidad sube con el orden: descarta el primer lote.
- **Originalidad ≠ ruido.** Lejos de la media no sirve si no funciona: novedad y utilidad se puntúan por separado.
- **Distancia con punto óptimo.** Dominios lejanos ayudan; absurdamente lejanos empeoran.
- **Evita lo que la evidencia dice que no sirve:** subir la temperatura (poca diversidad,
  peor calidad), imitar a genios famosos y darte feedback de "cuánto se parecen tus ideas"
  (fue de las peores estrategias medidas).
- **La diversidad se mide en el conjunto**, no idea a idea: una idea rara repetida con otro nombre no suma.

## Procedimiento

### 1. Encuadre (breve)
Fija: qué concepto se busca, para quién, y 1–3 **restricciones concretas**
(material, público, presupuesto, una palabra obligatoria...). Restricciones moderadas
aumentan la creatividad; demasiadas la hunden. Si el usuario no da ninguna, añade una tú
y dila.

### 2. Mapear la media (y prohibirla)
Escribe la lista de las **8–10 ideas más obvias** que daría cualquier persona o IA para
este encargo. Es el "centro de la campana". Quedan **prohibidas**, también sus variantes
superficiales (mismo mecanismo con otro nombre).

### 3. Muestreo verbalizado de las colas
Genera en rondas de 5 ideas, cada una con su **probabilidad estimada** de que un LLM
típico la propusiera para este encargo. Quédate solo con las de **p < 0,10**
(baja el umbral a 0,05 si aún salen típicas). Haz 2–4 rondas, cada una
pidiendo ideas distintas a todas las anteriores.

Formato interno:
```
<idea p="0.04">…</idea>
```

### 4. Variar la fuente de las ideas
En las rondas, alterna al menos dos de estas palancas:
- **Personas diversas y corrientes**: cómo lo resolvería una enfermera de noche, un
  pescador, un niño de 9 años, un técnico de ascensores... (mejor que personajes famosos).
- **Transferencia de dominio**: toma un mecanismo de un campo lejano (biología, logística,
  música, juegos, rituales...) y trasládalo. Distancia media-alta, no aleatoria.
- **Estímulo concreto forzado**: un sustantivo concreto al azar que la idea debe incorporar.
- **Combinación conceptual**: une dos conceptos que normalmente no van juntos.

### 5. Más audaz y todo distinto
Con la lista superviviente: (a) hazlas **más atrevidas**, (b) asegúrate de que **no hay
dos con el mismo mecanismo central**, (c) desarrolla cada una en 2–3 frases.
No te pongas puntuaciones numéricas de similitud a ti mismo durante este paso.

### 6. Reparar la utilidad sin volver a la media
Puntúa cada idea por separado: **Novedad (1–5)** y **Utilidad/viabilidad (1–5)**.
- Novedad alta + utilidad baja → intenta **reparar** la viabilidad conservando lo raro.
- Si al repararla se parece a una idea del paso 2 → descártala.
- Descarta lo que sea solo absurdo.
- **Equilibrio en la entrega:** al menos 2 de las ideas finales deben tener Utilidad ≥ 4.
  La prueba A/B mostró que la skill da ideas más distintas pero algo menos útiles
  (3,2 → 2,9 sobre 5). Con esta regla (v1.4) la utilidad se igualó a la del prompt simple
  (3,05 frente a 3,02), pero la reducción de copias solo fue significativa con uno de los dos
  jueces: se gana utilidad a costa de algo de distinción.
- Si el usuario prefiere, ajusta el dial: **"más raras"** (umbral p < 0,05, sin mínimo de
  utilidad) o **"más útiles"** (3 ideas con Utilidad ≥ 4).

### 7. Entrega
Presenta 3–7 ideas finales, ordenadas por novedad × utilidad. Para cada una:
- **Nombre + descripción breve**
- **Por qué no es la media** (de qué idea típica se aleja y cómo)
- **Novedad / Utilidad** y su **p estimada**
- **Primer paso para probarla**

Opcional, en una línea al final: "Ideas típicas descartadas: …" para que el usuario vea
el contraste. Si el usuario pide más, repite desde el paso 3 excluyendo todo lo anterior.

### 8. Campana: cuánto te has alejado de lo típico (medido)
Después de la lista, muestra una **campana de Gauss**. La posición de cada idea la
**calcula el script**, no la eliges tú: así la imagen puede salir mal y significa algo.
1. Escribe un `ideas.json` con **descripciones de una frase**:
   ```json
   {"title": "...",
    "typical": ["Nombre: de qué va", ...],
    "ideas": [{"name": "...", "desc": "de qué va", "p": 0.04}, ...]}
   ```
   Las `typical` (mínimo 4) se dibujan como rombos grises sobre el eje, apiladas si coinciden.
   Si tienes subagentes, pídeselas a uno **nuevo** con un prompt
   normal ("dame 10 ideas para…"); si no, usa las del paso 2.
2. **Mide por significado** si puedes (por orden de preferencia):
   - **Juez ciego** (si tienes subagentes): `python scripts/judge.py prompt ideas.json > prompt.txt`,
     pasa `prompt.txt` a un subagente nuevo, guarda su JSON en `respuesta.txt` y ejecuta
     `python scripts/judge.py merge ideas.json respuesta.txt`. El juez no sabe qué ideas son tuyas
     y puntúa a la vez el parecido de mecanismo y la **utilidad** (1–5) de todas, típicas incluidas.
   - **Embeddings**: si `sentence-transformers` está instalado, el script los usa solo.
   - **Palabras** (último recurso): TF-IDF; mide vocabulario, no significado. Dilo.
   - Sin juez, añade a cada idea `"u"` (utilidad 1–5) estimada por ti; la imagen la marca "(est.)".
3. Ejecuta `python scripts/bell_curve.py ideas.json campana.svg`. El subtítulo dice qué
   método se usó. Las típicas medidas entre sí forman la campana (media 0, σ 1); z ≥ 1,6σ = cola.
4. **Nota de cada idea (0–10)** = media geométrica de **Distinta** (10 × (1 − parecido con la
   típica más cercana); en modo palabras, 5 + 2,5·z) y **Útil** (utilidad pasada a 0–10). Una idea copia o absurda no puede
   sacar buena nota aunque la otra parte sea alta. Marcas: COPIA (parecido ≥ 7/10) y
   ABSURDA (utilidad ≤ 1,5). La imagen ordena las ideas por nota y compara su utilidad con la
   de las típicas. El script también imprime la tabla para pegarla en la respuesta.
5. Enseña la imagen en su sitio, debajo de la lista (PNG con `rsvg-convert`/`cairosvg`,
   o el SVG incrustado).
6. **Sé honesto con el resultado.** Si una idea cae cerca de lo típico, dilo y, si el
   usuario quiere, haz otra ronda del paso 3. No retoques descripciones para "subirla".

Sin forma de ejecutar código, no dibujes la campana: da solo la p y di que es una estimación.

## Ajustes

- **Modo rápido** (petición casual): pasos 2, 3 y 7 en una sola respuesta.
- **Modo profundo**: todas las rondas; si hay subagentes, usa varios con personas
  distintas y fusiona (aunque la evidencia sugiere que los roles importan más que el debate).
- Nombres, eslóganes o diseño visual: aplica igual; el "mecanismo central" es la metáfora o idea de fondo.

## Límites honestos
- Las probabilidades verbalizadas son estimaciones del modelo, no medidas reales; por eso la campana usa una medida externa.
- Prueba A/B (dic. 2026; 8 temas, 40 ideas por grupo, 2 jueces ciegos de modelos distintos):
  casi copias de una idea típica 14/40 → 3/40 (p = 0,001) y 7 de 8 temas mejor; a cambio,
  la utilidad media baja de 3,2 a 2,9 sobre 5 (p = 0,04). Ver `tests/ab-2026-12/`.
- Los jueces y los generadores son modelos de la misma empresa; no hay juez humano.
- La mayoría de estudios usan un modelo y un dominio y miden con embeddings o jueces IA.
- Pasos 1, 2, 5-reparación y la combinación concreta de palancas son inferencias a partir de
  la evidencia, no un método probado en bloque.
