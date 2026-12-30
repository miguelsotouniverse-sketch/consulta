#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LA COMBINADA DE CUERPO Y ROSTRO
================================
abdominoplastia + lipoescultura + retiro de implantes con mastopexia +
lifting de ceja + blefaroplastia superior + láser CO₂ en rostro y cuello +
endolifting facial

Por qué existe
--------------
El 30-dic-2026 el médico operó esa combinación —siete procedimientos en un
mismo tiempo quirúrgico— y pidió la hoja de indicaciones y la receta. No
había nada que sirviera: la combinada de cuerpo cubre el abdomen, la lipo y
la mama, y la de endolifting con CO₂ cubre la piel tratada con láser, pero
ninguna de las dos sabe de la otra. Entregarle las dos hojas por separado
habría dejado a la paciente con dos papeles que se contradicen en lo que más
se lee: cómo moverse, qué se pone encima de la piel y cuándo vuelve a hacer
ejercicio.

Lo que decidió el médico y no se inventó aquí
----------------------------------------------
  · La banda compresiva del endolifting va **sólo en cuello y papada**. El
    tercio superior, con las incisiones del lifting de ceja recién cerradas,
    queda libre: nada se amarra sobre la frente ni sobre la ceja. Por eso
    esta hoja tampoco lleva la VENDA de cabeza que sí lleva la hoja de
    lifting de ceja por separado — amarrar una venda ahí sería exactamente lo
    que él dijo que no.
  · El silicón para cicatrices es **gel para todas**, de la ceja al abdomen.
    Sus hojas de cuerpo mandan lámina y las de rostro gel; aquí escogió un
    solo producto.
  · No lleva montelukast. Los implantes se RETIRARON: no hay implante que
    proteger de una contractura capsular, así que la pregunta de implante
    tampoco se hace.
  · Sí lleva rivaroxabán: abdominoplastia más lipoescultura es contorno
    corporal, y ésa es la única cirugía a la que se lo da.

LOS CHOQUES QUE HUBO QUE RESOLVER
----------------------------------
1. «Camine semiflexionada» (abdomen) contra «no se agache con la cabeza por
   debajo del corazón» (párpados y ceja). Una paciente con las dos cosas no
   puede obedecer las dos como están escritas. Se resuelve nombrando la
   diferencia: el tronco se inclina desde la CADERA y la cabeza nunca baja
   del nivel del corazón.

2. «No aplique nada sobre las heridas salvo el Kitoscell» (incisiones)
   contra «la piel tratada con láser NUNCA debe quedar seca: Cicaplast y
   vaselina encima» (CO₂). Son dos superficies distintas y aquí conviven en
   la misma cara. La hoja lo dice por zona, no por producto: sobre la
   INCISIÓN va el Kitoscell; sobre la PIEL TRATADA van Clobesol, Cicaplast y
   vaselina en ese orden.

3. «No aplique hielo ni compresas» (cuerpo, por la piel sin sensibilidad)
   contra «frío local sobre los ojos cada hora» (blefaroplastia). La
   prohibición se limita a donde nació: abdomen, mamas y zonas de
   lipoescultura.

4. El protector solar. La blefaroplastia y el lifting de ceja lo mandan
   desde que la herida cierra; el CO₂ lo prohíbe antes del día 15. Manda el
   láser, que es la regla que el médico fijó el 29-nov-2026 justamente para
   que no fuera adivinanza.

5. Los plazos. En cada renglón del calendario manda el más lento de los
   siete procedimientos, que casi siempre es el abdomen.

Lo que necesita su revisión renglón por renglón
------------------------------------------------
Va marcado  # ←NUEVO  lo que no existía en ninguna hoja, y  # ←CONFIRMAR  los
plazos que él no dio.

Uso:  python3 construir_combinada_cuerpo_rostro.py [carpeta]
"""

import json
import hashlib
import datetime
import os
import sys

RAIZ = sys.argv[1] if len(sys.argv) > 1 else '.'
IND = os.path.join(RAIZ, 'indicaciones.json')
REC = os.path.join(RAIZ, 'recetas.json')

ID = 'combinada_cuerpo_rostro'
NOMBRE = ('Combinada de cuerpo y rostro — abdominoplastia + lipoescultura + '
          'retiro de implantes con mastopexia + lifting de ceja + '
          'blefaroplastia superior + CO₂ + endolifting')
PROC = ('Abdominoplastia + lipoescultura + retiro de implantes mamarios con '
        'mastopexia + lifting de ceja + blefaroplastia superior + láser CO₂ '
        'en rostro y cuello + endolifting facial')

# --- los plazos que él no dio ----------------------------------------------
VIDA_SOCIAL = 'Día 10–14'    # ←CONFIRMAR  cara roja e hinchada y abdomen tirante
MAQ_OJOS = 'Semana 2'        # ←CONFIRMAR  el de la blefaroplastia
SEMANAS_BANDA = 2            # [stated] endolifting: 2 semanas en casa


def copia(x):
    return json.loads(json.dumps(x, ensure_ascii=False))


# ===========================================================================
#                                LA HOJA
# ===========================================================================
cat = json.load(open(IND, encoding='utf-8'))
H = {h['id']: h for h in cat['hojas']}

if ID in H:
    raise SystemExit('ya existe la hoja ' + ID)

CUE = H['cuerpo_combinada']      # abdomen + lipo + mama
LAS = H['endolift_co2']          # endolifting facial + CO₂
BLE = H['blefaroplastia']        # párpados
CEJ = H['lifting_ceja']          # tercio superior


def ib(hoja, titulo):
    """El índice del bloque cuyo texto es exactamente ese encabezado."""
    for i, b in enumerate(hoja['bloques']):
        if b['t'] in ('h', 'h2') and str(b.get('x', '')).strip() == titulo:
            return i
    raise SystemExit('no encontré «%s» en %s' % (titulo, hoja['id']))


def tras(hoja, titulo, cuantos=1, salto=1):
    """Los bloques que siguen a un encabezado, copiados tal cual."""
    i = ib(hoja, titulo)
    return [copia(b) for b in hoja['bloques'][i + salto:i + salto + cuantos]]


def lista(hoja, titulo, salto=1):
    """Los renglones de la lista que sigue a un encabezado."""
    for b in tras(hoja, titulo, 4, salto):
        if b['t'] == 'ul':
            return b['x']
    raise SystemExit('no hay lista bajo «%s» en %s' % (titulo, hoja['id']))


def uno(xs, frag):
    """El único renglón que contiene ese fragmento."""
    hits = [x for x in xs if frag.lower() in x.lower()]
    if len(hits) != 1:
        raise SystemExit('esperaba un solo renglón con «%s» y hay %d'
                         % (frag, len(hits)))
    return hits[0]


def sin(xs, *frags):
    """La lista sin los renglones que contienen esos fragmentos."""
    fuera = []
    for f in frags:
        uno(xs, f)                      # que exista: si no, es que cambió
        fuera.append(f.lower())
    return [x for x in xs if not any(f in x.lower() for f in fuera)]


B = []

# ---------------------------------------------------------------- portada
B.append({'t': 'h2', 'x': 'Datos del procedimiento'})
B.append({'t': 'tabla', 'x': [
    ['Procedimiento', PROC],
    ['Zonas tratadas', ''],
]})

# ←NUEVO  son siete procedimientos y la hoja es larga: el resumen de arriba es
# lo que de verdad se lee el primer día. Está copiado del de endolifting+CO₂,
# que ya tenía esa forma, con lo del cuerpo agregado.
B.append({'t': 'nota', 'x':
    'SI HOY SÓLO PUEDE LEER UNA COSA, LEA ESTO. '
    '1) Camine desde hoy, 5–10 minutos cada 1–2 horas: es lo que previene un '
    'coágulo en las piernas. '
    '2) Camine y siéntese ligeramente inclinada desde la cadera la primera '
    'semana, pero sin bajar nunca la cabeza por debajo del corazón. '
    '3) La piel tratada con láser NUNCA debe quedar seca: Clobesol, después '
    'Cicaplast y encima vaselina, las veces que haga falta. '
    '4) No arranque costras, ni de la cara ni del cuerpo. '
    '5) Faja y brasier día y noche; la banda sólo en cuello y papada, '
    'mientras esté en casa. Nada amarrado sobre la frente ni la ceja. '
    '6) Mida su presión y repórtela: la presión alta es lo que forma '
    'hematomas. '
    '7) Termine completos el antibiótico y el antiviral. '
    '8) Nada de sol; protector FPS 50 a partir del día 15.'})

# ------------------------------------------------------- primeras 72 horas
B.append({'t': 'h', 'x': 'Primeras 72 horas'})
B.append(tras(CUE, 'Primeras 72 horas')[0])
B.append({'t': 'ul', 'x':
    lista(CUE, 'Primeras 72 horas', salto=2) + [
        # ←NUEVO  el choque 1, resuelto por escrito
        'Inclinarse sí, agacharse no: el tronco se inclina desde la cadera '
        'para no tensar el abdomen, pero la cabeza nunca baja por debajo del '
        'corazón. Agacharse a recoger algo del piso aumenta la inflamación de '
        'los párpados y el riesgo de sangrado en la cara. Pida que se lo '
        'levanten o flexione las rodillas manteniendo la cabeza arriba.',
        uno(lista(BLE, 'Primeras 72 horas', salto=2), 'Compresas frías')
            .replace('Nunca hielo directo sobre la piel.',
                     'Nunca hielo directo sobre la piel, y nunca sobre la '
                     'piel tratada con láser: siempre con una gasa limpia y '
                     'seca de por medio.'),
        uno(lista(BLE, 'Primeras 72 horas', salto=2), 'se talle los ojos'),
        uno(lista(BLE, 'Primeras 72 horas', salto=2), 'Reposo visual'),
        # ←NUEVO  lo que aporta el láser y el endolifting
        'La piel tratada con láser arde las primeras horas y cede sola. Si le '
        'arde de forma intensa y creciente, llámenos.',
        'No se exponga al viento, al polvo, al humo ni a la cocina caliente.',
        'Los puntos de entrada del endolifting son micropunciones, sin puntos '
        'de sutura. Pueden formar una costrita pequeña que se cae sola; no se '
        'la quite.',
    ]})

# --------------------------------------------------- presión arterial
for t in ('Sus dos medicamentos para la presión',
          'Toma de presión arterial en casa (días 1 a 10)'):
    B.append({'t': 'h2', 'x': t})
    B.append({'t': 'ul', 'x': lista(CUE, t)})

# ------------------------------------------------------------- el abdomen
t = 'Su abdomen: cómo moverse la primera semana'
B.append({'t': 'h', 'x': t})
B.append(tras(CUE, t)[0])
B.append({'t': 'ul', 'x': lista(CUE, t, salto=2)})

# ------------------------------------------------------------ las prendas
for t in ('Prenda de compresión', 'Brasier postquirúrgico'):
    B.append({'t': 'h', 'x': t})
    for b in tras(CUE, t, 3):
        B.append(b)

# ←NUEVO  la banda, acotada a cuello y papada por decisión del médico
B.append({'t': 'h', 'x': 'La banda del cuello'})
B.append({'t': 'p', 'x':
    'La banda sostiene el cuello y la papada mientras se desinflaman, donde '
    'pasó la fibra del endolifting. Se usa durante %d semanas, ÚNICAMENTE '
    'MIENTRAS ESTÁ EN CASA: no tiene que salir a la calle con ella.'
    % SEMANAS_BANDA})
B.append({'t': 'tabla', 'x': [
    ['Semanas 1–%d' % SEMANAS_BANDA,
     'Siempre que esté en casa, incluida la noche',
     'Fuera de casa no es necesaria'],
    ['A partir de la semana %d' % (SEMANAS_BANDA + 1), 'Ya no se usa', ''],
]})
B.append({'t': 'ul', 'x': [
    'La banda va en el cuello y bajo el mentón, y NADA MÁS. No la suba sobre '
    'la frente ni sobre las cejas, y no se amarre nada ahí: las incisiones '
    'del lifting de ceja no se comprimen.',
    'Ajuste: firme, nunca doloroso. Si siente hormigueo, adormecimiento o '
    'cambio de color en la piel, aflójela y llámenos.',
    'Pliegues: revise que no forme arrugas; un pliegue marca la piel.',
    'Póngasela sobre la piel ya cubierta con Cicaplast y vaselina. La '
    'vaselina la ensucia: tenga dos y lave una cada día, a mano.',
    'Si se la quitó para bañarse, vuelva a ponérsela enseguida y con la piel '
    'bien seca.',
]})

# ------------------------------------------- la piel tratada con láser
t = '4. Cuidado de la piel, todos los días'
B.append({'t': 'h', 'x': 'Cuidado de la piel tratada con láser, todos los días'})
B.append(tras(LAS, t)[0])
B.append({'t': 'ul', 'x': lista(LAS, t, salto=2) + [
    # ←NUEVO  el choque 2, dicho por zona
    'Sobre las INCISIONES de la ceja y de los párpados no va ni Clobesol ni '
    'Cicaplast: ahí va solamente el Kitoscell Q, como dice el apartado de las '
    'heridas de la cara. Clobesol, Cicaplast y vaselina son para la PIEL '
    'TRATADA CON LÁSER, no para las heridas.',
]})
t2 = 'Cómo lavarse la cara'
B.append({'t': 'h2', 'x': t2})
B.append({'t': 'ul', 'x': lista(LAS, t2)})

# -------------------------------------------------- ojos, ceja y heridas
B.append({'t': 'h', 'x': 'Ojos, ceja y heridas de la cara'})
B.append({'t': 'p', 'x':
    'Las incisiones de la ceja y de los párpados se limpian y se cuidan '
    'aparte de la piel tratada con láser. Mantenga las heridas limpias y '
    'secas y proteja los ojos del sol, el viento y el polvo.'})
# Del lifting de ceja se toma el cuidado de las incisiones SIN la venda: el
# médico dejó el tercio superior sin comprimir, así que no hay venda que
# quitar ni volver a poner.
B.append({'t': 'ul', 'x': [
    'Limpie las incisiones de la ceja 2 veces al día desde el primer día: '
    'lave con agua y jabón neutro, seque con gasa y aplique el Kitoscell Q '
    'gel con el esquema que viene más abajo. Así hasta el retiro de todos los '
    'puntos. Hágalo siempre con las manos recién lavadas.',
    uno(lista(BLE, 'Cuidado de ojos y heridas', salto=2), 'Limpieza:'),
    uno(lista(BLE, 'Cuidado de ojos y heridas', salto=2), 'Lentes de contacto'),
    uno(lista(BLE, 'Cuidado de ojos y heridas', salto=2), 'Maquillaje en los ojos'),
    uno(lista(BLE, 'Cuidado de ojos y heridas', salto=2), 'Lentes oscuros al salir'),
    'Use las lágrimas artificiales de su receta: 2 gotas en cada ojo cada 2 '
    'horas mientras esté despierta. No toque el gotero con el ojo ni con los '
    'dedos.',
    'No retire costras; se caen solas.',
    uno(lista(CEJ, '3. Cuidados diarios', salto=2), 'Secadora'),
    uno(lista(CEJ, '3. Cuidados diarios', salto=2), 'Tinte'),
    uno(lista(CEJ, 'Ropa y accesorios'), 'prendas que se abotonen'),
    uno(lista(CEJ, 'Ropa y accesorios'), 'aretes'),
    uno(lista(CEJ, 'Ropa y accesorios'), 'Puede usar lentes desde el día 1'),
    # El esquema completo del Kitoscell vive una sola vez, en el apartado de
    # las heridas del cuerpo. Aquí queda sólo lo que es propio del párpado.
    'En los párpados, el Kitoscell Q se aplica sólo sobre la herida y sin que '
    'le entre al ojo.',
]})

# --------------------------------------------- baño y heridas del cuerpo
t = 'Baño, heridas y cicatrices'
B.append({'t': 'h', 'x': 'Baño, heridas y cicatrices del cuerpo'})
B.append({'t': 'p', 'x':
    tras(CUE, t)[0]['x'] +
    ' No deje que el chorro de la regadera le dé en la cara: la piel tratada '
    'con láser se lava aparte, como dice el apartado anterior.'})     # ←NUEVO
cuerpo_banio = lista(CUE, t, salto=2)
B.append({'t': 'ul', 'x':
    [(x.replace('protector FPS 50 durante 12 meses',
                'protector FPS 50 durante 12 meses, que en la cara y el '
                'cuello empieza hasta el día 15')
      if x.startswith('Cicatrices:') else x)
     for x in cuerpo_banio
     if 'lámina de silicón' not in x.lower()
     and 'calor y frío local' not in x.lower()] + [
        # el choque 3: la prohibición de frío se queda donde nació
        uno(cuerpo_banio, 'Calor y frío local')
            .replace('Calor y frío local:',
                     'Calor y frío local en el cuerpo:')
            .replace('La piel tratada y la del pezón',
                     'La piel del abdomen, de las mamas y de las zonas de '
                     'lipoescultura'),
        # el silicón: gel para todas las cicatrices, de la ceja al abdomen
        uno(lista(BLE, 'Cuidado de ojos y heridas', salto=2),
            'Gel de silicón para cicatrices')
            .replace('sobre las cicatrices',
                     'sobre TODAS sus cicatrices, de la ceja al abdomen,'),
    ]})

# ----------------------------------------------- alimentación e hidratación
t = 'Alimentación e hidratación'
B.append({'t': 'h', 'x': t})
B.append(tras(CUE, t)[0])
B.append({'t': 'ul', 'x': lista(CUE, t, salto=2) + [
    'La piel tratada con láser pierde mucha agua: ésa es otra razón para '
    'beber lo indicado aunque no tenga sed.',
]})

# -------------------------------------------------- calendario de actividades
# Manda el más lento de los siete procedimientos, que casi siempre es el
# abdomen. Lo que sólo existe en la cara se agrega al final de su bloque.
B.append({'t': 'h', 'x': 'Calendario de actividades'})
B.append({'t': 'p', 'x':
    'Son siete procedimientos en un mismo tiempo quirúrgico, así que en cada '
    'renglón manda el plazo más largo de todos ellos: casi siempre el del '
    'abdomen. La mayoría de las pacientes vuelve a trabajo de escritorio en '
    '10–14 días y al ejercicio completo hacia la semana 8.'})
CAL_CARA = [                                                     # ←NUEVO
    ['Leer, pantallas, televisión', 'Día 3', 'En periodos cortos, con descansos'],
    ['Vida social', VIDA_SOCIAL, 'La cara se ve roja, hinchada y con moretones'],
    ['Maquillaje sobre la piel tratada con láser', 'Día 14',
     'Sólo con la piel cerrada por completo'],
    ['Maquillaje en los ojos', MAQ_OJOS, 'Con las heridas completamente cerradas'],
    ['Lentes de contacto', 'Semana 2', ''],
    ['Ácidos, retinoides, exfoliantes, mascarillas', 'Semana 4', ''],
    ['Plancha, tenazas y secadora con aire caliente', 'Semana 4', ''],
    ['Tinte, decoloración, keratina o permanente', 'Semana 6', ''],
    ['Depilación con cera o láser en la zona tratada', 'Semana 6',
     'Sólo con autorización'],
    ['Masaje o aparatos sobre la zona tratada', 'Mes 2',
     'Sólo con autorización del Dr. Soto'],
    ['Toxina botulínica, rellenos u otros tratamientos faciales', 'Mes 3',
     'Sólo con autorización'],
]
B.append({'t': 'tabla', 'x':
    copia(tras(CUE, 'Calendario de actividades', 2)[1]['x']) + CAL_CARA})
B.append({'t': 'p', 'x':
    'Protección solar: a partir del DÍA 15, protector FPS 50+ en rostro, '
    'cuello y cicatrices todos los días durante 12 meses, reaplicando cada 3 '
    'horas si está al aire libre. ANTES del día 15 no se pone nada de eso: el '
    'sol se evita con sombra, gorra y no salir. Ésta es la regla del láser y '
    'manda sobre cualquier otra.'})                                  # ←NUEVO

# ----------------------------------------------------------- qué es normal
t = 'Qué es normal'
B.append({'t': 'h', 'x': t})
B.append({'t': 'p', 'x': tras(CUE, t)[0]['x'] +
    ' En la cara, lo que se ve las primeras semanas es la piel cerrando y la '
    'inflamación bajando; la contracción del endolifting sigue trabajando '
    'durante meses.'})
B.append({'t': 'ul', 'x': lista(CUE, t, salto=2) + [
    'Ardor y sensación de quemadura de sol en la piel tratada las primeras '
    'horas.',
    'Piel de la cara roja intensa las primeras 2 semanas y rosada durante 2 a '
    '3 meses, con comezón mientras cierra.',
    uno(lista(BLE, t, salto=2), 'Mancha roja en lo blanco del ojo'),
    uno(lista(BLE, t, salto=2), 'Ojo seco o lagrimeo'),
    uno(lista(BLE, t, salto=2), 'Visión un poco borrosa'),
    uno(lista(BLE, t, salto=2), 'Dificultad para cerrar los ojos'),
    uno(lista(BLE, t, salto=2), 'Asimetría leve entre un ojo'),
    'Inflamación de la cara mayor entre el día 2 y el 3, y más marcada por la '
    'mañana.',
]})

# ------------------------------------------------------ molestia de garganta
for b in [copia(x) for x in CUE['bloques'][ib(CUE, 'Molestia de garganta'):
                                           ib(CUE, 'Molestia de garganta') + 4]]:
    B.append(b)

# -------------------------------------------------------- signos de alarma
t = 'Signos de alarma'
B.append({'t': 'h', 'x': t})
B.append(tras(CUE, t)[0])

t1 = 'Llámenos de inmediato, sin esperar'
B.append({'t': 'h2', 'x': t1})
ojo = lista(BLE, 'Llámenos de inmediato, sin esperar')
B.append({'t': 'ul', 'x': lista(CUE, t1) + [
    uno(ojo, 'Pérdida o disminución repentina de la visión'),
    uno(ojo, 'Dolor intenso en un ojo'),
    uno(ojo, 'Un ojo que se abulta'),
]})

t2 = 'Llámenos el mismo día'
B.append({'t': 'h2', 'x': t2})
B.append({'t': 'ul', 'x': lista(CUE, t2) + [
    # del láser y del endolifting
    'Ampollas pequeñas agrupadas, en racimo, con ardor o picor intenso, sobre '
    'todo alrededor de la boca: puede ser herpes sobre la piel tratada.',
    'Una costra oscura, una ampolla o una quemadura en un punto de entrada '
    'del endolifting.',
    'Asimetría al sonreír, al levantar la ceja o al cerrar el ojo.',
    'Incapacidad para cerrar el ojo que no mejora, con ardor intenso.',
    'Secreción amarilla o verde en el ojo, o ojo rojo con dolor.',
]})
B.append({'t': 'nota', 'x':
    'Llámenos a cualquier hora, de día o de noche. Su cirugía la resolvemos '
    'nosotros, que sabemos exactamente cómo quedó: no se automedique ni acuda '
    'a otro consultorio sin avisarnos.'})

# ------------------------------------------------------------------ cierre
for b in [copia(x) for x in CUE['bloques'][ib(CUE, 'Citas y constancia de entrega'):]]:
    B.append(b)

hoja = {
    'id': ID,
    'nombre': NOMBRE,
    'titulo': 'Recomendaciones postoperatorias — Cirugía combinada de cuerpo '
              'y rostro',
    # Sin `coincide`, como todas las combinadas: se escoge a mano. Proponerla
    # por una palabra suelta le daría a una paciente de lipo sola una semana
    # de Clobesol que nadie le indicó.
    'coincide': [],
    'entrada': CUE['entrada'],
    'preguntas': copia(CUE['preguntas']),
    'bloques': B,
}

# ---------------------------------------------------------------------------
# Redes de seguridad de la hoja
# ---------------------------------------------------------------------------
plano = json.dumps(B, ensure_ascii=False)
bajo = plano.lower()

# No lleva drenajes, como toda su cirugía de contorno.
for palabra in ['drenaje', 'drena', 'penrose', 'succión']:
    if palabra in bajo:
        raise SystemExit('la hoja menciona «%s» y no lleva drenajes' % palabra)

# La decisión del médico: nada amarrado en el tercio superior.
if 'venda' in bajo:
    raise SystemExit('quedó una venda de cabeza: el médico dejó el tercio '
                     'superior sin comprimir')

# El silicón es gel para todas las cicatrices.
if 'lámina de silicón' in bajo:
    raise SystemExit('quedó la lámina de silicón; él escogió gel para todas')
if 'gel de silicón' not in bajo:
    raise SystemExit('falta el gel de silicón')

# Los implantes se retiraron: no hay contractura que prevenir.
if 'montelukast' in bajo:
    raise SystemExit('la hoja menciona montelukast y no hay implante')

# Lo que esta hoja existe para decir.
for obliga in ['semiflexionada', 'ombligo', 'Brasier postquirúrgico',
               'Faja etapa 1', 'Clobesol', 'Cicaplast', 'vaselina',
               'banda', 'DÍA 15', 'párpado', 'Kitoscell',
               'cabeza por debajo del corazón', 'cuello y bajo el mentón']:
    if obliga.lower() not in bajo:
        raise SystemExit('falta «%s» en la hoja' % obliga)

# El protector solar no puede salir antes del día 15 por otra puerta.
if 'protector fps 50 durante 12 meses' in bajo and 'día 15' not in bajo:
    raise SystemExit('el protector solar quedó sin la regla del día 15')

# Ningún bloque puede colgar de una pregunta que la hoja no hace.
ids = {q['id'] for q in hoja['preguntas']}
for b in B:
    for clave in (b.get('si') or {}):
        if clave not in ids:
            raise SystemExit('un bloque depende de «%s», que nadie pregunta'
                             % clave)

# Un renglón repetido palabra por palabra es descuido, no énfasis.
for b in B:
    if b['t'] == 'ul' and len(b['x']) != len(set(b['x'])):
        rep = [x for x in b['x'] if b['x'].count(x) > 1][0]
        raise SystemExit('renglón duplicado: «%s»' % rep[:70])
    if b['t'] == 'tabla':
        filas = [r[0] for r in b['x']]
        if len(filas) != len(set(filas)):
            rep = [x for x in filas if filas.count(x) > 1][0]
            raise SystemExit('fila duplicada en una tabla: «%s»' % rep)

hoja['version'] = hashlib.sha256(json.dumps(
    {k: v for k, v in hoja.items() if k != 'version'},
    ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]

# Entra después de la combinada de cuerpo, que es su pariente más cercano.
pos = next(i for i, h in enumerate(cat['hojas'])
           if h['id'] == 'cuerpo_combinada') + 1
cat['hojas'].insert(pos, hoja)

cat['version'] = hashlib.sha256(json.dumps(
    {'hojas': cat['hojas']}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()
with open(IND, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

n = sum(len(b['x']) if b['t'] in ('ul', 'tabla', 'citas') else 1 for b in B)
print('hoja %s · versión %s · %d bloques, %d renglones'
      % (ID, hoja['version'], len(B), n))
print('catálogo de indicaciones  %s · %d hojas'
      % (cat['version'], len(cat['hojas'])))


# ===========================================================================
#                               LA RECETA
# ===========================================================================
rec = json.load(open(REC, encoding='utf-8'))
P = {p['id']: p for p in rec['plantillas']}

if ID in P:
    raise SystemExit('ya existe la plantilla ' + ID)

CU = P['cuerpo_combinada']
EC = P['endolift_co2']
BL = P['blefaroplastia']


def de(plantilla, parcial):
    hits = [m for m in plantilla['medicamentos']
            if parcial.lower() in m['nombre'].lower()]
    if not hits:
        raise SystemExit('no encontré «%s» en %s' % (parcial, plantilla['id']))
    return [copia(m) for m in hits]


# El orden es el de la combinada de cuerpo, que él ya lee de memoria:
#   · fuera el montelukast —no quedó implante—,
#   · la lámina de silicón cambia por el gel,
#   · entran las lágrimas artificiales antes del paracetamol,
#   · y el bloque del láser entra completo justo antes del esteroide.
LASER = (de(EC, 'Valaciclovir') + de(EC, 'Clobetasol') + de(EC, 'Cicaplast')
         + de(EC, 'Vaselina') + de(EC, 'Protector solar'))

MEDS = []
for m in CU['medicamentos']:
    if 'Montelukast' in m['nombre']:
        continue
    if 'Lámina de silicón' in m['nombre']:
        MEDS.extend(de(BL, 'Gel de silicón'))
        continue
    if m['nombre'].startswith('Paracetamol'):
        MEDS.extend(de(BL, 'Hipromelosa'))
    if m['nombre'].startswith('Dexametasona'):
        MEDS.extend(copia(LASER))
    MEDS.append(copia(m))

# El relajante venía redactado para un implante que se COLOCA («lo que aprieta
# cuando el implante quedó por detrás del músculo»). Aquí el implante se sacó:
# el espasmo viene de haber disecado el pectoral para retirarlo. Si no se
# reescribe, la paciente lee en su receta que trae un implante retromuscular.
cic = [m for m in MEDS if 'Ciclobenzaprina' in m['nombre']]
if len(cic) != 1:
    raise SystemExit('esperaba una sola ciclobenzaprina')
viejo = ('Es para el espasmo del músculo pectoral, que es lo que aprieta y '
         'arde cuando el implante quedó por detrás del músculo.')
if viejo not in cic[0]['indicacion']:
    raise SystemExit('cambió el texto de la ciclobenzaprina: reviselo')
cic[0]['indicacion'] = cic[0]['indicacion'].replace(viejo,
    'Es para el espasmo del músculo pectoral, que queda adolorido y apretado '
    'porque hubo que separarlo para sacar el implante que estaba por detrás '
    'de él.')

nombres = ' | '.join(m['nombre'] for m in MEDS)
if 'Montelukast' in nombres:
    raise SystemExit('el montelukast no salió')
if 'Lámina' in nombres:
    raise SystemExit('la lámina de silicón no se cambió por el gel')

# Las preguntas: las de la combinada de cuerpo SIN la del implante, porque
# aquí los implantes se retiraron. La del plano se queda —el pectoral se
# disecó para sacarlos— pero con el texto del retiro, no el de la colocación.
PREGS = []
for q in CU['preguntas']:
    if q['id'] == 'implante':
        continue
    q = copia(q)
    if q['id'] == 'retro':
        q['etiqueta'] = 'El implante retirado estaba en plano retromuscular'
        q['pieSi'] = 'implante retirado de plano retromuscular'
        q['pieNo'] = 'implante retirado de plano subglandular o subfascial'
        q['ayuda'] = ('Decide si la receta lleva el relajante muscular. Para '
                      'sacar un implante retromuscular hay que disecar el '
                      'pectoral; si estaba subglandular, el músculo no se '
                      'tocó y el relajante sobra.')
    PREGS.append(q)

# Los avisos: los de la combinada de cuerpo sin el del montelukast, más los
# dos del láser —el Clobesol y el día en que empieza el valaciclovir—.
AVISOS = [copia(a) for a in CU['avisos']
          if 'Montelukast' not in a['texto']]
for a in EC['avisos']:
    if 'Clobesol' in a['texto'] or 'valaciclovir' in a['texto']:
        AVISOS.insert(0, copia(a))

# Los signos de alarma: los del cuerpo más los del ojo y los del láser.
ALARMA = [copia(a) for a in CU['alarma']]
vistos = {a['t'] for a in ALARMA}
for fuente, frases in ((BL, ['Pérdida o disminución repentina de la visión',
                             'Dolor intenso en un ojo',
                             'Un ojo que se abulta',
                             'Secreción amarilla o verde en el ojo',
                             'Incapacidad para cerrar el ojo']),
                       (EC, ['Ampollas pequeñas agrupadas',
                             'Una costra oscura, una ampolla',
                             'Asimetría al sonreír'])):
    for f in frases:
        hits = [a for a in fuente['alarma'] if a['t'].startswith(f)]
        if len(hits) != 1:
            raise SystemExit('esperaba un solo signo que empiece con «%s»' % f)
        if hits[0]['t'] in vistos:
            raise SystemExit('signo repetido: «%s»' % f)
        ALARMA.append(copia(hits[0]))
        vistos.add(hits[0]['t'])

COMB = {
    'id': ID,
    'nombre': NOMBRE,
    'coincide': [],
    'procedimiento': PROC,
    'preguntas': PREGS,
    'medicamentos': MEDS,
    'profilaxis': copia(CU['profilaxis']),
    'profilaxisNota': CU['profilaxisNota'],
    'avisos': AVISOS,
    'alarma': ALARMA,
    'horaNota': CU['horaNota'],
}
if CU.get('momento'):
    COMB['momento'] = CU['momento']

# ---------------------------------------------------------------------------
# Redes de seguridad de la receta
# ---------------------------------------------------------------------------
for obliga in ['Rivaroxabán', 'Ciclobenzaprina', 'Paracetamol', 'Pantoprazol',
               'Dexametasona', 'Amoxicilina', 'Clindamicina', 'Hipromelosa',
               'Valaciclovir', 'Clobetasol', 'Cicaplast', 'Vaselina',
               'Protector solar', 'Gel de silicón', 'Pirfenidona']:
    if obliga not in nombres:
        raise SystemExit('falta %s en la receta combinada' % obliga)

ids = {q['id'] for q in PREGS}
for m in MEDS:
    for clave in (m.get('si') or {}):
        if clave not in ids and clave not in ('c24', 'menor'):
            raise SystemExit('«%s» depende de «%s», que nadie pregunta'
                             % (m['nombre'][:30], clave))
for a in AVISOS + ALARMA:
    for clave in (a.get('si') or {}):
        if clave not in ids and clave not in ('c24', 'menor'):
            raise SystemExit('un aviso depende de «%s», que nadie pregunta'
                             % clave)

# El relajante no puede entrar encendido: cuelga del plano, como él corrigió.
cic = [m for m in MEDS if 'Ciclobenzaprina' in m['nombre']][0]
if (cic.get('si') or {}).get('retro') is not True:
    raise SystemExit('la ciclobenzaprina tiene que colgar del plano')

# Un renglón o un signo repetido sería descuido.
if len(nombres.split(' | ')) != len(set(
        (m['nombre'], json.dumps(m.get('si'), sort_keys=True)) for m in MEDS)):
    raise SystemExit('hay renglones duplicados en la receta')
textos = [a['t'] for a in ALARMA]
if len(textos) != len(set(textos)):
    raise SystemExit('hay signos de alarma duplicados')

# Un esteroide de muy alta potencia tiene que salir con su tope escrito.
clo = [m for m in MEDS if 'Clobetasol' in m['nombre']][0]
if '7 días' not in clo['indicacion'] or 'párpados' not in clo['indicacion']:
    raise SystemExit('el Clobesol perdió su tope de 7 días o la prohibición '
                     'en los párpados')

COMB['version'] = hashlib.sha256(json.dumps(
    {k: v for k, v in COMB.items() if k != 'version'},
    ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]

i = next(k for k, p in enumerate(rec['plantillas'])
         if p['id'] == 'cuerpo_combinada')
rec['plantillas'].insert(i + 1, COMB)

rec['version'] = hashlib.sha256(json.dumps(
    {'plantillas': rec['plantillas'], 'hojas': rec['hojas'],
     'horas': rec['horas']},
    ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:16]
rec['generado'] = datetime.date.today().isoformat()
with open(REC, 'w', encoding='utf-8') as f:
    json.dump(rec, f, ensure_ascii=False, indent=1)

print('plantilla %s · versión %s · %d renglones, %d preguntas, %d alarmas'
      % (ID, COMB['version'], len(MEDS), len(PREGS), len(ALARMA)))
print('catálogo de recetas  %s · %d plantillas'
      % (rec['version'], len(rec['plantillas'])))
