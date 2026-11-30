#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HOJA DE CAMBIO O RETIRO DE IMPLANTES MAMARIOS
==============================================

Qué pidió
---------
El 29-nov-2026, revisando doce meses de agenda, salieron 11 casos de cambio o
retiro de implantes —tres de ellos con mastopexia en el mismo tiempo— sin
hoja propia. Se le preguntó qué tan distintos son los cuidados y contestó:
«los mismos de mastopexia».

Entonces por qué no entregar la de mastopexia
----------------------------------------------
Por lo mismo que pidió hojas separadas para Body 500 y Tummy 360: «debe haber
hojas diferentes para que la paciente no crea que nos equivocamos». Una
paciente a la que le retiraron los implantes y recibe una hoja encabezada
«MASTOPEXIA» supone que le hicieron otra cosa, o que ese papel es de alguien
más. El contenido es idéntico; el encabezado, no.

Qué cambia respecto de la hoja de origen
-----------------------------------------
Tres cosas y ninguna más: el título, el renglón de «Procedimiento» y la frase
del tabaco, que estaba redactada «En la mastopexia el tabaco reduce la
circulación del pezón…». Se deja en «Después de una cirugía de mama», que es
cierto para las tres hojas y no nombra una cirugía que esta paciente no tuvo.

Uso:  python3 construir_hoja_cambio_implantes.py [indicaciones.json]
      (correr DESPUÉS de todo lo que toque la hoja de mastopexia)
"""

import json
import hashlib
import datetime
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'indicaciones.json'

cat = json.load(open(RUTA, encoding='utf-8'))
H = {h['id']: h for h in cat['hojas']}
MASTO = H['mastopexia']

PROC_VIEJO = 'Mastopexia — sin implantes / con implantes'
PROC_NUEVO = 'Cambio o retiro de implantes mamarios'
TABACO_VIEJO = ('Tabaco y vapeador: ninguno por al menos 4 semanas. En la '
                'mastopexia el tabaco reduce la circulación del pezón y la '
                'areola y aumenta el riesgo de que las heridas se abran.')
TABACO_NUEVO = ('Tabaco y vapeador: ninguno por al menos 4 semanas. Después '
                'de una cirugía de mama el tabaco reduce la circulación del '
                'pezón y la areola y aumenta el riesgo de que las heridas se '
                'abran.')

hoja = json.loads(json.dumps(MASTO, ensure_ascii=False))
hoja['id'] = 'cambio_implantes'
hoja['nombre'] = 'Cambio o retiro de implantes'
hoja['titulo'] = ('Recomendaciones postoperatorias — Cambio o retiro de '
                  'implantes mamarios')
hoja['coincide'] = ['cambio de implantes', 'recambio de implantes',
                    'retiro de implantes', 'retiro de implante',
                    'explante', 'reposicion implante', 'reposición implante']

cambios = 0
for b in hoja['bloques']:
    if b['t'] == 'tabla':
        for fila in b['x']:
            if fila and fila[0] == 'Procedimiento' and fila[1] == PROC_VIEJO:
                fila[1] = PROC_NUEVO
                cambios += 1
    if b['t'] == 'ul':
        for k, y in enumerate(b['x']):
            if y == TABACO_VIEJO:
                b['x'][k] = TABACO_NUEVO
                cambios += 1
if cambios != 2:
    raise SystemExit('esperaba cambiar 2 renglones (procedimiento y tabaco), '
                     'cambié %d: la hoja de mastopexia cambió de texto' % cambios)

# ---------------------------------------------------------------------------
# REDES DE SEGURIDAD
# ---------------------------------------------------------------------------
plano = json.dumps(hoja, ensure_ascii=False)

# 1. Ni el título ni el cuerpo pueden seguir diciendo «mastopexia»: ésa es la
#    única razón por la que esta hoja existe aparte.
if 'mastopexia' in plano.lower():
    raise SystemExit('la hoja sigue nombrando a la mastopexia')

# 2. Fuera de esos dos renglones, es la misma hoja. Si difiere en algo más,
#    alguien editó una sola de las dos.
igual = plano.replace(PROC_NUEVO, PROC_VIEJO).replace(TABACO_NUEVO, TABACO_VIEJO)
base = json.dumps(MASTO, ensure_ascii=False)
for k in ('id', 'nombre', 'titulo', 'coincide', 'version'):
    igual = igual.replace(json.dumps(hoja[k], ensure_ascii=False),
                          json.dumps(MASTO[k], ensure_ascii=False), 1)
if json.loads(igual)['bloques'] != MASTO['bloques']:
    raise SystemExit('el cuerpo dejó de ser el de mastopexia')

# 3. Lo que hace útil la hoja sigue ahí.
for falta in ('brasier', 'pezón', 'amlodipino', '55 7215 5958'):
    if falta.lower() not in plano.lower():
        raise SystemExit('falta «%s» en la hoja' % falta)

# 4. Las palabras de búsqueda no se pisan con las de mastopexia.
for c in hoja['coincide']:
    if c in MASTO['coincide']:
        raise SystemExit('«%s» ya la usa la hoja de mastopexia' % c)

hoja['version'] = hashlib.sha256(json.dumps(
    {k: v for k, v in hoja.items() if k != 'version'},
    ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]

cat['hojas'] = [x for x in cat['hojas'] if x['id'] != 'cambio_implantes']
pos = [i for i, x in enumerate(cat['hojas']) if x['id'] == 'mastopexia'][0]
cat['hojas'].insert(pos + 1, hoja)

cat['version'] = hashlib.sha256(json.dumps(
    {'hojas': cat['hojas']}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()
with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

print('hoja cambio_implantes · versión %s · %d bloques'
      % (hoja['version'], len(hoja['bloques'])))
print('catálogo de indicaciones  %s' % cat['version'])
