"""Genera el prompt del juez de utilidad (ciego: A y B barajadas, sin etiquetas)."""
import json, os, random, sys
topic, tema = sys.argv[1], sys.argv[2]
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"{topic}.json")))
ideas = d["ideas"][:]
random.Random(topic).shuffle(ideas)
lines = "\n".join(f"- {i['name']}: {i['desc']}" for i in ideas)
print(f"""Eres un evaluador práctico. Tema: {tema}.
Puntúa cada idea de 1 a 5 en UTILIDAD: ¿se podría llevar a cabo con medios razonables y serviría de verdad para el objetivo?
1 = absurda o inviable · 3 = viable con pegas · 5 = viable y muy útil. No premies ni castigues la originalidad: solo utilidad.

{lines}

Responde SOLO con JSON: {{"<nombre exacto de la idea>": puntuación, ...}} con las {len(ideas)} ideas.""")
