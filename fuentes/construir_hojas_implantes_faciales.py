#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HOJAS DE MENTOPLASTÍA, ALOPLASTÍA E IMPLANTES DE PÓMULO
========================================================

Qué fijó el médico
------------------
  · Mentoplastía: abordaje EXTRAORAL.
  · Aloplastía: abordaje EXTRAORAL.
  · Implantes de pómulo: abordaje INTRAORAL, y por eso sólo ésos llevan
    cuidados de boca: dieta blanda 14 días y enjuague de clorhexidina 0.12 %.
  · La base de cuidados se copia de su hoja de rinoplastia (29-nov-2026).

Son tres hojas y no una, por la regla que él fijó ese mismo día: cada
procedimiento con su nombre, «para que la paciente no crea que nos
equivocamos». Las de mentoplastía y aloplastía son gemelas exactas —mismo
abordaje, mismos cuidados— y la de pómulo difiere sólo en la boca.

De la rinoplastia se conserva y qué se reescribe
-------------------------------------------------
SE CONSERVA TAL CUAL, porque es lo que hace útiles sus hojas y no depende de
la nariz: los dos medicamentos para la presión con su toma en casa cada 2
horas, el bloque de molestia de garganta condicionado a si hubo tubo, el
encuadre de los signos de alarma, y el cierre con el acuse de entrega.

SE REESCRIBE, porque es de nariz y aquí sería falso: la férula y las cintas,
la bigotera, el no sonarse, los anteojos apoyados sobre la nariz, el sangrado
nasal, el líquido claro por la nariz y los plazos de la punta. En su lugar va
lo propio de un implante: no presionar la zona, el riesgo de desplazamiento y
los signos de exposición o infección del implante, que es lo que de verdad se
vigila.

El reemplazo es por BLOQUE NOMBRADO, nunca por filtro de palabras. El
29-nov-2026 un filtro por palabras borró de otra hoja el renglón de la
embolia pulmonar porque contenía «pecho»; aquí cada bloque que sale se
identifica por su encabezado y cada uno que entra está escrito completo.

Lo que no se inventó
--------------------
Los plazos del calendario de actividades se heredan de la rinoplastia, que es
la base que él escogió, salvo los que son de nariz. No hay un solo plazo
nuevo inventado para estos procedimientos, y el 29-nov-2026 él los revisó uno
por uno y los dejó tal cual.

Uso:  python3 construir_hojas_implantes_faciales.py [indicaciones.json]
      (correr DESPUÉS de todo lo que toque la hoja de rinoplastia)
"""

import copy
import datetime
import hashlib
import json
import re
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'indicaciones.json'
cat = json.load(open(RUTA, encoding='utf-8'))
H = {h['id']: h for h in cat['hojas']}
RINO = H['rinoplastia']


def pos_de(bloques, texto, que):
    i = [k for k, b in enumerate(bloques) if b.get('x') == texto]
    if len(i) != 1:
        raise SystemExit('esperaba un solo bloque «%s» (%s) y hallé %d: la '
                         'hoja de rinoplastia cambió y hay que volver a '
                         'leerla' % (texto, que, len(i)))
    return i[0]


# ===========================================================================
# LOS BLOQUES QUE ENTRAN
# ===========================================================================
PRIMERAS_P = ('Cabeza elevada, frío sobre la zona y no presionar ni golpear '
              'el implante son las tres medidas más importantes de los '
              'primeros días. El implante queda colocado en una bolsa hecha a '
              'su medida sobre el hueso: lo que lo mantiene en su sitio '
              'mientras cicatriza es que nada lo empuje.')
PRIMERAS_UL = [
    'Cabeza elevada a 30–45° día y noche (dos o tres almohadas o un '
    'respaldo), durante 1–2 semanas. Duerma boca arriba; no de lado ni boca '
    'abajo.',
    'Compresas frías sobre la zona operada: gasas humedecidas en agua fría o '
    'chícharos congelados envueltos en una tela delgada, 15–20 minutos cada '
    'hora mientras esté despierta, durante las primeras 48–72 horas. Nunca '
    'hielo directo sobre la piel.',
    'No presione, no se recargue ni se dé masaje sobre la zona del implante, '
    'y no deje que se la toquen. Nada de cubrebocas apretados, antifaces para '
    'dormir, ni cargar niños o mascotas que puedan golpearle la cara.',
    'No se agache con la cabeza por debajo del corazón ni haga esfuerzos '
    '(cargar, pujar).',
    'Camine dentro de casa varias veces al día, acompañada las primeras 24 '
    'horas.',
]
HERIDAS_H = 'Cuidados de las heridas y de la zona del implante'
HERIDAS_P_FUERA = ('Sus heridas van por fuera. Lo que se cuida aquí son dos '
                   'cosas distintas: la herida, que es superficial, y la '
                   'posición del implante, que depende de que nada lo empuje '
                   'durante las primeras semanas.')
HERIDAS_UL_FUERA = [
    'Cintas o apósito: manténgalos secos. Si una orilla se despega, no la '
    'jale ni la vuelva a pegar; llámenos.',
    'Baño: puede bañarse a partir de las 24–48 horas. Lave la cara con una '
    'toallita húmeda evitando la herida, y seque a toques.',
    'A partir de que le retiremos las cintas, limpie la herida 2 veces al día '
    'con agua y jabón neutro, seque con gasa y aplique una capa delgada del '
    'ungüento indicado en su receta, hasta el retiro de los puntos.',
    'No retire costras; se caen solas. No aplique cremas, aceites, alcohol, '
    'remedios caseros ni maquillaje sobre la herida hasta que se lo '
    'autoricemos en consulta.',
    'Sol: use protector FPS 50 sobre la cicatriz todos los días durante 6 '
    'meses; la cicatriz nueva se mancha con facilidad.',
    'Nada de masaje ni de aparatos sobre la zona (radiofrecuencia, '
    'ultrasonido, drenaje) salvo que el Dr. Soto lo indique.',
]
HERIDAS_P_BOCA = ('Su herida va por DENTRO DE LA BOCA, y eso cambia el '
                  'cuidado: la boca cicatriza rápido pero está llena de '
                  'bacterias, así que la higiene de esos días es parte del '
                  'tratamiento y no una recomendación.')
HERIDAS_UL_BOCA = [
    'Enjuague con clorhexidina al 0.12 %: haga buches suaves durante 30 '
    'segundos y escupa, dos veces al día, después del desayuno y antes de '
    'dormir. No lo diluya y no coma ni beba en la media hora siguiente.',
    'Cepíllese los dientes desde el primer día, con cepillo suave, EVITANDO '
    'la zona de la herida. No use irrigador a presión.',
    'No se levante el labio para verse la herida, no la toque con la lengua '
    'ni con el dedo, y no se asome a revisarla jalando el labio: es la forma '
    'más común de abrir los puntos.',
    'Los puntos de dentro de la boca suelen caerse solos; no los jale.',
    'No use popote durante 14 días, no escupa con fuerza y no se enjuague '
    'fuerte: la succión y la presión abren la herida.',
    'Por fuera, si trae cintas o apósito, manténgalos secos. Puede bañarse a '
    'partir de las 24–48 horas.',
    'No presione, no se recargue ni se dé masaje sobre los pómulos, y no deje '
    'que se los toquen.',
]
ALIM_H = 'Alimentación e hidratación'
ALIM_P_FUERA = ('Coma alimentos blandos y a temperatura tibia la primera '
                'semana, y reduzca la sal para bajar la inflamación.')
ALIM_UL_FUERA = [
    'Primera semana: alimentos blandos que no obliguen a masticar mucho ni a '
    'abrir mucho la boca (purés, caldos, huevo, pescado, pasta). Masticar '
    'fuerte mueve la zona operada y duele.',
    'Temperatura: tibia o fría; evite bebidas y comidas muy calientes los '
    'primeros 3 días.',
    'Líquidos: 2 litros al día de agua natural.',
    'Sal: reduzca embutidos, enlatados, comida rápida, botanas y salsas.',
    'Estreñimiento: coma fibra (fruta, verdura, avena); pujar aumenta la '
    'presión en la cara.',
    'Alcohol: ninguno por al menos 2 semanas.',
    'Tabaco y vapeador: ninguno por al menos 4 semanas; retrasan la '
    'cicatrización y aumentan el riesgo de que el implante se infecte.',
]
ALIM_P_BOCA = ('Su dieta es blanda durante 14 DÍAS, y eso no es una '
               'recomendación: la herida está dentro de la boca y masticar '
               'fuerte la abre.')
ALIM_UL_BOCA = [
    'Días 1 a 14: dieta blanda. Purés, caldos tibios, huevo, pescado o pollo '
    'desmenuzado, pasta, yogur natural, plátano, papaya, avena. Nada que '
    'obligue a morder fuerte ni a abrir mucho la boca.',
    'Evite: manzana entera, elote, carne dura, pan con corteza, nueces, '
    'frituras, hielo y cualquier cosa que pueda clavarse en la herida.',
    'Temperatura: tibia o fría; evite bebidas y comidas muy calientes los '
    'primeros 3 días.',
    'Enjuáguese la boca con agua después de cada comida, con buches suaves, '
    'además de la clorhexidina.',
    'Líquidos: 2 litros al día de agua natural, sin popote.',
    'Sal: reduzca embutidos, enlatados, comida rápida, botanas y salsas.',
    'Estreñimiento: coma fibra (fruta, verdura, avena); pujar aumenta la '
    'presión en la cara.',
    'Alcohol: ninguno por al menos 2 semanas.',
    'Tabaco y vapeador: ninguno por al menos 4 semanas; en un implante '
    'colocado por la boca el tabaco es la primera causa de que la herida se '
    'abra y el implante se exponga.',
    'Desde el día 15 puede regresar a su dieta normal, aumentando poco a '
    'poco la consistencia.',
]
CAL_P = ('La mayoría de las pacientes vuelve a trabajo de oficina en 7–10 '
         'días y al ejercicio completo a las 4–6 semanas.')
CAL_TABLA = [
    ['Caminar dentro de casa', 'Día 0', 'Varias veces al día'],
    ['Trabajo de escritorio / home office', 'Día 7–10', ''],
    ['Manejar', 'Día 7–10', 'Sin analgésicos que den sueño'],
    ['Viaje en avión', 'Semana 2', 'Avísenos antes'],
    ['Ejercicio ligero (caminata)', 'Semana 2', 'Sin agacharse ni cargar'],
    ['Ejercicio completo (pesas, correr, yoga invertido)', 'Semana 4–6', ''],
    ['Nadar, alberca, mar', 'Semana 4–6', ''],
    ['Deportes de contacto o con pelota', 'Semana 8–12',
     'Un golpe puede mover el implante'],
    ['Dormir de lado', 'Semana 2', ''],
    ['Dormir boca abajo', 'Semana 6', ''],
    ['Sol directo', 'Semana 4', 'Siempre con protector FPS 50'],
    ['Tratamientos faciales, depilación o láser sobre la zona',
     'Semana 6–8', 'Sólo con autorización'],
    ['Masajes faciales y aparatos sobre la zona', 'Mes 3',
     'Sólo con autorización'],
]
NORMAL_P = ('La forma final tarda: la mayor parte de la inflamación baja en '
            '4 a 6 semanas, y el contorno termina de asentarse entre los 3 y '
            'los 6 meses. Antes de eso no se puede juzgar el resultado.')
NORMAL_UL = [
    'Inflamación y moretones en la cara y el cuello, mayores entre el día 2 y '
    '3. La mayor parte desaparece en 2 semanas.',
    'Asimetría mientras baja la inflamación: un lado se desinflama antes que '
    'el otro. No la mida ni la fotografíe para compararla estos días.',
    'La zona del implante se siente dura, abultada y adormecida. La '
    'sensibilidad regresa en semanas a meses.',
    'Sensación de cuerpo extraño o de que «algo está puesto»: desaparece '
    'conforme se desinflama.',
    'Dificultad para sonreír o para gesticular con naturalidad las primeras '
    'semanas.',
    'Dolor leve y sensación de presión. Mejora de forma clara a partir del '
    'día 2–3.',
]
NORMAL_UL_BOCA = NORMAL_UL + [
    'Dificultad para abrir mucho la boca y molestia al masticar las primeras '
    'semanas.',
    'Mal sabor de boca los primeros días, y los dientes manchados por la '
    'clorhexidina: la mancha se quita con limpieza dental después.',
]
ALARMA_YA = [
    'Falta de aire, dolor en el pecho o desmayo.',
    'Sangrado que no se detiene con presión suave después de 15 minutos.',
    'Golpe fuerte sobre la zona del implante.',
    'Pérdida o disminución repentina de la visión.',
    'Inflamación que crece rápido y de un solo lado, con la piel tensa, '
    'brillante y muy dolorosa.',
]
ALARMA_DIA = [
    'Fiebre de 38 °C o más.',
    'Dolor que empeora en lugar de mejorar y no cede con sus medicamentos.',
    'Enrojecimiento que se extiende, calor, pus o mal olor en la herida.',
    'Una herida que se abre o deja ver tejido, por fuera o por dentro de la '
    'boca.',
    'Que el implante se sienta movido, se note un borde nuevo o la forma '
    'cambie de un día para otro.',
    'Piel sobre el implante que se torna oscura, morada o con ampollas.',
    'Pérdida de sensibilidad que en vez de mejorar va empeorando.',
    'Náusea o vómito que no le permite tomar líquidos.',
]


def arma(ident, nombre, titulo, proc, coincide, boca):
    h = copy.deepcopy(RINO)
    h['id'] = ident
    h['nombre'] = nombre
    h['titulo'] = titulo
    h['coincide'] = coincide
    bl = h['bloques']

    # El renglón del procedimiento
    n = 0
    for b in bl:
        if b['t'] == 'tabla':
            for fila in b['x']:
                if fila and fila[0] == 'Procedimiento':
                    fila[1] = proc
                    n += 1
    if n != 1:
        raise SystemExit('%s: no hallé el renglón del procedimiento' % ident)

    # Primeras 72 horas
    i = pos_de(bl, 'Primeras 72 horas', 'encabezado de las primeras horas')
    bl[i + 1] = {'t': 'p', 'x': PRIMERAS_P}
    bl[i + 2] = {'t': 'ul', 'x': list(PRIMERAS_UL)}

    # Férula, nariz y heridas  ->  cuidados del implante
    i = pos_de(bl, 'Férula, nariz y heridas', 'sección de la nariz')
    bl[i] = {'t': 'h', 'x': HERIDAS_H}
    bl[i + 1] = {'t': 'p', 'x': HERIDAS_P_BOCA if boca else HERIDAS_P_FUERA}
    bl[i + 2] = {'t': 'ul',
                 'x': list(HERIDAS_UL_BOCA if boca else HERIDAS_UL_FUERA)}

    # Alimentación
    i = pos_de(bl, ALIM_H, 'alimentación')
    bl[i + 1] = {'t': 'p', 'x': ALIM_P_BOCA if boca else ALIM_P_FUERA}
    bl[i + 2] = {'t': 'ul',
                 'x': list(ALIM_UL_BOCA if boca else ALIM_UL_FUERA)}

    # Calendario de actividades
    i = pos_de(bl, 'Calendario de actividades', 'calendario')
    bl[i + 1] = {'t': 'p', 'x': CAL_P}
    bl[i + 2] = {'t': 'tabla', 'x': [list(f) for f in CAL_TABLA]}

    # Qué es normal
    i = pos_de(bl, 'Qué es normal', 'qué es normal')
    bl[i + 1] = {'t': 'p', 'x': NORMAL_P}
    bl[i + 2] = {'t': 'ul',
                 'x': list(NORMAL_UL_BOCA if boca else NORMAL_UL)}

    # Signos de alarma
    i = pos_de(bl, 'Llámenos de inmediato, sin esperar', 'alarma inmediata')
    bl[i + 1] = {'t': 'ul', 'x': list(ALARMA_YA), 'alarma': True}
    i = pos_de(bl, 'Llámenos el mismo día', 'alarma del mismo día')
    bl[i + 1] = {'t': 'ul', 'x': list(ALARMA_DIA), 'alarma': True}

    return h


MENTO = arma('mentoplastia', 'Mentoplastía',
             'Recomendaciones postoperatorias — Mentoplastía',
             'Mentoplastía con implante (abordaje extraoral)',
             ['mentoplastia', 'mentoplastía', 'implante de menton',
              'implante de mentón', 'genioplastia de aumento'], boca=False)
ALO = arma('aloplastia', 'Aloplastía',
           'Recomendaciones postoperatorias — Aloplastía',
           'Aloplastía facial con implante (abordaje extraoral)',
           ['aloplastia', 'aloplastía', 'aloplastia facial',
            'implante facial aloplastico', 'implante facial aloplástico'],
           boca=False)
POMULO = arma('implantes_pomulo', 'Implantes de pómulo',
              'Recomendaciones postoperatorias — Implantes de pómulo',
              'Implantes de pómulo (abordaje intraoral)',
              ['implantes de pomulo', 'implantes de pómulo',
               'implante malar', 'implantes malares', 'aumento de pomulos',
               'aumento de pómulos'], boca=True)

# ===========================================================================
# REDES DE SEGURIDAD
# ===========================================================================
for h, quien, boca in ((MENTO, 'mentoplastía', False),
                       (ALO, 'aloplastía', False),
                       (POMULO, 'pómulo', True)):
    plano = json.dumps(h, ensure_ascii=False)

    # 1. Nada de nariz. Es la razón por la que se reescribieron los bloques:
    #    una paciente de mentón a la que le dicen que no se suene la nariz
    #    deja de creerle al resto de la hoja.
    for sobra in ('férula', 'bigotera', 'fosas nasales', 'sonarse',
                  'columela', 'septorrinoplastia', 'anteojos',
                  'la punta', 'olfato'):
        if sobra.lower() in plano.lower():
            raise SystemExit('en %s quedó «%s», que es de rinoplastia'
                             % (quien, sobra))

    # 2. Lo que sí tiene que estar, porque es lo propio de un implante.
    for falta in ('no presione', 'se sienta movido', 'se exponga'
                  if boca else 'se infecte', 'protector FPS 50'):
        if falta.lower() not in plano.lower():
            raise SystemExit('en %s falta «%s»' % (quien, falta))

    # 3. La boca, sólo donde va.
    tiene_boca = 'clorhexidina' in plano.lower()
    if tiene_boca != boca:
        raise SystemExit('en %s los cuidados de boca %s'
                         % (quien, 'sobran' if tiene_boca else 'faltan'))
    if boca:
        for falta in ('0.12', '14 DÍAS', 'popote'):
            if falta not in plano:
                raise SystemExit('en pómulo falta «%s»' % falta)

    # 4. Lo que se conserva de la rinoplastia porque no depende de la nariz.
    for falta in ('amlodipino', 'metoprolol', 'baumanómetro',
                  'Recibí y entendí estas indicaciones.'):
        if falta not in plano:
            raise SystemExit('en %s se perdió «%s», que venía de la hoja de '
                             'origen' % (quien, falta))

    # 5. Los signos de alarma completos. Red puesta por el filtro de palabras
    #    que el 29-nov-2026 borró el renglón de la embolia pulmonar de otra
    #    hoja: aquí «dolor en el pecho» tiene que sobrevivir.
    for falta in ('dolor en el pecho', 'Fiebre de 38', '55 7215 5958'):
        if falta.lower() not in plano.lower():
            raise SystemExit('en %s falta el signo de alarma «%s»'
                             % (quien, falta))

    # 6. De usted, nunca de tú.
    tus = re.findall(r'\b(tienes|puedes|debes|tu cita|tus citas)\b', plano,
                     re.I)
    if tus:
        raise SystemExit('en %s hay tuteo: %s' % (quien, set(tus)))

    # 7. La hoja no quedó más corta que la de origen.
    if len(h['bloques']) != len(RINO['bloques']):
        raise SystemExit('%s cambió de número de bloques: %d contra %d'
                         % (quien, len(h['bloques']), len(RINO['bloques'])))

# 8. Mentoplastía y aloplastía son gemelas exactas: mismo abordaje, mismos
#    cuidados. Si un día difieren, que sea a propósito.
a = json.dumps(MENTO['bloques'], ensure_ascii=False).replace(
    'Mentoplastía con implante (abordaje extraoral)', 'X')
b = json.dumps(ALO['bloques'], ensure_ascii=False).replace(
    'Aloplastía facial con implante (abordaje extraoral)', 'X')
if a != b:
    raise SystemExit('mentoplastía y aloplastía dejaron de ser gemelas')

# 9. La de pómulo SÍ difiere, y debe diferir: si saliera idéntica a las otras
#    dos, es que los cuidados de boca no entraron.
if json.dumps(POMULO['bloques'], ensure_ascii=False).replace(
        'Implantes de pómulo (abordaje intraoral)', 'X') == a:
    raise SystemExit('la de pómulo salió igual que las extraorales')

# 10. Las palabras de búsqueda no se pisan entre hojas.
nuevas = {MENTO['id'], ALO['id'], POMULO['id']}
for h in (MENTO, ALO, POMULO):
    for otra in cat['hojas']:
        if otra['id'] in nuevas:
            continue
        for c in h['coincide']:
            if c in (otra.get('coincide') or []):
                raise SystemExit('«%s» ya la usa la hoja %s'
                                 % (c, otra['id']))

for h in (MENTO, ALO, POMULO):
    h['version'] = hashlib.sha256(json.dumps(
        {k: v for k, v in h.items() if k != 'version'},
        ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]
    cat['hojas'] = [x for x in cat['hojas'] if x['id'] != h['id']]
    pos = [i for i, x in enumerate(cat['hojas'])
           if x['id'] == 'rinoplastia'][0]
    cat['hojas'].insert(pos + 1, h)

if len(cat['hojas']) < 34:
    raise SystemExit('el catálogo encogió: %d hojas' % len(cat['hojas']))

cat['version'] = hashlib.sha256(json.dumps(
    {'hojas': cat['hojas']}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()
with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

for h in (MENTO, ALO, POMULO):
    print('hoja %-20s %s · %d bloques'
          % (h['id'], h['version'], len(h['bloques'])))
print('catálogo de indicaciones  %s · %d hojas'
      % (cat['version'], len(cat['hojas'])))
