#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EL STERIMAR ENTRA A LAS CUATRO HOJAS DE RINOPLASTIA
====================================================

Qué faltaba
-----------
El médico preguntó el 28-dic-2026 cada cuándo se usa el Sterimar en sus
indicaciones de rinoplastia. La respuesta, después de buscarlo en las 39
hojas y en todas las recetas, fue que **no estaba en ninguna parte**: ni
Sterimar, ni agua de mar, ni lavado nasal, ni irrigación bajo ningún otro
nombre. Lo único que decía la hoja sobre la nariz por dentro era que no se
sonara y que no metiera hisopos ni dedos, y en las orillas, que retirara las
costras de la entrada con un hisopo humedecido en agua.

Es decir: si el médico lo venía indicando de palabra, la paciente se iba sin
eso por escrito —y la costra de adentro, que es justo la que molesta y la que
tienta a hurgar, se quedaba sin nada que la reblandeciera.

Qué se decidió
--------------
El 28-dic-2026 el médico fijó la pauta: **desde el día siguiente de la
cirugía, 2 atomizaciones en cada fosa nasal 4 veces al día, durante 3
semanas**, aun con la férula puesta. El propósito que él mismo nombró no es
lavar: es *ir quitando costritas* —reblandecerlas para que salgan solas.

Y decidió que el renglón del hisopo con agua **se queda**. No lo sustituye:
el hisopo sigue siendo para la costra visible de la orilla, donde la paciente
sí puede ver lo que toca, y el Sterimar es para la de adentro, donde no debe
meter nada. Son dos cosas distintas y la hoja las dice como dos cosas
distintas.

Dónde se aplica
---------------
En las CUATRO hojas que llevan rinoplastia —la sola, la de rinoplastia con
blefaroplastia, la de lipoescultura con rinoplastia y la combinada facial— y
en sus cuatro recetas. El renglón de la hoja se mete en el mismo bloque donde
ya vive el del hisopo, inmediatamente después, para que hereden la misma
condición de impresión que ese bloque tenga ahora o llegue a tener.

Por qué el texto dice «sin introducir la punta»
-----------------------------------------------
Porque dos renglones más arriba la misma hoja prohíbe meter hisopos o dedos
en las fosas nasales. Un atomizador apoyado en la entrada no es eso, pero si
la hoja no lo aclara la paciente lee una contradicción y resuelve la duda
sola, casi siempre metiendo más de lo que debe.

El horario
----------
Las cuatro tomas van a las 08:00, 12:00, 16:00 y 20:00, que son horas del
catálogo. No se encima con el Avamys, que va a las 22:00, y deja la noche
libre.

Uso:  python3 sterimar_rinoplastia.py [carpeta]
"""

import json
import hashlib
import datetime
import os
import sys

RAIZ = sys.argv[1] if len(sys.argv) > 1 else '.'
IND = os.path.join(RAIZ, 'indicaciones.json')
REC = os.path.join(RAIZ, 'recetas.json')

HOJAS = ['rinoplastia', 'rino_blefaro', 'lipo_rino', 'facial_combinada']

# El renglón que ya existe y que NO se toca: es el ancla.
ANCLA = 'Orillas de las fosas nasales: retire las costras de la entrada'

RENGLON = ('Sterimar (agua de mar) para las costras de adentro: desde el día '
           'siguiente de su cirugía, aplique 2 atomizaciones en cada fosa '
           'nasal 4 veces al día durante 3 semanas, aun con la férula puesta. '
           'Reblandece las costras del interior para que salgan solas. '
           'Atomice con la cabeza derecha y apoye la punta del frasco en la '
           'entrada de la nariz, sin introducirla. No jale ni arranque las '
           'costras de adentro: con las atomizaciones se caen solas.')

STERIMAR = {
    'hoja': 'general',
    'nombre': ('Solución isotónica de agua de mar en atomizador '
               '(Sterimar®), frasco de 100 mL.'),
    'indicacion': ('Aplicar 2 atomizaciones en cada fosa nasal 4 veces al '
                   'día, empezando el día siguiente de su cirugía y durante '
                   '3 semanas. Sirve para reblandecer las costras del '
                   'interior de la nariz y que salgan solas. Atomice con la '
                   'cabeza derecha, apoyando la punta del frasco en la '
                   'entrada de la nariz sin introducirla.'),
    'cantidad': '1 frasco de 100 mL',
    'duracion': '3 semanas',
    'horario': {'n': 'Sterimar (nasal)', 'h': ['08:00', '12:00', '16:00', '20:00']},
}

# El Avamys marca el lugar: el Sterimar va junto a él, con lo nasal.
VECINO = 'Furoato de fluticasona'


def version_de(x):
    return hashlib.sha256(json.dumps(
        {k: v for k, v in x.items() if k != 'version'},
        ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]


# ───────────────────────────── las hojas ─────────────────────────────
cat = json.load(open(IND, encoding='utf-8'))
H = {h['id']: h for h in cat['hojas']}

for hid in HOJAS:
    if hid not in H:
        raise SystemExit('falta la hoja ' + hid)
    h = H[hid]

    if 'Sterimar' in json.dumps(h, ensure_ascii=False):
        raise SystemExit('el Sterimar ya estaba en ' + hid + '; no se duplica')

    puesto = 0
    for b in h['bloques']:
        if b.get('t') != 'ul':
            continue
        for j, li in enumerate(b['x']):
            if isinstance(li, str) and li.startswith(ANCLA):
                b['x'].insert(j + 1, RENGLON)
                puesto += 1
                break
    if puesto != 1:
        raise SystemExit('en ' + hid + ' encontré ' + str(puesto) +
                         ' renglones del hisopo y esperaba exactamente 1')

    # el renglón del hisopo con agua se queda: el médico lo pidió así
    if ANCLA not in json.dumps(h, ensure_ascii=False):
        raise SystemExit('se perdió el renglón del hisopo en ' + hid)

    antes = h['version']
    h['version'] = version_de(h)
    print('%-18s %s -> %s  (Sterimar después del hisopo)' % (hid, antes, h['version']))

cat['version'] = hashlib.sha256(json.dumps(
    {'hojas': cat['hojas']}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()
with open(IND, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)
print('catálogo de indicaciones  ' + cat['version'])

# ──────────────────────────── las recetas ────────────────────────────
rec = json.load(open(REC, encoding='utf-8'))
P = {p['id']: p for p in rec['plantillas']}

for hh in STERIMAR['horario']['h']:
    if hh not in rec['horas']:
        raise SystemExit('la hora ' + hh + ' no está en el catálogo de horas')

for pid in HOJAS:
    if pid not in P:
        raise SystemExit('falta la plantilla de receta ' + pid)
    p = P[pid]

    if any('Sterimar' in m['nombre'] for m in p['medicamentos']):
        raise SystemExit('el Sterimar ya estaba en la receta ' + pid)

    i = next((k for k, m in enumerate(p['medicamentos'])
              if VECINO in m['nombre']), None)
    if i is None:
        raise SystemExit('no encontré el Avamys en la receta ' + pid +
                         ': no sé dónde va lo nasal')
    p['medicamentos'].insert(i + 1, json.loads(json.dumps(STERIMAR, ensure_ascii=False)))

    antes = p['version']
    p['version'] = version_de(p)
    print('%-18s %s -> %s  (Sterimar junto al Avamys)' % (pid, antes, p['version']))

rec['version'] = hashlib.sha256(json.dumps(
    {'plantillas': rec['plantillas'], 'hojas': rec['hojas'], 'horas': rec['horas']},
    ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:16]
rec['generado'] = datetime.date.today().isoformat()
with open(REC, 'w', encoding='utf-8') as f:
    json.dump(rec, f, ensure_ascii=False, indent=1)
print('catálogo de recetas  ' + rec['version'])
