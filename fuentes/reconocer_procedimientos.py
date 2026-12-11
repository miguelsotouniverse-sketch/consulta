#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QUÉ PROCEDIMIENTO RECONOCE CADA HOJA Y CADA RECETA
===================================================

El 29-nov-2026, al revisar qué le faltaba al expediente para estar completo,
salió un defecto que llevaba meses ahí y que nadie podía ver desde adentro de
la aplicación:

  «ENDOLIFTING FACIAL» PROPONÍA LA HOJA Y LA RECETA DEL DEEP PLANE.

La causa, verificada en los datos: la de Deep Plane reconoce «lifting facial»,
y esa cadena está dentro de «endo-LIFTING FACIAL». Las hojas y la receta de
endolifting tenían su lista de reconocimiento VACÍA, así que no competían.
A una paciente de endolifting —ambulatoria, sedación más local, receta de tres
medicamentos— se le proponía la hoja del facelift completo y una receta de
dieciocho, con dos antihipertensivos.

El segundo caso: «DEEP PLANE + LÁSER CO₂» proponía la de Deep Plane sola, sin
el valaciclovir de la profilaxis antiviral ni el Clobesol. Misma causa: la
combinada tenía la lista vacía.

Y el tercero, el más silencioso: EL SUBÍNDICE ₂. Sus propias hojas escriben
«CO₂» con el subíndice tipográfico, que no es un acento y no lo quita la
normalización; «laser co₂» nunca coincidía con «laser co2». Eso se arregló en
index.html, no aquí.

LO QUE HACE ESTE SCRIPT

Llena las listas vacías de las once hojas y seis recetas que las tenían, con
dos mecanismos:

  · `coincide` — cualquiera de estas cadenas basta. Para procedimientos
    sueltos.
  · `requiere` — TODAS tienen que aparecer. Para las combinadas, que es lo que
    de verdad las distingue: «Deep Plane + CO₂» pide «deep plane» Y «co2», sin
    importar cómo se haya tecleado el título, y no se dispara con un Deep
    Plane solo. Una combinada reconoce más texto que cualquiera de sus partes,
    así que siempre les gana.

LAS CUATRO QUE SE QUEDAN VACÍAS A PROPÓSITO: faja, recomendaciones
preoperatorias, solicitud de laboratorios y VITALIA. No son procedimientos y
no deben proponerse solas al capturar uno.

Uso:  python3 reconocer_procedimientos.py [indicaciones.json] [recetas.json]
"""

import datetime
import hashlib
import json
import sys
import unicodedata

RUTA_IND = sys.argv[1] if len(sys.argv) > 1 else 'indicaciones.json'
RUTA_REC = sys.argv[2] if len(sys.argv) > 2 else 'recetas.json'

ind = json.load(open(RUTA_IND, encoding='utf-8'))
rec = json.load(open(RUTA_REC, encoding='utf-8'))

# ---------------------------------------------------------------------------
# HOJAS
# ---------------------------------------------------------------------------
HOJAS = {
    'endolift_facial': {'coincide': [
        'endolifting facial', 'endolift facial', 'endolifting de cara',
        'endolifting de rostro', 'endolifting facial con fibra laser']},
    'endolift_corporal': {'coincide': [
        'endolifting corporal', 'endolift corporal',
        'endolifting de cuerpo', 'endolifting corporal con fibra laser']},
    'deep_plane_co2': {'requiere': ['deep plane', 'co2']},
    'facial_combinada': {'requiere': ['deep plane', 'blefaro']},
    'rino_blefaro': {'requiere': ['rinoplastia', 'blefaro']},
    'body360_ribxcar': {'requiere': ['lipoescultura', 'ribxcar']},
    'cuerpo_combinada': {'requiere': ['abdominoplastia', 'mastopexia']},
}
# Las cuatro que no son procedimientos y no deben proponerse.
NO_PROPONEN = ['faja', 'preoperatorias', 'laboratorios', 'vitalia']

# ---------------------------------------------------------------------------
# RECETAS
# ---------------------------------------------------------------------------
RECETAS = {
    'endolift': {'coincide': [
        'endolifting', 'endolift', 'endolifting facial',
        'endolifting corporal']},
    'eco2': {'coincide': [
        'eco2', 'e co2', 'laser co2', 'laser de co2', 'laser ablativo',
        'resurfacing']},
    'deep_plane_co2': {'requiere': ['deep plane', 'co2']},
    'facial_combinada': {'requiere': ['deep plane', 'blefaro']},
    'rino_blefaro': {'requiere': ['rinoplastia', 'blefaro']},
    'cuerpo_combinada': {'requiere': ['abdominoplastia', 'mastopexia']},
}

H = {h['id']: h for h in ind['hojas']}
P = {p['id']: p for p in rec['plantillas']}

for ident, reglas in HOJAS.items():
    if ident not in H:
        raise SystemExit('no existe la hoja %s' % ident)
    H[ident].update(reglas)
for ident, reglas in RECETAS.items():
    if ident not in P:
        raise SystemExit('no existe la receta %s' % ident)
    P[ident].update(reglas)


# ---------------------------------------------------------------------------
# LA REGLA, REPRODUCIDA TAL CUAL CORRE EN LA APLICACIÓN
# ---------------------------------------------------------------------------
def plano(t):
    t = unicodedata.normalize('NFD', str(t or '').lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    SUB, SUP = '₀₁₂₃₄₅₆₇₈₉', '⁰¹²³⁴⁵⁶⁷⁸⁹'
    return ''.join(str(SUB.index(c)) if c in SUB
                   else str(SUP.index(c)) if c in SUP
                   else c for c in t).strip()


def sugerida(lista, proc):
    proc = plano(proc)
    mejor, largo, empate = None, -1, False
    for x in lista:
        suyo = -1
        req = x.get('requiere') or []
        if req:
            ps = [plano(c) for c in req]
            if all(p and p in proc for p in ps):
                suyo = 1000 + sum(len(p) for p in ps)   # combinada completa gana siempre (11-dic-2026)
        for c in (x.get('coincide') or []):
            p = plano(c)
            if p and p in proc and len(p) > suyo:
                suyo = len(p)
        if suyo < 0:
            continue
        if suyo > largo:
            largo, mejor, empate = suyo, x, False
        elif suyo == largo:
            empate = True
    return None if empate else mejor


# ---------------------------------------------------------------------------
# REDES DE SEGURIDAD
# ---------------------------------------------------------------------------
# 1. NINGÚN PROCEDIMIENTO PROPONE LO DE OTRA CIRUGÍA. Ésta es la red que no
#    existía y por eso el error del endolifting vivió meses. Se prueba con el
#    nombre de cada hoja y con las formas en que él los teclea de verdad,
#    incluido el subíndice.
CASOS = [
    ('Deep Plane Facelift', 'deep_plane', 'deep_plane'),
    ('Deep Plane Facelift completo + láser CO₂', 'deep_plane_co2',
     'deep_plane_co2'),
    ('Deep plane + CO2', 'deep_plane_co2', 'deep_plane_co2'),
    ('Deep Plane de cuello + blefaroplastia', 'facial_combinada',
     'facial_combinada'),
    ('Endolifting facial', 'endolift_facial', 'endolift'),
    ('Endolift facial', 'endolift_facial', 'endolift'),
    ('Endolifting corporal', 'endolift_corporal', 'endolift'),
    ('Láser eCO₂', 'eco2', 'eco2'),
    ('Láser eCO2', 'eco2', 'eco2'),
    ('Rinoplastia', 'rinoplastia', 'rinoplastia'),
    ('Rinoplastia + blefaroplastia', 'rino_blefaro', 'rino_blefaro'),
    ('Blefaroplastia', 'blefaroplastia', 'blefaroplastia'),
    ('Lipoescultura Body360', 'lipoescultura', 'body360'),
    # Para la combinada de cuerpo no hay receta propia y la de Body360 es la
    # que manda: la lipoescultura es la cirugía mayor de las dos y su receta
    # ya trae el anticoagulante. La de RibXcar sola se queda atrás, que es lo
    # correcto.
    ('Lipoescultura + RibXcar', 'body360_ribxcar', 'body360'),
    ('RibXcar', 'ribxcar', 'ribxcar'),
    ('Body 500', 'body500', 'body360'),
    ('Tummy 360', 'tummy360', 'body360'),
    ('Abdominoplastia', 'abdominoplastia', 'abdominoplastia'),
    ('Abdominoplastia + lipoescultura + mastopexia con implantes',
     'cuerpo_combinada', 'cuerpo_combinada'),
    ('Mastopexia', 'mastopexia', 'mastopexia'),
    ('Cambio de implantes', 'cambio_implantes', 'cambio_implantes'),
    ('Mamoplastia de aumento', 'mamoplastia_aumento', 'mamoplastia_aumento'),
    ('Reducción mamaria', 'reduccion_mamaria', 'reduccion_mamaria'),
    ('Lipotransferencia a glúteos', 'lipotransferencia_gluteos', 'body360'),
    ('Otoplastia', 'otoplastia', 'otoplastia'),
    ('Morpheus8', 'morpheus8', 'morpheus8'),
    ('Nanofat', 'nanofat', 'nanofat'),
    ('Lifting de ceja', 'lifting_ceja', 'lifting_ceja'),
    ('Mentoplastía', 'mentoplastia', 'mentoplastia'),
    ('Aloplastía', 'aloplastia', 'aloplastia'),
    ('Implantes de pómulo', 'implantes_pomulo', 'implantes_pomulo'),
    ('Cellfina', 'cellfina', 'cellfina'),
    ('Infiltración de cicatrices', 'infiltracion_cicatrices', None),
]
errores = []
for proc, hoja_ok, receta_ok in CASOS:
    h = sugerida(ind['hojas'], proc)
    p = sugerida(rec['plantillas'], proc)
    hid = h['id'] if h else None
    pid = p['id'] if p else None
    if hid != hoja_ok:
        errores.append('«%s» propone la hoja %s y esperaba %s'
                       % (proc, hid, hoja_ok))
    if pid != receta_ok:
        errores.append('«%s» propone la receta %s y esperaba %s'
                       % (proc, pid, receta_ok))
if errores:
    raise SystemExit('\n'.join(errores))

# 2. Las cuatro que no son procedimientos siguen sin proponerse nunca.
for ident in NO_PROPONEN:
    if H[ident].get('coincide') or H[ident].get('requiere'):
        raise SystemExit('«%s» no es un procedimiento y no debe proponerse'
                         % ident)

# 3. Una combinada nunca se dispara con una de sus partes sola.
for proc, no_debe in (('Deep Plane Facelift', 'deep_plane_co2'),
                      ('Rinoplastia', 'rino_blefaro'),
                      ('Blefaroplastia', 'rino_blefaro'),
                      ('Mastopexia', 'cuerpo_combinada'),
                      ('RibXcar', 'body360_ribxcar')):
    h = sugerida(ind['hojas'], proc)
    if h and h['id'] == no_debe:
        raise SystemExit('«%s» disparó la combinada %s' % (proc, no_debe))

# 4. Ya no queda ninguna hoja de procedimiento sin con qué reconocerse.
mudas = [h['id'] for h in ind['hojas']
         if h['id'] not in NO_PROPONEN
         and not h.get('coincide') and not h.get('requiere')]
if mudas:
    raise SystemExit('estas hojas no reconocen nada: %s' % ', '.join(mudas))
# La preoperatoria no reconoce procedimientos a propósito: vive en su propio
# documento y se escoge a mano. Si se propusiera por nombre, un «Deep Plane»
# capturado tendría dos candidatas y la aplicación callaría.
SIN_RECONOCER = ['preoperatoria']
mudas = [p['id'] for p in rec['plantillas']
         if p['id'] not in SIN_RECONOCER
         and not p.get('coincide') and not p.get('requiere')]
if mudas:
    raise SystemExit('estas recetas no reconocen nada: %s' % ', '.join(mudas))

# ---------------------------------------------------------------------------
for h in ind['hojas']:
    h['version'] = hashlib.sha256(json.dumps(
        {k: v for k, v in h.items() if k != 'version'},
        ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]
for p in rec['plantillas']:
    p['version'] = hashlib.sha256(json.dumps(
        {k: v for k, v in p.items() if k != 'version'},
        ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]

ind['version'] = hashlib.sha256(json.dumps(
    {'hojas': ind['hojas']}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
ind['generado'] = datetime.date.today().isoformat()
rec['version'] = hashlib.sha256(json.dumps(
    {'plantillas': rec['plantillas'], 'hojas': rec['hojas'],
     'horas': rec.get('horas')}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
rec['generado'] = datetime.date.today().isoformat()

with open(RUTA_IND, 'w', encoding='utf-8') as f:
    json.dump(ind, f, ensure_ascii=False, indent=1)
with open(RUTA_REC, 'w', encoding='utf-8') as f:
    json.dump(rec, f, ensure_ascii=False, indent=1)

print('hojas con reconocimiento nuevo    %d' % len(HOJAS))
print('recetas con reconocimiento nuevo  %d' % len(RECETAS))
print('procedimientos probados           %d, ninguno propone lo de otro'
      % len(CASOS))
print('catálogo de indicaciones          %s' % ind['version'])
print('catálogo de recetas               %s' % rec['version'])
