"""
RECETA PROPIA DE BODY360 5D (LIPOESCULTURA + RIBXCAR), CON PREGABALINA (11-dic-2026)

Ese mismo día el médico puso pregabalina en la receta de RibXcar sola y pidió
«agrégala ahí también» para Body360 5D.

Hasta hoy Body360 5D no tenía receta propia: «Lipoescultura + RibXcar» caía en
la plantilla de Body360, que es también la de lipoescultura sola, Body 500,
Tummy 360 y lipotransferencia a glúteos. Meter la pregabalina ahí se la habría
recetado a todas esas pacientes, que no tienen costillas remodeladas. Por eso
se crea la plantilla `body360_ribxcar`: la de Body360 COPIADA renglón por
renglón (con su rivaroxabán, antihipertensivos, clonazepam y todo lo demás),
más la pregabalina con el mismo esquema que RibXcar sola:
  · función renal normal      → 75 mg cada 12 h × 7 días (14 cápsulas)
  · función renal disminuida  → 75 mg cada 24 h, por la noche (7 cápsulas)

Se reconoce como la hoja gemela `body360_ribxcar`: por sus ingredientes,
«lipoescultura» Y «ribxcar» juntos. Así le gana a Body360 y a RibXcar sola.

Va después de `agregar_pregabalina_ribxcar.py`, de donde copia los dos
renglones de pregabalina ya aprobados en vez de reteclearlos.

Uso:  python3 fuentes/receta_body360_5d.py [ruta/recetas.json]
"""
import copy
import datetime
import hashlib
import json
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'recetas.json'
cat = json.load(open(RUTA, encoding='utf-8'))
P = {p['id']: p for p in cat['plantillas']}
if 'body360_ribxcar' in P:
    raise SystemExit('la receta body360_ribxcar ya existe; no se duplica')
for k in ('body360', 'ribxcar'):
    if k not in P:
        raise SystemExit('falta la plantilla %s' % k)

PREGA = [m for m in P['ribxcar']['medicamentos'] if m['nombre'].startswith('Pregabalina')]
if len(PREGA) != 2:
    raise SystemExit('esperaba 2 renglones de pregabalina en ribxcar; corra antes '
                     'agregar_pregabalina_ribxcar.py')
AVISO_RENAL = [a for a in P['ribxcar']['avisos'] if 'Pregabalina' in a['texto']]
if len(AVISO_RENAL) != 1:
    raise SystemExit('esperaba el aviso renal de pregabalina en ribxcar')

nueva = copy.deepcopy(P['body360'])
nueva['id'] = 'body360_ribxcar'
nueva['nombre'] = 'Body360 5D — Lipoescultura + RibXcar'
nueva['procedimiento'] = 'Body360® 5D — Lipoescultura + RibXcar® (remodelación costal)'
nueva['coincide'] = []
nueva['requiere'] = ['lipoescultura', 'ribxcar']

meds = nueva['medicamentos']
idx = next((i for i, m in enumerate(meds) if m['nombre'].startswith('Dexametasona')), None)
if idx is None or not meds[idx - 1]['nombre'].startswith('Ketorolaco'):
    raise SystemExit('la receta de Body360 cambió: esperaba ketorolaco y luego dexametasona')
meds[idx:idx] = copy.deepcopy(PREGA)
nueva['avisos'].append(copy.deepcopy(AVISO_RENAL[0]))

pos = [p['id'] for p in cat['plantillas']].index('ribxcar') + 1
cat['plantillas'].insert(pos, nueva)

nueva['version'] = hashlib.sha256(json.dumps(
    {k: v for k, v in nueva.items() if k != 'version'},
    ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]
cat['version'] = hashlib.sha256(json.dumps(
    {'plantillas': cat['plantillas'], 'hojas': cat['hojas'],
     'horas': cat.get('horas')}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()
with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

print('receta nueva              body360_ribxcar %s · %d medicamentos'
      % (nueva['version'], len(meds)))
print('catálogo de recetas       %s · %d plantillas'
      % (cat['version'], len(cat['plantillas'])))
