#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RECETA COMBINADA — RINOPLASTIA + BLEFAROPLASTIA
================================================

Qué pidió
---------
El 29-nov-2026, al entregar la hoja combinada de rinoplastia y
blefaroplastia, quedó señalado que la receta de esa combinación tampoco
existía: se entregaban las dos recetas sueltas. El médico contestó «haz las
recetas porfavor».

Por qué dos recetas juntas son un problema y dos hojas no tanto
----------------------------------------------------------------
Las dos recetas comparten DIECISÉIS medicamentos idénticos — paracetamol,
celecoxib, dexametasona, amlodipino, metoprolol, pantoprazol, tramadol…—.
Entregadas en el mismo sobre, la paciente ve el paracetamol dos veces y el
celecoxib dos veces. O toma el doble, que con un AINE y un esteroide es un
sangrado, o se detiene a decidir cuál de los dos papeles obedecer. Una hoja
repetida se relee; una dosis repetida se toma.

Cómo se construye
------------------
Sobre la receta de rinoplastia, que es la que trae más renglones, se agrega
lo único que la de blefaroplastia tiene y ella no: las lágrimas artificiales
(hipromelosa), que van en la misma posición en que están allá. Nada se
reteclea: los medicamentos se copian enteros, con sus condiciones de alergia
intactas.

Los avisos y los signos de alarma se unen sin repetir, y donde las dos hojas
describían el mismo signo con palabras distintas se conserva el de cada sitio
—el sangrado de la nariz a los 15 minutos y el de una herida del párpado a
los 10— porque son dos maniobras distintas sobre dos sitios distintos.

Uso:  python3 construir_receta_rino_blefaro.py [recetas.json]
      (correr DESPUÉS de todo lo que toque esas dos plantillas)
"""

import json
import hashlib
import datetime
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'recetas.json'

cat = json.load(open(RUTA, encoding='utf-8'))
P = {p['id']: p for p in cat['plantillas']}
RINO, BLEF = P['rinoplastia'], P['blefaroplastia']


def copia(x):
    return json.loads(json.dumps(x, ensure_ascii=False))


plant = copia(RINO)
plant['id'] = 'rino_blefaro'
plant['nombre'] = 'Rinoplastia + blefaroplastia'
plant['procedimiento'] = 'Rinoplastia ultrasónica y blefaroplastia'
plant['coincide'] = []          # una combinación la escoge el médico

# --- las lágrimas artificiales, de la receta de blefaroplastia ---
nombres_rino = [m['nombre'] for m in plant['medicamentos']]
lagrimas = [m for m in BLEF['medicamentos']
            if m['nombre'].lower().startswith('hipromelosa')]
if len(lagrimas) != 1:
    raise SystemExit('esperaba una hipromelosa en la receta de '
                     'blefaroplastia, encontré %d' % len(lagrimas))
if lagrimas[0]['nombre'] in nombres_rino:
    raise SystemExit('la hipromelosa ya estaba en la receta de rinoplastia')

# Va donde está allá: después del captopril, antes de lo nasal.
pos = [i for i, m in enumerate(plant['medicamentos'])
       if m['nombre'].lower().startswith('captopril')]
if not pos:
    raise SystemExit('no encontré el captopril para ubicar las lágrimas')
plant['medicamentos'].insert(pos[0] + 1, copia(lagrimas[0]))

# --- lo que la de blefaroplastia tuviera y aquí falte, que no se pierda ---
faltantes = [m for m in BLEF['medicamentos']
             if m['nombre'] not in [x['nombre'] for x in plant['medicamentos']]]
if faltantes:
    raise SystemExit('la receta de blefaroplastia tiene medicamentos que esta '
                     'combinada no recogió: %s'
                     % ', '.join(m['nombre'][:40] for m in faltantes))

# --- avisos y alarma: unión sin repetir ---
vistos = {json.dumps(a, ensure_ascii=False, sort_keys=True)
          for a in plant['avisos']}
for a in BLEF['avisos']:
    k = json.dumps(a, ensure_ascii=False, sort_keys=True)
    if k not in vistos:
        plant['avisos'].append(copia(a))
        vistos.add(k)

textos = {a['t'] for a in plant['alarma']}
for a in BLEF['alarma']:
    if a['t'] not in textos:
        plant['alarma'].append(copia(a))
        textos.add(a['t'])

# El sangrado quedó dicho dos veces, una por sitio. Se aclara de dónde habla
# cada uno en vez de borrar alguno: son dos maniobras distintas.
for a in plant['alarma']:
    if a['t'].startswith('Sangrado que no se detiene'):
        a['t'] = ('Sangrado de una herida de los párpados que no se detiene '
                  'después de 10 minutos de presión suave con una gasa.')

# ---------------------------------------------------------------------------
# REDES DE SEGURIDAD
# ---------------------------------------------------------------------------
meds = plant['medicamentos']
nombres = [m['nombre'] for m in meds]

# 1. NINGÚN MEDICAMENTO DOS VECES. Es la razón de existir de esta receta.
dup = [n for n in set(nombres) if nombres.count(n) > 1]
# El celecoxib aparece dos veces a propósito: una por cada esquema de dosis,
# y sólo se imprime una según la respuesta de edad y función renal.
dup = [n for n in dup if not n.lower().startswith('celecoxib')]
if dup:
    raise SystemExit('medicamento repetido en la receta combinada: %s'
                     % ', '.join(dup))

# 2. Lo propio de cada cirugía tiene que estar.
for clave, que in (('hipromelosa', 'las lágrimas artificiales del párpado'),
                   ('fluticasona', 'el esteroide nasal'),
                   ('oximetazolina', 'el descongestionante de rescate'),
                   ('bacitracina', 'el ungüento de las heridas'),
                   ('amoxicilina', 'el antibiótico'),
                   ('clindamicina', 'la rama de alergia a penicilina'),
                   ('amlodipino', 'el antihipertensivo'),
                   ('captopril', 'el rescate de presión')):
    if not any(clave in n.lower() for n in nombres):
        raise SystemExit('falta %s' % que)

# 3. Las preguntas que deciden los renglones siguen ahí.
ids = [q['id'] for q in plant['preguntas']]
for q in ('peni', 'sulfa', 'renal', 'sintram', 'tubo'):
    if q not in ids:
        raise SystemExit('falta la pregunta «%s»' % q)

# 4. Los signos de alarma de los dos sitios.
al = ' '.join(a['t'] for a in plant['alarma'])
for clave, que in (('Golpe fuerte en la nariz', 'el golpe en la nariz'),
                   ('Férula que se despega', 'la férula'),
                   ('líquido claro y aguado', 'la fuga de líquido claro'),
                   ('se abulta o se sale', 'el ojo que se abulta'),
                   ('visión doble', 'la visión doble'),
                   ('Dolor intenso en un ojo', 'el dolor de un ojo'),
                   ('Incapacidad para cerrar el ojo', 'el ojo que no cierra')):
    if clave not in al:
        raise SystemExit('falta el signo de alarma de %s' % que)
if len([a for a in plant['alarma']
        if a['t'].startswith('Sangrado')]) != 2:
    raise SystemExit('deben quedar los dos sangrados, el de la nariz y el del '
                     'párpado, cada uno con su maniobra')

# 5. No se propone sola.
if plant['coincide']:
    raise SystemExit('una receta combinada no se propone por palabra suelta')

plant['version'] = hashlib.sha256(json.dumps(
    {k: v for k, v in plant.items() if k != 'version'},
    ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]

cat['plantillas'] = [p for p in cat['plantillas'] if p['id'] != 'rino_blefaro']
pos = [i for i, p in enumerate(cat['plantillas']) if p['id'] == 'blefaroplastia'][0]
cat['plantillas'].insert(pos + 1, plant)

cat['version'] = hashlib.sha256(json.dumps(
    {'plantillas': cat['plantillas'], 'hojas': cat['hojas'],
     'horas': cat.get('horas')},
    ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()
with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

print('receta rino_blefaro · versión %s · %d medicamentos · %d signos de alarma'
      % (plant['version'], len(meds), len(plant['alarma'])))
print('catálogo de recetas  %s' % cat['version'])
