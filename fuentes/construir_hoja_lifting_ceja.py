#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HOJA DE LIFTING DE CEJA / TERCIO SUPERIOR ENDOSCÓPICO
======================================================

El 29-nov-2026 el Dr. Soto confirmó que este procedimiento sale solo, no sólo
acompañando a un Deep Plane, y fijó tres cosas:

  · El VENDAJE y el LAVADO DE CABELLO son iguales a los de su Deep Plane.
  · Es AMBULATORIA y SIN MALLA hemostática.
  · Las citas son: retiro de puntos al día 7 y revisión al mes.

Por eso la hoja sale de la de Deep Plane, y lo que se le quita es exactamente
lo que pertenece al facelift y no a este procedimiento. Se quita por LISTA
NOMBRADA, no por filtro de palabras: el 29-nov un filtro por palabras ya
borró de otra hoja el renglón de la embolia pulmonar —porque contenía la
palabra «pecho»— y esa lección no se repite.

LO QUE SE QUITA Y POR QUÉ

  1. La dieta para la glándula submandibular (tres bloques). Esa glándula no
     se toca en un lifting de ceja, y la dieta de 14 días sin ácidos, sin
     café y sin picante es una restricción seria que nadie debe cumplir sin
     motivo.
  2. El párrafo de la primera noche en la clínica y el retiro de drenajes.
     Él dijo ambulatoria.
  3. El calendario de citas del facelift entero, que empieza por el retiro de
     la malla a las 72 horas y sigue con puntos delante y detrás de la oreja.
     Se sustituye por el que él fijó.
  4. La frase que le pide acudir «con la venda la primera semana, la faja
     después»: aquí no hay faja.

LO QUE SE CONSERVA A PROPÓSITO: el bloque de baño y cabello tal cual —es lo
que él confirmó—, el cuidado de incisiones, los dos medicamentos para la
presión con su toma en casa, el calendario de actividades facial, la
protección solar de 12 meses y los signos de alarma completos.

LO QUE RESOLVIÓ DESPUÉS (29-nov-2026): preguntado por los dos herederos del
facelift que quedaban —la faja facial de las semanas 2 y 3, y el drenaje
linfático manual facial desde el día 7—, contestó que NINGUNA DE LAS DOS
aplica aquí. Así que la compresión de esta hoja termina al retirarse la venda
el día 8, y la hoja no manda terapia.

Uso:  python3 construir_hoja_lifting_ceja.py [indicaciones.json]
      (correr DESPUÉS de todo lo que toque la hoja de Deep Plane)
"""

import copy
import datetime
import hashlib
import json
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'indicaciones.json'
cat = json.load(open(RUTA, encoding='utf-8'))
H = {h['id']: h for h in cat['hojas']}
DP = H['deep_plane']

hoja = copy.deepcopy(DP)
hoja['id'] = 'lifting_ceja'
hoja['nombre'] = 'Lifting de ceja'
hoja['titulo'] = ('Recomendaciones postoperatorias — Lifting de ceja y tercio '
                  'superior')
hoja['coincide'] = ['lifting de ceja', 'levantamiento de ceja',
                    'lifting de cejas', 'tercio superior endoscopico',
                    'tercio superior endoscópico', 'browlift', 'brow lift',
                    'lifting frontal']

# ---------------------------------------------------------------------------
# 1. FUERA, por lista nombrada
# ---------------------------------------------------------------------------
GLANDULA = 'Alimentación — dieta para la glándula submandibular'
NOCHE = ('Usted pasa la primera noche en la clínica. A la mañana siguiente, '
         'antes de irse a casa, la revisamos: ahí se descarta hematoma y, si '
         'trae drenajes, se revisan —se retiran cuando el gasto y las '
         'características del líquido lo permiten, no por calendario—. Esa '
         'revisión es parte de su internamiento, no una cita: cuando usted '
         'lee esta hoja, ya ocurrió. Su primera cita en el consultorio es a '
         'las 72 horas.')
ACUDA = ('Todas son obligatorias. Recepción agenda y confirma cada cita con '
         'usted por WhatsApp. Acuda con lo que traiga puesto esa semana —la '
         'venda la primera, la faja después— y con un acompañante a las '
         'citas de las primeras 2 semanas.')
ACUDA_NUEVO = ('Todas son obligatorias. Recepción agenda y confirma cada cita '
               'con usted por WhatsApp. Acuda con la venda puesta a la cita '
               'en que toque retirarla, y con un acompañante a las citas de '
               'las primeras 2 semanas.')

# La sección de la glándula son tres bloques consecutivos: su encabezado, su
# párrafo y su lista. Se localizan por el encabezado y se cortan juntos.
i_gl = [i for i, b in enumerate(hoja['bloques']) if b.get('x') == GLANDULA]
if len(i_gl) != 1:
    raise SystemExit('no encontré la sección de la glándula submandibular')
i = i_gl[0]
if not (hoja['bloques'][i + 1]['t'] == 'p'
        and hoja['bloques'][i + 2]['t'] == 'ul'):
    raise SystemExit('la sección de la glándula ya no son tres bloques; '
                     'hay que volver a leerla antes de cortarla')
fuera = hoja['bloques'][i:i + 3]
del hoja['bloques'][i:i + 3]

quitados = 1
for k, b in enumerate(hoja['bloques']):
    if b.get('x') == NOCHE:
        hoja['bloques'][k] = {
            't': 'p',
            'x': 'Éste es un procedimiento ambulatorio: usted se va a su casa '
                 'el mismo día, acompañada, sin drenajes y sin nada que haya '
                 'que retirarle en la clínica. Si algo no se ve bien en esas '
                 'primeras horas, no espere a su cita: llámenos.'}
        quitados += 1
    if b.get('x') == ACUDA:
        hoja['bloques'][k] = {'t': 'p', 'x': ACUDA_NUEVO}
        quitados += 1
    if b['t'] == 'citas':
        b['x'] = [
            {'cita': 'Día 7', 'que': 'Retiro de puntos y revisión de las '
                                     'incisiones del cuero cabelludo'},
            {'cita': 'Mes 1', 'que': 'Revisión de cicatrices, inicio de '
                                     'silicona y fotografías'},
        ]
        quitados += 1
if quitados != 4:
    raise SystemExit('esperaba quitar la glándula, la noche en clínica, la '
                     'frase de la faja y el calendario de citas; hice %d'
                     % quitados)

# El bloque de la molestia de garganta remite dos veces a la dieta de la
# glándula, que aquí ya no existe. Se reescriben esos dos renglones en vez de
# borrarlos: lo que alivian —lo frío y el spray— sigue siendo válido, y el
# segundo renglón PROHIBÍA los caramelos por un motivo que aquí no aplica, así
# que dejarlo sería negarle a la paciente algo que sí puede usar.
FAJA_VIEJA = ('Faja facial: empieza el día 8, al retirarse la venda. Úsela '
              'las 24 horas del día durante toda la segunda semana —sólo se '
              'la quita para bañarse—. La tercera semana úsela únicamente '
              'para dormir, y al terminar el día 21 se suspende. La '
              'compresión no se suelta cuando sale la malla: ahí es cuando '
              'más se necesita.')
FRIO_VIEJO = ('Lo frío alivia, pero use sólo lo que su dieta de la glándula '
              'submandibular ya permite: gelatina fría, yogur natural, '
              'papaya, purés tibios o fríos y agua fresca a sorbos. Nada '
              'ácido.')
FRIO_NUEVO = ('Lo frío alivia: gelatina fría, yogur natural, papaya, purés '
              'tibios o fríos y agua fresca a sorbos.')
CARAMELO_VIEJO = ('En su caso NO chupe caramelos, pastillas para la garganta '
                  'ni chicles, aunque sean para esto: su dieta de la glándula '
                  'submandibular los prohíbe durante 14 días porque estimulan '
                  'la saliva. Con el spray y lo frío de esta lista es '
                  'suficiente; desde el día 15 ya los puede usar.')
CARAMELO_NUEVO = ('Puede usar pastillas para la garganta o caramelos sin '
                  'azúcar si le alivian, además del spray.')
# El renglón de los drenajes se va entero: en un procedimiento ambulatorio y
# sin drenajes, explicarle cómo cuidarlos sólo la asusta y la confunde.
ENDURECIDAS_VIEJA = ('Zonas endurecidas o con pequeños bordes bajo la piel. '
                     'Se suavizan en 2 a 3 meses con el drenaje linfático.')
ENDURECIDAS_NUEVA = ('Zonas endurecidas o con pequeños bordes bajo la piel. '
                     'Se suavizan solas en 2 a 3 meses.')
DRENAJES = ('Drenajes: si se le colocaron, no se retiran en una fecha fija. '
            'Se quitan cuando la cantidad y el aspecto del líquido lo '
            'permiten, y eso se revisa en cada cita. Mientras los traiga: no '
            'los jale, no los desconecte, no los destape y no los deje '
            'colgando —sujételos a su ropa—. Avísenos si uno se sale solo, '
            'deja de salir líquido o el líquido se vuelve rojo brillante.')
reescritos = 0
for b in hoja['bloques']:
    if b['t'] == 'ul' and isinstance(b['x'], list):
        for k, y in enumerate(b['x']):
            if y == FRIO_VIEJO:
                b['x'][k] = FRIO_NUEVO
                reescritos += 1
            if y == CARAMELO_VIEJO:
                b['x'][k] = CARAMELO_NUEVO
                reescritos += 1
            if y == ENDURECIDAS_VIEJA:
                b['x'][k] = ENDURECIDAS_NUEVA
                reescritos += 1
        if FAJA_VIEJA in b['x']:
            b['x'].remove(FAJA_VIEJA)
            reescritos += 1
        if DRENAJES in b['x']:
            b['x'].remove(DRENAJES)
            reescritos += 1
# El drenaje linfático vive en la tabla del calendario de actividades, no en
# una lista: se saca por su propio renglón.
for b in hoja['bloques']:
    if b['t'] == 'tabla' and isinstance(b['x'], list):
        antes = len(b['x'])
        b['x'] = [f for f in b['x']
                  if not (f and 'Drenaje linfático' in str(f[0]))]
        reescritos += antes - len(b['x'])
if reescritos != 6:
    raise SystemExit('esperaba reescribir los dos renglones de la garganta '
                     'que remiten a la dieta de la glándula, y quitar la '
                     'faja facial, los drenajes y las dos menciones del '
                     'drenaje linfático; hice %d' % reescritos)

# El bloque de incisiones habla de curarlas «hasta el retiro de todos los
# puntos», que ahora ocurre el día 7, y de iniciar silicona en la cita del
# mes 1: las dos siguen siendo ciertas y se dejan tal cual.

# ---------------------------------------------------------------------------
# REDES DE SEGURIDAD
# ---------------------------------------------------------------------------
plano = json.dumps(hoja, ensure_ascii=False)

# 1. Nada de lo que es del facelift y no de este procedimiento.
for sobra, porque in (
        ('glándula submandibular', 'esa glándula no se toca aquí'),
        ('malla hemostática', 'él dijo que no lleva'),
        ('primera noche en la clínica', 'él dijo ambulatoria'),
        ('la faja después', 'aquí no hay faja'),
        ('Drenajes: si se le colocaron', 'es ambulatoria y sin drenajes'),
        ('Faja facial', 'él dijo que aquí no lleva faja facial'),
        ('Drenaje linfático', 'él dijo que aquí no manda linfático'),
        ('detrás de la oreja', 'las incisiones son del cuero cabelludo')):
    if sobra.lower() in plano.lower():
        raise SystemExit('quedó «%s»: %s' % (sobra, porque))

# 2. Lo que él SÍ confirmó tiene que seguir ahí, palabra por palabra.
for falta, que in (
        ('El baño completo y el lavado de cabello empiezan el día 8',
         'el lavado de cabello igual que en Deep Plane'),
        ('Mientras traiga la venda', 'el vendaje igual que en Deep Plane'),
        ('Día 7', 'el retiro de puntos al día 7'),
        ('Mes 1', 'la revisión al mes')):
    if falta not in plano:
        raise SystemExit('falta %s («%s»)' % (que, falta))

# 3. Los signos de alarma completos. Esta red existe por el filtro de palabras
#    que el 29-nov-2026 borró el renglón de la embolia pulmonar de otra hoja.
for falta in ('Presión sistólica', 'Fiebre de 38', '55 7215 5958',
              'protector FPS 50'):
    if falta.lower() not in plano.lower():
        raise SystemExit('falta «%s» en la hoja' % falta)

# 4. Sólo se quitaron tres BLOQUES del cuerpo —los de la glándula—; lo demás
#    que salió fueron renglones dentro de listas y una fila de la tabla.
if len(hoja['bloques']) != len(DP['bloques']) - 3:
    raise SystemExit('se perdieron bloques de más: %d contra %d'
                     % (len(hoja['bloques']), len(DP['bloques'])))
if [b.get('x') for b in fuera][0] != GLANDULA:
    raise SystemExit('se cortó la sección equivocada')

# 5. Todo material al paciente se escribe de USTED.
import re
tus = re.findall(r'\b(tienes|puedes|debes|tu cita|tus citas)\b', plano, re.I)
if tus:
    raise SystemExit('hay tuteo: %s' % set(tus))

# 6. Las palabras de búsqueda no se pisan con las de otra hoja.
for otra in cat['hojas']:
    if otra['id'] == hoja['id']:
        continue
    for c in hoja['coincide']:
        if c in (otra.get('coincide') or []):
            raise SystemExit('«%s» ya la usa la hoja %s' % (c, otra['id']))

hoja['version'] = hashlib.sha256(json.dumps(
    {k: v for k, v in hoja.items() if k != 'version'},
    ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]

cat['hojas'] = [x for x in cat['hojas'] if x['id'] != hoja['id']]
pos = [i for i, x in enumerate(cat['hojas']) if x['id'] == 'deep_plane'][0]
cat['hojas'].insert(pos + 1, hoja)

cat['version'] = hashlib.sha256(json.dumps(
    {'hojas': cat['hojas']}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()
with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

print('hoja lifting_ceja         %s · %d bloques (del facelift salieron 3)'
      % (hoja['version'], len(hoja['bloques'])))
print('catálogo de indicaciones  %s · %d hojas'
      % (cat['version'], len(cat['hojas'])))
