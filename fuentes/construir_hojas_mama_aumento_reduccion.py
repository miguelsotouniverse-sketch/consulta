#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HOJAS DE MAMOPLASTIA DE AUMENTO Y DE REDUCCIÓN MAMARIA O DE PEZÓN
==================================================================

Las dos salen de la hoja de mastopexia, por la misma razón por la que salió de
ahí la de cambio de implantes: el Dr. Soto fijó el 29-nov-2026 que cada
procedimiento lleve hoja con su nombre aunque el contenido sea idéntico,
«para que la paciente no crea que nos equivocamos».

LO QUE CAMBIA EN LA DE AUMENTO, y sale de lo que él contestó ese día:

  · NO SE MANDA MASAJE DE LOS IMPLANTES. Va escrito en la hoja, no omitido:
    media internet lo recomienda y otras pacientes se lo van a decir. Un
    renglón que dice «no» pesa más que un silencio.
  · LA BANDA COMPRESIVA SUPERIOR VA SÓLO SI LOS IMPLANTES QUEDARON
    RETROMUSCULARES, y su esquema es el mismo de su faja: 6 semanas día y
    noche y 6 semanas 12 horas, desde el día 1. Como depende de un dato del
    quirófano, la hoja lo PREGUNTA antes de imprimirse, igual que ya pregunta
    si la anestesia fue con tubo. En plano subglandular ese bloque no sale, y
    la paciente no se lleva una indicación que no le toca.

LO QUE CAMBIA EN LA DE REDUCCIÓN: el título y el renglón del procedimiento.
Él no reportó ninguna diferencia de cuidados respecto de la mastopexia, y las
incisiones son las mismas.

EN LAS DOS se generaliza la frase del tabaco, que en la hoja de origen dice
«En la mastopexia el tabaco reduce la circulación del pezón…» y nombraría una
cirugía que esta paciente no tuvo.

Uso:  python3 construir_hojas_mama_aumento_reduccion.py [indicaciones.json]
      (correr DESPUÉS de todo lo que toque la hoja de mastopexia)
"""

import copy
import datetime
import hashlib
import json
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'indicaciones.json'
cat = json.load(open(RUTA, encoding='utf-8'))
H = {h['id']: h for h in cat['hojas']}
MASTO = H['mastopexia']

PROC_VIEJO = 'Mastopexia — sin implantes / con implantes'
TABACO_VIEJO = ('Tabaco y vapeador: ninguno por al menos 4 semanas. En la '
                'mastopexia el tabaco reduce la circulación del pezón y la '
                'areola y aumenta el riesgo de que las heridas se abran.')
TABACO_NUEVO = ('Tabaco y vapeador: ninguno por al menos 4 semanas. Después '
                'de una cirugía de mama el tabaco reduce la circulación del '
                'pezón y la areola y aumenta el riesgo de que las heridas se '
                'abran.')


def desde_mastopexia(ident, nombre, titulo, proc, coincide):
    h = copy.deepcopy(MASTO)
    h['id'] = ident
    h['nombre'] = nombre
    h['titulo'] = titulo
    h['coincide'] = coincide
    cambios = 0
    for b in h['bloques']:
        if b['t'] == 'tabla':
            for fila in b['x']:
                if fila and fila[0] == 'Procedimiento' and fila[1] == PROC_VIEJO:
                    fila[1] = proc
                    cambios += 1
        if b['t'] == 'ul':
            for k, y in enumerate(b['x']):
                if y == TABACO_VIEJO:
                    b['x'][k] = TABACO_NUEVO
                    cambios += 1
    if cambios != 2:
        raise SystemExit('%s: esperaba cambiar el procedimiento y el tabaco, '
                         'cambié %d renglones' % (ident, cambios))
    return h


# ---------------------------------------------------------------------------
# 1. MAMOPLASTIA DE AUMENTO
# ---------------------------------------------------------------------------
aum = desde_mastopexia(
    'mamoplastia_aumento', 'Mamoplastia de aumento',
    'Recomendaciones postoperatorias — Mamoplastia de aumento',
    'Mamoplastia de aumento con implantes',
    ['mamoplastia de aumento', 'mamoplastía de aumento', 'aumento mamario',
     'aumento de busto', 'aumento de senos', 'protesis mamarias',
     'prótesis mamarias'])

# La pregunta del plano, junto a la que ya existe sobre el tubo.
aum.setdefault('preguntas', [])
aum['preguntas'] = list(aum['preguntas']) + [{
    'id': 'retro',
    'etiqueta': 'Los implantes quedaron en plano retromuscular',
    'tipo': 'sino',
    'ayuda': 'Decide si la hoja lleva la banda compresiva superior. La banda '
             'es para el implante que quedó por detrás del músculo; en plano '
             'subglandular o subfascial no aplica y la paciente no debe '
             'llevarse esa indicación.',
}]

# El renglón del masaje, en la lista de cuidados del brasier.
i_brasier = [i for i, b in enumerate(aum['bloques'])
             if b['t'] == 'h' and b['x'] == 'Brasier postquirúrgico']
if len(i_brasier) != 1:
    raise SystemExit('no encontré la sección del brasier en la de origen')
i = i_brasier[0]
# la lista de cuidados del brasier es el primer `ul` después del encabezado
i_ul = next(k for k in range(i, len(aum['bloques']))
            if aum['bloques'][k]['t'] == 'ul')
aum['bloques'][i_ul]['x'].append(
    'No se dé masaje a los implantes ni permita que se los den. En nuestro '
    'protocolo el masaje no se indica: lo va a leer en internet y se lo van a '
    'recomendar otras pacientes, y aun así no lo haga. Si alguien le insiste, '
    'llámenos antes.')

# El bloque de la banda, condicionado al plano. Va justo después de la tabla
# del brasier para que se lea como parte de la misma prenda.
i_tabla = next(k for k in range(i, len(aum['bloques']))
               if aum['bloques'][k]['t'] == 'tabla')
BANDA = [
    {'t': 'h2', 'x': 'Banda compresiva superior', 'si': {'retro': True}},
    {'t': 'p', 'si': {'retro': True},
     'x': 'Sus implantes quedaron por detrás del músculo. La banda va por '
          'encima del busto y lo que hace es sostenerlos abajo mientras el '
          'músculo se acomoda: sin ella tienden a subirse, y una vez que '
          'suben ya no bajan solos.'},
    {'t': 'tabla', 'si': {'retro': True},
     'x': [['Semanas 1–6', 'Banda día y noche', 'Desde el primer día; '
            'retirar solo para bañarse'],
           ['Semanas 7–12', 'Banda 12 horas al día', 'De preferencia por la '
            'noche']]},
    {'t': 'ul', 'si': {'retro': True},
     'x': ['La banda se coloca por encima del brasier postquirúrgico, no en '
           'lugar de él: son dos prendas y se usan juntas.',
           'Ajuste: firme, nunca doloroso. Si siente hormigueo, adormecimiento '
           'o cambio de color en la piel, aflójela y llámenos.',
           'Si un implante se ve más alto que el otro, no la apriete de más '
           'por su cuenta: avísenos y lo revisamos.']},
]
for k, b in enumerate(BANDA):
    aum['bloques'].insert(i_tabla + 1 + k, b)

# ---------------------------------------------------------------------------
# 2. REDUCCIÓN MAMARIA O DE PEZÓN
# ---------------------------------------------------------------------------
red = desde_mastopexia(
    'reduccion_mamaria', 'Reducción mamaria o de pezón',
    'Recomendaciones postoperatorias — Reducción mamaria o de pezón',
    'Reducción mamaria o de pezón',
    ['reduccion mamaria', 'reducción mamaria', 'mamoplastia de reduccion',
     'mamoplastía de reducción', 'reduccion de pezon', 'reducción de pezón',
     'reduccion de senos', 'reducción de senos'])

# ---------------------------------------------------------------------------
# REDES DE SEGURIDAD
# ---------------------------------------------------------------------------
for h, quien in ((aum, 'aumento'), (red, 'reducción')):
    plano = json.dumps(h, ensure_ascii=False)

    # 1. Ninguna de las dos puede seguir nombrando a la mastopexia: ésa es la
    #    única razón por la que existen aparte.
    if 'mastopexia' in plano.lower() or 'mastopexía' in plano.lower():
        raise SystemExit('la hoja de %s sigue nombrando a la mastopexia'
                         % quien)

    # 2. Lo que hace útil la hoja sigue ahí. El brasier y el teléfono de
    #    seguimiento se vigilan porque son lo que la paciente busca en el
    #    papel, y los signos de alarma porque un filtro por palabras ya borró
    #    una vez el renglón de la embolia pulmonar de otra hoja.
    for falta in ('brasier', 'pezón', 'amlodipino', '55 7215 5958',
                  'tos con sangre', 'pantorrilla', 'Fiebre de 38'):
        if falta.lower() not in plano.lower():
            raise SystemExit('falta «%s» en la hoja de %s' % (falta, quien))

    # 3. Las palabras de búsqueda no se pisan entre hojas: si dos hojas
    #    coinciden, la aplicación no propone ninguna y el médico la escoge a
    #    mano sin saber por qué.
    for otra in cat['hojas']:
        if otra['id'] in ('mamoplastia_aumento', 'reduccion_mamaria'):
            continue
        for c in h['coincide']:
            if c in (otra.get('coincide') or []):
                raise SystemExit('«%s» ya la usa la hoja %s'
                                 % (c, otra['id']))

# 4. La de aumento lleva lo suyo y SÓLO condicionado donde debe estarlo.
texto_aum = json.dumps(aum, ensure_ascii=False)
if 'No se dé masaje a los implantes' not in texto_aum:
    raise SystemExit('se perdió el renglón del masaje')
if not any(q['id'] == 'retro' for q in aum['preguntas']):
    raise SystemExit('la hoja de aumento no pregunta el plano')
banda = [b for b in aum['bloques']
         if 'Banda compresiva superior' == b.get('x')]
if len(banda) != 1 or banda[0].get('si', {}).get('retro') is not True:
    raise SystemExit('la banda debe depender del plano retromuscular')
sueltos = [b for b in aum['bloques']
           if 'banda' in json.dumps(b.get('x'), ensure_ascii=False).lower()
           and b.get('si', {}).get('retro') is not True]
if sueltos:
    raise SystemExit('hay %d renglón(es) de la banda que se imprimen aunque '
                     'el implante no sea retromuscular' % len(sueltos))
if 'Semanas 1–6' not in texto_aum or 'Semanas 7–12' not in texto_aum:
    raise SystemExit('el esquema de 6 y 6 semanas de la banda no quedó')

# 5. La de reducción es la de mastopexia salvo el título y el procedimiento.
igual = json.dumps(red, ensure_ascii=False)
igual = igual.replace(json.dumps('Reducción mamaria o de pezón',
                                 ensure_ascii=False),
                      json.dumps(PROC_VIEJO, ensure_ascii=False))
igual = igual.replace(TABACO_NUEVO, TABACO_VIEJO)
if json.loads(igual)['bloques'] != MASTO['bloques']:
    raise SystemExit('la de reducción dejó de ser el cuerpo de mastopexia')

# 6. El catálogo nunca encoge.
for h, vecina in ((aum, 'mastopexia'), (red, 'mastopexia')):
    h['version'] = hashlib.sha256(json.dumps(
        {k: v for k, v in h.items() if k != 'version'},
        ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]
    cat['hojas'] = [x for x in cat['hojas'] if x['id'] != h['id']]
    pos = [i for i, x in enumerate(cat['hojas']) if x['id'] == vecina][0]
    cat['hojas'].insert(pos + 1, h)

if len(cat['hojas']) < 27:
    raise SystemExit('el catálogo encogió: %d hojas' % len(cat['hojas']))

cat['version'] = hashlib.sha256(json.dumps(
    {'hojas': cat['hojas']}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()
with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

print('hoja mamoplastia_aumento  %s · %d bloques · banda condicionada'
      % (aum['version'], len(aum['bloques'])))
print('hoja reduccion_mamaria    %s · %d bloques'
      % (red['version'], len(red['bloques'])))
print('catálogo de indicaciones  %s · %d hojas'
      % (cat['version'], len(cat['hojas'])))
