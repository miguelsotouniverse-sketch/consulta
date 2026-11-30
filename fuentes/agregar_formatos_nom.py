#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LOS FORMATOS QUE ESTABAN EN EL DICCIONARIO Y NO EN LA APLICACIÓN
=================================================================

El 29-nov-2026, al revisar qué faltaba de formatos, salieron tres cosas que
no se ven desde adentro de la aplicación y sí al cotejarla contra su propio
diccionario:

1. LA ESCALA DE CAPRINI ESTABA CONSTRUIDA Y ERA INALCANZABLE.
   En el esquema están sus cuatro campos, la tabla completa de 35 reactivos
   con sus puntajes y los cinco niveles de riesgo; en index.html está
   `calculaCaprini()`, que suma el puntaje, deriva el nivel y propone la
   profilaxis en pantalla. Lo único que no existía era el documento, así que
   nadie podía abrirla. La estratificación de riesgo trombótico —la que
   sostiene su protocolo de nadroparina y enoxaparina— llevaba meses escrita
   y sin usarse.

2. LA NOTA INICIAL DE URGENCIA tampoco existía, con sus ocho campos ya
   etiquetados en el diccionario: signos vitales, evolución, diagnósticos y
   pronóstico. Es la nota de la paciente que llega fuera de cita.

3. EL CORREO DE LA PACIENTE no se pedía en la historia clínica. El campo
   existe desde siempre, pero sólo aparecía en la hoja frontal y en el aviso
   de privacidad.

Este script toca el ESQUEMA. Los dos documentos nuevos se declaran en
index.html, que es donde vive la lista; aquí sólo se abre la puerta para que
sus campos los encuentren.

Y de paso pone al día el catálogo `tipo_documento`, que se quedó nueve
documentos atrás: no nombraba la orden de internamiento, la constancia de
acompañante, las dos recetas, las indicaciones de alta, las preoperatorias,
los laboratorios, el gabinete, VITALIA ni la nota médica.

Uso:  python3 agregar_formatos_nom.py [campos.json]
"""

import json
import hashlib
import datetime
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'campos.json'

e = json.load(open(RUTA, encoding='utf-8'))
P = {c['id']: c for c in e['campos']}

# ---------------------------------------------------------------------------
# 1. El correo, también en la historia clínica
# ---------------------------------------------------------------------------
c = P.get('paciente_correo')
if not c:
    raise SystemExit('no existe paciente_correo en el esquema')
if 'Historia clínica' not in c['aparece']:
    c['aparece'] = c['aparece'] + ', Historia clínica'

# ---------------------------------------------------------------------------
# 2. El catálogo de tipos de documento, al día
# ---------------------------------------------------------------------------
FALTABAN = [
    'Nota preoperatoria',
    'Receta',
    'Receta postoperatoria',
    'Recomendaciones preoperatorias',
    'Solicitud de laboratorios preoperatorios',
    'Solicitud de estudios de gabinete',
    'Indicaciones de alta',
    'Orden de internamiento',
    'Constancia de acompañante',
    'Indicaciones de consumo VITALIA',
    'Nota médica',
]
cat = e['catalogos']['tipo_documento']
antes_cat = len(cat)
for t in FALTABAN:
    if t not in cat:
        cat.append(t)

# El campo doc_tipo lleva su propia copia de la lista: si no se actualiza,
# la pantalla sigue ofreciendo el catálogo viejo.
dt = P.get('doc_tipo')
if dt and isinstance(dt.get('opciones'), list):
    for t in FALTABAN:
        if t not in dt['opciones']:
            dt['opciones'].append(t)

# ---------------------------------------------------------------------------
# REDES DE SEGURIDAD
# ---------------------------------------------------------------------------
# 1. La Caprini tiene que seguir completa: sus cuatro campos, los 35 reactivos
#    y los cinco niveles. Si algo de eso falta, el documento nuevo abriría una
#    hoja que no puede calcular nada.
for cid in ('caprini_factores', 'caprini_total', 'caprini_riesgo',
            'caprini_profilaxis'):
    if cid not in P:
        raise SystemExit('falta el campo %s' % cid)
if len(e.get('puntos_caprini') or {}) < 30:
    raise SystemExit('la tabla de puntajes de Caprini está incompleta')
if len(e['catalogos'].get('caprini_riesgo') or []) != 5:
    raise SystemExit('los niveles de riesgo de Caprini dejaron de ser cinco')
marcables = P['caprini_factores'].get('opciones') or []
sin_puntaje = [o for o in marcables if o not in e['puntos_caprini']]
if sin_puntaje:
    raise SystemExit('estos reactivos se pueden marcar y no suman puntos: %s'
                     % ', '.join(sin_puntaje[:3]))

# 2. La nota de urgencia necesita sus campos etiquetados.
urg = [c2 for c2 in e['campos'] if 'Urgencia' in str(c2.get('aparece'))]
if len(urg) < 6:
    raise SystemExit('la nota de urgencia se quedó con %d campos' % len(urg))

# 3. El esquema nunca encoge.
if len(e['campos']) < 158:
    raise SystemExit('el esquema encogió: %d campos' % len(e['campos']))

# 4. El catálogo y la lista del campo tienen que decir lo mismo.
if dt and sorted(set(dt['opciones'])) != sorted(set(cat)):
    faltan = set(cat) - set(dt['opciones'])
    sobran = set(dt['opciones']) - set(cat)
    raise SystemExit('el catálogo y doc_tipo no coinciden: faltan %s, sobran %s'
                     % (sorted(faltan)[:3], sorted(sobran)[:3]))

e['generado'] = datetime.date.today().isoformat()
sin = {k: v for k, v in e.items() if k not in ('version', 'generado')}
e['version'] = hashlib.sha256(
    json.dumps(sin, ensure_ascii=False, sort_keys=True).encode('utf-8')
).hexdigest()[:16]

with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(e, f, ensure_ascii=False, indent=1)

print('correo de la paciente  -> también en la historia clínica')
print('tipo_documento         %d -> %d' % (antes_cat, len(cat)))
print('campos del esquema     %d' % len(e['campos']))
print('esquema                %s' % e['version'])
