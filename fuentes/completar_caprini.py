#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LOS DOS REACTIVOS QUE LE FALTABAN A LA CAPRINI
===============================================

Desde el 9-sep-2026 quedó anotado un pendiente: confirmar contra la fuente si
al formato de Caprini del consultorio le faltaban «cirugía artroscópica»
(2 puntos) y «artroplastia electiva» (5 puntos). El 29-nov-2026 el Dr. Soto
confirmó que sí, y pidió además que las dosis de profilaxis se impriman en la
hoja en vez de quedarse sólo en la pantalla.

POR QUÉ IMPORTAN DOS REACTIVOS

Porque un reactivo que no está en la tabla vale cero. Una paciente operada de
rodilla hace tres semanas sumaba 0 por ese antecedente y podía salir
clasificada como riesgo moderado cuando le correspondía alto —que es
justamente el umbral donde entra la profilaxis farmacológica—. Son los dos
reactivos de mayor peso quirúrgico de la escala original y eran los dos que
faltaban.

LAS DOSIS

Ya estaban escritas en la aplicación, en la conducta de cada nivel de riesgo,
pero sólo se veían en pantalla: no entraban al documento. Esta parte se
resuelve en index.html, donde la conducta del nivel calculado ahora se
PROPONE en el campo de profilaxis indicada, que es el que se imprime. Se
propone, no se impone: si el médico ya escribió algo distinto, no se le pisa.

Uso:  python3 completar_caprini.py [campos.json]
"""

import datetime
import hashlib
import json
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'campos.json'
e = json.load(open(RUTA, encoding='utf-8'))
P = {c['id']: c for c in e['campos']}

NUEVOS = [
    ('Cirugía artroscópica', 2),
    ('Artroplastia electiva de cadera o rodilla', 5),
]

pc = e['puntos_caprini']
cat = e['catalogos']['caprini']
opc = P['caprini_factores']['opciones']
antes = len(pc)

for nombre, puntos in NUEVOS:
    pc[nombre] = puntos
    if nombre not in cat:
        # Se inserta junto a los reactivos de su mismo peso, no al final: la
        # lista en pantalla está ordenada por puntaje y una casilla de 5
        # puntos entre las de 1 se marca por error.
        iguales = [x for x in cat if pc.get(x) == puntos]
        pos = cat.index(iguales[-1]) + 1 if iguales else len(cat)
        cat.insert(pos, nombre)
    if nombre not in opc:
        iguales = [x for x in opc if pc.get(x) == puntos]
        pos = opc.index(iguales[-1]) + 1 if iguales else len(opc)
        opc.insert(pos, nombre)

# ---------------------------------------------------------------------------
# REDES DE SEGURIDAD
# ---------------------------------------------------------------------------
# 1. Los dos entraron, con su puntaje.
for nombre, puntos in NUEVOS:
    if pc.get(nombre) != puntos:
        raise SystemExit('%s no quedó con %d puntos' % (nombre, puntos))
    if nombre not in cat or nombre not in opc:
        raise SystemExit('%s no aparece en la lista marcable' % nombre)

# 2. NINGÚN REACTIVO MARCABLE VALE CERO. Ésta es la red que de verdad importa:
#    una casilla que se puede marcar y no suma hace que la escala mienta hacia
#    abajo, justo en el umbral donde entra la profilaxis farmacológica.
sin_puntaje = [o for o in opc if o not in pc]
if sin_puntaje:
    raise SystemExit('estos reactivos se pueden marcar y no suman: %s'
                     % ', '.join(sin_puntaje[:3]))

# 3. La lista marcable y el catálogo dicen lo mismo.
if sorted(set(opc)) != sorted(set(cat)):
    raise SystemExit('el catálogo caprini y las opciones del campo '
                     'divergieron')

# 4. La tabla nunca encoge, y los cinco niveles siguen ahí.
if len(pc) < 37:
    raise SystemExit('la tabla de Caprini quedó en %d reactivos' % len(pc))
if len(e['catalogos'].get('caprini_riesgo') or []) != 5:
    raise SystemExit('los niveles de riesgo dejaron de ser cinco')

# 5. La escala sigue pudiendo llegar a cada nivel. Si el reactivo de 5 puntos
#    se hubiera colado como 0, esto no lo detectaría; por eso se revisa el
#    rango real de puntajes disponibles.
pesos = sorted(set(pc.values()))
if pesos != [1, 2, 3, 5]:
    raise SystemExit('los pesos de la escala cambiaron: %s' % pesos)

e['generado'] = datetime.date.today().isoformat()
sin = {k: v for k, v in e.items() if k not in ('version', 'generado')}
e['version'] = hashlib.sha256(
    json.dumps(sin, ensure_ascii=False, sort_keys=True).encode('utf-8')
).hexdigest()[:16]
with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(e, f, ensure_ascii=False, indent=1)

print('reactivos de Caprini  %d -> %d' % (antes, len(pc)))
for nombre, puntos in NUEVOS:
    print('   +%d  %s' % (puntos, nombre))
print('esquema               %s' % e['version'])
