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

EL PLAZO LO FIJÓ ÉL el 29-nov-2026, y por eso la hoja ya lo imprime: la
restricción dura OCHO SEMANAS, y en ese tiempo sentarse se permite ÚNICAMENTE
sobre el cojín de BBL. No es «siéntese poco»: es que el único asiento
permitido es ése. La primera versión de esta hoja remitía el plazo a la
consulta porque él aún no lo había dicho; ya no hace falta.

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
     'x': ['DURANTE 8 SEMANAS no se siente directamente sobre los glúteos. '
           'El único asiento permitido en ese tiempo es el COJÍN DE BBL, que '
           'deja los glúteos en el aire y la apoya en los muslos. Una '
           'almohada común no sirve: se hunde y la grasa queda aplastada '
           'igual.',
           'Lleve el cojín con usted a todos lados —al coche, al trabajo, a '
           'casa de quien la reciba—. El día que no lo trae es el día que se '
           'sienta en una silla cualquiera.',
           'Aun con el cojín, levántese cada 20 minutos y camine un poco.',
           'Duerma boca abajo o de lado, nunca boca arriba.',
           'En el coche, viaje sobre el cojín, o de lado o boca abajo en el '
           'asiento trasero, con el cinturón puesto. Si el trayecto es '
           'largo, deténgase cada hora y camine.',
           'No se dé masaje en los glúteos ni permita que se lo den, y no '
           'use la faja apretada sobre ellos: la faja comprime la zona '
           'donadora, no el injerto.',
           'No se meta a tina, alberca, jacuzzi, mar ni vapor mientras se lo '
           'hayamos prohibido para las heridas.'],
     },
    {'t': 'nota',
     'x': 'OCHO SEMANAS, contadas desde el día de su cirugía. No las acorte '
          'porque ya no le duela ni porque se vea bien: lo que se aplasta en '
          'este tiempo no se recupera después, y la pérdida se nota meses '
          'más tarde, cuando ya no hay nada que hacer. Si tiene que estar '
          'sentada muchas horas por su trabajo, dígannoslo y lo resolvemos '
          'con usted.'},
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
for falta in ('COJÍN DE BBL', 'Duerma boca abajo o de lado',
              'DURANTE 8 SEMANAS', 'OCHO SEMANAS'):
    if falta not in plano:
        raise SystemExit('falta «%s»' % falta)

# 3. El plazo que él fijó es de OCHO semanas y no puede cambiar por descuido.
#    Antes esta red impedía que alguien inventara un plazo; ahora que él lo
#    dio, impide lo contrario: que alguien lo mueva.
import re
otros = set(re.findall(r'(\d+)\s+semanas', plano, re.I))
if '8' not in otros:
    raise SystemExit('la restricción perdió su plazo de 8 semanas')
if 'cojín de BBL' not in plano and 'COJÍN DE BBL' not in plano:
    raise SystemExit('se perdió el cojín de BBL, que es el único asiento '
                     'permitido')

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
