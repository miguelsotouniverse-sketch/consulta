#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HOJA COMBINADA — RINOPLASTIA + BLEFAROPLASTIA
==============================================

Qué pidió
---------
El 29-nov-2026: «no hay indicaciones postoperatorias de rinoplastia +
blefaroplastia. Me ayudas a generarlas porfavor». Las dos hojas sueltas
existen desde hace semanas; la combinación —que es de las que más opera— no.

Hasta hoy, a esa paciente se le entregaban las dos hojas. Dos hojas juntas no
son una hoja combinada: se repiten seis secciones enteras, y donde se
contradicen, la paciente escoge. Aquí se contradicen en algo que usa todos
los días.

LAS TRES CONTRADICCIONES QUE SE RESOLVIERON
--------------------------------------------
1. LOS ANTEOJOS. Es la grave. La hoja de blefaroplastia prohíbe los lentes de
   contacto 2 semanas y manda «use sus anteojos de graduación». La de
   rinoplastia prohíbe apoyar anteojos sobre la nariz 6 semanas. Entregadas
   juntas, le dicen a la misma paciente que use y que no use anteojos, y la
   que pesa en la vida real es la de blefaroplastia —porque sin contactos no
   ve—. El resultado sería un armazón apoyado sobre los huesos nasales recién
   operados, justo las dos semanas en que no hay alternativa.
   Se resuelve con un tercer camino, escrito completo: los anteojos no se
   apoyan en la nariz durante 6 semanas; esas semanas se sostienen con cinta
   a la frente o con un soporte de frente, y los lentes de contacto regresan
   hasta la semana 2. ←CONFIRMAR con el médico.

2. EL FRÍO. La hoja de blefaroplastia manda compresas frías sobre los ojos;
   la de rinoplastia, sobre ojos y mejillas y NUNCA sobre la nariz. Copiada
   sola, la primera lleva la compresa —y su peso— sobre la férula. Aquí se
   escribe en un solo renglón, con la prohibición dentro.

3. LA CABEZA ELEVADA. Blefaroplastia dice 1 semana; rinoplastia, 1–2 semanas.
   Gana el plazo largo: es la misma cabeza.

Lo que se copia sin tocar
--------------------------
Los dos medicamentos para la presión, la toma de presión en casa y la sección
de molestia de garganta se copian ENTERAS de la hoja de rinoplastia, con su
condición `si: {tubo}` intacta. Son idénticas en las dos hojas de origen, y
retecleadas se separarían de las otras quince el día que cambie una dosis.

Lo que se une y se limpia
--------------------------
Las listas se unen y se les quitan los renglones repetidos: las dos hojas
dicen lo mismo sobre caminar, no agacharse, estreñimiento, alcohol, tabaco,
la mancha roja en lo blanco del ojo, la fiebre, el pus y la falta de aire.
Un signo de alarma impreso dos veces se lee como dos cosas distintas.

Uso:  python3 construir_hoja_rino_blefaro.py [indicaciones.json]
      (correr DESPUÉS de todo lo que toca rinoplastia y blefaroplastia:
       copia esas dos hojas ya corregidas)
"""

import json
import hashlib
import datetime
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'indicaciones.json'

cat = json.load(open(RUTA, encoding='utf-8'))
H = {h['id']: h for h in cat['hojas']}
RINO = H['rinoplastia']
BLEF = H['blefaroplastia']


def bloque(hoja, i):
    """Copia profunda del bloque i, para no amarrar la hoja nueva a la vieja."""
    return json.loads(json.dumps(hoja['bloques'][i], ensure_ascii=False))


def tras(hoja, encabezado, tipo):
    """El primer bloque de ese tipo DESPUÉS de ese encabezado. Por texto y no
       por número: si mañana alguien mete una sección, esto sigue encontrando
       lo suyo en vez de copiar el bloque de al lado en silencio."""
    visto = False
    for b in hoja['bloques']:
        if b['t'] in ('h', 'h2') and b['x'] == encabezado:
            visto = True
            continue
        if visto and b['t'] == tipo:
            return json.loads(json.dumps(b, ensure_ascii=False))
        if visto and b['t'] in ('h', 'h2'):
            break
    raise SystemExit('no encontré un «%s» bajo «%s»' % (tipo, encabezado))


def indice(hoja, encabezado):
    for i, b in enumerate(hoja['bloques']):
        if b['t'] in ('h', 'h2') and b['x'] == encabezado:
            return i
    raise SystemExit('no encontré el encabezado «%s»' % encabezado)


def une(a, b, fuera=()):
    """Une dos listas conservando el orden y sin repetir. `fuera` saca
       renglones que se reemplazan por uno escrito a mano."""
    out = []
    for y in list(a) + list(b):
        if y in out or y in fuera:
            continue
        out.append(y)
    return out


# ---------------------------------------------------------------------------
# 1. PRIMERAS 72 HORAS
# ---------------------------------------------------------------------------
r72 = tras(RINO, 'Primeras 72 horas', 'ul')['x']
b72 = tras(BLEF, 'Primeras 72 horas', 'ul')['x']

CABEZA_R = [y for y in r72 if y.startswith('Cabeza elevada')][0]
CABEZA_B = [y for y in b72 if y.startswith('Cabeza elevada')][0]
FRIO_R = [y for y in r72 if y.startswith('Compresas frías')][0]
FRIO_B = [y for y in b72 if y.startswith('Compresas frías')][0]
CAMINAR_B = [y for y in b72 if y.startswith('Caminar dentro de casa')][0]
ACOMP_B = [y for y in b72 if y.startswith('Acompañado')][0]
AGACHAR_B = [y for y in b72 if y.startswith('No agacharse')][0]

FRIO_NUEVO = (
    'Compresas frías sobre los ojos y las mejillas, NUNCA sobre la nariz ni '
    'sobre la férula: gasas humedecidas en agua fría o chícharos congelados '
    'envueltos en una tela delgada, 15 minutos cada hora mientras esté '
    'despierta, los primeros 3 días. No apoye el peso de la compresa; sólo '
    'déjela descansar sobre los párpados.')

bloques72 = une([CABEZA_R], [y for y in r72 if y not in (CABEZA_R, FRIO_R)],
                fuera=())
bloques72 = une([CABEZA_R, FRIO_NUEVO],
                [y for y in r72 if y not in (CABEZA_R, FRIO_R)])
bloques72 = une(bloques72,
                [y for y in b72 if y not in (CABEZA_B, FRIO_B, CAMINAR_B,
                                             ACOMP_B, AGACHAR_B)])

# ---------------------------------------------------------------------------
# 2. FÉRULA, NARIZ, OJOS Y HERIDAS
# ---------------------------------------------------------------------------
rher = tras(RINO, 'Férula, nariz y heridas', 'ul')['x']
bher = tras(BLEF, 'Cuidado de ojos y heridas', 'ul')['x']

ANTEOJOS_R = [y for y in rher if y.startswith('Anteojos')][0]
SOL_R = [y for y in rher if y.startswith('Sol:')][0]
BANO_B = [y for y in bher if y.startswith('Baño')][0]
CARA_B = [y for y in bher if y.startswith('Cara:')][0]
CREMAS_B = [y for y in bher if y.startswith('Cremas')][0]
CONTACTO_B = [y for y in bher if y.startswith('Lentes de contacto')][0]
OSCUROS_B = [y for y in bher if y.startswith('Lentes oscuros')][0]
CICATRIZ_B = [y for y in bher if y.startswith('Cicatrices')][0]

ANTEOJOS_NUEVO = (
    'ANTEOJOS Y LENTES DE CONTACTO. Nada debe apoyarse sobre su nariz durante '
    '6 semanas, y los lentes de contacto no se usan durante las 2 primeras. '
    'Esas dos semanas son las difíciles: si necesita sus anteojos de '
    'graduación, péguelos con cinta a la frente o use un soporte de frente, '
    'de modo que el armazón no toque la nariz en ningún momento. A partir de '
    'la semana 2 ya puede usar lentes de contacto, y los anteojos vuelven a '
    'apoyarse en la nariz a partir de la semana 6.')

OSCUROS_NUEVO = (
    'Lentes oscuros al salir: protegen los ojos del sol, el viento y el '
    'polvo, pero tampoco se apoyan en la nariz las primeras 6 semanas — '
    'péguelos a la frente igual que los de graduación, o use una gorra de '
    'ala ancha mientras tanto.')

SOL_NUEVO = (
    'Sol: la piel de la nariz y las cicatrices de los párpados se manchan con '
    'facilidad. Gorra y protector FPS 50 durante 6 meses, todos los días.')

hergloria = une([y for y in rher if y not in (ANTEOJOS_R, SOL_R)],
                [y for y in bher if y not in (BANO_B, CARA_B, CREMAS_B,
                                              CONTACTO_B, OSCUROS_B,
                                              CICATRIZ_B)])
bloquesHer = hergloria + [ANTEOJOS_NUEVO, OSCUROS_NUEVO, SOL_NUEVO]

# ---------------------------------------------------------------------------
# 3. ALIMENTACIÓN
# ---------------------------------------------------------------------------
rali = tras(RINO, 'Alimentación e hidratación', 'ul')['x']
bali = tras(BLEF, 'Alimentación e hidratación', 'ul')['x']
PROTEINA_B = [y for y in bali if y.startswith('Proteína')][0]
SAL_B = [y for y in bali if y.startswith('Sal:')][0]
bloquesAli = une(rali, [PROTEINA_B]) + []
# la advertencia de la sal se queda con la redacción de blefaroplastia, que
# explica por qué importa en los párpados; se sustituye la de rinoplastia
SAL_R = [y for y in rali if y.startswith('Sal:')][0]
bloquesAli = [SAL_B if y == SAL_R else y for y in bloquesAli]

# ---------------------------------------------------------------------------
# 4. CALENDARIO
# ---------------------------------------------------------------------------
rtab = RINO['bloques'][indice(RINO, 'Calendario de actividades') + 2]
btab = BLEF['bloques'][indice(BLEF, 'Calendario de actividades') + 2]
if rtab['t'] != 'tabla' or btab['t'] != 'tabla':
    raise SystemExit('el calendario dejó de ser una tabla en alguna hoja')

por_actividad = {}
orden = []
for fila in rtab['x'] + btab['x']:
    act = fila[0]
    if act not in por_actividad:
        por_actividad[act] = list(fila)
        orden.append(act)

# Lo que las dos tablas nombran distinto pero es lo mismo, y los plazos que
# tienen que ganar por ser los más largos.
por_actividad['Leer, pantallas, televisión'][2] = \
    'En periodos cortos, con descansos'
por_actividad['Manejar'][2] = \
    'Cuando vea con claridad y sin inflamación de párpados que lo limite'
por_actividad['Trabajo de escritorio / home office'][2] = \
    'Descansos frecuentes para los ojos'
# Alberca: rinoplastia manda 4–6 semanas y blefaroplastia 3–4. Gana la nariz.
por_actividad.pop('Alberca, mar, vapor, sauna', None)
if 'Alberca, mar, vapor, sauna' in orden:
    orden.remove('Alberca, mar, vapor, sauna')
por_actividad['Nadar, alberca, mar'][2] = \
    'Con las heridas de los párpados completamente cerradas'
# Ejercicio completo: 4–6 semanas de la nariz, no 3–4 de los párpados.
for act in list(por_actividad):
    if act.startswith('Ejercicio completo'):
        por_actividad[act][1] = 'Semana 4–6'
# Los lentes, en la tabla, apuntan al renglón largo de arriba.
if 'Lentes de contacto' in por_actividad:
    por_actividad['Lentes de contacto'][2] = 'No antes; vea el apartado de anteojos'
por_actividad['Anteojos apoyados en la nariz'][2] = \
    'Antes de eso, pegados a la frente o con soporte'

# «Tratamientos faciales» estaba en los dos renglones finales, con dos plazos
# distintos (semana 6 y semana 6–8). Se funden en uno solo, con el plazo
# largo, para que no haya que decidir cuál de los dos manda.
for viejo in ('Tratamientos faciales, depilación o láser en la nariz',
              'Tinte de pestañas, extensiones, tratamientos faciales'):
    if viejo in por_actividad:
        del por_actividad[viejo]
        orden.remove(viejo)
NUEVA_ACT = ('Tratamientos faciales, depilación o láser; tinte o extensiones '
             'de pestañas')
por_actividad[NUEVA_ACT] = [NUEVA_ACT, 'Semana 6–8', 'Sólo con autorización']
orden.append(NUEVA_ACT)


def cuando_(celda):
    """Cuántos días representa «Día 7–10» o «Semana 4–6», para poder ordenar
       el calendario. Una tabla que salta de la semana 8 al día 3 —porque una
       hoja se pegó después de la otra— se lee como si el orden no importara,
       y aquí el orden ES la instrucción."""
    import re
    t = celda.lower().replace('–', '-')
    n = [int(x) for x in re.findall(r'\d+', t)]
    if not n:
        return (999, 999)
    mult = 30 if t.startswith('mes') else (7 if t.startswith('semana') else 1)
    # Se ordena por el inicio y, a igualdad, por el final: «semana 4» va antes
    # que «semana 4–6», que es como se lee un calendario.
    return (n[0] * mult, n[-1] * mult)


orden.sort(key=lambda a: cuando_(por_actividad[a][1]))

tablaCal = {'t': 'tabla', 'cols': list(rtab['cols']),
            'x': [por_actividad[a] for a in orden]}

# ---------------------------------------------------------------------------
# 5. QUÉ ES NORMAL
# ---------------------------------------------------------------------------
rnor = tras(RINO, 'Qué es normal', 'ul')['x']
bnor = tras(BLEF, 'Qué es normal', 'ul')['x']
bloquesNor = une(rnor, bnor)

# LOS MORETONES, QUE ES DONDE LAS DOS HOJAS SE CONTRADECÍAN.
# Rinoplastia: «Moretones e inflamación alrededor de los ojos y mejillas…
# Desaparecen en 1–2 semanas». Blefaroplastia: los mismos moretones, «2–3
# semanas». Impresos uno debajo del otro, la paciente lee dos plazos para la
# misma cosa y se queda con el corto, que es el que no se va a cumplir cuando
# son las dos cirugías. Se funden en un solo renglón con el plazo largo.
MORET = [y for y in bloquesNor if y.startswith('Moretones')]
INFLA = [y for y in bloquesNor if y.startswith('Inflamación de párpados')]
if len(MORET) != 2:
    raise SystemExit('esperaba los dos renglones de moretones, hay %d'
                     % len(MORET))
for y in MORET[1:] + INFLA:
    bloquesNor.remove(y)
bloquesNor = [('Moretones e inflamación alrededor de los ojos, los párpados y '
               'a veces las mejillas, mayores entre el día 2 y el 3 y más '
               'marcados por la mañana. Los moretones cambian de morado a '
               'verde y amarillo, y desaparecen en 2 a 3 semanas.')
              if y == MORET[0] else y for y in bloquesNor]

# «Mancha roja en lo blanco del ojo» está en las dos, con dos redacciones.
mancha = [y for y in bloquesNor if y.startswith('Mancha roja')]
if len(mancha) > 1:
    for y in mancha[1:]:
        bloquesNor.remove(y)
# Lo mismo con el dolor leve, que cada hoja describe a su manera.
dolor = [y for y in bloquesNor if y.startswith('Dolor leve')]
if len(dolor) > 1:
    for y in dolor[1:]:
        bloquesNor.remove(y)
    bloquesNor = [('Dolor leve: tirantez y ardor en los párpados, y presión '
                   'en la nariz. Mejora de forma clara a partir del día 2–3.')
                  if y == dolor[0] else y for y in bloquesNor]

# ---------------------------------------------------------------------------
# 6. SIGNOS DE ALARMA
# ---------------------------------------------------------------------------
rya = tras(RINO, 'Llámenos de inmediato, sin esperar', 'ul')['x']
bya = tras(BLEF, 'Llámenos de inmediato, sin esperar', 'ul')['x']
rhoy = tras(RINO, 'Llámenos el mismo día', 'ul')['x']
bhoy = tras(BLEF, 'Llámenos el mismo día', 'ul')['x']

VISION_R = [y for y in rya if y.startswith('Pérdida')][0]
bloquesYa = une([y for y in rya if y != VISION_R], bya)
bloquesHoy = une(rhoy, bhoy)
# «Sangrado» aparece en las dos con tiempos distintos (15 min por la nariz,
# 10 min de presión en una herida). No se funden: son dos sitios distintos y
# dos maniobras distintas. Se deja claro de dónde habla cada uno.
bloquesHoy = [('Sangrado de una herida de los párpados que no se detiene '
               'después de 10 minutos de presión suave con una gasa.')
              if y.startswith('Sangrado que no se detiene') else y
              for y in bloquesHoy]

# La infección estaba dicha dos veces —«en la nariz o en la herida» y «en una
# herida»—. Dos renglones casi iguales en una lista de signos de alarma se
# leen como dos signos distintos, y el que lee acaba buscando la diferencia.
INFEC = [y for y in bloquesHoy if y.startswith('Enrojecimiento que se extiende')]
for y in INFEC[1:]:
    bloquesHoy.remove(y)
bloquesHoy = [('Enrojecimiento que se extiende, calor, pus o mal olor en la '
               'nariz o en cualquiera de las heridas.')
              if y == INFEC[0] else y for y in bloquesHoy]

# ---------------------------------------------------------------------------
# LA HOJA
# ---------------------------------------------------------------------------
B = []


def h(x):
    B.append({'t': 'h', 'x': x})


def h2(x):
    B.append({'t': 'h2', 'x': x})


def p(x):
    B.append({'t': 'p', 'x': x})


def ul(x):
    B.append({'t': 'ul', 'x': x})


h2('Datos del procedimiento')
B.append({'t': 'tabla', 'cols': ['Campo', 'Dato'],
          'x': [['Procedimiento',
                 'Rinoplastia ultrasónica y blefaroplastia']]})

h('Primeras 72 horas')
p('Cabeza elevada, frío sobre los ojos —nunca sobre la nariz— y no apoyar ni '
  'golpear nada sobre la nariz son las tres medidas más importantes de los '
  'primeros días.')
ul(bloques72)

h2('Sus dos medicamentos para la presión')
B.append(tras(RINO, 'Sus dos medicamentos para la presión', 'ul'))
h2('Toma de presión arterial en casa (días 1 a 10)')
B.append(tras(RINO, 'Toma de presión arterial en casa (días 1 a 10)', 'ul'))

h('Férula, nariz, ojos y heridas')
p('La férula protege la nueva forma de la nariz: no la moje, no la mueva y no '
  'la retire usted. Las heridas de los párpados se mantienen limpias y secas, '
  'y los ojos protegidos del sol, el polvo y el viento.')
ul(bloquesHer)

h('Alimentación e hidratación')
p('Coma alimentos blandos y tibios la primera semana y reduzca la sal: la sal '
  'hincha los párpados y retrasa que baje la inflamación de la nariz.')
ul(bloquesAli)

h('Calendario de actividades')
p('La mayoría de los pacientes vuelve a trabajo de oficina en 7–10 días y al '
  'ejercicio completo a las 4–6 semanas, que es el plazo de la nariz.')
B.append(tablaCal)

h('Qué es normal')
p('Los moretones y la inflamación de los párpados bajan en 2–3 semanas. La '
  'nariz tarda más: la mayor parte de su inflamación baja en 3 meses, y la '
  'punta termina de definirse entre los 12 y 18 meses.')
ul(bloquesNor)

# Garganta: las cuatro piezas, con su condición intacta.
iGar = indice(RINO, 'Molestia de garganta')
for k in range(iGar, iGar + 4):
    B.append(bloque(RINO, k))

h('Signos de alarma')
p('Ante cualquiera de estos síntomas llámenos al teléfono de urgencias del '
  'consultorio, a cualquier hora.')
h2('Llámenos de inmediato, sin esperar')
ul(bloquesYa)
h2('Llámenos el mismo día')
ul(bloquesHoy)

h('Citas y constancia de entrega')
p('Sus citas de control se coordinan con recepción.')
p('Recibí y entendí estas indicaciones.')
B.append({'t': 'firmas', 'x': ['Paciente']})

hoja = {
    'id': 'rino_blefaro',
    'titulo': 'Recomendaciones postoperatorias — Rinoplastia y blefaroplastia',
    # `nombre` sale impreso en el pie de cada página y es lo que se ve al
    # escoger la hoja. Sin él, el pie decía «undefined · versión 388caf8e» —
    # se vio leyendo el PDF, no el código, y por eso abajo hay una red que
    # compara las llaves de esta hoja contra las de sus dos hojas de origen.
    'nombre': 'Rinoplastia + blefaroplastia',
    # El párrafo de entrada es el mismo de todas las hojas y no se reteclea.
    'entrada': RINO['entrada'],
    'coincide': [],
    'preguntas': json.loads(json.dumps(RINO['preguntas'], ensure_ascii=False)),
    'bloques': B,
}

# ---------------------------------------------------------------------------
# REDES DE SEGURIDAD
# ---------------------------------------------------------------------------
plano = json.dumps(hoja, ensure_ascii=False)

# 1. La contradicción de los anteojos no puede volver.
if 'use sus anteojos de graduación' in plano:
    raise SystemExit('volvió el renglón que manda usar anteojos sin decir que '
                     'no se apoyan en la nariz')
if 'péguelos con cinta a la frente' not in plano:
    raise SystemExit('se perdió la salida para las dos semanas sin lentes')

# 2. El frío nunca sobre la nariz.
frios = [y for b in B if b['t'] == 'ul' for y in b['x']
         if y.startswith('Compresas frías')]
if len(frios) != 1:
    raise SystemExit('esperaba un solo renglón de compresas frías, hay %d'
                     % len(frios))
if 'NUNCA sobre la nariz' not in frios[0]:
    raise SystemExit('el renglón del frío dejó de prohibir la nariz')

# 3. Ningún renglón repetido en ninguna lista: es una hoja hecha de dos.
for b in B:
    if b['t'] == 'ul' and len(set(b['x'])) != len(b['x']):
        raise SystemExit('una lista quedó con renglones repetidos')
actividades = [f[0] for f in tablaCal['x']]
if len(set(actividades)) != len(actividades):
    raise SystemExit('el calendario quedó con actividades repetidas')

# 4. Que no se haya caído nada de lo propio de cada cirugía.
for falta, que in (('Férula', 'la férula de la nariz'),
                   ('párpados', 'los párpados'),
                   ('amlodipino', 'los medicamentos para la presión'),
                   ('captopril', 'el rescate de presión'),
                   ('55 7215 5958', 'el WhatsApp de seguimiento'),
                   ('columela', 'la herida de la columela'),
                   ('no se suene la nariz', 'no sonarse la nariz')):
    if falta.lower() not in plano.lower():
        raise SystemExit('falta %s en la hoja combinada' % que)

# 5. La garganta sigue colgando de la pregunta, no impresa siempre.
gar = [b for b in B if b.get('si') == {'tubo': True}]
if len(gar) != 4:
    raise SystemExit('la sección de garganta debe ser 4 bloques condicionados, '
                     'son %d' % len(gar))

# 6. Nada de hojas vecinas: aquí no hay faja, ni malla, ni láser.
for ajeno in ('faja', 'malla hemostática', 'Clobesol', 'drenaje'):
    if ajeno.lower() in plano.lower():
        raise SystemExit('se coló «%s», que no es de esta cirugía' % ajeno)

# 7. No se propone sola: es una combinación y la escoge el médico.
if hoja['coincide']:
    raise SystemExit('una hoja combinada no se propone por palabra suelta')

# 8. Las mismas llaves que sus dos hojas de origen, ni una menos. Faltaban
#    `nombre` y `entrada`: el pie imprimía «undefined» y la hoja salía sin el
#    párrafo de apertura que llevan las otras diecinueve.
faltan = ((set(RINO.keys()) | set(BLEF.keys()))
          - set(hoja.keys()) - {'version'})   # la versión se calcula abajo
if faltan:
    raise SystemExit('a la hoja combinada le faltan llaves que sus dos hojas '
                     'de origen sí tienen: %s' % ', '.join(sorted(faltan)))
if not hoja.get('nombre') or not hoja.get('entrada'):
    raise SystemExit('nombre y entrada no pueden ir vacíos')

hoja['version'] = hashlib.sha256(json.dumps(
    {k: v for k, v in hoja.items() if k != 'version'},
    ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]

cat['hojas'] = [x for x in cat['hojas'] if x['id'] != 'rino_blefaro']
# Va junto a sus dos hojas de origen, después de blefaroplastia.
pos = [i for i, x in enumerate(cat['hojas']) if x['id'] == 'blefaroplastia'][0]
cat['hojas'].insert(pos + 1, hoja)

cat['version'] = hashlib.sha256(json.dumps(
    {'hojas': cat['hojas']}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()

with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

renglones = sum(len(b['x']) for b in B if b['t'] in ('ul', 'tabla'))
print('hoja rino_blefaro · versión %s · %d bloques · %d renglones'
      % (hoja['version'], len(B), renglones))
print('catálogo de indicaciones  %s' % cat['version'])
