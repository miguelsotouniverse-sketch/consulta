#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MONTELUKAST EN TODA MAMA CON IMPLANTE, Y LAS DOS RECETAS QUE FALTABAN
======================================================================

El 30-nov-2026 el Dr. Soto cerró dos huecos de las recetas de mama:

  1. MAMOPLASTIA DE AUMENTO y REDUCCIÓN MAMARIA llevan los mismos
     medicamentos que su mastopexia. Se crean con nombre propio, igual que se
     hizo con el cambio de implantes, por la regla que él fijó: cada
     procedimiento con su nombre aunque el contenido sea idéntico.

  2. MONTELUKAST 10 mg cada 24 horas por 6 meses, para profilaxis de
     contractura capsular, en TODA cirugía de mama DONDE HAYA IMPLANTE.

POR QUÉ EL MONTELUKAST NO PUEDE IR FIJO

Porque «cirugía de mama» y «cirugía de mama con implante» no son lo mismo, y
en varias de estas recetas depende del día: una mastopexia puede llevar
implante o no; un «cambio o retiro» puede terminar sin implante alguno; una
reducción normalmente no lleva. Si el renglón fuera fijo, se le recetarían
seis meses de un medicamento a quien no tiene nada que proteger —y, peor, en
el explante el papel diría que trae implante.

Así que entra una pregunta nueva, «¿Se colocaron implantes?», al lado de la
que ya existe sobre el plano retromuscular, y el montelukast cuelga de ella.
Es la misma regla que él fijó el 24-nov para el relajante muscular: no se da
por supuesto, se pregunta.

OJO CON EL PLANO: la pregunta del plano retromuscular y ésta son distintas y
las dos siguen haciéndose. El plano decide el relajante del pectoral; la
presencia del implante decide el montelukast. Un implante subglandular no
lleva relajante y sí lleva montelukast.

Uso:  python3 montelukast_y_recetas_mama.py [recetas.json]
      (correr DESPUÉS de todo lo que toque la receta de mastopexia)
"""

import copy
import datetime
import hashlib
import json
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'recetas.json'
cat = json.load(open(RUTA, encoding='utf-8'))
P = {p['id']: p for p in cat['plantillas']}
MASTO = P['mastopexia']

# ---------------------------------------------------------------------------
# 1. LAS DOS RECETAS NUEVAS, clonadas de mastopexia
# ---------------------------------------------------------------------------
NUEVAS = [
    ('mamoplastia_aumento', 'Mamoplastia de aumento',
     'Mamoplastia de aumento con implantes',
     ['mamoplastia de aumento', 'mamoplastía de aumento', 'aumento mamario',
      'aumento de busto', 'aumento de senos', 'protesis mamarias',
      'prótesis mamarias']),
    ('reduccion_mamaria', 'Reducción mamaria o de pezón',
     'Reducción mamaria o de pezón',
     ['reduccion mamaria', 'reducción mamaria', 'mamoplastia de reduccion',
      'mamoplastía de reducción', 'reduccion de pezon', 'reducción de pezón',
      'reduccion de senos', 'reducción de senos']),
]
for ident, nombre, proc, coincide in NUEVAS:
    nueva = copy.deepcopy(MASTO)
    nueva['id'] = ident
    nueva['nombre'] = nombre
    nueva['procedimiento'] = proc
    nueva['coincide'] = list(coincide)
    cat['plantillas'] = [p for p in cat['plantillas'] if p['id'] != ident]
    pos = [i for i, p in enumerate(cat['plantillas'])
           if p['id'] == 'mastopexia'][0]
    cat['plantillas'].insert(pos + 1, nueva)
P = {p['id']: p for p in cat['plantillas']}

# ---------------------------------------------------------------------------
# 2. LA PREGUNTA Y EL MONTELUKAST
# ---------------------------------------------------------------------------
CON_IMPLANTE_POSIBLE = ['mastopexia', 'mamoplastia_aumento',
                        'reduccion_mamaria', 'cambio_implantes',
                        'cuerpo_combinada']

PREGUNTA = {
    'id': 'implante',
    'etiqueta': 'Se colocaron implantes',
    'tipo': 'sino',
    'obligatoria': True,
    'enPie': True,
    'pieSi': 'con implante mamario',
    'pieNo': 'sin implante mamario',
    'ayuda': 'Decide si la receta lleva el montelukast para profilaxis de '
             'contractura capsular. Es una pregunta DISTINTA de la del plano: '
             'el plano decide el relajante del pectoral, y esto decide el '
             'montelukast. Un implante subglandular no lleva relajante y sí '
             'lleva montelukast. Si se retiraron sin colocar otros, conteste '
             'que no.',
}

MONTELUKAST = {
    'hoja': 'general',
    'nombre': 'Montelukast 10 mg, tabletas.',
    'indicacion': 'Tomar 1 tableta vía oral cada 24 horas, por la noche, '
                  'durante 6 meses. Sirve para reducir el riesgo de '
                  'contractura capsular, que es el endurecimiento de la '
                  'cápsula que el cuerpo forma alrededor del implante. Son '
                  'seis meses completos: no lo suspenda porque se sienta '
                  'bien, porque la mama esté suave o porque se le acabe la '
                  'caja; pídanos la siguiente. Si llega a tener cambios de '
                  'ánimo, sueños muy vívidos, insomnio o ansiedad, '
                  'suspéndalo y avísenos.',
    'cantidad': '30 tabletas por mes, 180 en total',
    'duracion': '6 meses',
    'horario': {'n': 'Montelukast (noche)', 'h': ['22:00']},
    'si': {'implante': True},
}

AVISO = {
    'si': {'implante': True},
    'tono': '',
    'texto': 'Montelukast 10 mg por 6 meses como profilaxis de contractura '
             'capsular. Es un uso fuera de indicación de etiqueta: coméntelo '
             'con la paciente y anote en el expediente que se le explicó. '
             'Vigile síntomas neuropsiquiátricos, que es la advertencia '
             'formal del fármaco.',
}

tocadas = 0
for ident in CON_IMPLANTE_POSIBLE:
    p = P.get(ident)
    if not p:
        raise SystemExit('no existe la receta %s' % ident)

    # La pregunta, junto a la del plano y sin duplicarla.
    p['preguntas'] = [q for q in p['preguntas'] if q['id'] != 'implante']
    donde = [i for i, q in enumerate(p['preguntas']) if q['id'] == 'retro']
    pos = donde[0] if donde else len(p['preguntas'])
    p['preguntas'].insert(pos, copy.deepcopy(PREGUNTA))

    # El medicamento, después del relajante si lo hay, para que los dos
    # renglones que dependen del implante queden juntos en el papel.
    p['medicamentos'] = [m for m in p['medicamentos']
                         if 'Montelukast' not in m['nombre']]
    donde = [i for i, m in enumerate(p['medicamentos'])
             if 'Ciclobenzaprina' in m['nombre']]
    pos = donde[0] + 1 if donde else len(p['medicamentos'])
    p['medicamentos'].insert(pos, copy.deepcopy(MONTELUKAST))

    p['avisos'] = [a for a in p['avisos']
                   if 'Montelukast' not in a.get('texto', '')]
    p['avisos'].insert(0, copy.deepcopy(AVISO))
    tocadas += 1

# ---------------------------------------------------------------------------
# REDES DE SEGURIDAD
# ---------------------------------------------------------------------------
# 1. El montelukast NUNCA sale sin implante. Ésta es la red que importa: seis
#    meses de un medicamento para proteger algo que no existe, y un papel que
#    le diría a una paciente explantada que trae implante.
for ident in CON_IMPLANTE_POSIBLE:
    p = P[ident]
    mon = [m for m in p['medicamentos'] if 'Montelukast' in m['nombre']]
    if len(mon) != 1:
        raise SystemExit('%s: esperaba un montelukast y hay %d'
                         % (ident, len(mon)))
    if mon[0].get('si', {}).get('implante') is not True:
        raise SystemExit('%s: el montelukast no depende del implante' % ident)
    if '6 meses' not in mon[0]['indicacion']:
        raise SystemExit('%s: el montelukast perdió sus 6 meses' % ident)
    if not any(q['id'] == 'implante' and q.get('obligatoria')
               for q in p['preguntas']):
        raise SystemExit('%s: la pregunta del implante falta o es opcional'
                         % ident)

# 2. Las dos preguntas siguen siendo DISTINTAS y las dos se hacen. Si alguien
#    las fusiona, un implante subglandular se queda sin montelukast.
for ident in CON_IMPLANTE_POSIBLE:
    ids = [q['id'] for q in P[ident]['preguntas']]
    if ids.count('implante') != 1 or ids.count('retro') != 1:
        raise SystemExit('%s: deben estar las dos preguntas, una sola vez '
                         'cada una: %s' % (ident, ids))
    cic = [m for m in P[ident]['medicamentos']
           if 'Ciclobenzaprina' in m['nombre']]
    if len(cic) != 1 or cic[0].get('si', {}).get('retro') is not True:
        raise SystemExit('%s: el relajante dejó de depender del plano'
                         % ident)

# 3. Donde NO hay implante posible, el montelukast no se coló.
for p in cat['plantillas']:
    if p['id'] in CON_IMPLANTE_POSIBLE:
        continue
    if any('Montelukast' in m['nombre'] for m in p['medicamentos']):
        raise SystemExit('el montelukast se coló en %s' % p['id'])

# 4. Las dos recetas nuevas son la de mastopexia salvo nombre, identificador,
#    procedimiento y palabras de búsqueda.
for ident, nombre, proc, _ in NUEVAS:
    a = json.dumps(P[ident]['medicamentos'], ensure_ascii=False)
    b = json.dumps(MASTO['medicamentos'], ensure_ascii=False)
    if a != b:
        raise SystemExit('%s dejó de llevar los mismos medicamentos que '
                         'mastopexia' % ident)
    if P[ident]['procedimiento'] != proc:
        raise SystemExit('%s no dice su propio procedimiento' % ident)
    if 'astopexia' in json.dumps(
            {k: v for k, v in P[ident].items()
             if k in ('id', 'nombre', 'procedimiento', 'coincide')},
            ensure_ascii=False):
        raise SystemExit('%s sigue nombrando a la mastopexia' % ident)

# 5. Nadie le roba la sugerencia a nadie entre las de mama.
import unicodedata


def plano(t):
    t = unicodedata.normalize('NFD', str(t or '').lower())
    return ''.join(c for c in t if unicodedata.category(c) != 'Mn').strip()


ESPERA = {
    'Mamoplastia de aumento': 'mamoplastia_aumento',
    'Aumento mamario': 'mamoplastia_aumento',
    'Reducción mamaria': 'reduccion_mamaria',
    'Reducción de pezón': 'reduccion_mamaria',
    'Mastopexia': 'mastopexia',
    'Cambio de implantes': 'cambio_implantes',
    'Retiro de implantes': 'cambio_implantes',
}
for proc, quien in ESPERA.items():
    hay = [p['id'] for p in cat['plantillas']
           if any(plano(c) in plano(proc) for c in (p.get('coincide') or []))]
    largo, mejor, empate = -1, None, False
    for p in cat['plantillas']:
        suyo = -1
        for c in (p.get('coincide') or []):
            q = plano(c)
            if q and q in plano(proc) and len(q) > suyo:
                suyo = len(q)
        if suyo < 0:
            continue
        if suyo > largo:
            largo, mejor, empate = suyo, p['id'], False
        elif suyo == largo:
            empate = True
    sale = None if empate else mejor
    if sale != quien:
        raise SystemExit('«%s» propone la receta %s y esperaba %s'
                         % (proc, sale, quien))

if len(cat['plantillas']) < 19:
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

print('recetas nuevas            mamoplastia_aumento, reduccion_mamaria')
print('montelukast condicionado  en %d recetas de mama' % tocadas)
print('catálogo de recetas       %s · %d plantillas'
      % (cat['version'], len(cat['plantillas'])))
