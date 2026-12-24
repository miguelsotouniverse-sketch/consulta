#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LA GUÍA FACIAL CON FOTOGRAFÍAS EN LOS GESTOS ACTIVOS
=====================================================

Lo que cambia y por qué
-----------------------
`construir_rehabilitacion_facial.py` dejó cada ejercicio con un dibujo SVG:
una cara de línea con la flecha del movimiento. Funciona, pero un gesto de
mímica se copia mejor viéndolo hecho que viéndolo esquematizado, y la
paciente lo va a repetir treinta veces al día frente al espejo.

El 24-dic-2026 el médico pidió que la hoja saliera con las fotografías de su
guía impresa. Se le agrega a cada ejercicio activo el nombre de su fotografía;
el dibujo se queda en el registro y se sigue imprimiendo cuando la foto no
está disponible.

Qué lleva foto y qué no
-----------------------
Los DOCE gestos activos, los que la paciente hace sola frente al espejo,
llevan fotografía. Los ONCE restantes —masajes y maniobras con ayuda de la
mano— se quedan con su dibujo, y no por falta de material: en una maniobra lo
que hay que entender es dónde va la mano y hacia dónde empuja, y eso un
esquema con flecha lo dice más claro que una fotografía, donde la mano tapa
justo la zona que se quiere enseñar.

Dónde viven las fotos
---------------------
NO en este repositorio, que es público y las imágenes tienen licencia: viven
en la carpeta `guia-rehabilitacion` del Drive del consultorio y las sirve el
gateway con la acción `imagenesGuia`, igual que los PDF de laboratorio. El
catálogo sólo guarda el NOMBRE del archivo; si el gateway no las devuelve, la
hoja imprime el dibujo y no se rompe nada.

Uso:  python3 fotos_rehabilitacion.py [indicaciones.json]
      (después de construir_rehabilitacion_facial.py)
"""

import datetime
import hashlib
import json
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'indicaciones.json'
HOJA = 'rehabilitacion_facial'

# El título del ejercicio es la llave: es lo que el médico lee y lo que no
# cambia de una corrida a otra. Si alguien renombra un ejercicio, este paso
# falla en vez de dejar la foto pegada al ejercicio equivocado.
# El segundo valor es el FOCO: qué parte de la cara tiene que quedar dentro
# de la tira cuando se recorta. Una foto de frente recortada al centro deja
# fuera la boca, y en un ejercicio de boca eso la vuelve inútil. Es el
# porcentaje vertical del encuadre, como el `object-position` de CSS.
FOTOS = {
    'Levantar las cejas':                      ('cejas_levantar',  32),
    'Juntar las cejas':                        ('cejas_juntar',    34),
    'Cerrar los ojos suavemente':              ('calma',           40),
    'Sonrisa con labios cerrados':             ('sonrisa_cerrada', 60),
    'Sonrisa mostrando los dientes de arriba': ('sonrisa_dientes', 62),
    'Arrugar la nariz':                        ('arrugar_nariz',   52),
    'Inflar las mejillas':                     ('inflar_mejillas', 62),
    'Labios de beso':                          ('labios_beso',     64),
    'Pasar el aire':                           ('pasar_aire',      64),
    'Mostrar los dientes de abajo':            ('dientes_abajo',   64),
    'Decir «iii» y «uuu»':                     ('iii_uuu',         58),
    'Bajar las comisuras':                     ('bajar_comisuras', 62),
}

# Los que se quedan con dibujo a propósito. Se listan para que, si mañana
# alguien agrega un ejercicio nuevo, este paso avise en vez de callarse.
SIN_FOTO = [
    'Masaje de la frente',
    'Ceja con ayuda',
    'Párpado con ayuda',
    'Masaje de la mejilla',
    'Sonrisa con ayuda',
    'Masaje del labio superior',
    'Beso con ayuda',
    'Masaje del labio inferior',
    'Labio inferior con ayuda',
    'Tensar el cuello',
    'Comisura con ayuda',
]

with open(RUTA, encoding='utf-8') as f:
    cat = json.load(f)

H = {h['id']: h for h in cat['hojas']}
if HOJA not in H:
    raise SystemExit('no está la hoja %s: corre antes '
                     'construir_rehabilitacion_facial.py' % HOJA)
hoja = H[HOJA]

titulos = []
puestas = 0
for b in hoja['bloques']:
    if b.get('t') != 'ejercicios':
        continue
    for e in b['x']:
        t = e.get('titulo', '')
        titulos.append(t)
        if t in FOTOS:
            e['foto'], e['foco'] = FOTOS[t]
            puestas += 1

# ---- redes de seguridad ----

# 1. Todos los ejercicios de la hoja están contemplados: o con foto, o en la
#    lista de los que se quedan con dibujo. Un ejercicio nuevo cae aquí.
sueltos = [t for t in titulos if t not in FOTOS and t not in SIN_FOTO]
if sueltos:
    raise SystemExit('ejercicios sin decidir si llevan foto: ' + ', '.join(sueltos))

# 2. Todas las fotos que declaré se usaron. Si un título cambió, la foto se
#    queda huérfana y nadie se entera: que falle.
usadas = set(t for t in titulos if t in FOTOS)
huerfanas = [t for t in FOTOS if t not in usadas]
if huerfanas:
    raise SystemExit('fotos que no encontraron su ejercicio: ' + ', '.join(huerfanas))

# 3. Ningún ejercicio perdió su dibujo. La foto se SUMA, no sustituye: si el
#    gateway no sirve las imágenes, la hoja tiene que seguir imprimiéndose.
for b in hoja['bloques']:
    if b.get('t') != 'ejercicios':
        continue
    for e in b['x']:
        if not str(e.get('dibujo', '')).startswith('<svg'):
            raise SystemExit('«%s» se quedó sin dibujo de respaldo' % e.get('titulo'))

# 4. Y que el nombre del archivo sea un nombre de archivo, no una ruta ni algo
#    que se pueda colar al gateway.
for b in hoja['bloques']:
    if b.get('t') != 'ejercicios':
        continue
    for e in b['x']:
        f = e.get('foto')
        if f is not None and not str(f).replace('_', '').isalnum():
            raise SystemExit('nombre de foto raro: %r' % f)
        k = e.get('foco')
        if f is not None and not (isinstance(k, int) and 0 <= k <= 100):
            raise SystemExit('foco fuera de rango en «%s»: %r' % (e.get('titulo'), k))

if puestas != len(FOTOS):
    raise SystemExit('esperaba %d fotos y puse %d' % (len(FOTOS), puestas))

hoja.pop('version', None)
hoja['version'] = hashlib.sha256(json.dumps(
    hoja, ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]

cat['version'] = hashlib.sha256(json.dumps(
    {'hojas': cat['hojas']}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()

with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

print('catálogo  %s · hoja %s · %d ejercicios con fotografía, %d con dibujo'
      % (cat['version'], hoja['version'], puestas, len(SIN_FOTO)))
