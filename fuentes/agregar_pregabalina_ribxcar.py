"""
PREGABALINA EN LA RECETA DE RIBXCAR SOLA (11-dic-2026)

El médico la pidió para sus pacientes de RibXcar: «puedes meterlo en las
recetas de ribxcar». Esquema que se le propuso y él aceptó: 75 mg cada 12 horas
(la vida media de la pregabalina es de unas 6 h; por etiqueta va en dos o tres
tomas y en el posoperatorio se usa en dos), por 7 días.

Dos renglones con la misma lógica que el celecoxib:
  · función renal normal      → 75 mg cada 12 h × 7 días (14 cápsulas)
  · función renal disminuida  → 75 mg cada 24 h, por la noche (7 cápsulas)
La pregabalina se elimina por riñón sin metabolizarse: con depuración < 60
mL/min la dosis diaria se reduce a la mitad.

Va en el pliego `general`. Como todo renglón de la receta, se puede deseleccionar
en el caso que no la lleve.

Sólo toca la plantilla `ribxcar` (RibXcar sola). Body360 5D usa la receta de
Body360 y no se toca.

Uso:  python3 fuentes/agregar_pregabalina_ribxcar.py [ruta/recetas.json]
Es idempotente: si la pregabalina ya está, se niega a duplicarla.
"""
import datetime
import hashlib
import json
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'recetas.json'
cat = json.load(open(RUTA, encoding='utf-8'))
P = {p['id']: p for p in cat['plantillas']}
if 'ribxcar' not in P:
    raise SystemExit('no existe la plantilla ribxcar')
rx = P['ribxcar']
meds = rx['medicamentos']

if any('Pregabalina' in m['nombre'] for m in meds):
    raise SystemExit('la pregabalina ya está en la receta de ribxcar; no se duplica')

AVISO = ('No maneje ni realice actividades que requieran estar alerta mientras '
         'la tome; puede dar mareo o somnolencia. Levántese despacio.')

NORMAL = {
    'hoja': 'general',
    'nombre': 'Pregabalina 75 mg, cápsulas.',
    'indicacion': 'Tomar 1 cápsula vía oral cada 12 horas durante 7 días, para '
                  'el dolor de las costillas. ' + AVISO,
    'si': {'renal': False},
    'cantidad': '14 cápsulas',
    'duracion': '7 días',
    'horario': {'n': 'Pregabalina', 'h': ['09:00', '21:00']},
}
RENAL = {
    'hoja': 'general',
    'nombre': 'Pregabalina 75 mg, cápsulas.',
    'indicacion': 'Tomar 1 cápsula vía oral cada 24 horas, por la noche, durante '
                  '7 días, para el dolor de las costillas. ' + AVISO,
    'si': {'renal': True},
    'cantidad': '7 cápsulas',
    'duracion': '7 días',
    'horario': {'n': 'Pregabalina', 'h': ['21:00']},
}

# Va justo después de los analgésicos (ketorolaco) y antes de la dexametasona.
idx = next((i for i, m in enumerate(meds) if m['nombre'].startswith('Dexametasona')), None)
if idx is None:
    raise SystemExit('no encontré la dexametasona en ribxcar; la receta cambió')
if not meds[idx - 1]['nombre'].startswith('Ketorolaco'):
    raise SystemExit('esperaba el ketorolaco antes de la dexametasona')
meds[idx:idx] = [NORMAL, RENAL]

rx['avisos'].append({
    'si': {'renal': True}, 'tono': '',
    'texto': 'Pregabalina reducida a 75 mg cada 24 horas por función renal disminuida.'})

for h in ('09:00', '21:00'):
    if h not in cat['horas']:
        raise SystemExit('la hora %s no está en el catálogo de horas' % h)

rx['version'] = hashlib.sha256(json.dumps(
    {k: v for k, v in rx.items() if k != 'version'},
    ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]
cat['version'] = hashlib.sha256(json.dumps(
    {'plantillas': cat['plantillas'], 'hojas': cat['hojas'],
     'horas': cat.get('horas')}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()
with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

print('pregabalina en ribxcar    %s' % rx['version'])
print('catálogo de recetas       %s · %d plantillas'
      % (cat['version'], len(cat['plantillas'])))
