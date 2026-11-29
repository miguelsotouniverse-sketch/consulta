#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HOJA DE ABDOMINOPLASTIA SOLA
=============================

Qué pidió
---------
El 29-nov-2026, revisando doce meses de su agenda, salieron 10 casos de
abdominoplastia sin lipoescultura ni mastopexia. La única hoja que la cubre
es la combinada de cuerpo, que habla de mamas en cuatro secciones: a esa
paciente se le entrega una hoja que le indica brasier postquirúrgico, le
prohíbe levantar los brazos tres semanas y le describe cómo van a descender
sus mamas. Lo que no es suyo, estorba; y lo que estorba, se deja de leer.

Era un pendiente declarado desde el 24-nov-2026.

De dónde sale el contenido
---------------------------
De la combinada de cuerpo, que él ya aprobó, quitando lo de la mastopexia
renglón por renglón. No se reteclea nada: lo que no se borra, se copia tal
cual. Así la faja, las heridas, la alimentación, los signos de alarma y la
sección de garganta siguen siendo los mismos que en las otras hojas de
cuerpo, y el día que cambie una dosis cambia en todas.

LO ÚNICO QUE CAMBIA DE FONDO: LOS BRAZOS
-----------------------------------------
En la combinada, para levantarse de la cama dice «no se impulse con los
brazos —jalan el pecho—». Esa prohibición es de la mastopexia, no de la
abdominoplastia: sin cirugía de mama, los brazos son justamente lo que debe
usar para no hacer fuerza con el abdomen. Copiarla aquí dejaría a la paciente
sin ninguna forma de levantarse. Se escribe al revés, con el abdomen
protegido.

Los plazos del calendario se heredan de la combinada. ←CONFIRMAR: una
abdominoplastia sola podría permitir plazos algo más cortos, pero eso lo
decide el médico, no este script.

Uso:  python3 construir_hoja_abdominoplastia.py [indicaciones.json]
      (correr DESPUÉS de construir_hoja_cuerpo_combinada.py)
"""

import json
import hashlib
import datetime
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'indicaciones.json'

cat = json.load(open(RUTA, encoding='utf-8'))
H = {h['id']: h for h in cat['hojas']}
COMB = H['cuerpo_combinada']


def copia(x):
    return json.loads(json.dumps(x, ensure_ascii=False))


def idx(encabezado):
    for i, b in enumerate(COMB['bloques']):
        if b['t'] in ('h', 'h2') and b['x'] == encabezado:
            return i
    raise SystemExit('no encontré «%s» en la combinada de cuerpo' % encabezado)


# QUÉ SE QUITA, UNO POR UNO.
#
# La primera versión de este script filtraba por palabra —«mama», «pezón»,
# «pecho»— y se llevó por delante el signo de alarma de EMBOLIA PULMONAR:
# «Falta de aire, dolor en el pecho, tos con sangre…». Un filtro automático
# que borra renglones de una lista de signos de alarma es exactamente la
# clase de herramienta que no se debe usar aquí. Se quitan por su texto,
# nombrados, y al final hay una red que exige que no haya sobrevivido nada
# de mastopexia Y que los signos de alarma sigan completos.
FUERA = (
    'Brazos pegados al cuerpo',          # es de la mastopexia, y contradice
                                         # la nueva instrucción de levantarse
    'Mamas altas y apretadas',
    'Asimetría leve entre un lado y otro',
    'Sensibilidad del pezón',
    'Una mama que crece rápido',
    'Pezón o areola que se torna',
)
MAMA = ('mama', 'pezón', 'pezon', 'areola', 'brasier', 'mastopexia')


def de_mama(t):
    tl = t.lower()
    return any(p in tl for p in MAMA)


def limpia(lista, cambios=None):
    """Quita los renglones nombrados en FUERA y aplica los reescritos."""
    cambios = cambios or {}
    out = []
    for y in lista:
        if y in cambios:
            nuevo = cambios[y]
            if nuevo:
                out.append(nuevo)
            continue
        if any(y.startswith(f) for f in FUERA):
            continue
        out.append(y)
    return out


B = []
bl = COMB['bloques']

# --- datos del procedimiento ---
B.append(copia(bl[idx('Datos del procedimiento')]))
B.append({'t': 'tabla', 'cols': None,
          'x': [['Procedimiento', 'Abdominoplastia'], ['Zonas tratadas', '']]})

# --- primeras 72 horas ---
i = idx('Primeras 72 horas')
B.append(copia(bl[i]))
B.append(copia(bl[i + 1]))
LEVANTARSE_VIEJO = [y for y in bl[i + 2]['x'] if y.startswith('Para levantarse')][0]
LEVANTARSE_NUEVO = (
    'Para levantarse: suba primero el respaldo de la cama y ayúdese con los '
    'brazos, nunca haciendo fuerza con el abdomen. Pida ayuda los primeros '
    'días. Ya sentada en la orilla, espere 1–2 minutos antes de ponerse de '
    'pie: es común sentir mareo.')
B.append({'t': 'ul', 'x': limpia(bl[i + 2]['x'],
                                 {LEVANTARSE_VIEJO: LEVANTARSE_NUEVO})})

# --- presión arterial, igual que en todas ---
for enc in ('Sus dos medicamentos para la presión',
            'Toma de presión arterial en casa (días 1 a 10)'):
    j = idx(enc)
    B.append(copia(bl[j]))
    B.append(copia(bl[j + 1]))

# --- el abdomen, la faja, el baño, la alimentación ---
for enc in ('Su abdomen: cómo moverse la primera semana',
            'Prenda de compresión',
            'Baño, heridas y cicatrices',
            'Alimentación e hidratación'):
    j = idx(enc)
    k = j + 1
    B.append(copia(bl[j]))
    while k < len(bl) and bl[k]['t'] not in ('h', 'h2'):
        b = copia(bl[k])
        if b['t'] == 'ul':
            CH = {}
            for y in b['x']:
                if 'sobre las mamas ni' in y:
                    CH[y] = y.replace('sobre las mamas ni sobre la herida del '
                                      'abdomen', 'sobre la herida del abdomen')
                elif 'la faja y el brasier' in y:
                    CH[y] = y.replace('la faja y el brasier', 'la faja')
                elif 'La piel tratada y la del pezón tienen' in y:
                    CH[y] = y.replace('La piel tratada y la del pezón tienen',
                                      'La piel tratada tiene')
                elif y.startswith('Tabaco y vapeador'):
                    CH[y] = ('Tabaco y vapeador: ninguno por al menos 4 '
                             'semanas. El tabaco reduce la circulación de la '
                             'piel del abdomen, que en una abdominoplastia ya '
                             'viene tensa, y aumenta el riesgo de que la '
                             'herida se abra.')
            b['x'] = limpia(b['x'], CH)
        B.append(b)
        k += 1

# --- calendario, sin los renglones de brazos y mamas ---
j = idx('Calendario de actividades')
B.append(copia(bl[j]))
B.append({'t': 'p', 'x':
          'La mayoría de las pacientes vuelve a trabajo de escritorio en '
          '10–14 días y al ejercicio completo hacia la semana 8. Las '
          'abdominales son lo último, hasta la semana 12.'})
tab = copia(bl[j + 2])
filas = []
for f in tab['x']:
    act = f[0]
    if act.startswith('Levantar los brazos'):
        continue          # restricción de la mastopexia
    nota = f[2] if len(f) > 2 else ''
    if act.startswith('Trabajo de escritorio'):
        nota = 'Pararse y caminar cada hora; sin cargar'
    if act.startswith('Ejercicio de piernas'):
        nota = 'Sin usar el abdomen'
    if act.startswith('Ejercicio completo'):
        nota = ''
    if act.startswith('Relaciones sexuales'):
        nota = 'Sin presión sobre el abdomen'
    if act.startswith('Viaje en avión'):
        nota = ('Con faja, medias de compresión y caminando en el vuelo; '
                'avísenos antes')
    if de_mama(nota):
        raise SystemExit('quedó una nota de mastopexia en «%s»' % act)
    filas.append([act, f[1], nota])
tab['x'] = filas
B.append(tab)

# --- qué es normal ---
j = idx('Qué es normal')
B.append(copia(bl[j]))
B.append({'t': 'p', 'x':
          'El resultado no se ve en las primeras semanas. La inflamación baja '
          'de forma progresiva y el contorno final del abdomen se aprecia '
          'entre los 3 y los 6 meses.'})
B.append({'t': 'ul', 'x': limpia(bl[j + 2]['x'])})

# --- garganta, con su condición ---
j = idx('Molestia de garganta')
for k in range(j, j + 4):
    B.append(copia(bl[k]))

# --- signos de alarma ---
j = idx('Signos de alarma')
B.append(copia(bl[j]))
B.append(copia(bl[j + 1]))
for enc in ('Llámenos de inmediato, sin esperar', 'Llámenos el mismo día'):
    k = idx(enc)
    B.append(copia(bl[k]))
    B.append({'t': 'ul', 'x': limpia(bl[k + 1]['x'])})

# --- cierre ---
j = idx('Citas y constancia de entrega')
for k in range(j, len(bl)):
    B.append(copia(bl[k]))

hoja = {
    'id': 'abdominoplastia',
    'titulo': 'Recomendaciones postoperatorias — Abdominoplastia',
    'nombre': 'Abdominoplastia',
    'entrada': COMB['entrada'],
    'coincide': ['abdominoplastia', 'abdominoplastía', 'abdomino',
                 'lipoabdominoplastia', 'dermolipectomia',
                 'dermolipectomía'],
    'preguntas': copia(COMB['preguntas']),
    'bloques': B,
}

# ---------------------------------------------------------------------------
# REDES DE SEGURIDAD
# ---------------------------------------------------------------------------
plano = json.dumps(hoja, ensure_ascii=False)

# 1. Ni una palabra de mastopexia: es la razón de existir de esta hoja.
for p in ('brasier', 'pezón', 'areola', 'mastopexia', 'mamas'):
    if p in plano.lower():
        raise SystemExit('quedó «%s» en la hoja de abdominoplastia sola' % p)

# 2. Los brazos: aquí SÍ se usan para levantarse.
lev = [y for b in B if b['t'] == 'ul' for y in b['x']
       if y.startswith('Para levantarse')]
if len(lev) != 1 or 'ayúdese con los brazos' not in lev[0]:
    raise SystemExit('se perdió la corrección de los brazos; sin ella la '
                     'paciente se queda sin forma de levantarse')
if 'no se impulse con los brazos' in plano.lower():
    raise SystemExit('volvió la prohibición de los brazos, que es de la '
                     'mastopexia')

# 2b. LOS SIGNOS DE ALARMA, COMPLETOS. Un filtro ya se llevó una vez el de
#     embolia pulmonar por contener la palabra «pecho». No puede repetirse.
for falta, que in (('Falta de aire, dolor en el pecho', 'embolia pulmonar'),
                   ('pantorrilla', 'trombosis en la pierna'),
                   ('Desmayo, confusión', 'el desmayo'),
                   ('bolsa de líquido', 'el seroma'),
                   ('morada oscura, gris o negra', 'la necrosis de la piel')):
    if falta.lower() not in plano.lower():
        raise SystemExit('SE PERDIÓ EL SIGNO DE ALARMA DE %s' % que.upper())
ya = [b for b in B if b['t'] == 'ul'][-2]
if len(ya['x']) < 3:
    raise SystemExit('la lista de «llámenos de inmediato» quedó en %d '
                     'renglones: se está filtrando de más' % len(ya['x']))

# 3. Lo propio de la abdominoplastia tiene que estar completo.
for falta, que in (('semiflexionada', 'caminar semiflexionada'),
                   ('ombligo', 'el cuidado del ombligo'),
                   ('Faja etapa 1', 'el esquema de la faja'),
                   ('Enderezarse por completo', 'cuándo enderezarse'),
                   ('amlodipino', 'los medicamentos de la presión'),
                   ('pantorrilla', 'el signo de trombosis'),
                   ('55 7215 5958', 'el WhatsApp de seguimiento')):
    if falta.lower() not in plano.lower():
        raise SystemExit('falta %s' % que)

# 4. No lleva drenajes: él lo fijó el 24-nov-2026.
if 'drenaje' in plano.lower():
    raise SystemExit('esta hoja no debe hablar de drenajes')

# 5. Las mismas llaves que la hoja de la que sale.
faltan = set(COMB.keys()) - set(hoja.keys()) - {'version'}
if faltan:
    raise SystemExit('faltan llaves: %s' % ', '.join(sorted(faltan)))

# 6. Que la combinada no haya perdido nada: se copió de ella, no se tocó.
if len(COMB['bloques']) != 46:
    raise SystemExit('la combinada de cuerpo cambió de tamaño; revise que '
                     'este script siga copiando lo que cree')

hoja['version'] = hashlib.sha256(json.dumps(
    {k: v for k, v in hoja.items() if k != 'version'},
    ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]

cat['hojas'] = [x for x in cat['hojas'] if x['id'] != 'abdominoplastia']
pos = [i for i, x in enumerate(cat['hojas']) if x['id'] == 'cuerpo_combinada'][0]
cat['hojas'].insert(pos, hoja)

cat['version'] = hashlib.sha256(json.dumps(
    {'hojas': cat['hojas']}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()
with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

renglones = sum(len(b['x']) for b in B if b['t'] in ('ul', 'tabla'))
print('hoja abdominoplastia · versión %s · %d bloques · %d renglones'
      % (hoja['version'], len(B), renglones))
print('catálogo de indicaciones  %s' % cat['version'])
