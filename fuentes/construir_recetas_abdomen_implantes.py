#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LAS DOS RECETAS QUE SE QUEDARON SIN HOJA GEMELA
================================================

El 29-nov-2026 se armaron cinco hojas de indicaciones nuevas, y al revisar el
estado del sistema salió que dos de ellas no tenían receta que proponerles:

  · ABDOMINOPLASTIA SOLA. Existía la de la combinada de cuerpo (abdominoplastia
    + lipoescultura + mastopexia con implantes), que carga el relajante
    muscular del implante retromuscular y los signos de alarma de la mama.
    Para una abdominoplastia sola eso sobra y confunde.

  · CAMBIO O RETIRO DE IMPLANTES. El Dr. Soto fijó la regla el 29-nov: «los
    cuidados son los mismos de su mastopexia», y pidió documento con nombre
    propio aunque el contenido sea idéntico, «para que la paciente no crea que
    nos equivocamos». La receta sigue esa misma regla: es la de mastopexia,
    con su nombre y sus signos de alarma redactados como los de su hoja.

Y un tercer hueco, más silencioso: BODY 500 y TUMMY 360 no disparaban ninguna
sugerencia de receta, porque ninguna plantilla tenía esos nombres en su lista
de coincidencias. Se capturaba el procedimiento y la receta salía en blanco.
Son variantes de la lipoescultura, así que se agregan a la plantilla Body360.

DOS SUPUESTOS QUE EL DR. SOTO DEBE CONFIRMAR, y que no se pueden deducir de
nada escrito —van señalados aquí para que no pasen inadvertidos—:

  1. La abdominoplastia sola conserva el RIVAROXABÁN. Su regla registrada es
     «rivaroxabán sólo en pacientes de contorno corporal», y la abdominoplastia
     lo es; además es el procedimiento de mayor riesgo trombótico de su
     consulta. Pero él nunca lo dijo de la abdominoplastia sola. Queda puesto,
     y es deseleccionable como cualquier otro renglón.
  2. Body 500 y Tummy 360 usan la receta de Body360 tal cual.

Uso:  python3 construir_recetas_abdomen_implantes.py [recetas.json]
"""

import copy
import datetime
import hashlib
import json
import sys
import unicodedata

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'recetas.json'
cat = json.load(open(RUTA, encoding='utf-8'))
P = {p['id']: p for p in cat['plantillas']}

for base in ('cuerpo_combinada', 'mastopexia', 'body360'):
    if base not in P:
        raise SystemExit('no está la plantilla base %s' % base)

# ---------------------------------------------------------------------------
# 1. ABDOMINOPLASTIA SOLA  —  la combinada de cuerpo, sin la parte de la mama
# ---------------------------------------------------------------------------
abd = copy.deepcopy(P['cuerpo_combinada'])
abd['id'] = 'abdominoplastia'
abd['nombre'] = 'Abdominoplastia'
abd['procedimiento'] = 'Abdominoplastia'
abd['coincide'] = ['abdominoplastia', 'abdominoplastía', 'abdomino',
                   'lipoabdominoplastia', 'dermolipectomia', 'dermolipectomía']

# Fuera la pregunta del plano del implante: aquí no hay implante.
abd['preguntas'] = [q for q in abd['preguntas'] if q['id'] != 'retro']

# Fuera el relajante muscular, que es para el espasmo del pectoral.
abd['medicamentos'] = [m for m in abd['medicamentos']
                       if 'Ciclobenzaprina' not in m['nombre']]

# Fuera los avisos que dependen de esa pregunta.
abd['avisos'] = [a for a in abd['avisos'] if 'retro' not in (a.get('si') or {})]

# Signos de alarma: los del abdomen y los del anticoagulante, sin los de mama.
abd['alarma'] = [{'t': t} for t in [
    'Falta de aire, dolor en el pecho, tos con sangre o sensación de que el '
    'corazón late muy rápido.',
    'Dolor, hinchazón o calor en una sola pantorrilla o pierna.',
    'Sangrado que no para, sangre en la orina o en las evacuaciones, moretones '
    'que aparecen solos o encías que sangran: está tomando un anticoagulante.',
    'Desmayo, confusión o somnolencia excesiva.',
    'Piel del abdomen, sobre todo alrededor del ombligo, que se pone morada '
    'oscura, gris o negra.',
    'Sangrado rojo brillante que empapa gasas o toallas en menos de 1 hora.',
    'Una zona que crece rápido, se pone tensa y muy dolorosa, o que se siente '
    'como bolsa de líquido.',
    'Fiebre de 38 °C o más.',
    'Enrojecimiento que se extiende, calor, pus o mal olor en una incisión.',
    'Mareo persistente, palidez marcada u orina muy escasa.',
]]

# ---------------------------------------------------------------------------
# 2. CAMBIO O RETIRO DE IMPLANTES  —  la de mastopexia, con nombre propio
# ---------------------------------------------------------------------------
imp = copy.deepcopy(P['mastopexia'])
imp['id'] = 'cambio_implantes'
imp['nombre'] = 'Cambio o retiro de implantes mamarios'
imp['procedimiento'] = 'Cambio o retiro de implantes mamarios'
imp['coincide'] = ['cambio de implantes', 'recambio de implantes',
                   'retiro de implantes', 'retiro de implante', 'explante',
                   'reposicion implante', 'reposición implante']

# La pregunta del plano se queda, y gana sentido: en un recambio el implante
# puede cambiar de plano respecto de la cirugía anterior.
for q in imp['preguntas']:
    if q['id'] == 'retro':
        q['ayuda'] = ('Decide si la receta lleva el relajante muscular. En un '
                      'recambio el plano puede no ser el de la cirugía '
                      'anterior: conteste por el plano con el que quedó HOY. '
                      'Si se retiraron los implantes sin colocar otros, '
                      'conteste que no.')

# Signos de alarma redactados igual que en su hoja de cambio o retiro.
imp['alarma'] = [{'t': t} for t in [
    'Falta de aire, dolor en el pecho, tos con sangre o sensación de que el '
    'corazón late muy rápido.',
    'Dolor, hinchazón o calor en una sola pantorrilla o pierna.',
    'Desmayo, confusión o somnolencia excesiva.',
    'Una mama que crece rápido, se pone tensa, dura y muy dolorosa, mucho más '
    'que la otra.',
    'Pezón o areola que se torna morada oscura, gris o negra, o que se siente '
    'fría.',
    'Fiebre de 38 °C o más.',
    'Sangrado rojo brillante que empapa gasas o el brasier.',
    'Enrojecimiento que se extiende, calor, pus o mal olor en una herida.',
    'Una herida que se abre o deja ver tejido.',
    'Salida de líquido abundante o una zona que se siente como bolsa de '
    'líquido.',
    'Vómito que no para y no le permite tomar los medicamentos.',
]]

# ---------------------------------------------------------------------------
# 3. LAS VARIANTES DE LIPOESCULTURA ENCUENTRAN SU RECETA
# ---------------------------------------------------------------------------
# Body 500 y Tummy 360 no disparaban nada: se capturaba el procedimiento y la
# receta salía en blanco. La lipotransferencia a glúteos tampoco, y el
# 30-nov-2026 él confirmó que lleva la misma receta que Body360 —es la misma
# cirugía más el injerto, y el anticoagulante de contorno corporal es lo que
# manda—.
for termino in ('body500', 'body 500', 'tummy360', 'tummy 360', 'tummy',
                'lipotransferencia a gluteos', 'lipotransferencia a glúteos',
                'injerto de grasa a gluteos', 'injerto de grasa a glúteos',
                'lipoinyeccion de gluteos', 'lipoinyección de glúteos',
                'aumento de gluteos con grasa',
                'aumento de glúteos con grasa'):
    if termino not in P['body360']['coincide']:
        P['body360']['coincide'].append(termino)
P['body360']['nombre'] = ('Body360 / Lipoescultura (incluye Body 500, '
                          'Tummy 360 y lipotransferencia a glúteos)')

# ---------------------------------------------------------------------------
# REDES DE SEGURIDAD
# ---------------------------------------------------------------------------
BASE_ABD = P['cuerpo_combinada']
BASE_IMP = P['mastopexia']

# 1. La abdominoplastia no se queda sin lo que sostiene su postoperatorio.
nombres_abd = ' '.join(m['nombre'] + ' ' + m['indicacion']
                       for m in abd['medicamentos'])
for falta in ('Amlodipino', 'Metoprolol', 'Captopril', 'Rivaroxabán',
              'Paracetamol', 'Dexametasona', 'Pantoprazol', 'Clonazepam',
              'Ondansetrón'):
    if falta not in nombres_abd:
        raise SystemExit('la abdominoplastia se quedó sin %s' % falta)
if 'Ciclobenzaprina' in nombres_abd:
    raise SystemExit('la abdominoplastia no lleva el relajante del pectoral')
if len(abd['medicamentos']) != len(BASE_ABD['medicamentos']) - 1:
    raise SystemExit('de la combinada de cuerpo sólo debía salir un renglón')

# 2. El antibiótico sigue dependiendo de la alergia a penicilina, en las dos.
for p in (abd, imp):
    atb = [m for m in p['medicamentos'] if m['hoja'] == 'antibiotico']
    if len(atb) != 2 or not all(m.get('si', {}).get('peni') for m in atb):
        raise SystemExit('%s: el antibiótico dejó de preguntar la alergia'
                         % p['id'])

# 3. El renglón de la garganta sigue atado a si hubo tubo, en las dos.
for p in (abd, imp):
    van = [m for m in p['medicamentos'] if 'Bencidamina' in m['nombre']]
    if len(van) != 1 or van[0].get('si', {}).get('tubo') is not True:
        raise SystemExit('%s: el spray de garganta debe depender del tubo'
                         % p['id'])

# 4. La embolia y la trombosis sobreviven en las dos. Esto se vigila porque un
#    filtro por palabras ya borró una vez el renglón de la embolia pulmonar.
for p in (abd, imp):
    al = ' '.join(a['t'] for a in p['alarma'])
    for clave, que in (('tos con sangre', 'embolia pulmonar'),
                       ('pantorrilla', 'trombosis venosa'),
                       ('Fiebre de 38', 'fiebre'),
                       ('Desmayo', 'desmayo')):
        if clave not in al:
            raise SystemExit('%s: falta el signo de alarma de %s'
                             % (p['id'], que))

# 5. La abdominoplastia avisa del anticoagulante; la de mama, no (no lo lleva).
if 'anticoagulante' not in ' '.join(a['t'] for a in abd['alarma']):
    raise SystemExit('lleva rivaroxabán y no avisa de los sangrados')
if 'Rivaroxabán' in ' '.join(m['nombre'] for m in imp['medicamentos']):
    raise SystemExit('el cambio de implantes no es contorno corporal')

# 6. Nada de mama en la abdominoplastia, nada de abdomen en la de mama.
if any(x in ' '.join(a['t'] for a in abd['alarma']).lower()
       for x in ('seno', 'mama', 'areola', 'pezón')):
    raise SystemExit('quedó un signo de alarma de mama en la abdominoplastia')
if 'ombligo' in ' '.join(a['t'] for a in imp['alarma']).lower():
    raise SystemExit('quedó un signo de alarma de abdomen en la de implantes')

# 7. El relajante del pectoral sigue en la de implantes y sigue condicionado.
cic = [m for m in imp['medicamentos'] if 'Ciclobenzaprina' in m['nombre']]
if len(cic) != 1 or cic[0].get('si', {}).get('retro') is not True:
    raise SystemExit('el relajante debe seguir atado al plano retromuscular')
if len(imp['medicamentos']) != len(BASE_IMP['medicamentos']):
    raise SystemExit('la de implantes debe traer los mismos renglones que '
                     'mastopexia, que es la regla que él fijó')

# ---------------------------------------------------------------------------
# Se insertan y se vuelve a firmar
# ---------------------------------------------------------------------------
for nueva, vecina in ((abd, 'cuerpo_combinada'), (imp, 'mastopexia')):
    nueva['version'] = hashlib.sha256(json.dumps(
        {k: v for k, v in nueva.items() if k != 'version'},
        ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]
    cat['plantillas'] = [p for p in cat['plantillas'] if p['id'] != nueva['id']]
    pos = [i for i, p in enumerate(cat['plantillas'])
           if p['id'] == vecina][0]
    cat['plantillas'].insert(pos + 1, nueva)

P['body360']['version'] = hashlib.sha256(json.dumps(
    {k: v for k, v in P['body360'].items() if k != 'version'},
    ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]

# 8. NINGUNA HOJA DE INDICACIONES PROPONE UNA RECETA EQUIVOCADA.
#    Se reproduce aquí la misma regla que corre en la aplicación: se sugiere
#    sólo cuando coincide UNA plantilla. Lo que esta red prohíbe no es que
#    falte sugerencia, es que salga la de otra cirugía.
def plano(t):
    t = unicodedata.normalize('NFD', str(t or '').lower())
    return ''.join(c for c in t if unicodedata.category(c) != 'Mn').strip()


ESPERADO = {
    'Abdominoplastia': 'abdominoplastia',
    'Cambio o retiro de implantes mamarios': 'cambio_implantes',
    'Body 500': 'body360',
    'Tummy 360': 'tummy360_o_body360',
    'Lipoescultura': 'body360',
    'Mastopexia': 'mastopexia',
    'Rinoplastia': 'rinoplastia',
    'Otoplastia': 'otoplastia',
    'Abdominoplastia + lipoescultura + mastopexia con implantes': None,
}
for proc, quien in ESPERADO.items():
    hay = [p['id'] for p in cat['plantillas']
           if any(plano(c) in plano(proc) for c in (p.get('coincide') or []))]
    sale = hay[0] if len(hay) == 1 else None
    if quien is None:
        if sale is not None:
            raise SystemExit('«%s» no debe proponer nada sola y propone %s'
                             % (proc, sale))
    elif quien == 'tummy360_o_body360':
        if sale != 'body360':
            raise SystemExit('«%s» debería proponer body360 y propone %s'
                             % (proc, sale))
    elif sale is not None and sale != quien:
        raise SystemExit('«%s» propone la receta de %s' % (proc, sale))

if len(cat['plantillas']) < 17:
    raise SystemExit('el catálogo encogió: %d plantillas'
                     % len(cat['plantillas']))

cat['version'] = hashlib.sha256(json.dumps(
    {'plantillas': cat['plantillas'], 'hojas': cat['hojas'],
     'horas': cat.get('horas')},
    ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()
with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

print('abdominoplastia      %s · %d medicamentos · %d signos de alarma'
      % (abd['version'], len(abd['medicamentos']), len(abd['alarma'])))
print('cambio_implantes     %s · %d medicamentos · %d signos de alarma'
      % (imp['version'], len(imp['medicamentos']), len(imp['alarma'])))
print('body360              %s · ahora también Body 500 y Tummy 360'
      % P['body360']['version'])
print('catálogo de recetas  %s · %d plantillas'
      % (cat['version'], len(cat['plantillas'])))
