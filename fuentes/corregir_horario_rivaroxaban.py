#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EL RIVAROXABÁN SE TOMA A LAS 8 DE LA NOCHE, NO A LAS 8 DE LA MAÑANA
====================================================================

Por qué existe este script
--------------------------
La corrección ya estaba hecha en `recetas.json` y publicada —el médico la
pidió en diciembre de 2026—, pero nunca se escribió como paso de la cadena.
El 17-dic-2026, al reconstruir el catálogo desde cero para otro cambio, la
cadena devolvió otra vez `08:00` en las seis recetas de contorno corporal.

Eso es peor que un error: es un error que ya se había corregido y que
volvía solo. El siguiente que regenerara `recetas.json` habría vuelto a
mandar la alarma equivocada sin tocar nada ni enterarse.

Qué dice el médico
------------------
El rivaroxabán se toma 24 horas después de la inyección de Clexane, es
decir a las 8:00 p.m. La plantilla tenía 08:00 y la app de pacientes mandó
alarmas a las ocho de la mañana: medio día antes de lo que toca, en un
anticoagulante.

Dónde
-----
En las seis recetas que llevan rivaroxabán, que son todas las de contorno
corporal: él no lo da en ninguna otra cirugía.

Uso:  python3 corregir_horario_rivaroxaban.py [recetas.json]
      (después de lipoescultura_y_combinadas_11dic.py, el último paso que
       crea o clona recetas con rivaroxabán)
"""

import datetime
import hashlib
import json
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'recetas.json'

VIEJA = ('Tomar 1 tableta vía oral cada 24 horas durante 10 días, a la misma '
         'hora. No la suspenda por su cuenta ni tome aspirina ni '
         'antiinflamatorios que no estén en esta receta.')

NUEVA = ('Tomar 1 tableta vía oral cada 24 horas a las 8:00 p.m., durante 10 '
         'días. La primera tableta se toma 24 horas después de la inyección '
         'de Clexane. No la suspenda por su cuenta ni tome aspirina ni '
         'antiinflamatorios que no estén en esta receta.')

cat = json.load(open(RUTA, encoding='utf-8'))

tocadas = []
for p in cat['plantillas']:
    for m in p['medicamentos']:
        if 'Rivaroxab' not in m['nombre']:
            continue
        if m.get('indicacion') != VIEJA:
            raise SystemExit('el renglón de rivaroxabán de %s no dice lo que '
                             'esperaba: «%s»' % (p['id'], m.get('indicacion')))
        m['indicacion'] = NUEVA
        if m.get('horario', {}).get('h') != ['08:00']:
            raise SystemExit('el horario de rivaroxabán de %s no era 08:00: %s'
                             % (p['id'], m.get('horario')))
        m['horario']['h'] = ['20:00']
        tocadas.append(p['id'])

# ---------------------------------------------------------------------------
# REDES DE SEGURIDAD
# ---------------------------------------------------------------------------
# 1. Es la única cosa que da en contorno corporal y en nada más: si aparece
#    en otra receta, alguien lo clonó a donde no va.
CORPORAL = {'body360', 'lipoescultura', 'body360_ribxcar', 'cuerpo_combinada',
            'abdominoplastia', 'lipo_rino'}
if set(tocadas) != CORPORAL:
    raise SystemExit('el rivaroxabán aparece en %s y esperaba %s'
                     % (sorted(tocadas), sorted(CORPORAL)))

# 2. Que no quede ni un 08:00 ni una indicación sin la hora escrita. La hora
#    va en el texto además del horario: el texto es lo que lee la paciente,
#    el horario es lo que programa la alarma, y el error de diciembre fue
#    justamente que uno dijera una cosa y el otro otra.
for p in cat['plantillas']:
    for m in p['medicamentos']:
        if 'Rivaroxab' not in m['nombre']:
            continue
        if m['horario']['h'] != ['20:00']:
            raise SystemExit('quedó un horario equivocado en ' + p['id'])
        if '8:00 p.m.' not in m['indicacion']:
            raise SystemExit('la indicación de %s no dice la hora' % p['id'])

for p in cat['plantillas']:
    p['version'] = hashlib.sha256(json.dumps(
        {k: v for k, v in p.items() if k != 'version'},
        ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]
cat['version'] = hashlib.sha256(json.dumps(
    {'plantillas': cat['plantillas'], 'hojas': cat['hojas'],
     'horas': cat.get('horas')}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()

with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

print('rivaroxabán a las 20:00 en %d recetas · catálogo %s'
      % (len(tocadas), cat['version']))
