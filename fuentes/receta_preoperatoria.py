#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RECETA PREOPERATORIA — LO QUE SE TOMA ANTES DE ENTRAR A QUIRÓFANO
==================================================================

El 2-dic-2026 el Dr. Soto pidió un formato para imprimir los medicamentos que
sus pacientes toman el día ANTES del Deep Plane: amlodipino 5 mg, y además
valaciclovir cuando el procedimiento incluye láser CO₂.

POR QUÉ NO BASTABA CON LO QUE YA HABÍA

Los dos medicamentos YA ESTÁN en sus recetas posoperatorias, y las dos
indicaciones dicen con todas sus letras que empiezan antes: el amlodipino «la
primera tableta se toma la MAÑANA ANTERIOR a la cirugía», y el valaciclovir
«empezando el día ANTES del procedimiento». El problema es de tiempos: esa
receta se entrega al alta, cuando el día anterior ya pasó. La paciente no
tenía con qué ir a la farmacia a tiempo.

EL RIESGO QUE ESTO INTRODUCE, Y CÓMO QUEDA ATENDIDO

Al entregar los dos medicamentos en dos recetas distintas —una antes y otra al
alta—, una paciente puede entender que son tratamientos distintos, comprar dos
cajas y tomar doble dosis de un antihipertensivo. Por eso:

  · Cada renglón de esta receta lo dice en su propio texto: es el MISMO
    tratamiento que volverá a ver en su receta posoperatoria, no una dosis
    extra.
  · Y la receta lleva un aviso para el médico recordándoselo al entregarla.

No se cambió ninguna de las 24 recetas posoperatorias: ahí los renglones ya
están bien escritos y modificarlas por esto habría sido mover 24 documentos
para arreglar uno.

LO QUE LLEVA Y LO QUE NO

Exactamente lo que él dictó: amlodipino siempre, valaciclovir sólo si hay
láser CO₂ —y por eso la receta lo PREGUNTA, igual que las demás preguntan el
plano del implante o la alergia—. Nada más. El metoprolol no entra: su
protocolo lo arranca el día del alta, no antes.

Los dos renglones se copian de sus recetas ya aprobadas, no se reescriben: el
amlodipino de la de Deep Plane y el valaciclovir de la de Deep Plane + CO₂.

Uso:  python3 receta_preoperatoria.py [recetas.json] [campos.json]
      (correr DESPUÉS de todo lo que toque esas dos recetas)
"""

import copy
import datetime
import hashlib
import json
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'recetas.json'
RUTA_CAMPOS = sys.argv[2] if len(sys.argv) > 2 else 'campos.json'
cat = json.load(open(RUTA, encoding='utf-8'))
P = {p['id']: p for p in cat['plantillas']}


def renglon(ident, clave, que):
    hay = [m for m in P[ident]['medicamentos'] if clave in m['nombre']]
    if len(hay) != 1:
        raise SystemExit('esperaba un solo renglón de %s en %s y hallé %d'
                         % (que, ident, len(hay)))
    return copy.deepcopy(hay[0])


# ---------------------------------------------------------------------------
# EL MOMENTO DE CADA RECETA
# ---------------------------------------------------------------------------
# Las 24 que había se entregan al alta; ésta se entrega antes. La aplicación
# usa esta marca para no ofrecer una receta posoperatoria dentro del documento
# preoperatorio ni al revés: 24 plantillas en un selector son 24 maneras de
# escoger la equivocada con prisa.
for p in cat['plantillas']:
    p.setdefault('momento', 'post')

AMLO = renglon('deep_plane', 'Amlodipino', 'amlodipino')
VALA = renglon('deep_plane_co2', 'Valaciclovir', 'valaciclovir')

MISMO = (' Este medicamento volverá a aparecer en la receta que se le entrega '
         'al salir: es el MISMO tratamiento, no una dosis adicional. No '
         'compre otra caja ni duplique la toma.')
AMLO['indicacion'] = AMLO['indicacion'] + MISMO
VALA['indicacion'] = VALA['indicacion'] + MISMO
VALA['si'] = {'co2': True}

PREOP = {
    'id': 'preoperatoria',
    'nombre': 'Preoperatoria — lo que se toma antes de la cirugía',
    'momento': 'pre',
    # Sin procedimiento fijo a propósito: ésta sirve para la cirugía que diga
    # el expediente, y la ficha impresa cae al nombre capturado en el
    # consentimiento. Y pide la FECHA de la cirugía, porque «la mañana
    # anterior» no es una instrucción si el papel no dice anterior a qué día.
    'procedimiento': '',
    'conFechaCirugia': True,
    'coincide': [],
    # El papel tiene que decir, en lo primero que se lee, cuál de las dos
    # recetas es. Sin el sufijo las dos se titulan «RECETA» y las dos traen
    # amlodipino: ahí es donde una paciente compra dos cajas.
    'sufijoTitulo': ' — antes de la cirugía',
    'paraPaciente': 'Surta estos medicamentos HOY y tómelos como dice arriba. '
                    'Al salir de la cirugía se le entregará otra receta: '
                    'estos mismos medicamentos vuelven a aparecer ahí porque '
                    'se siguen tomando, NO son dosis adicionales.',
    'preguntas': [
        {
            'id': 'co2',
            'etiqueta': 'El procedimiento incluye láser CO₂',
            'tipo': 'sino',
            'obligatoria': True,
            'enPie': True,
            'pieSi': 'con láser CO₂',
            'pieNo': 'sin láser CO₂',
            'ayuda': 'Decide si la receta lleva el valaciclovir. La profilaxis '
                     'antiviral es del láser ablativo y empieza el día ANTES '
                     'del procedimiento: si se contesta tarde, ya no sirve. '
                     'Sin láser, ese renglón no aplica.',
        },
    ],
    'medicamentos': [AMLO, VALA],
    'profilaxis': [],
    'profilaxisNota': '',
    'avisos': [
        {
            'si': {},
            'tono': 'ojo',
            'texto': 'Esta receta se entrega ANTES de la cirugía, para que la '
                     'paciente surta y empiece a tiempo. Sus dos renglones '
                     'vuelven a aparecer en la receta posoperatoria: '
                     'dígaselo al entregarla, para que no compre dos cajas '
                     'ni duplique la dosis del antihipertensivo.',
        },
        {
            'si': {'co2': True},
            'tono': '',
            'texto': 'Valaciclovir desde el día ANTERIOR al procedimiento. Si '
                     'la paciente lo empieza el mismo día, la profilaxis ya '
                     'perdió su ventana.',
        },
        {
            'si': {'co2': False},
            'tono': '',
            'texto': 'Sin láser CO₂: sólo el amlodipino. Si el plan cambia y '
                     'se agrega láser, hay que reimprimir esta receta a '
                     'tiempo.',
        },
    ],
    'alarma': [
        {'t': 'Presión por debajo de 90 en la cifra de arriba, mareo al '
              'ponerse de pie o desmayo después de tomar el amlodipino.'},
        {'t': 'Cualquier reacción a un medicamento: ronchas, comezón, '
              'hinchazón de labios o lengua, o dificultad para respirar.'},
        {'t': 'Si le brota un fuego labial o una lesión en la piel del rostro '
              'antes de la cirugía, avísenos ANTES de venir.'},
    ],
    'horaNota': cat['plantillas'][0].get('horaNota', ''),
}

cat['plantillas'] = [p for p in cat['plantillas'] if p['id'] != 'preoperatoria']
cat['plantillas'].insert(0, PREOP)

# ---------------------------------------------------------------------------
# REDES DE SEGURIDAD
# ---------------------------------------------------------------------------
# 1. Lleva lo que él dictó y nada más. Un medicamento de más en una receta que
#    se toma SIN supervisión y antes de entrar a quirófano es peor aquí que en
#    cualquier otra.
nombres = [m['nombre'] for m in PREOP['medicamentos']]
if len(nombres) != 2:
    raise SystemExit('la preoperatoria debe llevar exactamente dos renglones')
if not any('Amlodipino' in n for n in nombres):
    raise SystemExit('falta el amlodipino')
if not any('Valaciclovir' in n for n in nombres):
    raise SystemExit('falta el valaciclovir')
if any('Metoprolol' in n for n in nombres):
    raise SystemExit('el metoprolol arranca el día del alta, no antes')

# 2. El valaciclovir SÓLO si hay láser, y preguntado.
vala = [m for m in PREOP['medicamentos'] if 'Valaciclovir' in m['nombre']][0]
if vala.get('si', {}).get('co2') is not True:
    raise SystemExit('el valaciclovir no depende del láser CO₂')
amlo = [m for m in PREOP['medicamentos'] if 'Amlodipino' in m['nombre']][0]
if amlo.get('si'):
    raise SystemExit('el amlodipino va siempre, sin condición')
if not any(q['id'] == 'co2' and q.get('obligatoria')
           for q in PREOP['preguntas']):
    raise SystemExit('la pregunta del láser falta o es opcional')

# 3. Los dos renglones avisan que son el MISMO tratamiento de la posoperatoria.
#    Sin esto, el riesgo de esta receta es una doble dosis de antihipertensivo.
for m in PREOP['medicamentos']:
    if 'no una dosis adicional' not in m['indicacion']:
        raise SystemExit('«%s» no advierte que se repite en la posoperatoria'
                         % m['nombre'])

# 4. Y los dos conservan lo que decían en la receta de origen: que empiezan
#    ANTES. Si alguien reescribe eso, la receta pierde su razón de existir.
if 'MAÑANA ANTERIOR' not in amlo['indicacion']:
    raise SystemExit('el amlodipino perdió el «la mañana anterior»')
if 'día ANTES' not in vala['indicacion']:
    raise SystemExit('el valaciclovir perdió el «el día antes»')

# 5. Es la única preoperatoria, y las demás siguen siendo posoperatorias.
pre = [p for p in cat['plantillas'] if p.get('momento') == 'pre']
if len(pre) != 1 or pre[0]['id'] != 'preoperatoria':
    raise SystemExit('debe haber exactamente una receta preoperatoria')
sin = [p['id'] for p in cat['plantillas'] if not p.get('momento')]
if sin:
    raise SystemExit('estas recetas no dicen su momento: %s' % ', '.join(sin))

# 6. El papel se distingue del de alta a simple vista, y le dice a la paciente
#    qué hacer con él. Las dos recetas comparten renglones; si además
#    comparten título, el aviso de «no una dosis adicional» llega tarde.
if 'antes de la cirugía' not in PREOP.get('sufijoTitulo', ''):
    raise SystemExit('el título impreso no distingue la receta preoperatoria')
if 'NO son dosis adicionales' not in PREOP.get('paraPaciente', ''):
    raise SystemExit('falta la línea dirigida a la paciente')
if not PREOP.get('conFechaCirugia'):
    raise SystemExit('sin la fecha de la cirugía, «la mañana anterior» no dice '
                     'anterior a qué día')
# Y que ninguna receta de alta la haya heredado: ahí la cirugía ya pasó.
otras = [p['id'] for p in cat['plantillas']
         if p['id'] != 'preoperatoria' and p.get('conFechaCirugia')]
if otras:
    raise SystemExit('estas recetas de alta piden la fecha de la cirugía, que '
                     'ya pasó: %s' % ', '.join(otras))

# 7. No se propone sola por el nombre del procedimiento: se escoge a mano
#    dentro de su propio documento. Un «Deep Plane» capturado tiene que
#    seguir proponiendo la receta posoperatoria de Deep Plane.
if PREOP['coincide'] or PREOP.get('requiere'):
    raise SystemExit('la preoperatoria no se propone por procedimiento')

if len(cat['plantillas']) < 25:
    raise SystemExit('el catálogo encogió: %d' % len(cat['plantillas']))

# 8. El catálogo de tipos de documento nombra el formato nuevo, y la lista
#    del campo doc_tipo dice lo mismo que el catálogo.
esq = json.load(open(RUTA_CAMPOS, encoding='utf-8'))
tipos = esq['catalogos']['tipo_documento']
campos = {c['id']: c for c in esq['campos']}
if 'Receta preoperatoria' not in tipos:
    tipos.append('Receta preoperatoria')
if 'Receta preoperatoria' not in campos['doc_tipo']['opciones']:
    campos['doc_tipo']['opciones'].append('Receta preoperatoria')
if sorted(set(tipos)) != sorted(set(campos['doc_tipo']['opciones'])):
    raise SystemExit('el catálogo y doc_tipo divergieron')
esq['generado'] = datetime.date.today().isoformat()
sin_v = {k: v for k, v in esq.items() if k not in ('version', 'generado')}
esq['version'] = hashlib.sha256(json.dumps(
    sin_v, ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:16]
with open(RUTA_CAMPOS, 'w', encoding='utf-8') as f:
    json.dump(esq, f, ensure_ascii=False, indent=1)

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

print('receta preoperatoria  %s · amlodipino siempre, valaciclovir si hay CO₂'
      % PREOP['version'])
print('tipo_documento        %d tipos · esquema %s' % (len(tipos), esq['version']))
print('catálogo de recetas   %s · %d plantillas (1 pre, %d post)'
      % (cat['version'], len(cat['plantillas']),
         len([p for p in cat['plantillas'] if p.get('momento') == 'post'])))
