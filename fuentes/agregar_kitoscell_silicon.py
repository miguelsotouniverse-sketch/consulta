#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KITOSCELL Q Y SILICÓN PARA LAS CICATRICES
==========================================

Lo que cambia y por qué
-----------------------
El médico lo decidió el 20-dic-2026, para TODOS sus procedimientos, en su
expediente y en el de la Dra. Damián:

    días 3 a 14     Kitoscell Q gel (pirfenidona 8 % + antiséptico),
                    3 veces al día sobre las heridas
    día 14          con la herida cerrada —sin costras ni puntos— se
                    suspende el Kitoscell y empieza el silicón
    silicón         mínimo 3 meses; hasta 6 si la cicatriz sigue rosada,
                    engrosada o con comezón
    no se encima    la lámina se pega sobre piel limpia y seca; un gel
                    debajo le quita adherencia

Kitoscell Q y no el Kitoscell normal (PFD): el Q trae antiséptico y su
ficha lo indica sobre herida que aún no cierra. El PFD queda sólo como
alternativa para quien no tolere el silicón, y eso lo decide el médico en
consulta: no va en la hoja.

Silicón en GEL en cara (no se ve, se puede maquillar encima) y en LÁMINA en
cuerpo (mama, abdomen, lipo). Esto lo propuse yo y el médico no lo objetó;
si quiere lámina en todo, se cambia en el diccionario SILICON.  ←CONFIRMAR

Dónde el ungüento con antibiótico ya estaba en la receta
--------------------------------------------------------
Rinoplastia, rino + blefaro, lipo + rino, combinada facial y otoplastia ya
llevan Nebapol/Neosporin 7 días. Ahí el Kitoscell NO se suma encima: entra
el día 8, cuando el ungüento termina, y sigue hasta el día 14. Dos cosas
sobre la misma herida al mismo tiempo no es una indicación que la paciente
pueda seguir bien.

Dónde decía «el ungüento indicado en su receta» y la receta NO traía ninguno
---------------------------------------------------------------------------
Deep Plane, lifting de ceja, Deep Plane + CO₂, aloplastía y mentoplastía:
la hoja mandaba aplicar un ungüento que la receta no tenía. Ahora ese
renglón nombra el Kitoscell Q, que sí va en la receta.

Expedientes con la venda vieja (el de la Dra. Damián, a dic-2026)
-------------------------------------------------------------------
Donde la hoja todavía dice «Mientras traiga la venda no toque las
incisiones», la paciente no se cura sola hasta el día 8. Ahí el Kitoscell
entra el día 8, al retirarse la venda, en la hoja y en la receta. El
script lo detecta solo; no hay que decírselo.

Dónde NO se aplica, y por qué
-----------------------------
RibXcar sola, Cellfina, micro/nanofat y endolifting: son punciones, no
heridas con puntos. Implantes de pómulo: la herida va dentro de la boca.
Láser eCO₂ y Morpheus8: no hay incisión; la piel tratada ya tiene su
protocolo (Cicaplast, vaselina). En las combinadas con láser, el Kitoscell
va sólo en las incisiones, nunca sobre la piel tratada con láser.  ←CONFIRMAR

Uso:  python3 agregar_kitoscell_silicon.py [indicaciones.json] [recetas.json]
      (al final de la cadena)
"""

import json
import hashlib
import datetime
import sys

RUTA_IND = sys.argv[1] if len(sys.argv) > 1 else 'indicaciones.json'
RUTA_RX = sys.argv[2] if len(sys.argv) > 2 else 'recetas.json'

# ---------------------------------------------------------------- qué hoja
# hoja de indicaciones -> (encabezado de la sección de heridas,
#                          día en que entra el Kitoscell, silicón, extras)
GEL, LAMINA = 'gel', 'lamina'
HOJAS = {
    'deep_plane':                ('Incisiones', 3, GEL, ()),
    'lifting_ceja':              ('Incisiones', 3, GEL, ()),
    'deep_plane_co2':            ('Incisiones del lifting', 3, GEL, ('laser',)),
    'facial_combinada':          ('Cuello (contorno cervical)', 8, GEL, ('laser', 'ojo')),
    'otoplastia':                ('Heridas detrás de las orejas', 8, GEL, ()),
    'aloplastia':                ('Cuidados de las heridas y de la zona del implante', 3, GEL, ()),
    'mentoplastia':              ('Cuidados de las heridas y de la zona del implante', 3, GEL, ()),
    'rinoplastia':               ('Férula, nariz y heridas', 8, GEL, ()),
    'blefaroplastia':            ('Cuidado de ojos y heridas', 3, GEL, ('ojo',)),
    'rino_blefaro':              ('Férula, nariz, ojos y heridas', 8, GEL, ('ojo',)),
    'lipoescultura':             ('Baño y cuidado de heridas', 3, LAMINA, ()),
    'lipoescultura_sola':        ('Baño y cuidado de heridas', 3, LAMINA, ()),
    'lipotransferencia_gluteos': ('Baño y cuidado de heridas', 3, LAMINA, ()),
    'body500':                   ('Baño y cuidado de heridas', 3, LAMINA, ()),
    'tummy360':                  ('Baño y cuidado de heridas', 3, LAMINA, ()),
    'body360_ribxcar':           ('Baño y cuidado de heridas', 3, LAMINA, ()),
    'lipo_rino':                 ('Baño y cuidado de heridas del cuerpo', 8, LAMINA, ()),
    'mastopexia':                ('Baño y cuidado de cicatrices', 3, LAMINA, ()),
    'reduccion_mamaria':         ('Baño y cuidado de cicatrices', 3, LAMINA, ()),
    'mamoplastia_aumento':       ('Baño y cuidado de cicatrices', 3, LAMINA, ()),
    'cambio_implantes':          ('Baño y cuidado de cicatrices', 3, LAMINA, ()),
    'abdominoplastia':           ('Baño, heridas y cicatrices', 3, LAMINA, ()),
    'cuerpo_combinada':          ('Baño, heridas y cicatrices', 3, LAMINA, ()),
}

# plantilla de receta -> (día en que entra el Kitoscell, silicón)
RECETAS = {
    'deep_plane': (3, GEL), 'lifting_ceja': (3, GEL),
    'deep_plane_co2': (3, GEL), 'facial_combinada': (8, GEL),
    'otoplastia': (8, GEL), 'aloplastia': (3, GEL), 'mentoplastia': (3, GEL),
    'rinoplastia': (8, GEL), 'blefaroplastia': (3, GEL),
    'rino_blefaro': (8, GEL),
    'body360': (3, LAMINA), 'lipoescultura': (3, LAMINA),
    'body360_ribxcar': (3, LAMINA), 'lipo_rino': (8, LAMINA),
    'mastopexia': (3, LAMINA), 'reduccion_mamaria': (3, LAMINA),
    'mamoplastia_aumento': (3, LAMINA), 'cambio_implantes': (3, LAMINA),
    'abdominoplastia': (3, LAMINA), 'cuerpo_combinada': (3, LAMINA),
}

# ---------------------------------------------------------------- textos
SEGUIMIENTO = ('Úselo mínimo 3 meses. Si a los 3 meses la cicatriz sigue '
               'rosada, engrosada o con comezón, continúe hasta los 6 meses. '
               'Si le irrita la piel, suspéndalo y avísenos.')


VENDA_VIEJA = 'Mientras traiga la venda no toque las incisiones'


def linea_kitoscell(dia, extras, venda=False):
    if venda:
        t = ('Kitoscell Q gel: a partir del día 8, al retirarse la venda, '
             'aplique una capa delgada sobre sus heridas 3 veces al día, '
             'después de limpiarlas, hasta el día 14 —aunque ya se le hayan '
             'retirado los puntos—. Es lo único que se aplica sobre las heridas.')
    elif dia == 8:
        t = ('Kitoscell Q gel: a partir del día 8, cuando termine el ungüento '
             'con antibiótico, aplique una capa delgada sobre sus heridas 3 '
             'veces al día, después de limpiarlas, hasta el día 14. No use el '
             'ungüento y el Kitoscell juntos: uno sustituye al otro.')
    else:
        t = ('Kitoscell Q gel: a partir del día 3, aplique una capa delgada '
             'sobre sus heridas 3 veces al día, después de limpiarlas, hasta '
             'el día 14 —aunque ya se le hayan retirado los puntos—. Es lo '
             'único que se aplica sobre las heridas.')
    if 'laser' in extras:
        t += ' Póngalo sólo en las heridas, nunca sobre la piel tratada con láser.'
    if 'ojo' in extras:
        t += ' En los párpados, sólo sobre la herida y sin que le entre al ojo.'
    return t


SILICON = {
    GEL: ('Gel de silicón para cicatrices: el día 14, con las heridas '
          'completamente cerradas —sin costras ni puntos—, suspenda el '
          'Kitoscell Q y empiece el gel de silicón. Aplique una capa delgada '
          'sobre las cicatrices 2 veces al día y déjelo secar; no lo combine '
          'con el Kitoscell. ' + SEGUIMIENTO),
    LAMINA: ('Lámina de silicón para cicatrices: el día 14, con las heridas '
             'completamente cerradas —sin costras ni puntos—, suspenda el '
             'Kitoscell Q y empiece la lámina. Recórtela a la medida de cada '
             'cicatriz y úsela de 12 a 24 horas al día. Quítesela para '
             'bañarse, lave la cicatriz y la lámina con agua y jabón neutro, '
             'séquelas bien y vuelva a ponerla; no la pegue sobre ninguna '
             'crema. ' + SEGUIMIENTO.replace('suspéndalo', 'suspéndala')
             .replace('Úselo', 'Úsela')),
}

SILICONA_VIEJA = ('A partir de su cita del mes 1 inicie gel o parches de '
                  'silicona sobre las cicatrices, 2 veces al día, durante 3 '
                  'meses.')
CITA_VIEJA = 'Revisión de cicatrices, inicio de silicona y fotografías'
CITA_NUEVA = 'Revisión de cicatrices y fotografías'

UNGUENTO = 'del ungüento indicado en su receta'
# Hojas cuya receta NO traía ungüento: el renglón de curación pasa a nombrar
# el Kitoscell. En las de día 3 se agrega el día en que empieza.
UNGUENTO_A_KITOSCELL = {
    'deep_plane': ('aplique una capa delgada ' + UNGUENTO,
                   'a partir del día 3 aplique una capa delgada de Kitoscell Q gel'),
    'lifting_ceja': ('aplique una capa delgada ' + UNGUENTO,
                     'a partir del día 3 aplique una capa delgada de Kitoscell Q gel'),
    'deep_plane_co2': ('aplique una capa delgada ' + UNGUENTO,
                       'a partir del día 3 aplique una capa delgada de Kitoscell Q gel'),
    'aloplastia': (UNGUENTO, 'de Kitoscell Q gel'),
    'mentoplastia': (UNGUENTO, 'de Kitoscell Q gel'),
}

# ---------------------------------------------------------------- recetas
def renglon_kitoscell(dia, venda=False):
    if venda:
        dia = 8
    return {
        'hoja': 'general',
        'nombre': ('Pirfenidona 8 % / dialil óxido de disulfuro modificado, '
                   'gel tópico (Kitoscell Q®), tubo de 40 g.'),
        'indicacion': ('Aplicar una capa delgada sobre las heridas 3 veces al '
                       'día, después de limpiarlas, del día %d al día 14 '
                       'posoperatorio. Sólo sobre las heridas.' % dia
                       + (' Empieza al retirarse la venda.' if venda else
                          ' Empieza cuando termina el ungüento con antibiótico; '
                          'no se usan juntos.' if dia == 8 else '')),
        'cantidad': '1 tubo de 40 g',
        'duracion': 'Días %d a 14' % dia,
        'horario': {'n': 'Kitoscell Q en heridas',
                    't': 'Mañana, tarde y noche (días %d a 14)' % dia},
    }


RENGLON_SILICON = {
    GEL: {
        'hoja': 'general',
        'nombre': 'Gel de silicón para cicatrices, tubo de 15 g.',
        'indicacion': ('A partir del día 14, con las heridas cerradas y sin '
                       'costras: suspender el Kitoscell Q y aplicar una capa '
                       'delgada sobre las cicatrices 2 veces al día. Mínimo 3 '
                       'meses; hasta 6 meses si la cicatriz sigue rosada, '
                       'engrosada o con comezón.'),
        'cantidad': '1 tubo de 15 g (reponer al terminarse)',
        'duracion': '3 a 6 meses',
        'horario': {'n': 'Gel de silicón', 't': 'Mañana y noche, desde el día 14'},
    },
    LAMINA: {
        'hoja': 'general',
        'nombre': 'Lámina de silicón para cicatrices, autoadherible y reutilizable.',
        'indicacion': ('A partir del día 14, con las heridas cerradas y sin '
                       'costras: suspender el Kitoscell Q, recortar la lámina a '
                       'la medida de cada cicatriz y usarla de 12 a 24 horas al '
                       'día. Retirarla para el baño, lavarla con agua y jabón '
                       'neutro y volver a colocarla. Mínimo 3 meses; hasta 6 '
                       'meses si la cicatriz sigue rosada, engrosada o con '
                       'comezón.'),
        'cantidad': '1 paquete (reponer cuando pierda adherencia)',
        'duracion': '3 a 6 meses',
        'horario': {'n': 'Lámina de silicón', 't': '12 a 24 horas al día, desde el día 14'},
    },
}


def huella(d, n):
    return hashlib.sha256(json.dumps(d, ensure_ascii=False, sort_keys=True)
                          .encode('utf-8')).hexdigest()[:n]


# ================================================================ indicaciones
cat = json.load(open(RUTA_IND, encoding='utf-8'))
H = {h['id']: h for h in cat['hojas']}

if 'Kitoscell' in json.dumps(cat, ensure_ascii=False):
    raise SystemExit('las indicaciones ya traen Kitoscell: no lo duplico')

CON_VENDA = set()   # hojas con la venda vieja: el Kitoscell entra el día 8

for hid, (encabezado, dia, sil, extras) in HOJAS.items():
    if hid not in H:
        raise SystemExit('falta la hoja ' + hid)
    h = H[hid]
    B = h['bloques']

    # 1. la sección de heridas y su lista
    i = next((k for k, b in enumerate(B)
              if b['t'] in ('h', 'h2') and b['x'] == encabezado), None)
    if i is None:
        raise SystemExit('en %s no encontré el encabezado «%s»' % (hid, encabezado))
    j = next((k for k in range(i + 1, len(B))
              if B[k]['t'] == 'ul' or B[k]['t'] in ('h', 'h2')), None)
    if j is None or B[j]['t'] != 'ul':
        raise SystemExit('en %s no hay lista debajo de «%s»' % (hid, encabezado))
    lista = B[j]['x']

    # 2. el ungüento que la receta no traía
    venda = any(isinstance(x, str) and VENDA_VIEJA in x for x in lista)
    if venda:
        CON_VENDA.add(hid)
    if hid in UNGUENTO_A_KITOSCELL:
        viejo, nuevo = UNGUENTO_A_KITOSCELL[hid]
        if venda:
            viejo, nuevo = UNGUENTO, 'de Kitoscell Q gel'
        n = sum(1 for x in lista if isinstance(x, str) and viejo in x)
        if n != 1:
            raise SystemExit('en %s esperaba 1 renglón con «%s» y hay %d' % (hid, viejo, n))
        B[j]['x'] = lista = [x.replace(viejo, nuevo) if isinstance(x, str) else x
                             for x in lista]

    # 3. Kitoscell + silicón: en lugar de la silicona del mes 1, o al final
    nuevos = [linea_kitoscell(dia, extras, venda), SILICON[sil]]
    if SILICONA_VIEJA in lista:
        k = lista.index(SILICONA_VIEJA)
        lista[k:k + 1] = nuevos
    else:
        lista.extend(nuevos)

    # 4. la cita del mes 1 ya no inicia la silicona
    for b in B:
        if b['t'] == 'citas':
            for c in b['x']:
                if c.get('que') == CITA_VIEJA:
                    c['que'] = CITA_NUEVA

    # Red de seguridad
    todo = json.dumps(h, ensure_ascii=False)
    for frase in ('inicie gel o parches de silicona', 'inicio de silicona'):
        if frase in todo:
            raise SystemExit('quedó viva la frase «%s» en %s' % (frase, hid))
    if hid in UNGUENTO_A_KITOSCELL and UNGUENTO in todo:
        raise SystemExit('quedó un ungüento sin receta en ' + hid)

    antes = h['version']
    h['version'] = huella({k: v for k, v in h.items() if k != 'version'}, 8)
    print('%-26s %s -> %s  Kitoscell día %d · silicón en %s'
          % (hid, antes, h['version'], 8 if venda else dia, sil))

# Ninguna otra hoja puede seguir con la silicona del mes 1
for h in cat['hojas']:
    if SILICONA_VIEJA in json.dumps(h, ensure_ascii=False):
        raise SystemExit('la hoja %s sigue con la silicona del mes 1' % h['id'])

cat['version'] = huella({'hojas': cat['hojas']}, 16)
cat['generado'] = datetime.date.today().isoformat()
with open(RUTA_IND, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)
print('indicaciones  ' + cat['version'])

# ================================================================ recetas
rxc = json.load(open(RUTA_RX, encoding='utf-8'))
P = {p['id']: p for p in rxc['plantillas']}

if 'Kitoscell' in json.dumps(rxc, ensure_ascii=False):
    raise SystemExit('las recetas ya traen Kitoscell: no lo duplico')

for pid, (dia, sil) in RECETAS.items():
    if pid not in P:
        raise SystemExit('falta la plantilla ' + pid)
    rx = P[pid]
    meds = rx['medicamentos']
    tiene_unguento = any('ungüento' in m['nombre'] for m in meds)
    if tiene_unguento != (dia == 8):
        raise SystemExit('%s: el ungüento con antibiótico %s en la receta y el '
                         'Kitoscell entra el día %d; no cuadra'
                         % (pid, 'está' if tiene_unguento else 'NO está', dia))
    # Después del último renglón de la hoja general que no es de rescate
    k = max((i for i, m in enumerate(meds)
             if m['hoja'] == 'general' and not m.get('rescate')), default=None)
    if k is None:
        raise SystemExit('%s no tiene hoja general' % pid)
    meds[k + 1:k + 1] = [renglon_kitoscell(dia, pid in CON_VENDA),
                         dict(RENGLON_SILICON[sil])]

    antes = rx['version']
    rx['version'] = huella({k: v for k, v in rx.items() if k != 'version'}, 8)
    print('receta %-20s %s -> %s' % (pid, antes, rx['version']))

rxc['version'] = huella({'plantillas': rxc['plantillas'], 'hojas': rxc['hojas'],
                         'horas': rxc.get('horas')}, 16)
rxc['generado'] = datetime.date.today().isoformat()
with open(RUTA_RX, 'w', encoding='utf-8') as f:
    json.dump(rxc, f, ensure_ascii=False, indent=1)
print('recetas       %s (%d plantillas)' % (rxc['version'], len(rxc['plantillas'])))
