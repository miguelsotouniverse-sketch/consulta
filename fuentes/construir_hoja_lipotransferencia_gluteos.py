#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HOJA DE LIPOTRANSFERENCIA A GLÚTEOS
====================================

El 29-nov-2026 el Dr. Soto aprobó el mapeo: los cuidados son los de su
lipoescultura, más la restricción de no apoyarse sobre los glúteos.

La hoja de lipoescultura YA LO ANTICIPABA. Su renglón de postura dice: «Si
tiene injerto de glúteos, siga la indicación específica de no apoyarse sobre
ellos» — una indicación específica que no existía en ninguna parte. La
paciente leía que debía seguir algo que nadie le había dado. Esta hoja es esa
indicación, y en ella el renglón se sustituye por el bloque completo.

UN DATO QUE ÉL NO HA FIJADO Y QUE AQUÍ NO SE INVENTA: cuántos días dura la
restricción. En la literatura va de dos a ocho semanas y depende de cuánta
grasa se injertó y de cómo prendió, que es algo que él ve en la cita. Así que
la hoja NO pone un número: dice que la restricción se mantiene hasta que él la
levante en consulta, y que la paciente pregunte en cada cita si ya puede. Es
preferible a un número inventado que la paciente seguiría al pie de la letra.
                                                              ←CONFIRMAR

Uso:  python3 construir_hoja_lipotransferencia_gluteos.py [indicaciones.json]
      (correr DESPUÉS de todo lo que toque la hoja de lipoescultura)
"""

import copy
import datetime
import hashlib
import json
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'indicaciones.json'
cat = json.load(open(RUTA, encoding='utf-8'))
H = {h['id']: h for h in cat['hojas']}
LIPO = H['lipoescultura']

PROC_VIEJO = 'Lipoescultura Body360® (4D / 5D)'
PROC_NUEVO = 'Lipotransferencia a glúteos (lipoescultura con injerto de grasa)'
POSTURA_VIEJA = ('Postura: no duerma boca abajo las primeras 2 semanas. Si '
                 'tiene injerto de glúteos, siga la indicación específica de '
                 'no apoyarse sobre ellos.')

hoja = copy.deepcopy(LIPO)
hoja['id'] = 'lipotransferencia_gluteos'
hoja['nombre'] = 'Lipotransferencia a glúteos'
hoja['titulo'] = ('Recomendaciones postoperatorias — Lipotransferencia a '
                  'glúteos')
hoja['coincide'] = ['lipotransferencia a gluteos', 'lipotransferencia a '
                    'glúteos', 'injerto de grasa a gluteos',
                    'injerto de grasa a glúteos', 'lipoinyeccion de gluteos',
                    'lipoinyección de glúteos', 'aumento de gluteos con '
                    'grasa', 'aumento de glúteos con grasa']

cambios = 0
for b in hoja['bloques']:
    if b['t'] == 'tabla':
        for fila in b['x']:
            if fila and fila[0] == 'Procedimiento' and fila[1] == PROC_VIEJO:
                fila[1] = PROC_NUEVO
                cambios += 1

# El renglón de postura se sustituye por el bloque de la restricción.
i_post = [i for i, b in enumerate(hoja['bloques'])
          if b.get('x') == POSTURA_VIEJA]
if len(i_post) != 1:
    raise SystemExit('no encontré el renglón de postura de la lipoescultura; '
                     'si cambió de texto, hay que volver a leerlo antes de '
                     'sustituirlo')
i = i_post[0]
BLOQUE = [
    {'t': 'h', 'x': 'La grasa injertada: cómo no perderla'},
    {'t': 'p',
     'x': 'La grasa que se le injertó todavía no tiene circulación propia. '
          'Durante las primeras semanas se está alimentando de los tejidos de '
          'alrededor, y lo único que puede impedírselo es la presión: '
          'sentarse encima, acostarse encima o apretar la zona. La grasa que '
          'se aplasta en esos días no se recupera después. Es la indicación '
          'más importante de toda esta hoja.'},
    {'t': 'ul',
     'x': ['No se siente directamente sobre los glúteos. Para sentarse, '
           'coloque un cojín firme debajo de los MUSLOS, de modo que los '
           'glúteos queden en el aire; una almohada blanda no sirve porque '
           'se hunde.',
           'Para comer o trabajar, siéntese así el menor tiempo posible y '
           'levántese cada 20 minutos.',
           'Duerma boca abajo o de lado, nunca boca arriba.',
           'En el coche, viaje de lado o boca abajo en el asiento trasero, '
           'con el cinturón puesto. Si el trayecto es largo, deténgase cada '
           'hora y camine.',
           'No se dé masaje en los glúteos ni permita que se lo den, y no '
           'use la faja apretada sobre ellos: la faja comprime la zona '
           'donadora, no el injerto.',
           'No se meta a tina, alberca, jacuzzi, mar ni vapor mientras se lo '
           'hayamos prohibido para las heridas.'],
     },
    {'t': 'nota',
     'x': 'CUÁNTO TIEMPO: hasta que el Dr. Soto se lo autorice en consulta. '
          'El plazo no es igual para todas —depende de cuánta grasa se '
          'injertó y de cómo esté prendiendo—, y por eso no lleva una fecha '
          'impresa. Pregunte en CADA cita si ya puede sentarse normal, y no '
          'lo dé por hecho antes de que se lo digamos.'},
    {'t': 'p',
     'x': 'Postura en lo demás: siga caminando desde el primer día, que es lo '
          'que previene los coágulos, y no duerma boca arriba mientras dure '
          'la restricción.'},
]
hoja['bloques'][i:i + 1] = BLOQUE
cambios += 1

if cambios != 2:
    raise SystemExit('esperaba cambiar el procedimiento y la postura, '
                     'cambié %d' % cambios)

# ---------------------------------------------------------------------------
# REDES DE SEGURIDAD
# ---------------------------------------------------------------------------
plano = json.dumps(hoja, ensure_ascii=False)

# 1. No puede quedar la remisión a una indicación que ahora ES esta hoja.
if 'siga la indicación específica' in plano:
    raise SystemExit('la hoja sigue remitiendo a una indicación que no existe')

# 2. La restricción tiene que estar completa: sin el cojín bajo los muslos y
#    sin el «no boca arriba», el resto del bloque no sirve de nada.
for falta in ('cojín firme debajo de los MUSLOS', 'Duerma boca abajo o de '
              'lado', 'hasta que el Dr. Soto se lo autorice'):
    if falta not in plano:
        raise SystemExit('falta «%s»' % falta)

# 3. No se inventa un plazo. Si alguien escribe aquí un número de semanas,
#    que sea porque él lo fijó, y entonces habrá que quitar esta red a mano.
import re
if re.search(r'(?:durante|por)\s+\d+\s+semanas?[^.]{0,40}(?:gl[úu]teo|sentar|'
             r'injerto)', plano, re.I):
    raise SystemExit('alguien le puso un plazo a la restricción: confírmelo '
                     'con el médico antes de dejarlo')

# 4. Lo que hace útil la hoja sigue ahí, incluidos los signos de alarma que un
#    filtro por palabras ya borró una vez en otra hoja.
for falta in ('faja', 'amlodipino', '55 7215 5958', 'tos con sangre',
              'pantorrilla', 'Fiebre de 38'):
    if falta.lower() not in plano.lower():
        raise SystemExit('falta «%s» en la hoja' % falta)

# 5. Las palabras de búsqueda no se pisan con las de otra hoja.
for otra in cat['hojas']:
    if otra['id'] == hoja['id']:
        continue
    for c in hoja['coincide']:
        if c in (otra.get('coincide') or []):
            raise SystemExit('«%s» ya la usa la hoja %s' % (c, otra['id']))

hoja['version'] = hashlib.sha256(json.dumps(
    {k: v for k, v in hoja.items() if k != 'version'},
    ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]

cat['hojas'] = [x for x in cat['hojas'] if x['id'] != hoja['id']]
pos = [i for i, x in enumerate(cat['hojas']) if x['id'] == 'lipoescultura'][0]
cat['hojas'].insert(pos + 1, hoja)

cat['version'] = hashlib.sha256(json.dumps(
    {'hojas': cat['hojas']}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()
with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

print('hoja lipotransferencia_gluteos  %s · %d bloques'
      % (hoja['version'], len(hoja['bloques'])))
print('catálogo de indicaciones        %s · %d hojas'
      % (cat['version'], len(cat['hojas'])))
