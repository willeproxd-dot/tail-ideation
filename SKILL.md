---
name: tail-ideation
description: Generate concepts that are different from the typical "average" ideas any LLM would give (anti mode-collapse), not necessarily better, with a procedure inspired by research (Verbalized Sampling, serial order effect, constraints, domain transfer) and a bell-curve chart that measures how far each idea is from the typical ones. Use for original, non-obvious, out-of-the-box ideas, concepts, names or brainstorming, or when ideas feel generic or AI-like. También en castellano: ideas distintas, originales, fuera de la caja, que no sean lo de siempre.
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
**calcula el script**, no la eliges tú: así la imagen puede salir mal y, por tanto, significa algo.
1. Escribe un `ideas.json` con **descripciones de una frase** (sin ellas mide peor):
   ```json
   {"title": "...",
    "typical": ["idea típica + de qué va", ...],
    "ideas": [{"name": "...", "desc": "de qué va", "p": 0.04}, ...]}
   ```
   Las `typical` son las del paso 2 (mínimo 4). Si tienes subagentes, mejor pídeselas
   a uno nuevo con un prompt normal ("dame 10 ideas para…"), para que no las elijas tú.
2. Ejecuta `python scripts/bell_curve.py ideas.json campana.svg` (solo librería estándar).
   - Convierte cada texto en un vector (palabras y trigramas) y mide su distancia a la
     idea típica más parecida. Las típicas medidas entre sí forman la campana (media 0, σ 1).
   - z > 1,6σ = cola. La p que estimaste se muestra al lado solo como contraste.
3. Enseña la imagen en su sitio, debajo de la lista (PNG con `rsvg-convert`/`cairosvg`,
   o el SVG incrustado). Ejemplo: `assets/example.png`.
4. **Sé honesto con el resultado.** Si una idea cae cerca de lo típico, dilo y, si el
   usuario quiere, sustitúyela repitiendo el paso 3. No toques la descripción para "subirla".

Límite: mide distancia de **vocabulario**. La misma idea con otras palabras puede salir
lejos, y una idea nueva que usa palabras del tema puede salir cerca. Dilo si pasa.
Sin forma de ejecutar código, no dibujes la campana: da solo la p y di que es una estimación.

## Ajustes

- **Modo rápido** (petición casual): pasos 2, 3 y 7 en una sola respuesta.
- **Modo profundo**: todas las rondas; si hay subagentes, usa varios con personas
  distintas y fusiona (aunque la evidencia sugiere que los roles importan más que el debate).
- Nombres, eslóganes o diseño visual: aplica igual; el "mecanismo central" es la metáfora o idea de fondo.

## Límites honestos
- Las probabilidades verbalizadas son estimaciones del modelo, no medidas reales; por eso la campana usa una medida externa.
- No hay comparación A/B que pruebe que el procedimiento completo da ideas más distintas que un prompt simple; la campana sirve para comprobarlo caso a caso.
- La mayoría de estudios usan un modelo y un dominio y miden con embeddings o jueces IA.
- Pasos 1, 2, 5-reparación y la combinación concreta de palancas son inferencias a partir de
  la evidencia, no un método probado en bloque.
