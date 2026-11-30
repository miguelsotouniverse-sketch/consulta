#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HOJAS DE CELLFINA Y DE INFILTRACIÓN DE CICATRICES / FIBROSIS BIG
=================================================================

El 29-nov-2026 el Dr. Soto aprobó armarlas a partir de «una base común de
procedimiento en consultorio», y ya antes había dicho de estas dos: «las
recomendaciones son las mismas, pero debe haber hojas diferentes para que la
paciente no crea que nos equivocamos».

Las dos hojas eran IDÉNTICAS salvo el título y el renglón del procedimiento,
que es exactamente lo que él instruyó.

EL 30-NOV-2026 ESO CAMBIÓ EN UN PUNTO, y conviene entender por qué: dictó que
Cellfina lleva receta —antibiótico y dos analgésicos— y que la INFILTRACIÓN DE
CICATRICES va SIN RECETA posoperatoria. El bloque de medicamentos de la hoja
empieza diciendo «tome exclusivamente los medicamentos de su receta», y a la
paciente de infiltración no se le va a entregar ninguna. Dejarlo igual la
mandaría a buscar un papel que no existe. Así que ese bloque, y sólo ése, es
distinto en cada hoja; todo lo demás sigue siendo idéntico.

DE DÓNDE SALE CADA RENGLÓN DE LA BASE

Ninguno se escribió para esta hoja: todos se copian de hojas suyas ya
aprobadas. El bloque de medicamentos y prohibiciones viene entero de la hoja
de otoplastia; los signos de alarma y el cierre, de la de lipoescultura. Lo
único redactado aquí es el encuadre —qué es un procedimiento de consultorio y
qué esperar— y los cuidados de higiene y sol, que son genéricos y no afirman
nada particular de ninguno de los dos procedimientos.

LO QUE DELIBERADAMENTE NO LLEVA

  · Plazos de reposo, de ejercicio y de baño con número de días. Él no los ha
    fijado para estos dos procedimientos y aquí no se inventan: la hoja
    remite a lo que se le indique en consulta.                 ←CONFIRMAR
  · El bloque de molestia de garganta, porque en consultorio no hay
    intubación.
  · Los medicamentos para la presión, que son de cirugía abierta y no de un
    procedimiento de consultorio.

Uso:  python3 construir_hojas_consultorio.py [indicaciones.json]
      (correr DESPUÉS de las hojas de otoplastia y lipoescultura, de donde
      copia renglones)
"""

import copy
import datetime
import hashlib
import json
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'indicaciones.json'
cat = json.load(open(RUTA, encoding='utf-8'))
H = {h['id']: h for h in cat['hojas']}
OTO = H['otoplastia']
LIPO = H['lipoescultura']


def bloque_de(hoja, prueba, que):
    """Copia un bloque ya aprobado de otra hoja, buscándolo por su texto."""
    hallados = [b for b in hoja['bloques'] if prueba(b)]
    if len(hallados) != 1:
        raise SystemExit('esperaba un solo bloque de %s en la hoja %s y hallé '
                         '%d: cambió de texto y hay que volver a leerlo'
                         % (que, hoja['id'], len(hallados)))
    return copy.deepcopy(hallados[0])


MEDS = [
    bloque_de(OTO, lambda b: b['t'] == 'ul' and isinstance(b['x'], list)
              and b['x'] and b['x'][0].startswith('Tome exclusivamente'),
              'medicamentos'),
    bloque_de(OTO, lambda b: b['t'] == 'p'
              and str(b['x']).startswith('Prohibidos durante 14 días'),
              'encabezado de prohibidos'),
    bloque_de(OTO, lambda b: b['t'] == 'ul' and isinstance(b['x'], list)
              and b['x'] and b['x'][0].startswith('Aspirina'),
              'lista de prohibidos'),
    bloque_de(OTO, lambda b: b['t'] == 'p'
              and str(b['x']).startswith('Tabaco, vapeador y nicotina'),
              'tabaco'),
    bloque_de(OTO, lambda b: b['t'] == 'p'
              and str(b['x']).startswith('Alcohol: prohibido'), 'alcohol'),
]
ALARMA_H = bloque_de(LIPO, lambda b: b['t'] == 'h' and b['x'] ==
                     'Signos de alarma', 'encabezado de alarma')
ALARMA_P = bloque_de(LIPO, lambda b: b['t'] == 'p' and
                     str(b['x']).startswith('Ante cualquiera de estos'),
                     'entrada de alarma')
ALARMA_UL = bloque_de(LIPO, lambda b: b['t'] == 'ul' and
                      isinstance(b['x'], list) and b['x'] and
                      b['x'][0].startswith('Dolor, hinchazón o calor en una '
                                           'sola pantorrilla'),
                      'lista de alarma del mismo día')
CIERRE = [
    bloque_de(LIPO, lambda b: b['t'] == 'h' and b['x'] ==
              'Citas y constancia de entrega', 'cierre'),
    bloque_de(LIPO, lambda b: b['t'] == 'p' and b['x'] ==
              'Sus citas de control se coordinan con recepción.', 'citas'),
    bloque_de(LIPO, lambda b: b['t'] == 'p' and b['x'] ==
              'Recibí y entendí estas indicaciones.', 'acuse'),
    bloque_de(LIPO, lambda b: b['t'] == 'firmas', 'firmas'),
]

ENTRADA = ('Su recuperación forma parte del resultado. Estas indicaciones son '
           'generales; si alguna difiere de lo que el Dr. Soto le indicó en '
           'persona, siga siempre la indicación personal.')


# El renglón de apertura del bloque de medicamentos, que es lo único que
# distingue a las dos hojas.
CON_RECETA = ('Tome exclusivamente los medicamentos de su receta, en las '
              'dosis y horarios indicados, hasta terminarlos. El control del '
              'dolor viene indicado en su receta; no agregue ningún otro '
              'analgésico por su cuenta.')
SIN_RECETA = ('Para este procedimiento no se entrega receta: no necesita '
              'tomar nada de forma rutinaria. Si tiene molestia, no se '
              'automedique ni agregue analgésicos por su cuenta; llámenos y '
              'le decimos qué tomar.')


def base(ident, nombre, titulo, proc, coincide, receta=True):
    bl = []
    bl.append({'t': 'h2', 'x': 'Datos del procedimiento'})
    bl.append({'t': 'tabla', 'x': [['Procedimiento', proc],
                                   ['Zonas tratadas', '']]})

    bl.append({'t': 'h', 'x': 'Primeras 48 horas'})
    bl.append({'t': 'p',
               'x': 'Éste es un procedimiento de consultorio: usted se va a '
                    'su casa el mismo día y puede hacer vida normal, pero la '
                    'zona tratada necesita que la deje en paz mientras se '
                    'desinflama.'})
    bl.append({'t': 'ul',
               'x': ['Es esperable que la zona se vea inflamada, enrojecida y '
                     'con moretones, y que se sienta adolorida o endurecida. '
                     'Aumenta en los primeros días y después cede.',
                     'No se dé masaje, no se apriete ni se frote la zona '
                     'tratada, y no permita que se lo hagan.',
                     'No aplique hielo, calor, cremas, aceites ni ningún '
                     'producto que no le hayamos indicado por escrito.',
                     'Camine y muévase con normalidad; el reposo absoluto no '
                     'le ayuda.',
                     'Si trae una gasa o un apósito, retírelo cuando le '
                     'hayamos dicho y no lo moje antes.']})

    bl.append({'t': 'h', 'x': 'Medicamentos'})
    meds = copy.deepcopy(MEDS)
    # El primer bloque copiado es el renglón de «tome exclusivamente…».
    meds[0] = {'t': 'ul', 'x': [CON_RECETA if receta else SIN_RECETA]}
    bl.extend(meds)

    bl.append({'t': 'h', 'x': 'Cuidados de la zona'})
    bl.append({'t': 'ul',
               'x': ['Lave la zona 2 veces al día con agua y jabón neutro, '
                     'sin tallar, y seque dando toquecitos con una toalla '
                     'limpia.',
                     'Nada de tina, alberca, jacuzzi, mar, vapor ni sauna '
                     'hasta que se lo autoricemos.',
                     'Protector solar FPS 50+ todos los días sobre la zona '
                     'tratada si queda expuesta al sol, y reaplíquelo cada 3 '
                     'o 4 horas. El sol sobre una zona inflamada deja manchas '
                     'que después cuestan mucho trabajo.',
                     'Nada de depilación, exfoliantes, cremas con ácidos ni '
                     'tratamientos de otro consultorio sobre esa zona hasta '
                     'que la revisemos.']})

    bl.append({'t': 'h', 'x': 'Actividad'})
    bl.append({'t': 'p',
               'x': 'Puede retomar su vida normal el mismo día. El ejercicio, '
                    'y en especial el de impacto o el que comprima la zona '
                    'tratada, se reanuda cuando se lo indiquemos en su cita: '
                    'el plazo no es igual para todas y por eso no lleva una '
                    'fecha impresa. Pregúntelo en la consulta.'})

    bl.append({'t': 'h', 'x': 'Qué es normal'})
    bl.append({'t': 'ul',
               'x': ['Moretones que cambian de morado a verde y amarillo, y '
                     'que pueden bajar hacia zonas más abajo por la gravedad.',
                     'Endurecimiento o bolitas bajo la piel de la zona '
                     'tratada durante varias semanas, que se ablandan solas.',
                     'Punzadas o sensación de ardor breve en la zona.',
                     'Que el resultado no se vea todavía: mientras hay '
                     'inflamación no se puede juzgar, y eso toma semanas.']})

    bl.append(copy.deepcopy(ALARMA_H))
    bl.append(copy.deepcopy(ALARMA_P))
    bl.append(copy.deepcopy(ALARMA_UL))
    bl.append({'t': 'nota', 'alarma': True,
               'x': 'Llámenos a cualquier hora, de día o de noche: lo suyo lo '
                    'resolvemos nosotros, que sabemos exactamente qué se le '
                    'hizo. No acuda a otro servicio ni se automedique sin '
                    'avisarnos antes. Teléfono de urgencias del consultorio, '
                    'y WhatsApp de seguimiento 55 7215 5958.'})

    bl.extend(copy.deepcopy(CIERRE))

    return {'id': ident, 'nombre': nombre, 'titulo': titulo,
            'coincide': coincide, 'entrada': ENTRADA, 'bloques': bl}


cel = base('cellfina', 'Cellfina',
           'Recomendaciones posteriores — Cellfina',
           'Cellfina® — tratamiento de celulitis',
           ['cellfina', 'cellfina para celulitis', 'subcision de celulitis',
            'subcisión de celulitis'])
inf = base('infiltracion_cicatrices', 'Infiltración de cicatrices',
           'Recomendaciones posteriores — Infiltración de cicatrices',
           'Infiltración de cicatrices / Fibrosis Big', receta=False,
           coincide=
           ['infiltracion de cicatrices', 'infiltración de cicatrices',
            'fibrosis big', 'infiltracion de cicatriz',
            'infiltración de cicatriz', 'infiltracion de fibrosis',
            'infiltración de fibrosis'])

# ---------------------------------------------------------------------------
# REDES DE SEGURIDAD
# ---------------------------------------------------------------------------
# 1. Las dos siguen siendo la misma hoja salvo el procedimiento Y el renglón
#    de la receta, que es la única diferencia autorizada (30-nov-2026).
a = json.dumps(cel['bloques'], ensure_ascii=False).replace(
    'Cellfina® — tratamiento de celulitis', 'X').replace(CON_RECETA, 'R')
b = json.dumps(inf['bloques'], ensure_ascii=False).replace(
    'Infiltración de cicatrices / Fibrosis Big', 'X').replace(SIN_RECETA, 'R')
if a != b:
    raise SystemExit('las dos hojas difieren en algo más que el renglón de '
                     'la receta; si es intencional, quite esta red a '
                     'propósito')

# 1b. Y cada una dice lo suyo: la de infiltración no puede mandar a buscar
#     una receta que no existe.
if CON_RECETA in json.dumps(inf, ensure_ascii=False):
    raise SystemExit('la infiltración va sin receta y la hoja la menciona')
if SIN_RECETA in json.dumps(cel, ensure_ascii=False):
    raise SystemExit('Cellfina sí lleva receta y la hoja dice que no')

for h, quien, abre in ((cel, 'Cellfina', CON_RECETA),
                       (inf, 'infiltración', SIN_RECETA)):
    plano = json.dumps(h, ensure_ascii=False)
    if abre not in plano:
        raise SystemExit('en %s falta el renglón que abre los medicamentos'
                         % quien)

    # 2. Los renglones copiados llegaron completos. Si un día la hoja de
    #    origen cambia de texto, `bloque_de` ya habría tronado; esto cuida que
    #    no se hayan quedado en el camino al ensamblar.
    for falta in ('Aspirina',
                  'Tabaco, vapeador y nicotina', 'Alcohol: prohibido',
                  'Fiebre de 38', 'pus o mal olor', '55 7215 5958',
                  'Recibí y entendí estas indicaciones.'):
        if falta not in plano:
            raise SystemExit('en %s falta el renglón «%s»' % (quien, falta))

    # 3. Nada de lo que es de quirófano y no de consultorio.
    for sobra in ('amlodipino', 'metoprolol', 'bencidamina', 'faja',
                  'brasier', 'tubo'):
        if sobra.lower() in plano.lower():
            raise SystemExit('en %s se coló «%s», que es de cirugía abierta'
                             % (quien, sobra))

    # 4. La regla del médico: la paciente llama AL CONSULTORIO, nunca se la
    #    manda a un servicio de urgencias ajeno.
    if 'No acuda a otro servicio' not in plano:
        raise SystemExit('en %s falta la instrucción de llamarnos a nosotros'
                         % quien)

    # 5. Todo el material al paciente se escribe de USTED.
    import re
    tus = re.findall(r'\b(tienes|puedes|debes|tu cita|tus citas)\b', plano,
                     re.I)
    if tus:
        raise SystemExit('en %s hay tuteo: %s' % (quien, set(tus)))

    # 6. Las palabras de búsqueda no se pisan con las de otra hoja.
    for otra in cat['hojas']:
        if otra['id'] in ('cellfina', 'infiltracion_cicatrices'):
            continue
        for c in h['coincide']:
            if c in (otra.get('coincide') or []):
                raise SystemExit('«%s» ya la usa la hoja %s'
                                 % (c, otra['id']))

for h in (cel, inf):
    h['version'] = hashlib.sha256(json.dumps(
        {k: v for k, v in h.items() if k != 'version'},
        ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]
    cat['hojas'] = [x for x in cat['hojas'] if x['id'] != h['id']]
    cat['hojas'].append(h)

if len(cat['hojas']) < 30:
    raise SystemExit('el catálogo encogió: %d hojas' % len(cat['hojas']))

cat['version'] = hashlib.sha256(json.dumps(
    {'hojas': cat['hojas']}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()
with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

print('hoja cellfina                 %s · %d bloques'
      % (cel['version'], len(cel['bloques'])))
print('hoja infiltracion_cicatrices  %s · %d bloques'
      % (inf['version'], len(inf['bloques'])))
print('catálogo de indicaciones      %s · %d hojas'
      % (cat['version'], len(cat['hojas'])))
