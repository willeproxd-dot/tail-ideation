---
name: tail-ideation
description: Generate concepts that are clearly different from the typical "average" ideas any LLM would give (anti mode-collapse), not better ones, with a research-inspired procedure (angles first, over-generate, pick the most spread-out ideas, verbalized sampling) and a bell-curve chart that measures, with a blind judge, how far each idea is from the typical ones. Tested on 20 topics: ideas resemble the typical ones much less (8.3 to 5.0 out of 10) but are judged somewhat less useful (4.0 to 3.5 out of 5). Use for original, non-obvious, out-of-the-box ideas, names or brainstorming, or when ideas feel generic or AI-like. También en castellano: ideas distintas, originales, fuera de la caja, que no sean lo de siempre.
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

### 0. Preguntar antes de proponer
Si el usuario está presente, hazle **2–3 preguntas cortas** antes de generar: para qué lo
quiere, qué restricción real tiene y qué ideas se le han ocurrido ya (esas cuentan como
"media" en el paso 2). Si no está o tiene prisa, supón lo razonable y dilo en una línea.
Preguntar mejora la calidad y conserva la diversidad y la autoría en estudios con personas.

### 1. Encuadre (breve)
Fija: qué concepto se busca, para quién, y 1–3 **restricciones concretas**
(material, público, presupuesto, una palabra obligatoria...). Restricciones moderadas
aumentan la creatividad; demasiadas la hunden. Si el usuario no da ninguna, añade una tú
y dila.

### 2. Mapear la media (y prohibirla)
Escribe la lista de las **8–10 ideas más obvias** que daría cualquier persona o IA para
este encargo, más las que haya dado el usuario. Es el "centro de la campana". Quedan
**prohibidas**, también sus variantes superficiales (mismo mecanismo con otro nombre).

### 3. Ángulos primero (no ideas)
Escribe **6–8 ángulos** de una línea: el *mecanismo* o la *palanca* con la que se
resolvería el encargo, no la idea terminada. Para cada uno, piensa primero por qué no es
la media y después estima su **p** (probabilidad de que un LLM típico lo propusiera).
Quédate con los de **p < 0,10** que no compartan mecanismo entre sí ni con el paso 2.
Para variar los ángulos, alterna al menos dos palancas:
- **Personas diversas y corrientes**: una enfermera de noche, un pescador, un niño de 9 años…
- **Analogía de distancia media** (por defecto): un mecanismo de un campo vecino, no
  absurdo. Las lejanas, solo en modo "más raras".
- **Estímulo concreto forzado** o **combinación** de dos conceptos que no suelen ir juntos.

### 4. Generar de más
Desarrolla **3 ideas por ángulo** (unas 18–24 en total), cada una en **una frase de
25 palabras como mucho**, que diga **qué se hace y cómo funciona** en lenguaje llano
(sin nombres poéticos ni adornos). Aún no las pulas.

### 5. Prueba de realidad: filtrar, no arreglar
A cada candidata hazle tres preguntas, en tu cabeza:
1. **¿Quién lo hace y con qué medios?** Con recursos normales del usuario (o de quien
   lo encarga) y en semanas, no años.
2. **¿Resuelve el objetivo directamente**, no de rebote?
3. **¿Alguien lo usaría mañana** sin que haya que convencerle mucho?
Puntúa la **Utilidad de 1 a 5 con esas tres preguntas** y sé estricto: si falla una, no
pasa de 3. **Descarta todas las de Utilidad < 4. No las arregles**: arreglar una idea rara
suele devolverla a lo típico o dejarla a medias. Descarta también las que compartan
mecanismo con la media del paso 2.

### 6. Elegir las más separadas entre las supervivientes
1. **Deduplica por mecanismo.**
2. **Elige 5 con selección dispersa (MMR)** *solo entre las de Utilidad ≥ 4*: primero la más
   alejada de la media; después, en cada paso, la que más se diferencie de las ya elegidas
   y de la media.
3. Si sobreviven menos de 5, **vuelve al paso 3** con ángulos nuevos (no rebajes el listón).

(La v1.4 obligaba a tener ideas útiles arreglándolas; la v1.5 arreglaba solo las elegidas.
En la prueba de 20 temas las dos bajaron la utilidad de 4,1 a 3,3. La v1.6 filtra antes de
elegir y no arregla nada: subió la utilidad a 3,5 (+0,25 frente a v1.5, p = 0,005) con un
parecido con lo típico de 5,0 (frente a 4,65, diferencia no significativa). No llegó al
objetivo de utilidad 4 con parecido ≤ 4,6.)

Dial opcional: **"más raras"** (acepta Utilidad ≥ 3, analogías lejanas) o **"más útiles"**
(solo Utilidad 5).

### 7. Entrega
Presenta 3–7 ideas finales, ordenadas por novedad × utilidad. Para cada una:
- **Nombre + descripción breve**
- **Por qué no es la media** (de qué idea típica se aleja y cómo)
- **Novedad / Utilidad** y su **p estimada**
- **Primer paso para probarla**

Opcional, en una línea al final: "Ideas típicas descartadas: …" para que el usuario vea
el contraste. Si el usuario pide más, repite desde el paso 3 excluyendo todo lo anterior. Ofrece que el
usuario elija y combine: suele salir algo mejor que cualquier idea suelta.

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
   - **Juez ciego, vecino más cercano** (si tienes subagentes; recomendado):
     `python scripts/judge.py nn-prompt ideas.json 1 > p1.txt` y lo mismo con `2` (orden inverso).
     Pasa cada prompt a un subagente **nuevo** (mejor 2–3 de modelos distintos) y guarda
     cada respuesta como `resp_orden1_<juez>.txt` / `resp_orden2_<juez>.txt`. Después:
     `python scripts/judge.py nn-merge ideas.json resp_orden*_*.txt`. Para cada idea, el juez
     elige la típica más parecida, puntúa el parecido (0–10) y la utilidad (1–5); todo se
     promedia entre órdenes y jueces. El juez no sabe qué ideas son tuyas.
   - **Juez de pares** (antiguo, solo con pocas típicas): `judge.py prompt` / `judge.py merge`.
   - **Embeddings**: si `sentence-transformers` está instalado, el script los usa solo.
   - **Palabras** (último recurso): TF-IDF; mide vocabulario, no significado. Dilo.
   - Sin juez, añade a cada idea `"u"` (utilidad 1–5) estimada por ti; la imagen la marca "(est.)".
   - Cuantas más típicas, mejor referencia: si puedes, pide 10 a cada uno de 2–3 subagentes.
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
- **Pruebas principales (dic. 2026; 20 temas, 30 típicas de 3 modelos, 2 jueces ciegos, criterio fijado antes):**
  | | Parecido con lo típico (0–10) | Utilidad (1–5) |
  |---|---|---|
  | "Dame 5 ideas originales" | 8,3 | 4,0 |
  | v1.5 | 4,6 | 3,2 |
  | **v1.6 (esta)** | **5,0** | **3,5** |
  Sale de lo típico en 20 de 20 temas, pero las ideas distintas se juzgan algo menos útiles:
  hay un intercambio real que ninguna versión ha eliminado. Si el usuario quiere ideas
  útiles ya, díselo y usa el dial "más útiles". Ver `tests/ab-2026-12-v15/` y `-v16/`.
- Los jueces y los generadores son modelos de la misma empresa; no hay juez humano.
- La mayoría de estudios usan un modelo y un dominio y miden con embeddings o jueces IA.
- Pasos 1, 2, 5-reparación y la combinación concreta de palancas son inferencias a partir de
  la evidencia, no un método probado en bloque.
