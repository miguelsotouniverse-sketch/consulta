#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HOJAS DE BODY 500 Y TUMMY 360
==============================

Qué pidió
---------
El 29-nov-2026, revisando la agenda, aparecieron 11 casos agendados como
«Body 500» o «Tummy 360» — nombres que la hoja de lipoescultura no reconoce,
porque sólo busca «lipoescultura», «liposuccion», «body360» y «body 360».
A esas pacientes la aplicación no les propone ninguna hoja.

Se le preguntó si llevaban la misma hoja y contestó: «las recomendaciones son
las mismas, pero debe haber hojas diferentes para que la paciente no crea que
nos equivocamos».

Es la razón correcta y no es cosmética. Una paciente que pagó un Body 500 y
recibe una hoja que dice «Body360» en el encabezado asume una de dos cosas:
que le entregaron la hoja de otra paciente, o que le hicieron otra cirugía.
Las dos la hacen llamar, y la segunda le arruina la confianza en todo lo
demás que diga el papel.

Cómo se construyen
-------------------
Las dos salen de la hoja de lipoescultura por la MISMA función. No se copian
a mano ni se mantienen por separado: el día que cambie el esquema de la faja
en lipoescultura y se vuelva a correr la cadena, cambia en las tres. Lo único
que cambia por hoja es el título, el nombre, el renglón de «Procedimiento» y
las palabras con las que se propone sola.

El cuerpo queda idéntico, incluido el renglón que apunta a la hoja de
Body360 5D para las pacientes que además llevan RibXcar: si una paciente de
Body 500 lleva corset, necesita leer eso igual.

Uso:  python3 construir_hojas_body500_tummy360.py [indicaciones.json]
      (correr DESPUÉS de todo lo que toque la hoja de lipoescultura)
"""

import json
import hashlib
import datetime
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'indicaciones.json'

cat = json.load(open(RUTA, encoding='utf-8'))
H = {h['id']: h for h in cat['hojas']}
LIPO = H['lipoescultura']

PROC_VIEJO = 'Lipoescultura Body360® (4D / 5D)'


def arma(hid, nombre, titulo, procedimiento, coincide):
    hoja = json.loads(json.dumps(LIPO, ensure_ascii=False))
    hoja['id'] = hid
    hoja['nombre'] = nombre
    hoja['titulo'] = titulo
    hoja['coincide'] = coincide
    cambiado = 0
    for b in hoja['bloques']:
        if b['t'] == 'tabla':
            for fila in b['x']:
                if fila and fila[0] == 'Procedimiento' and fila[1] == PROC_VIEJO:
                    fila[1] = procedimiento
                    cambiado += 1
    if cambiado != 1:
        raise SystemExit('esperaba cambiar un solo renglón de «Procedimiento» '
                         'en %s, cambié %d' % (hid, cambiado))
    hoja['version'] = hashlib.sha256(json.dumps(
        {k: v for k, v in hoja.items() if k != 'version'},
        ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]
    return hoja


NUEVAS = [
    arma('body500', 'Body 500',
         'Recomendaciones postoperatorias — Body 500',
         'Body 500®',
         ['body500', 'body 500']),
    arma('tummy360', 'Tummy 360',
         'Recomendaciones postoperatorias — Tummy 360',
         'Tummy 360®',
         ['tummy360', 'tummy 360', 'tummy']),
]

# ---------------------------------------------------------------------------
# REDES DE SEGURIDAD
# ---------------------------------------------------------------------------
base = json.dumps(LIPO['bloques'], ensure_ascii=False)
for hoja in NUEVAS:
    # 1. El cuerpo es el mismo salvo el renglón del procedimiento: si alguna
    #    vez difieren en otra cosa, es que alguien editó una sola de las tres.
    cuerpo = json.dumps(hoja['bloques'], ensure_ascii=False)
    if cuerpo.replace(hoja['bloques'][1]['x'][0][1], PROC_VIEJO) != base:
        raise SystemExit('%s dejó de ser la hoja de lipoescultura con otro '
                         'nombre' % hoja['id'])
    # 2. El nombre viejo no puede quedarse en el encabezado ni en el pie.
    if 'Body360' in hoja['titulo'] or 'Body360' in hoja['nombre']:
        raise SystemExit('%s sigue anunciándose como Body360' % hoja['id'])
    if hoja['bloques'][1]['x'][0][1] == PROC_VIEJO:
        raise SystemExit('%s imprime «Body360» en el renglón del '
                         'procedimiento' % hoja['id'])
    # 3. Lo que hace útil la hoja sigue ahí.
    # (Nada de drenajes: él no los usa, y la hoja de lipoescultura tampoco
    #  los menciona. Se vigila lo que sí debe estar.)
    for falta in ('Faja etapa 1', 'RibXcar', 'amlodipino', '55 7215 5958'):
        if falta.lower() not in cuerpo.lower():
            raise SystemExit('a %s le falta %s' % (hoja['id'], falta))

# 4. Las palabras de búsqueda no se pisan entre hojas: si «body 500» también
#    estuviera en lipoescultura, la aplicación propondría dos hojas iguales
#    con nombres distintos, que es peor que no proponer ninguna.
usadas = {}
for h in cat['hojas'] + NUEVAS:
    for c in h.get('coincide', []):
        if c in usadas and usadas[c] != h['id']:
            raise SystemExit('la palabra «%s» la usan %s y %s'
                             % (c, usadas[c], h['id']))
        usadas[c] = h['id']

ids = [h['id'] for h in NUEVAS]
cat['hojas'] = [x for x in cat['hojas'] if x['id'] not in ids]
pos = [i for i, x in enumerate(cat['hojas']) if x['id'] == 'lipoescultura'][0]
for k, hoja in enumerate(NUEVAS):
    cat['hojas'].insert(pos + 1 + k, hoja)

cat['version'] = hashlib.sha256(json.dumps(
    {'hojas': cat['hojas']}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()
with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

for hoja in NUEVAS:
    print('hoja %-10s · versión %s · %d bloques · se propone con %s'
          % (hoja['id'], hoja['version'], len(hoja['bloques']),
             ', '.join(hoja['coincide'])))
print('catálogo de indicaciones  %s' % cat['version'])
