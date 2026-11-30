#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EL ORDEN DE LAS CREMAS Y EL PROTECTOR SOLAR AL DÍA 15
======================================================

Dos decisiones del médico el 29-nov-2026, sobre las tres hojas de láser
ablativo: eCO₂, Deep Plane + CO₂ y la combinada facial.

1. EL ORDEN DE LAS CREMAS
--------------------------
Preguntó si entre el Clobesol y el Cicaplast hay que esperar o se ponen uno
tras otro, y al revisarlo salió que la lista de cuidados los enumera
«Cicaplast, Clobesol, vaselina» — que es el orden contrario al correcto, y
una lista numerada visualmente se lee como una secuencia.

Importa por el esteroide: con el emoliente puesto primero llega menos
Clobesol a la piel, y lo que llega se corre hacia donde no debe —la hoja
prohíbe aplicarlo en los párpados—. Su instrucción: «sí, clobesol primero y
luego cicaplast».

Se reordena la lista y se antepone un renglón que dice la secuencia completa,
porque el orden no se deduce de ver tres renglones.

2. EL PROTECTOR SOLAR EMPIEZA EL DÍA 15
----------------------------------------
Las tres hojas y las tres recetas decían «en cuanto la piel esté
completamente cerrada». Se le propuso agregar un recuadro que explicara cómo
reconocer ese cierre, y contestó: «no puede ser adivinanza. Se utiliza
protector solar a partir del día 15».

Tiene razón y es mejor: una fecha no se interpreta. La paciente no tiene que
juzgar si su piel ya cerró —y de paso el día 15 cae con margen sobre el
cierre de 7 a 10 días que la propia hoja anuncia, y después del maquillaje,
que ya estaba en el día 14—.

Las recetas cambian igual, porque las dos cosas se entregan juntas y es la
misma instrucción. En Morpheus8 y nanofat NO se toca nada: ahí la piel nunca
se abre y el protector empieza al día siguiente.

Uso:  python3 corregir_cremas_y_protector_dia15.py [indicaciones.json] [recetas.json]
"""

import json
import hashlib
import datetime
import sys

RUTA_IND = sys.argv[1] if len(sys.argv) > 1 else 'indicaciones.json'
RUTA_RX = sys.argv[2] if len(sys.argv) > 2 else 'recetas.json'

ABIERTA = ('eco2', 'deep_plane_co2', 'facial_combinada')
CERRADA = ('morpheus8', 'nanofat')

ORDEN = ('EL ORDEN DE LAS TRES IMPORTA. Primero el Clobesol, capa delgada y '
         'sólo sobre la zona tratada. Espere unos minutos, hasta que la piel '
         'ya no se vea húmeda. Después el Cicaplast sobre toda la zona, y '
         'encima la vaselina. Nunca los mezcle en la mano: eso diluye el '
         'medicamento y lo corre a donde no debe ir.')

SOLAR_VIEJO = ('Protector solar FPS 50+: en cuanto la piel esté completamente '
               'cerrada, todos los días durante 12 meses, reaplicando cada 3 '
               'horas si está al aire libre. Antes de que cierre, el sol se '
               'evita con sombra, gorra y no salir.')
SOLAR_NUEVO = ('Protector solar FPS 50+: a partir del DÍA 15, todos los días '
               'durante 12 meses, reaplicando cada 3 horas si está al aire '
               'libre. Antes del día 15 no se pone nada de eso: el sol se '
               'evita con sombra, gorra y no salir.')

RX_VIEJO = ('Aplicar en rostro y cuello todos los días EN CUANTO la piel esté '
            'completamente cerrada, reaplicando cada 3 horas si está al aire '
            'libre, durante 12 meses. Antes de que cierre, el sol se evita '
            'con sombra y gorra, no con protector.')
RX_NUEVO = ('Aplicar en rostro y cuello todos los días A PARTIR DEL DÍA 15 '
            'posterior al procedimiento, reaplicando cada 3 horas si está al '
            'aire libre, durante 12 meses. Antes del día 15 el sol se evita '
            'con sombra y gorra, no con protector.')

# ---------------------------------------------------------------------------
# 1. LAS HOJAS
# ---------------------------------------------------------------------------
cat = json.load(open(RUTA_IND, encoding='utf-8'))
H = {h['id']: h for h in cat['hojas']}

for hid in ABIERTA:
    hoja = H[hid]
    tocada = False
    for b in hoja['bloques']:
        if b['t'] != 'ul':
            continue
        if not any(y.startswith('Cicaplast') for y in b['x']):
            continue
        x = list(b['x'])
        clo = [y for y in x if y.startswith('Clobesol')]
        cic = [y for y in x if y.startswith('Cicaplast')]
        vas = [y for y in x if y.startswith('Vaselina')]
        if not (clo and cic and vas):
            raise SystemExit('en %s falta una de las tres cremas' % hid)
        resto = [y for y in x if y not in clo + cic + vas]
        resto = [SOLAR_NUEVO if y == SOLAR_VIEJO else y for y in resto]
        b['x'] = [ORDEN] + clo + cic + vas + resto
        tocada = True
        break
    if not tocada:
        raise SystemExit('no encontré la lista de cremas en %s' % hid)

    plano = json.dumps(hoja, ensure_ascii=False)
    if SOLAR_VIEJO in plano:
        raise SystemExit('%s sigue esperando el cierre para el protector' % hid)
    if 'DÍA 15' not in plano:
        raise SystemExit('%s se quedó sin la fecha del protector' % hid)
    i_clo = b['x'].index(clo[0])
    i_cic = b['x'].index(cic[0])
    if not (i_clo < i_cic):
        raise SystemExit('en %s el Cicaplast sigue antes del Clobesol' % hid)

    hoja['version'] = hashlib.sha256(json.dumps(
        {k: v for k, v in hoja.items() if k != 'version'},
        ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]
    print('hoja   %-18s -> %s' % (hid, hoja['version']))

# Donde la piel no se abre, nada cambia.
for hid in CERRADA:
    p = json.dumps(H[hid], ensure_ascii=False)
    if 'DÍA 15' in p:
        raise SystemExit('%s no debe esperar al día 15: ahí la piel no se '
                         'abre y el protector empieza mañana' % hid)
    if 'desde mañana' not in p:
        raise SystemExit('%s perdió su arranque al día siguiente' % hid)

cat['version'] = hashlib.sha256(json.dumps(
    {'hojas': cat['hojas']}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()
with open(RUTA_IND, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)
print('catálogo de indicaciones  %s' % cat['version'])

# ---------------------------------------------------------------------------
# 2. LAS RECETAS
# ---------------------------------------------------------------------------
rx = json.load(open(RUTA_RX, encoding='utf-8'))
P = {p['id']: p for p in rx['plantillas']}

for pid in ABIERTA:
    sol = [m for m in P[pid]['medicamentos']
           if m['nombre'].lower().startswith('protector solar')]
    if len(sol) != 1:
        raise SystemExit('esperaba un protector solar en la receta de %s' % pid)
    if sol[0]['indicacion'] != RX_VIEJO:
        raise SystemExit('la indicación del protector en %s ya no es la que '
                         'este script esperaba corregir' % pid)
    sol[0]['indicacion'] = RX_NUEVO
    P[pid]['version'] = hashlib.sha256(json.dumps(
        {k: v for k, v in P[pid].items() if k != 'version'},
        ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]
    print('receta %-18s -> %s' % (pid, P[pid]['version']))

for pid in CERRADA:
    sol = [m for m in P[pid]['medicamentos']
           if m['nombre'].lower().startswith('protector solar')][0]
    if 'DÍA 15' in sol['indicacion']:
        raise SystemExit('%s no lleva el día 15' % pid)

rx['version'] = hashlib.sha256(json.dumps(
    {'plantillas': rx['plantillas'], 'hojas': rx['hojas'],
     'horas': rx.get('horas')},
    ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:16]
rx['generado'] = datetime.date.today().isoformat()
with open(RUTA_RX, 'w', encoding='utf-8') as f:
    json.dump(rx, f, ensure_ascii=False, indent=1)
print('catálogo de recetas       %s' % rx['version'])
