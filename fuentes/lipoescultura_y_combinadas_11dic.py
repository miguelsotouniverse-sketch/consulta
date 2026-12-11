#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LIPOESCULTURA SIN MARCA, LIPOESCULTURA + RINOPLASTIA Y ENDOLIFTING FACIAL + CO₂
================================================================================
Tres pedidos del 11-dic-2026, en los dos expedientes (el suyo y el de la
Dra. Damián):

1. «Necesitamos hacer una de lipoescultura, porque existe lipoescultura
   body360 pero esa puede confundir a quien se hizo por ejemplo una
   lipoescultura de solamente espalda.»
   La hoja `lipoescultura` imprimía «Lipoescultura Body360® (4D / 5D)» y
   hablaba del corset de RibXcar; la receta de Body360 imprimía
   «Lipoescultura Body360®». Se crean la hoja `lipoescultura_sola` y la
   receta `lipoescultura`, iguales en contenido clínico, con el procedimiento
   «Lipoescultura» y sin el corset ni los glúteos. Las de Body360 se quedan
   para Body360.

2. «Indicaciones de alta para lipoescultura + rinoplastia.» Hoja y receta
   combinadas `lipo_rino`. Dos hojas sueltas se contradicen en la postura, el
   frío, el baño, la comida y el calendario; dos recetas sueltas duplican
   dieciséis medicamentos. Se resuelve escribiendo una sola.

3. «Uno de endolifting facial + CO₂ facial.» Hoja y receta `endolift_co2`.

QUÉ SE DECIDIÓ AL COMBINAR (←CONFIRMAR con el médico lo marcado)
------------------------------------------------------------------
lipo + rino
  · Postura: semisentada a 30–45° y boca arriba, con almohada bajo las
    rodillas, 2 semanas; ni de lado ni boca abajo (gana rinoplastia).
  · Frío: SÓLO sobre ojos y mejillas. Nunca sobre la nariz ni sobre las zonas
    de la lipoescultura, que tienen menos sensibilidad y se queman.
  · Baño: a las 48 h (gana lipo), con la cabeza fuera del chorro (rino).
  · Faja: para ponérsela, que la ayuden — agacharse con la cabeza por debajo
    del corazón está prohibido por la nariz.
  · Comida: blanda y tibia la primera semana (rino) y 2–3 L de líquidos (lipo).
  · Calendario: en cada actividad gana el plazo más largo.
  · Receta: la de Body360 completa (con rivaroxabán, porque es contorno
    corporal) más lo nasal de rinoplastia. ←CONFIRMAR el rivaroxabán junto a
    una nariz recién operada.
endolifting facial + CO₂
  · Protector solar: desde el DÍA 15 (regla del CO₂), no desde el día 1 como
    dice la hoja de endolifting sola.
  · Cremas: Clobesol, Cicaplast y vaselina van sobre la piel tratada con láser,
    incluidos los puntos de entrada que queden dentro de ella. ←CONFIRMAR
  · Banda compresiva: 2 semanas en casa, puesta sobre la piel ya cubierta con
    Cicaplast y vaselina, y lavada a diario. ←CONFIRMAR
  · Maquillaje día 14, ejercicio semana 3, alberca semana 4, sol semana 6,
    toxina o rellenos mes 3: gana el CO₂ en todo.
  · Receta: antibiótico y paracetamol del endolifting + valaciclovir, Clobesol,
    Cicaplast, vaselina, protector y dexametasona del CO₂.
  · Citas: las coordina recepción; no se imprime tabla de fechas.

RECONOCIMIENTO
---------------
Las combinadas se reconocen por sus ingredientes (`requiere`). La regla de
`index.html` ya decía que una combinada «siempre le gana a cualquiera de sus
partes», pero no era cierto cuando una parte tiene una frase larga:
«endolifting facial» (18 letras) le ganaba a «endolift» + «co2» (11). Este
script deja el cambio en `index.html` aparte; aquí sólo se declaran las listas:
  · Body360:       requiere lipoescultura + body       (no «Body 500», que pide además 500)
  · Body 500:      requiere lipoescultura + body + 500
  · Tummy 360:     requiere lipoescultura + tummy
  · Lipo sola:     coincide lipoescultura / liposucción
  · lipo + rino:   requiere lipoescultura + rinoplastia
  · endolift + CO₂: requiere endolift + facial + co2

Uso:  python3 fuentes/lipoescultura_y_combinadas_11dic.py [carpeta del repo]
"""
import copy
import datetime
import hashlib
import json
import os
import sys

RAIZ = sys.argv[1] if len(sys.argv) > 1 else '.'
RI = os.path.join(RAIZ, 'indicaciones.json')
RR = os.path.join(RAIZ, 'recetas.json')
IND = json.load(open(RI, encoding='utf-8'))
REC = json.load(open(RR, encoding='utf-8'))
H = {h['id']: h for h in IND['hojas']}
P = {p['id']: p for p in REC['plantillas']}

for nuevo in ('lipoescultura_sola', 'lipo_rino', 'endolift_co2'):
    if nuevo in H:
        raise SystemExit('la hoja %s ya existe; no se duplica' % nuevo)
for nuevo in ('lipoescultura', 'lipo_rino', 'endolift_co2'):
    if nuevo in P:
        raise SystemExit('la receta %s ya existe; no se duplica' % nuevo)

cp = copy.deepcopy


def bajo(hoja, encabezado, tipo, n=0):
    """El n-ésimo bloque de ese tipo bajo ese encabezado, copiado."""
    visto, k = False, 0
    for b in hoja['bloques']:
        if b['t'] in ('h', 'h2') and b['x'] == encabezado:
            visto = True
            continue
        if visto and b['t'] in ('h', 'h2'):
            break
        if visto and b['t'] == tipo:
            if k == n:
                return cp(b)
            k += 1
    raise SystemExit('no encontré «%s» #%d bajo «%s» en %s'
                     % (tipo, n, encabezado, hoja['id']))


def renglon(lista, empieza):
    for x in lista:
        if x.startswith(empieza):
            return x
    raise SystemExit('no encontré el renglón que empieza «%s»' % empieza)


def med(plantilla, empieza, n=0):
    hall = [m for m in plantilla['medicamentos'] if m['nombre'].startswith(empieza)]
    if len(hall) <= n:
        raise SystemExit('no encontré %s en %s' % (empieza, plantilla['id']))
    return cp(hall[n])


def sin_repetir(*listas):
    vistos, out = set(), []
    for l in listas:
        for x in l:
            k = json.dumps(x, ensure_ascii=False, sort_keys=True)
            if k not in vistos:
                vistos.add(k)
                out.append(x)
    return out


GARGANTA_TITULO = 'Molestia de garganta'


def garganta(hoja):
    """Los tres bloques de garganta y su nota, tal cual, con su `si`."""
    i = [n for n, b in enumerate(hoja['bloques'])
         if b['t'] == 'h2' and b['x'] == GARGANTA_TITULO][0]
    return [cp(b) for b in hoja['bloques'][i:i + 4]]


# =============================================================================
# 1. LIPOESCULTURA SIN MARCA
# =============================================================================
B360 = H['lipoescultura']
sola = cp(B360)
sola['id'] = 'lipoescultura_sola'
sola['nombre'] = 'Lipoescultura'
sola['titulo'] = 'Recomendaciones postoperatorias — Lipoescultura'
sola['coincide'] = ['lipoescultura', 'lipo escultura', 'liposuccion', 'liposucción']
sola.pop('requiere', None)
for b in sola['bloques']:
    if b['t'] == 'tabla' and b['x'] and b['x'][0][0] == 'Procedimiento':
        b['x'][0][1] = 'Lipoescultura'
    if b['t'] == 'ul':
        b['x'] = [x for x in b['x'] if 'RibXcar' not in x and 'Body360' not in x]
    if b['t'] == 'p' and b['x'].startswith('Postura:'):
        b['x'] = 'Postura: no duerma boca abajo las primeras 2 semanas.'
if 'Body360' in json.dumps(sola, ensure_ascii=False) or 'RibXcar' in json.dumps(sola, ensure_ascii=False):
    raise SystemExit('a la lipoescultura sin marca se le quedó Body360 o RibXcar')

# La de Body360 deja de llamarse por «lipoescultura» a secas.
B360['coincide'] = ['body360', 'body 360']
B360['requiere'] = ['lipoescultura', 'body']
H['body500']['requiere'] = ['lipoescultura', 'body', '500']
H['tummy360']['requiere'] = ['lipoescultura', 'tummy']

R360 = P['body360']
rsola = cp(R360)
rsola['id'] = 'lipoescultura'
rsola['nombre'] = 'Lipoescultura'
rsola['procedimiento'] = 'Lipoescultura'
rsola['coincide'] = ['lipoescultura', 'lipo escultura', 'liposuccion', 'liposucción']
rsola.pop('requiere', None)
R360['coincide'] = [c for c in R360['coincide']
                    if c not in ('lipoescultura', 'lipo escultura', 'liposuccion')]
R360['requiere'] = ['lipoescultura', 'body']

# =============================================================================
# 2. LIPOESCULTURA + RINOPLASTIA
# =============================================================================
L, R = sola, H['rinoplastia']
lul = lambda enc, n=0: bajo(L, enc, 'ul', n)['x']
rul = lambda enc, n=0: bajo(R, enc, 'ul', n)['x']

L72, R72 = lul('Primeras 72 horas'), rul('Primeras 72 horas')
primeras = [
    renglon(L72, 'Caminar 5–10'),
    renglon(L72, 'Levantarse despacio'),
    'Reposo relativo: no reposo absoluto en cama. Descanse semisentado(a), con la '
    'cabeza elevada a 30–45° (dos o tres almohadas o un respaldo) y una almohada bajo '
    'las rodillas, día y noche durante 2 semanas. Duerma boca arriba; no de lado ni '
    'boca abajo.',
    renglon(L72, 'Mover tobillos'),
    renglon(L72, 'Respiraciones profundas'),
    'Frío SOLAMENTE sobre los ojos y las mejillas, nunca sobre la nariz ni sobre las '
    'zonas de la lipoescultura: gasas humedecidas en agua fría o chícharos congelados '
    'envueltos en una tela delgada, 15–20 minutos cada hora mientras esté despierto(a), '
    'las primeras 48–72 horas. La piel de las zonas de la lipoescultura tiene menos '
    'sensibilidad y se quema con frío o calor sin que lo note.',
    renglon(R72, 'Respiración por la boca'),
    renglon(R72, 'Gasa bajo la nariz'),
    renglon(R72, 'No se suene'),
    renglon(R72, 'Estornudar'),
    'No agacharse con la cabeza por debajo del corazón ni hacer esfuerzos (cargar, '
    'pujar). Para ponerse y quitarse la faja pida ayuda, en lugar de agacharse.',
    renglon(L72, 'Salida de líquido'),
    'Siempre acompañado(a) las primeras 24–48 horas; no se bañe solo(a) la primera vez.',
]

faja_ul = bajo(L, 'Prenda de compresión', 'ul')
faja_ul['x'] = [x for x in faja_ul['x'] if 'RibXcar' not in x]

nariz = rul('Férula, nariz y heridas')
nariz = [x for x in nariz if not x.startswith('Baño:')]

LB = lul('Baño y cuidado de heridas')
bano = [
    'Puede bañarse a partir de las 48 horas, con agua tibia, acompañado(a) la primera '
    'vez y con la cabeza fuera del chorro: la férula no se moja. Lave el cabello con '
    'la cabeza hacia atrás, como en la estética.',
] + [x for x in LB]

LA, RA = lul('Alimentación e hidratación'), rul('Alimentación e hidratación')
comida = [
    renglon(RA, 'Primera semana'),
    renglon(RA, 'Temperatura'),
    'Líquidos: de 2 a 3 litros al día de agua natural, suero oral o agua de coco. '
    'Después de una lipoescultura el cuerpo pierde líquido, y con la nariz tapada la '
    'boca se reseca más. Evite refrescos y bebidas muy azucaradas.',
    renglon(LA, 'Proteína'),
    renglon(RA, 'Sal'),
    renglon(RA, 'Picante'),
    'Estreñimiento: es frecuente por los analgésicos y la menor actividad, y pujar '
    'aumenta la presión en la cara. Coma fibra (fruta, verdura, avena) y avise si '
    'pasan más de 3 días sin evacuar.',
    renglon(LA, 'Orina'),
    renglon(LA, 'Alcohol'),
    'Tabaco y vapeador: ninguno por al menos 4 semanas; retrasan la cicatrización, '
    'aumentan el riesgo de complicaciones y el humo irrita la nariz.',
]

calendario = [
    ['Caminar', 'Día 0', 'Obligatorio, varias veces al día'],
    ['Trabajo de escritorio / home office', 'Día 7–10', 'Pararse y caminar cada hora'],
    ['Manejar', 'Día 7–10', 'Sin analgésicos que den sueño, con movilidad completa para frenar y buena visión'],
    ['Viaje en avión corto (< 3 h)', 'Semana 2', 'Con faja, medias de compresión y caminando en el vuelo; avise antes: la cabina puede congestionar la nariz'],
    ['Viaje largo (> 3 h)', 'Semana 3–4', 'Solo con autorización'],
    ['Dormir de lado', 'Semana 2', ''],
    ['Relaciones sexuales', 'Semana 2–3', 'Sin presión sobre las zonas tratadas ni sobre la cara'],
    ['Ejercicio ligero (caminadora, bicicleta fija)', 'Semana 3', 'Intensidad baja, sin agacharse ni cargar'],
    ['Cargar objetos pesados (> 5 kg)', 'Semana 4', 'Incluye cargar niños'],
    ['Alberca, mar, tina, vapor', 'Semana 4–6', 'Con incisiones completamente cerradas'],
    ['Sol directo en la cara', 'Semana 4', 'Siempre con gorra y FPS 50'],
    ['Ejercicio completo (pesas, correr, abdomen, yoga invertido)', 'Semana 6', ''],
    ['Dormir boca abajo', 'Semana 6', ''],
    ['Anteojos apoyados en la nariz', 'Semana 6', ''],
    ['Sol directo en el cuerpo / bronceado', 'Semana 6–8', 'Protector solar FPS 50 en cicatrices por 12 meses'],
    ['Tratamientos faciales, depilación o láser en la nariz', 'Semana 6–8', 'Solo con autorización'],
    ['Deportes de contacto o con pelota', 'Semana 8–12', 'Riesgo de golpe en la nariz'],
]

LN, RN = lul('Qué es normal'), rul('Qué es normal')
normal = [x for x in LN if not x.startswith('Dolor:')] + \
         [x for x in RN if not x.startswith('Dolor leve')] + [
    'Dolor: en el cuerpo, sensación de haber hecho mucho ejercicio, ardor y '
    'sensibilidad al tacto; en la nariz, presión. Mejora de forma clara a partir del '
    'día 3–5.']

LI = bajo(L, 'Llámenos de inmediato, sin esperar', 'ul')['x']
RI_ = bajo(R, 'Llámenos de inmediato, sin esperar', 'ul')['x']
inmediato = [
    renglon(RI_, 'Sangrado rojo brillante por la nariz'),
    renglon(LI, 'Falta de aire'),
    renglon(LI, 'Desmayo'),
    renglon(RI_, 'Golpe fuerte'),
    renglon(RI_, 'Pérdida o disminución'),
]
LM = bajo(L, 'Llámenos el mismo día', 'ul')['x']
RM = bajo(R, 'Llámenos el mismo día', 'ul')['x']
mismo = [
    renglon(LM, 'Dolor, hinchazón o calor en una sola'),
    renglon(LM, 'Fiebre'),
    'Sangrado rojo brillante en una incisión del cuerpo que empapa gasas o toallas en menos de 1 hora.',
    renglon(LM, 'Una zona que crece'),
    'Enrojecimiento que se extiende, calor, pus o mal olor en una incisión, en la nariz o en la herida de la columela.',
    renglon(LM, 'Piel que se torna'),
    renglon(RM, 'Piel de la nariz'),
    renglon(RM, 'Salida abundante'),
    renglon(RM, 'Férula que se despega'),
    renglon(LM, 'Dolor que empeora'),
    renglon(LM, 'Mareo persistente'),
    renglon(LM, 'Náusea o vómito'),
]

def ul(x, **k):
    d = {'t': 'ul', 'x': x}
    d.update(k)
    return d

def i_de(hoja, enc):
    return [n for n, b in enumerate(hoja['bloques']) if b['t'] in ('h', 'h2') and b['x'] == enc][0]

LB_ = L['bloques']
presion = [cp(b) for b in LB_[i_de(L, 'Sus dos medicamentos para la presión'):i_de(L, 'Prenda de compresión')]]
alarma_cab = [cp(b) for b in LB_[i_de(L, 'Signos de alarma'):i_de(L, 'Signos de alarma') + 3]]
cierre = [cp(b) for b in LB_[i_de(L, 'Citas y constancia de entrega'):]]

lr = {
    'id': 'lipo_rino',
    'nombre': 'Lipoescultura + rinoplastia',
    'titulo': 'Recomendaciones postoperatorias — Lipoescultura y rinoplastia',
    'coincide': [],
    'requiere': ['lipoescultura', 'rinoplastia'],
    'entrada': L['entrada'],
    'preguntas': cp(L['preguntas']),
    'bloques': [
        {'t': 'h2', 'x': 'Datos del procedimiento'},
        {'t': 'tabla', 'cols': ['Campo', 'Dato'],
         'x': [['Procedimiento', 'Lipoescultura y rinoplastia ultrasónica'],
               ['Zonas tratadas (lipoescultura)', '']]},
        {'t': 'h', 'x': 'Primeras 72 horas'},
        {'t': 'p', 'x': 'Caminar desde el mismo día previene coágulos en las piernas; '
                        'la cabeza elevada, el frío alrededor de los ojos y no golpear ni '
                        'presionar la nariz protegen su rinoplastia. Las dos cosas a la vez.'},
        ul(primeras),
    ] + presion + [
        {'t': 'h', 'x': 'Prenda de compresión'},
        bajo(L, 'Prenda de compresión', 'p'),
        bajo(L, 'Prenda de compresión', 'tabla'),
        faja_ul,
        {'t': 'h', 'x': 'Nariz y férula'},
        bajo(R, 'Férula, nariz y heridas', 'p'),
        ul(nariz),
        {'t': 'h', 'x': 'Baño y cuidado de heridas del cuerpo'},
        ul(bano),
        {'t': 'h', 'x': 'Alimentación e hidratación'},
        ul(comida),
        {'t': 'h', 'x': 'Calendario de actividades'},
        {'t': 'p', 'x': 'La mayoría de los pacientes vuelve a trabajo de oficina en 7–10 '
                        'días y al ejercicio completo a las 6 semanas. Donde la lipoescultura '
                        'y la nariz piden plazos distintos, aquí ya está el más largo.'},
        {'t': 'tabla', 'cols': ['Actividad', 'A partir de', 'Nota'], 'x': calendario},
        {'t': 'h', 'x': 'Qué es normal'},
        {'t': 'p', 'x': 'El resultado no se ve en las primeras semanas. El contorno del '
                        'cuerpo se aprecia entre los 3 y 6 meses; la nariz baja la mayor '
                        'parte de su inflamación en 3 meses, pero la punta termina de '
                        'definirse entre los 12 y 18 meses.'},
        ul(normal),
    ] + garganta(L) + alarma_cab + [
        {'t': 'h2', 'x': 'Llámenos el mismo día'},
        ul(mismo, alarma=True),
    ] + cierre,
}
# alarma_cab trae «Signos de alarma», su párrafo y «Llámenos de inmediato»;
# su lista se reemplaza por la unida.
k = [n for n, b in enumerate(lr['bloques']) if b['t'] == 'h2' and b['x'] == 'Llámenos de inmediato, sin esperar'][0]
lr['bloques'].insert(k + 1, ul(inmediato, alarma=True))

texto = json.dumps(lr, ensure_ascii=False)
for ajeno in ('RibXcar', 'Body360', 'glúteos', 'malla', 'párpado'):
    if ajeno in texto:
        raise SystemExit('se coló «%s» en lipo + rino' % ajeno)
for debe in ('faja', 'férula', 'rivaroxab' if False else 'amlodipino', 'pantorrilla'):
    if debe not in texto:
        raise SystemExit('a lipo + rino le falta «%s»' % debe)

# ---- receta lipo + rino: Body360 completa + lo nasal de rinoplastia --------
RR_ = P['rinoplastia']
rlr = cp(R360)
rlr.update({'id': 'lipo_rino', 'nombre': 'Lipoescultura + rinoplastia',
            'procedimiento': 'Lipoescultura y rinoplastia ultrasónica',
            'coincide': [], 'requiere': ['lipoescultura', 'rinoplastia']})
ms = rlr['medicamentos']
ia = max(i for i, m in enumerate(ms) if m['hoja'] == 'antibiotico')
ms.insert(ia + 1, med(RR_, 'Bacitracina'))
ic = [i for i, m in enumerate(ms) if m['nombre'].startswith('Rivaroxabán')][0]
ms[ic:ic] = [med(RR_, 'Furoato de fluticasona'), med(RR_, 'Oximetazolina')]
rlr['avisos'] = [a for a in RR_['avisos'] if a['si'] == {}] + \
                [cp(a) for a in R360['avisos']] + [{
    'si': {}, 'tono': 'ojo',
    'texto': 'Rivaroxabán con una rinoplastia: el anticoagulante va por la '
             'lipoescultura (contorno corporal) y aumenta el riesgo de sangrado '
             'nasal. Si en este caso no lo quiere, deselecciónelo.'}]
rlr['avisos'] = sin_repetir(rlr['avisos'])
rlr['alarma'] = sin_repetir(
    [a for a in RR_['alarma'] if not a['t'].startswith(('Falta de aire', 'Fiebre'))],
    R360['alarma'])
rlr['alarma'] = [a for a in rlr['alarma'] if not a['t'].startswith('Enrojecimiento')]
rlr['alarma'].insert(4, {'t': 'Enrojecimiento que se extiende, calor, pus o mal olor en una '
                              'incisión, en la nariz o en la herida de la columela.'})

# =============================================================================
# 3. ENDOLIFTING FACIAL + CO₂
# =============================================================================
E, C = H['endolift_facial'], H['eco2']
eul = lambda enc, n=0: bajo(E, enc, 'ul', n)['x']
cul = lambda enc, n=0: bajo(C, enc, 'ul', n)['x']

E48 = eul('1. Primeras 48 horas')
C72 = cul('1. Primeras 72 horas')
primeras_ec = [
    'Inflamación y moretones: aumentan durante las primeras 48 a 72 horas, sobre todo '
    'al despertar, y después empiezan a bajar.',
    'Duerma boca arriba y con la cabecera elevada, con dos o tres almohadas, la '
    'primera semana.',
    renglon(C72, 'Frío local'),
    renglon(C72, 'Ardor'),
    renglon(C72, 'No se exponga'),
    renglon(C72, 'Beba al menos'),
    renglon(E48, 'Camine desde'),
    renglon(E48, 'Tome el paracetamol'),
    'Empiece el antibiótico hoy y termínelo completo, aunque ya no le moleste nada.',
    'Los puntos de entrada del endolifting son micropunciones, sin puntos de sutura. '
    'Si quedan dentro de la piel tratada con láser, se cuidan igual que ella; fuera '
    'de ella, manténgalos limpios y secos. Pueden formar una costrita pequeña que se '
    'cae sola; no se la quite.',
]

meds_ec = cul('2. Sus medicamentos')
meds_ec = [renglon(meds_ec, 'Tome los medicamentos')] + [
    'El antibiótico es por el endolifting: termínelo completo.'] + \
    [x for x in meds_ec if not x.startswith('Tome los medicamentos')]

banda_ul = bajo(E, '2. La banda compresiva', 'ul')
banda_ul['x'] = [x for x in banda_ul['x'] if not x.startswith('Higiene')] + [
    'Póngasela sobre la piel ya cubierta con Cicaplast y vaselina. La vaselina la '
    'ensucia: tenga dos y lave una cada día, a mano.']

piel = cul('3. Cuidado de la piel, todos los días')
piel = [x if not x.startswith('Nada de ácidos') else x for x in piel]
lavado = cul('Cómo lavarse la cara')

calendario_ec = [
    ['Caminar', 'El mismo día', 'Suave, varias veces al día'],
    ['Manejar', 'Mañana', 'Hoy no, por la sedación'],
    ['Salir de casa a la sombra', 'Día 1', 'Con gorra o sombrero de ala ancha'],
    ['Trabajo de oficina / home office', 'Día 3', 'La cara se ve roja, hinchada y con moretones'],
    ['Ejercicio ligero (caminata)', 'Día 7', 'Sin sudar'],
    ['Vida social', 'Día 10–14', 'Cuando la piel haya cerrado'],
    ['Maquillaje sobre la piel tratada', 'Día 14', 'Sólo con la piel cerrada por completo'],
    ['Ejercicio completo, sudor', 'Semana 3', 'Con la piel cerrada'],
    ['Alberca, mar, vapor, sauna, jacuzzi', 'Semana 4', 'Con la piel y los puntos de entrada cerrados'],
    ['Ácidos, retinoides, exfoliantes, mascarillas', 'Semana 4', ''],
    ['Sol directo', 'Semana 6', 'Siempre con gorra y FPS 50; el sol antes de tiempo mancha la piel tratada'],
    ['Depilación con cera o láser en la zona tratada', 'Semana 6', 'Sólo con autorización'],
    ['Masaje o aparatos sobre la zona tratada', 'Mes 2', 'Sólo con autorización del Dr. Soto'],
    ['Toxina botulínica, rellenos u otros tratamientos faciales', 'Mes 3', 'Sólo con autorización'],
]

EN, CN = eul('5. Lo que es normal y no debe preocuparle'), cul('6. Lo que es normal y no debe preocuparle')
normal_ec = [x for x in CN if not x.startswith('El resultado final')] + [
    renglon(EN, 'Moretones'), renglon(EN, 'Adormecimiento'), renglon(EN, 'Zonas duras'),
    renglon(EN, 'Sensación de tirantez'), renglon(EN, 'Asimetría entre')]

EA = eul('6. Signos de alarma: llame al teléfono de urgencias')
CA = cul('7. Signos de alarma: llame al teléfono de urgencias')
alarma_ec = [
    renglon(CA, 'Dolor que aumenta'),
    renglon(CA, 'Ampollas pequeñas'),
    renglon(CA, 'Fiebre'),
    renglon(CA, 'Zonas que se ponen amarillas'),
    renglon(CA, 'Enrojecimiento'),
    renglon(EA, 'Enrojecimiento que se extiende alrededor'),
    renglon(EA, 'Una costra oscura'),
    renglon(EA, 'Una zona que se endurece'),
    renglon(CA, 'Una zona de piel'),
    renglon(CA, 'Sangrado'),
    renglon(EA, 'Asimetría al sonreír'),
]

ec = {
    'id': 'endolift_co2',
    'nombre': 'Endolifting facial + láser CO₂',
    'titulo': 'Recomendaciones posteriores — Endolifting facial y láser de CO₂',
    'coincide': [],
    'requiere': ['endolift', 'facial', 'co2'],
    'entrada': C['entrada'] if C.get('entrada') else E['entrada'],
    'preguntas': cp(C['preguntas']),
    'bloques': [
        {'t': 'h2', 'x': 'Datos del procedimiento'},
        {'t': 'tabla', 'cols': ['Campo', 'Dato'],
         'x': [['Procedimiento', 'Endolifting facial (cara y cuello) y láser fraccionado de CO₂ (eCO₂)'],
               ['Zonas tratadas', '']]},
        {'t': 'nota', 'x': 'SI HOY SÓLO PUEDE LEER UNA COSA, LEA ESTO. 1) Hoy no maneje y '
                           'no se quede sola: llevó anestesia. 2) La piel tratada con láser '
                           'NUNCA debe quedar seca: Cicaplast y vaselina encima, las veces '
                           'que haga falta. 3) No arranque costras ni piel que se desprende. '
                           '4) Use la banda compresiva en casa durante 2 semanas. 5) Termine '
                           'completos el antibiótico y el antiviral. 6) Nada de sol hasta que '
                           'la piel cierre; protector FPS 50 a partir del día 15, todos los '
                           'días durante 12 meses.'},
        {'t': 'h', 'x': '1. Primeras 72 horas'},
        {'t': 'p', 'x': 'Se le hicieron dos tratamientos. El endolifting pasó una fibra '
                        'muy delgada por debajo de la piel, a través de punciones del tamaño '
                        'de un piquete de aguja, para contraer el tejido. El láser de CO₂ '
                        'trató la superficie: esa piel queda en carne viva y se cierra sola '
                        'en 7 a 10 días, y mientras tanto no debe secarse ni un momento. '
                        'Tenga las manos limpias cada vez que se toque la cara.'},
        ul(primeras_ec),
        {'t': 'h2', 'x': 'Hoy, porque llevó anestesia'},
        bajo(E, 'Hoy, porque llevó sedación', 'ul'),
        {'t': 'h', 'x': '2. Sus medicamentos'},
        ul(meds_ec),
        {'t': 'h', 'x': '3. La banda compresiva'},
        bajo(E, '2. La banda compresiva', 'p'),
        bajo(E, '2. La banda compresiva', 'tabla'),
        banda_ul,
        {'t': 'h', 'x': '4. Cuidado de la piel, todos los días'},
        bajo(C, '3. Cuidado de la piel, todos los días', 'p'),
        ul(piel),
        {'t': 'h2', 'x': 'Cómo lavarse la cara'},
        ul(lavado),
        {'t': 'h', 'x': '5. Calendario de actividades'},
        {'t': 'p', 'x': 'Lo que manda es el cierre de la piel tratada con láser: hasta que '
                        'no haya cerrado por completo, nada de sudor, agua de alberca, '
                        'maquillaje ni sol.'},
        {'t': 'tabla', 'cols': ['Actividad', 'A partir de', 'Nota'], 'x': calendario_ec},
        {'t': 'h', 'x': '6. Lo que es normal y no debe preocuparle'},
        {'t': 'p', 'x': 'El resultado de los dos tratamientos es progresivo: lo que se ve '
                        'las primeras semanas es la piel cerrando y la inflamación bajando. '
                        'La contracción y el colágeno nuevo siguen trabajando entre los 3 y '
                        'los 6 meses.'},
        ul(normal_ec),
    ] + garganta(C) + [
        {'t': 'h', 'x': '7. Signos de alarma: llame al teléfono de urgencias', 'alarma': True},
        ul(alarma_ec, alarma=True),
        bajo(C, '7. Signos de alarma: llame al teléfono de urgencias', 'nota'),
        {'t': 'h', 'x': '8. Citas y constancia de entrega'},
        {'t': 'p', 'x': 'Recepción agenda y confirma cada cita con usted por WhatsApp.'},
        {'t': 'p', 'x': 'Recibí esta hoja de indicaciones y mi receta.'},
        {'t': 'firmas', 'x': ['Paciente', 'Médico que entrega']},
    ],
}
# El encabezado de alarma de las hojas faciales no lleva la marca `alarma`;
# se deja como el de la hoja de CO₂.
ec['bloques'] = [({k: v for k, v in b.items() if k != 'alarma'}
                  if b['t'] == 'h' and b['x'].startswith('7. Signos') else b)
                 for b in ec['bloques']]

texto = json.dumps(ec, ensure_ascii=False)
if 'a partir del DÍA 15' not in texto:
    raise SystemExit('el protector solar del CO₂ (día 15) no quedó en la hoja')
if 'Protector solar FPS 50+ todos los días sobre la zona tratada, hasta' in texto:
    raise SystemExit('se coló el protector desde el día 1 del endolifting')

# ---- receta endolift + CO₂ ---------------------------------------------------
RE, RC = P['endolift'], P['eco2']
rec_ec = cp(RC)
rec_ec.update({'id': 'endolift_co2', 'nombre': 'Endolifting facial + láser CO₂',
               'procedimiento': 'Endolifting facial y láser fraccionado de CO₂ (eCO₂)',
               'coincide': [], 'requiere': ['endolift', 'facial', 'co2']})
rec_ec['preguntas'] = sin_repetir(cp(RE['preguntas']), cp(RC['preguntas']))
rec_ec['medicamentos'] = [med(RE, 'Amoxicilina'), med(RE, 'Clindamicina'),
                          med(RE, 'Paracetamol')] + cp(RC['medicamentos'])
rec_ec['avisos'] = sin_repetir(
    [a for a in RC['avisos'] if 'no lleva antibiótico' not in a['texto']],
    cp(RE['avisos']))
rec_ec['alarma'] = cp(RE['alarma'])
rec_ec['alarma'].insert(1, {'t': 'Ampollas pequeñas agrupadas, en racimo, con ardor o '
                                 'picor intenso, sobre todo alrededor de la boca: puede '
                                 'ser herpes y se trata el mismo día.'})
rec_ec['profilaxis'] = cp(RE['profilaxis'])
rec_ec['profilaxisNota'] = RE.get('profilaxisNota')

# =============================================================================
# ESCRITURA
# =============================================================================
def version(d):
    d['version'] = hashlib.sha256(json.dumps(
        {k: v for k, v in d.items() if k != 'version'},
        ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]

for d in (sola, B360, H['body500'], H['tummy360'], lr, ec):
    version(d)
for d in (rsola, R360, rlr, rec_ec):
    version(d)

def tras(lista, ancla, nuevo):
    pos = [i for i, x in enumerate(lista) if x['id'] == ancla][0]
    lista.insert(pos + 1, nuevo)

tras(IND['hojas'], 'lipoescultura', sola)
tras(IND['hojas'], 'rino_blefaro', lr)
tras(IND['hojas'], 'endolift_facial', ec)
tras(REC['plantillas'], 'body360', rsola)
tras(REC['plantillas'], 'rinoplastia', rlr)
tras(REC['plantillas'], 'endolift', rec_ec)

IND['version'] = hashlib.sha256(json.dumps(
    {'hojas': IND['hojas']}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
REC['version'] = hashlib.sha256(json.dumps(
    {'plantillas': REC['plantillas'], 'hojas': REC['hojas'],
     'horas': REC.get('horas')}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
hoy = datetime.date.today().isoformat()
IND['generado'] = REC['generado'] = hoy
json.dump(IND, open(RI, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(REC, open(RR, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

print('hojas nuevas     lipoescultura_sola %s · lipo_rino %s · endolift_co2 %s'
      % (sola['version'], lr['version'], ec['version']))
print('recetas nuevas   lipoescultura %s · lipo_rino %s (%d med) · endolift_co2 %s (%d med)'
      % (rsola['version'], rlr['version'], len(rlr['medicamentos']),
         rec_ec['version'], len(rec_ec['medicamentos'])))
print('catálogos        indicaciones %s · recetas %s' % (IND['version'], REC['version']))
