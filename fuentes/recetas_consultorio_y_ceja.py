#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LAS RECETAS QUE FALTABAN: CEJA, IMPLANTES FACIALES Y CELLFINA
==============================================================

El 30-nov-2026 el Dr. Soto cerró el último hueco del catálogo:

  · LIFTING DE CEJA: las mismas que su Deep Plane.
  · MENTOPLASTÍA y ALOPLASTÍA: antibiótico y un par de analgésicos, igual que
    CELLFINA. Confirmó cuáles: amoxicilina/clavulanato, paracetamol y
    celecoxib.
  · IMPLANTES DE PÓMULO: por ser intraoral, antibiótico con cobertura contra
    anaerobios —escogió amoxicilina/clavulanato—, dos analgésicos y
    desinflamante.
  · INFILTRACIÓN DE CICATRICES: SIN RECETA posoperatoria.

LO QUE SE HEREDA Y NO SE INVENTA

El esqueleto de las tres de consultorio sale de su receta de endolifting, que
ya es la suya corta: el antibiótico que cambia solo según la alergia a
penicilina, y el paracetamol. Lo único que se agrega es el segundo analgésico
que él pidió, con la misma regla que llevan todas sus recetas: celecoxib, que
pasa a cada 24 horas en mayores de 65 o con función renal disminuida, y que
se cambia por ketorolaco si hay alergia a sulfas.

En la de pómulo, el desinflamante es su dexametasona 4 mg por 10 días, que es
el esteroide que él usa en prácticamente todas sus cirugías; no es un
medicamento nuevo ni una pauta inventada.

UNA COSA QUE AGREGO Y QUE ÉL NO ENUMERÓ

La de pómulo lleva también el ENJUAGUE DE CLORHEXIDINA al 0.12 %, 14 días.
No lo mencionó al dictar la receta, pero sí lo fijó como parte del
postoperatorio y está impreso en su hoja de indicaciones. Sin el renglón en
la receta, la hoja le pide a la paciente usar durante dos semanas algo que
nadie le recetó y que no va a poder surtir.                     ←CONFIRMAR

LA CONSECUENCIA DE «INFILTRACIÓN VA SIN RECETA»

Hasta hoy la hoja de infiltración de cicatrices era gemela exacta de la de
Cellfina, por instrucción suya. Ya no puede serlo: su bloque de medicamentos
empieza diciendo «tome exclusivamente los medicamentos de su receta», y ahora
no va a haber receta. Eso se corrige en `construir_hojas_consultorio.py`.

Uso:  python3 recetas_consultorio_y_ceja.py [recetas.json]
      (correr DESPUÉS de todo lo que toque las recetas de Deep Plane y
      endolifting, de donde copia renglones)
"""

import copy
import datetime
import hashlib
import json
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'recetas.json'
cat = json.load(open(RUTA, encoding='utf-8'))
P = {p['id']: p for p in cat['plantillas']}
DP = P['deep_plane']
ENDO = P['endolift']
MASTO = P['mastopexia']


def renglon_de(plantilla, clave, que):
    """Copia un renglón ya aprobado de otra receta, buscándolo por su nombre."""
    hay = [m for m in plantilla['medicamentos'] if clave in m['nombre']]
    if len(hay) != 1:
        raise SystemExit('esperaba un solo renglón de %s en %s y hallé %d: '
                         'cambió de texto y hay que volver a leerlo'
                         % (que, plantilla['id'], len(hay)))
    return copy.deepcopy(hay[0])


def pregunta_de(plantilla, ident):
    hay = [q for q in plantilla['preguntas'] if q['id'] == ident]
    if len(hay) != 1:
        raise SystemExit('no hallé la pregunta %s en %s'
                         % (ident, plantilla['id']))
    return copy.deepcopy(hay[0])


def aviso_de(plantilla, clave):
    hay = [a for a in plantilla['avisos'] if clave in a.get('texto', '')]
    if not hay:
        raise SystemExit('no hallé el aviso «%s» en %s'
                         % (clave, plantilla['id']))
    return copy.deepcopy(hay[0])


# ===========================================================================
# 1. LIFTING DE CEJA — la de Deep Plane con nombre propio
# ===========================================================================
ceja = copy.deepcopy(DP)
ceja['id'] = 'lifting_ceja'
ceja['nombre'] = 'Lifting de ceja'
ceja['procedimiento'] = 'Lifting de ceja y tercio superior'
ceja['coincide'] = ['lifting de ceja', 'levantamiento de ceja',
                    'lifting de cejas', 'tercio superior endoscopico',
                    'tercio superior endoscópico', 'browlift', 'brow lift',
                    'lifting frontal']

# ===========================================================================
# 2. LA BASE DE CONSULTORIO — antibiótico y dos analgésicos
# ===========================================================================
BASE_MEDS = [
    renglon_de(ENDO, 'Amoxicilina', 'amoxicilina/clavulanato'),
    renglon_de(ENDO, 'Clindamicina', 'clindamicina'),
    renglon_de(ENDO, 'Paracetamol', 'paracetamol'),
]
# El segundo analgésico, con las tres variantes que llevan todas sus recetas.
for clave in ('Celecoxib', 'Ketorolaco'):
    for m in MASTO['medicamentos']:
        if clave in m['nombre']:
            BASE_MEDS.append(copy.deepcopy(m))

BASE_PREGUNTAS = [
    pregunta_de(ENDO, 'peni'),
    pregunta_de(MASTO, 'sulfa'),
    pregunta_de(MASTO, 'renal'),
    pregunta_de(ENDO, 'otras'),
]
BASE_AVISOS = [
    aviso_de(MASTO, 'Alergia a sulfas: celecoxib contraindicado'),
    aviso_de(MASTO, 'Celecoxib cada 24 horas'),
    aviso_de(ENDO, 'Alergia leve a penicilina'),
    aviso_de(ENDO, 'Alergia grave a penicilina'),
    aviso_de(ENDO, 'menor de 18 años'),
]

ALARMA_IMPLANTE = [
    'Fiebre de 38 °C o más.',
    'Dolor que empeora en lugar de mejorar y no cede con sus medicamentos.',
    'Enrojecimiento que se extiende, calor, pus o mal olor en la herida.',
    'Una herida que se abre o deja ver tejido.',
    'Que el implante se sienta movido, se note un borde nuevo o la forma '
    'cambie de un día para otro.',
    'Piel sobre el implante que se torna oscura, morada o con ampollas.',
    'Inflamación que crece rápido y de un solo lado, con la piel tensa, '
    'brillante y muy dolorosa.',
]
ALARMA_CONSULTORIO = [
    'Fiebre de 38 °C o más.',
    'Dolor que empeora en lugar de mejorar y no cede con sus medicamentos.',
    'Enrojecimiento que se extiende alrededor de la zona tratada, con calor, '
    'pus o mal olor.',
    'Una zona que crece rápido, se pone tensa y muy dolorosa.',
    'Piel que se torna oscura, morada o con ampollas.',
]


def de_consultorio(ident, nombre, proc, coincide, alarma, extra=()):
    p = {
        'id': ident,
        'nombre': nombre,
        'procedimiento': proc,
        'coincide': list(coincide),
        'preguntas': copy.deepcopy(BASE_PREGUNTAS),
        'medicamentos': copy.deepcopy(BASE_MEDS) + [copy.deepcopy(x)
                                                    for x in extra],
        'profilaxis': copy.deepcopy(ENDO['profilaxis']),
        'profilaxisNota': ENDO['profilaxisNota'],
        'avisos': copy.deepcopy(BASE_AVISOS),
        'alarma': [{'t': t} for t in alarma],
        'horaNota': ENDO['horaNota'],
    }
    return p


MENTO = de_consultorio(
    'mentoplastia', 'Mentoplastía', 'Mentoplastía con implante',
    ['mentoplastia', 'mentoplastía', 'implante de menton',
     'implante de mentón', 'genioplastia de aumento'], ALARMA_IMPLANTE)
ALO = de_consultorio(
    'aloplastia', 'Aloplastía', 'Aloplastía facial con implante',
    ['aloplastia', 'aloplastía', 'aloplastia facial',
     'implante facial aloplastico', 'implante facial aloplástico'],
    ALARMA_IMPLANTE)
CELL = de_consultorio(
    'cellfina', 'Cellfina', 'Cellfina® — tratamiento de celulitis',
    ['cellfina', 'cellfina para celulitis', 'subcision de celulitis',
     'subcisión de celulitis'], ALARMA_CONSULTORIO)

# ===========================================================================
# 3. IMPLANTES DE PÓMULO — lo de arriba más desinflamante y enjuague
# ===========================================================================
DEXA = renglon_de(MASTO, 'Dexametasona', 'dexametasona')
CLORHEX = {
    'hoja': 'general',
    'nombre': 'Clorhexidina 0.12 %, solución para enjuague bucal.',
    'indicacion': 'Haga buches suaves con 15 mL durante 30 segundos y escupa, '
                  'dos veces al día —después del desayuno y antes de dormir—, '
                  'durante 14 días. No la diluya, no la trague y no coma ni '
                  'beba en la media hora siguiente. Es normal que los dientes '
                  'se manchen mientras la usa; la mancha se quita después con '
                  'una limpieza dental.',
    'cantidad': '1 frasco de 240 mL',
    'duracion': '14 días',
    'horario': {'n': 'Enjuague de clorhexidina', 'h': ['09:00', '22:00']},
}
POMULO = de_consultorio(
    'implantes_pomulo', 'Implantes de pómulo',
    'Implantes de pómulo (abordaje intraoral)',
    ['implantes de pomulo', 'implantes de pómulo', 'implante malar',
     'implantes malares', 'aumento de pomulos', 'aumento de pómulos'],
    ALARMA_IMPLANTE + [
        'Una herida de dentro de la boca que se abre, sangra o deja ver el '
        'implante.',
        'Mal sabor persistente, mal olor o salida de pus por la boca.',
    ],
    extra=[DEXA, CLORHEX])
POMULO['avisos'].insert(0, {
    'si': {},
    'tono': 'ojo',
    'texto': 'Abordaje INTRAORAL: el antibiótico se escogió por su cobertura '
             'contra anaerobios de boca. Si hay alergia a penicilina, la '
             'receta cambia sola a clindamicina, que también los cubre.',
})

# ===========================================================================
# 4. INFILTRACIÓN DE CICATRICES — sin receta, y que no quede una vieja
# ===========================================================================
cat['plantillas'] = [p for p in cat['plantillas']
                     if p['id'] != 'infiltracion_cicatrices']

# ===========================================================================
# REDES DE SEGURIDAD
# ===========================================================================
NUEVAS = [ceja, MENTO, ALO, CELL, POMULO]

# 1. Las de consultorio llevan lo que él pidió: un antibiótico que cambia con
#    la alergia y DOS analgésicos.
for p in (MENTO, ALO, CELL, POMULO):
    atb = [m for m in p['medicamentos'] if m['hoja'] == 'antibiotico']
    if len(atb) != 2 or not all(m.get('si', {}).get('peni') for m in atb):
        raise SystemExit('%s: el antibiótico no depende de la alergia'
                         % p['id'])
    nombres = ' '.join(m['nombre'] for m in p['medicamentos'])
    if 'Paracetamol' not in nombres:
        raise SystemExit('%s: falta el paracetamol' % p['id'])
    aines = [m for m in p['medicamentos']
             if 'Celecoxib' in m['nombre'] or 'Ketorolaco' in m['nombre']]
    if len(aines) != 3:
        raise SystemExit('%s: faltan las variantes del segundo analgésico'
                         % p['id'])
    if not any(m.get('si', {}).get('sulfa') is True for m in aines):
        raise SystemExit('%s: sin alternativa para la alergia a sulfas'
                         % p['id'])
    # 2. Nada de cirugía mayor en una receta de consultorio.
    for sobra in ('Amlodipino', 'Metoprolol', 'Captopril', 'Rivaroxab',
                  'Clonazepam', 'Tramadol', 'Bencidamina'):
        if sobra.lower() in nombres.lower():
            raise SystemExit('%s: se coló %s, que es de cirugía abierta'
                             % (p['id'], sobra))

# 3. Sólo la de pómulo lleva boca y desinflamante.
for p in (MENTO, ALO, CELL):
    n = ' '.join(m['nombre'] for m in p['medicamentos'])
    if 'Clorhexidina' in n:
        raise SystemExit('%s es extraoral y no lleva enjuague' % p['id'])
    if 'Dexametasona' in n:
        raise SystemExit('%s no lleva desinflamante: él no lo pidió' % p['id'])
np = ' '.join(m['nombre'] for m in POMULO['medicamentos'])
for falta in ('Clorhexidina', 'Dexametasona', 'Amoxicilina'):
    if falta not in np:
        raise SystemExit('la de pómulo se quedó sin %s' % falta)

# 4. Mentoplastía y aloplastía son gemelas exactas, y Cellfina comparte el
#    cuerpo de medicamentos pero no sus signos de alarma.
a = json.dumps(MENTO['medicamentos'], ensure_ascii=False)
b = json.dumps(ALO['medicamentos'], ensure_ascii=False)
c = json.dumps(CELL['medicamentos'], ensure_ascii=False)
if not (a == b == c):
    raise SystemExit('las tres de consultorio deben llevar los mismos '
                     'medicamentos: él dijo «igual que Cellfina»')
if json.dumps(MENTO['alarma']) == json.dumps(CELL['alarma']):
    raise SystemExit('Cellfina no lleva implante: sus alarmas no pueden ser '
                     'las del implante')

# 5. La de ceja es la de Deep Plane salvo nombre y procedimiento.
if json.dumps(ceja['medicamentos'], ensure_ascii=False) != \
        json.dumps(DP['medicamentos'], ensure_ascii=False):
    raise SystemExit('la de ceja dejó de ser la de Deep Plane')
if 'acelift' in ceja['procedimiento'] or 'eep' in ceja['nombre']:
    raise SystemExit('la de ceja sigue nombrando al facelift')

# 6. La infiltración de cicatrices NO tiene receta, y nadie se la propone.
if any(p['id'] == 'infiltracion_cicatrices' for p in cat['plantillas']):
    raise SystemExit('la infiltración no debe tener receta')

# 7. Las palabras de búsqueda no se pisan.
ids_nuevos = {p['id'] for p in NUEVAS}
for p in NUEVAS:
    for otra in cat['plantillas']:
        if otra['id'] in ids_nuevos:
            continue
        for cc in p['coincide']:
            if cc in (otra.get('coincide') or []):
                raise SystemExit('«%s» ya la usa la receta %s'
                                 % (cc, otra['id']))

# ---------------------------------------------------------------------------
VECINAS = {'lifting_ceja': 'deep_plane', 'mentoplastia': 'rinoplastia',
           'aloplastia': 'mentoplastia', 'implantes_pomulo': 'aloplastia',
           'cellfina': 'morpheus8'}
for p in NUEVAS:
    cat['plantillas'] = [x for x in cat['plantillas'] if x['id'] != p['id']]
    vecina = VECINAS[p['id']]
    donde = [i for i, x in enumerate(cat['plantillas'])
             if x['id'] == vecina]
    pos = donde[0] + 1 if donde else len(cat['plantillas'])
    cat['plantillas'].insert(pos, p)

if len(cat['plantillas']) < 23:
    raise SystemExit('el catálogo encogió: %d' % len(cat['plantillas']))

for p in cat['plantillas']:
    p['version'] = hashlib.sha256(json.dumps(
        {k: v for k, v in p.items() if k != 'version'},
        ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]
cat['version'] = hashlib.sha256(json.dumps(
    {'plantillas': cat['plantillas'], 'hojas': cat['hojas'],
     'horas': cat.get('horas')}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()
with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

for p in NUEVAS:
    print('receta %-20s %s · %d medicamentos'
          % (p['id'], p['version'], len(p['medicamentos'])))
print('infiltración de cicatrices  sin receta, por indicación suya')
print('catálogo de recetas         %s · %d plantillas'
      % (cat['version'], len(cat['plantillas'])))
