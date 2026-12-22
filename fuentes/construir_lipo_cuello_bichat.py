#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LIPOESCULTURA DE CUELLO + BICHECTOMÍA — HOJA Y RECETA
======================================================

Lo que pidió y lo que contestó (22-dic-2026)
--------------------------------------------
El médico pidió las indicaciones de alta y la receta de esta combinación.
Antes de escribirlas contestó las cuatro cosas que no se pueden deducir:

  · RECETA: la misma de implantes de pómulo, tal cual. Es su plantilla de
    abordaje intraoral: amoxicilina/clavulanato —o clindamicina si hay
    alergia a penicilina—, paracetamol, celecoxib en sus dos variantes
    según función renal, ketorolaco si hay alergia a sulfas, dexametasona y
    clorhexidina. SIN antihipertensivos: su regla es que las lipos no los
    llevan, y esa receta no los trae.
  · ANESTESIA: sedación, ambulatoria. Se va a casa el mismo día. Por eso
    esta hoja NO lleva la sección de molestia de garganta ni la receta el
    spray de bencidamina: sin tubo ni mascarilla, esa molestia no aplica y
    el texto sobraría. Y por eso sí lleva la sección de sedación.
  · COMPRESIÓN: faja facial 24 horas los primeros 7 días —sólo se retira
    para bañarse— y del día 8 al 21 únicamente para dormir.
  · SUTURA: «no hay sutura». Ni en las punciones del cuello ni en la boca.
    Así que esta hoja no promete ningún retiro de puntos, y lo dice en voz
    alta: una paciente que espera que le quiten puntos y nadie se los quita
    acaba llamando preocupada, o peor, hurgándose ella.

De dónde sale cada texto
------------------------
Casi nada se redactó de cero. La boca —clorhexidina, cepillado, popote,
dieta blanda 14 días— se copia de su hoja de implantes de pómulo, que es su
texto ya aprobado para abordaje intraoral. La sección de sedación se copia
de su hoja de endolifting facial. La faja es la frase literal de su hoja de
combinada facial, que es el esquema que escogió.

Lo que NO lleva, y por qué
--------------------------
  · Drenajes: no se mencionan. No preguntó por ellos y no me toca suponer
    que esta lipo los lleva ni que no.                            ←CONFIRMAR
  · Drenaje linfático: su protocolo de lipoescultura corporal lo incluye.
    Aquí no, porque no dijo que aplicara al cuello.               ←CONFIRMAR
  · Calendario de citas con fechas: se deja «se coordinan con recepción»,
    igual que su hoja de implantes de pómulo, porque contestó cuándo NO se
    retiran puntos pero no qué citas quiere.                      ←CONFIRMAR

Uso:  python3 construir_lipo_cuello_bichat.py [indicaciones.json] [recetas.json]
      (después de construir_hojas_implantes_faciales.py, de donde clona)
"""

import copy
import datetime
import hashlib
import json
import sys

RUTA_IND = sys.argv[1] if len(sys.argv) > 1 else 'indicaciones.json'
RUTA_REC = sys.argv[2] if len(sys.argv) > 2 else 'recetas.json'

ID = 'lipo_cuello_bichat'
PROC = ('Lipoescultura de cuello y lipectomía de bolas de Bichat por vía '
        'intraoral')

# Dos palabras cortas que aparecen escriba como escriba el procedimiento
# —«lipoescultura de cuello + bichectomía», «lipo de cuello y bichat»—, y
# que sumadas pesan más que «lipoescultura» sola: si no, esta combinación
# caería en la receta de contorno corporal, que lleva rivaroxabán.
REQUIERE = ['lipo', 'cuello', 'bich']

# ---------------------------------------------------------------------------
# LA RECETA
# ---------------------------------------------------------------------------
rec = json.load(open(RUTA_REC, encoding='utf-8'))
P = {p['id']: p for p in rec['plantillas']}

if 'implantes_pomulo' not in P:
    raise SystemExit('falta la receta de implantes de pómulo, de la que clono')

nueva = copy.deepcopy(P['implantes_pomulo'])
nueva['id'] = ID
nueva['nombre'] = 'Lipoescultura de cuello + bichectomía'
nueva['procedimiento'] = PROC
nueva['coincide'] = []
nueva['requiere'] = REQUIERE
nueva.pop('procedimientoBichat', None)

rec['plantillas'] = [p for p in rec['plantillas'] if p['id'] != ID]
rec['plantillas'].append(nueva)

# ---------------------------------------------------------------------------
# LA HOJA
# ---------------------------------------------------------------------------
ind = json.load(open(RUTA_IND, encoding='utf-8'))
H = {h['id']: h for h in ind['hojas']}

if 'implantes_pomulo' not in H:
    raise SystemExit('falta la hoja de implantes de pómulo, de la que copio '
                     'el cuidado de la boca')

POM = H['implantes_pomulo']


def renglon_de(hoja, trozo):
    """Trae un renglón ya aprobado de otra hoja, por un trozo de su texto.
    Si el texto cambió, falla aquí y no en el papel de la paciente."""
    for b in hoja['bloques']:
        if b.get('t') != 'ul':
            continue
        for x in b['x']:
            if trozo in x:
                return x
    raise SystemExit('ya no encuentro en %s el renglón «%s»'
                     % (hoja['id'], trozo))


# — de la hoja de implantes de pómulo: el cuidado de una herida intraoral —
CEPILLO = renglon_de(POM, 'Cepíllese los dientes desde el primer día')
NO_LABIO = renglon_de(POM, 'No se levante el labio')
POPOTE = renglon_de(POM, 'No use popote durante 14 días')
DIETA_14 = renglon_de(POM, 'Días 1 a 14: dieta blanda')
EVITE = renglon_de(POM, 'Evite: manzana entera')
TEMPERATURA = renglon_de(POM, 'Temperatura: tibia o fría')
ENJUAGUE_AGUA = renglon_de(POM, 'Enjuáguese la boca con agua después de cada')
LIQUIDOS = renglon_de(POM, 'Líquidos: 2 litros al día')
ESTRENIMIENTO = renglon_de(POM, 'Estreñimiento: coma fibra')
DIA_15 = renglon_de(POM, 'Desde el día 15 puede regresar a su dieta normal')
MANCHA = renglon_de(POM, 'Mal sabor de boca los primeros días')

# — de la hoja de endolifting facial: el día de la sedación —
END = H['endolift_facial']
SED1 = renglon_de(END, 'Hoy no maneje')
SED2 = renglon_de(END, 'Que alguien la acompañe de regreso')
SED3 = renglon_de(END, 'No tome alcohol hoy')

# — de la hoja de combinada facial: la faja que escogió —
FAJA = renglon_de(H['facial_combinada'], 'Faja facial: úsela las 24 horas')

hoja = {
    'id': ID,
    'nombre': 'Lipoescultura de cuello y bichectomía',
    'titulo': 'Recomendaciones postoperatorias — Lipoescultura de cuello y '
              'bichectomía',
    'coincide': [],
    'requiere': REQUIERE,
    'entrada': POM.get('entrada', ''),
    'preguntas': [],
    'bloques': [

        {'t': 'h2', 'x': 'Datos del procedimiento'},
        {'t': 'tabla', 'cols': ['Campo', 'Dato'],
         'x': [['Procedimiento', PROC]]},

        {'t': 'nota', 'x':
            'SI HOY SÓLO PUEDE LEER UNA COSA, LEA ESTO. 1) Su faja no se '
            'quita: 24 horas al día los primeros 7 días, sólo para bañarse. '
            '2) Duerma boca arriba con la cabeza elevada. 3) Enjuague con '
            'clorhexidina dos veces al día y dieta blanda 14 días: su herida '
            'va por dentro de la boca. 4) No hay puntos que quitar, ni en el '
            'cuello ni en la boca. 5) Hoy no se quede sola: llevó sedación. '
            'Lo demás de esta hoja lo puede leer con calma mañana.'},

        {'t': 'h', 'x': '1. Primeras 72 horas'},
        {'t': 'p', 'x':
            'Se hicieron dos cosas: se retiró grasa del cuello con una cánula '
            'muy delgada, por punciones, y se retiraron las bolas de Bichat '
            'por dentro de la boca. Por eso esta hoja habla de dos zonas que '
            'se cuidan distinto: el cuello, que necesita compresión, y la '
            'boca, que necesita higiene. Las dos importan igual.'},
        {'t': 'ul', 'x': [
            'Duerma y descanse boca arriba, con la cabeza elevada a 30–45° '
            '(dos o tres almohadas firmes o un respaldo), día y noche, '
            'durante 2 semanas. No duerma de lado ni boca abajo: la cara '
            'amanece mucho más hinchada.',
            'Frío local sobre el cuello y las mejillas: compresas frías o gel '
            'frío envueltos en un paño delgado, limpio y seco, 15 a 20 '
            'minutos cada hora mientras esté despierta, durante las primeras '
            '48 a 72 horas. Nunca hielo directo sobre la piel, y nunca un '
            'paño que ya se usó. Colóquelo sobre la faja, sin apretar.',
            'No se agache con la cabeza por debajo del corazón, no cargue '
            'nada de más de 2 kg y no puje.',
            'Cuello: manténgalo recto. Para voltear, gire los hombros junto '
            'con la cabeza.',
            'Camine dentro de casa varias veces al día desde hoy, suave.',
            'Tome los medicamentos de su receta a sus horas, no «sólo si '
            'duele», y termine el antibiótico completo aunque ya se sienta '
            'bien.',
        ]},

        {'t': 'h2', 'x': 'Hoy, porque llevó sedación'},
        {'t': 'ul', 'x': [SED1, SED2, SED3]},

        {'t': 'h', 'x': '2. La faja facial'},
        {'t': 'p', 'x':
            'La faja es lo que hace que la piel del cuello se pegue otra vez '
            'al tejido de abajo en su posición nueva. Una faja floja o que se '
            'quita «un ratito» no comprime: es el único tratamiento que '
            'depende por completo de usted.'},
        {'t': 'ul', 'x': [
            FAJA,
            'Debe quedar firme pero sin lastimarle ni marcarle la piel, y sin '
            'que le estorbe para respirar o tragar. Si se le recorre, '
            'acomódela usted misma.',
            'Puede lavarla a mano con jabón neutro y dejarla secar; mientras '
            'tanto use la de repuesto si le dimos dos.',
            'Avísenos si le lastima, si le deja marca o si no logra '
            'ajustarla.',
        ]},

        {'t': 'h', 'x': '3. La boca'},
        {'t': 'p', 'x':
            'Su herida de las bolas de Bichat va por DENTRO DE LA BOCA, y eso '
            'cambia el cuidado: la boca cicatriza rápido pero está llena de '
            'bacterias, así que la higiene de estos días es parte del '
            'tratamiento y no una recomendación.'},
        {'t': 'ul', 'x': [
            'Enjuague con clorhexidina al 0.12 %: haga buches suaves durante '
            '30 segundos y escupa, dos veces al día, después del desayuno y '
            'antes de dormir. No lo diluya y no coma ni beba en la media hora '
            'siguiente.',
            CEPILLO,
            NO_LABIO,
            POPOTE,
            'No hay puntos que retirar. Si siente algún hilo dentro de la '
            'boca, se cae solo: no lo jale.',
            ENJUAGUE_AGUA,
        ]},

        {'t': 'h', 'x': '4. Las punciones del cuello'},
        {'t': 'ul', 'x': [
            'Las entradas de la cánula son punciones muy pequeñas y NO llevan '
            'puntos de sutura. No hay nada que quitar después.',
            'Manténgalas limpias y secas. Si se forma una costrita, se cae '
            'sola: no se la quite.',
            'Si trae cintas o apósito, manténgalos secos.',
            'Puede bañarse a partir de las 24 a 48 horas: quítese la faja, '
            'báñese con agua tibia —nunca caliente—, seque bien la piel y el '
            'cabello y vuelva a ponerse la faja enseguida.',
            'Es normal que salga un poco de líquido rosado o anaranjado por '
            'las punciones los primeros dos días. Si empapa la gasa, '
            'avísenos.',
            'No aplique cremas, aceites ni remedios caseros sobre las '
            'punciones hasta que la revisemos.',
        ]},

        {'t': 'h', 'x': '5. Alimentación'},
        {'t': 'p', 'x':
            'Su dieta es blanda durante 14 DÍAS, y eso no es una '
            'recomendación: la herida está dentro de la boca y masticar '
            'fuerte la abre.'},
        {'t': 'ul', 'x': [
            DIETA_14, EVITE, TEMPERATURA, LIQUIDOS, ESTRENIMIENTO,
            'Sal: reduzca embutidos, enlatados, comida rápida, botanas y '
            'salsas, que retienen líquido y le inflaman más la cara.',
            'Alcohol: ninguno por al menos 2 semanas.',
            'Tabaco y vapeador: ninguno por al menos 4 semanas. La nicotina '
            'reduce la circulación de la piel y en una herida dentro de la '
            'boca es la primera causa de que se abra.',
            DIA_15,
        ]},

        {'t': 'h', 'x': '6. Calendario de actividades'},
        {'t': 'tabla', 'cols': ['Actividad', 'Desde', 'Nota'], 'x': [
            ['Caminar dentro de casa', 'Hoy', 'Varias veces al día, suave'],
            ['Bañarse', 'Día 2', 'Quitándose la faja y volviéndosela a poner'],
            ['Trabajo de escritorio / home office', 'Día 7',
             'Antes, el cuello se ve hinchado y la faja estorba'],
            ['Manejar', 'Día 7', 'Sin analgésicos que den sueño'],
            ['Vida social', 'Día 14', ''],
            ['Caminata al aire libre', 'Semana 2', 'Sin agacharse ni cargar'],
            ['Viaje en avión', 'Semana 2', 'Avísenos antes'],
            ['Alberca y mar', 'Semana 4', ''],
            ['Pesas, correr, yoga, deportes de impacto', 'Semana 4', ''],
            ['Sauna, vapor, temazcal, jacuzzi', 'Semana 6', ''],
            ['Tratamientos faciales y masajes del cuello', 'Mes 3',
             'Sólo con autorización del Dr. Soto'],
        ]},

        {'t': 'h', 'x': '7. Lo que es normal y no debe preocuparle'},
        {'t': 'p', 'x':
            'La forma final del cuello tarda: la mayor parte de la '
            'inflamación baja en 4 a 6 semanas, y el contorno termina de '
            'asentarse entre los 3 y los 6 meses. Antes de eso no se puede '
            'juzgar el resultado, y no vale la pena fotografiarse para '
            'compararse.'},
        {'t': 'ul', 'x': [
            'Inflamación y moretones en el cuello, la mandíbula y las '
            'mejillas. Aumentan hasta el día 2 o 3 y después bajan.',
            'El cuello se siente duro, apretado o «acartonado» durante '
            'semanas. Es el tejido cicatrizando, y se suaviza solo.',
            'Zonas adormecidas o con hormigueo en el cuello y bajo la '
            'mandíbula. La sensibilidad regresa en semanas a meses.',
            'Las mejillas se ven más llenas los primeros días, no más '
            'delgadas: están inflamadas por dentro. El efecto de las bolas de '
            'Bichat se empieza a ver cuando eso baja, y tarda meses.',
            'Dificultad para abrir mucho la boca y molestia al masticar las '
            'primeras semanas.',
            'Irregularidades o escalones al tacto en el cuello mientras baja '
            'la inflamación.',
            MANCHA,
        ]},

        {'t': 'h', 'x': '8. Signos de alarma', 'alarma': True},
        {'t': 'p', 'x':
            'Ante cualquiera de estos síntomas llámenos al teléfono de '
            'urgencias del consultorio, a cualquier hora. Lo suyo lo '
            'resolvemos nosotros, que sabemos exactamente cómo quedó.'},
        {'t': 'h2', 'x': 'Llámenos de inmediato, sin esperar'},
        {'t': 'ul', 'x': [
            'Dificultad para respirar o para tragar, o sensación de que algo '
            'le aprieta la garganta por dentro.',
            'Falta de aire, dolor en el pecho o desmayo.',
            'Inflamación del cuello que crece rápido, se siente dura o tensa, '
            'o se acompaña de dolor intenso.',
            'Sangrado que no se detiene con presión suave después de 15 '
            'minutos, o que empapa la gasa.',
        ]},
        {'t': 'h2', 'x': 'Llámenos el mismo día'},
        {'t': 'ul', 'x': [
            'Fiebre de 38 °C o más.',
            'Dolor que empeora en lugar de mejorar y no cede con sus '
            'medicamentos.',
            'Enrojecimiento que se extiende, calor, pus o mal olor, en el '
            'cuello o dentro de la boca.',
            'Una herida de la boca que se abre o deja ver tejido.',
            'Piel del cuello que se torna oscura, morada o con ampollas.',
            'Náusea o vómito que no le permite tomar líquidos ni sus '
            'medicamentos.',
            'Pérdida de sensibilidad que en vez de mejorar va empeorando.',
        ]},

        {'t': 'h', 'x': '9. Citas y constancia de entrega'},
        {'t': 'p', 'x': 'Sus citas de control se coordinan con recepción, que '
                        'se las agenda y se las confirma por WhatsApp.'},
        {'t': 'p', 'x': 'Recibí esta hoja de indicaciones y mi receta.'},
        {'t': 'firmas', 'x': ['Paciente', 'Médico que entrega']},
    ],
}

ind['hojas'] = [h for h in ind['hojas'] if h['id'] != ID]
ind['hojas'].append(hoja)

# ---------------------------------------------------------------------------
# REDES DE SEGURIDAD
# ---------------------------------------------------------------------------
texto = json.dumps(hoja, ensure_ascii=False)

# 1. Lo que él decidió, dicho en el papel.
if 'las 24 horas durante los primeros 7 días' not in texto:
    raise SystemExit('se perdió la faja de 7 días que escogió')
if 'Días 1 a 14: dieta blanda' not in texto:
    raise SystemExit('se perdió la dieta blanda de 14 días')
if 'clorhexidina al 0.12 %' not in texto:
    raise SystemExit('se perdió el enjuague de clorhexidina')
if 'llevó sedación' not in texto:
    raise SystemExit('se perdió la sección de la sedación')

# 2. NO HAY SUTURA. Lo dijo con esas palabras, y una hoja que prometa un
#    retiro de puntos que nunca va a ocurrir hace que la paciente llame
#    preocupada o se hurgue la herida buscando hilos.
for frase in ('retiro de puntos', 'retirar los puntos', 'se le retiran los '
              'puntos', 'retiro de los puntos'):
    if frase in texto.lower():
        raise SystemExit('esta cirugía no lleva sutura: sobra «%s»' % frase)
if 'NO llevan puntos de sutura' not in texto:
    raise SystemExit('la hoja debe decir en voz alta que no hay puntos')

# 3. Sedación ambulatoria: sin tubo no hay molestia posintubación, y la
#    paciente no pasa la noche en la clínica.
#    Ojo con la palabra «garganta» a secas: la primera versión de esta red
#    la prohibía entera y tumbó el signo de alarma de que algo le aprieta la
#    garganta por dentro, que en una lipo de cuello es el que avisa de un
#    hematoma comprimiendo la vía aérea. Se prohíbe la SECCIÓN, no la
#    palabra.
for frase in ('Molestia de garganta', 'bencidamina', 'Vantal', 'ronquera',
              'mascarilla en la vía aérea', 'spray para la garganta',
              'noche en la clínica', 'primera noche'):
    if frase.lower() in texto.lower():
        raise SystemExit('con sedación ambulatoria sobra «%s»' % frase)
if 'aprieta la garganta' not in texto:
    raise SystemExit('falta el signo de alarma de la vía aérea, que en una '
                     'lipo de cuello es el que no puede faltar')

# 4. La receta que escogió no lleva antihipertensivos, así que la hoja no
#    puede hablarle de ellos. Es justo lo que le pasa hoy a la hoja de
#    implantes de pómulo, que le explica a la paciente unos medicamentos
#    para la presión que su receta no incluye.
for frase in ('amlodipino', 'metoprolol', 'captopril', 'baumanómetro'):
    if frase.lower() in texto.lower():
        raise SystemExit('su receta no lleva %s: la hoja no puede mandarlo'
                         % frase)

# 5. La receta clonada llegó completa y sin lo que no es suyo.
nombres = [m['nombre'] for m in nueva['medicamentos']]
if len(nombres) != 8:
    raise SystemExit('esperaba los 8 renglones de implantes de pómulo y hay %d'
                     % len(nombres))
if not any('Clorhexidina' in n for n in nombres):
    raise SystemExit('falta la clorhexidina, que es el enjuague de la '
                     'incisión intraoral')
for prohibido in ('Rivaroxab', 'Amlodipino', 'Metoprolol', 'Bencidamina',
                  'Montelukast'):
    if any(prohibido in n for n in nombres):
        raise SystemExit('la receta no debe llevar %s' % prohibido)

# 6. Que la combinación gane por nombre, y que no le robe el suyo a nadie.
#    «lipoescultura» sola mide 13 y es la receta de contorno corporal, que
#    lleva rivaroxabán: por eso el requiere suma tres términos.
suma = sum(len(t) for t in REQUIERE)
if suma <= len('lipoescultura'):
    raise SystemExit('el requiere (%d) no le gana a «lipoescultura» (%d)'
                     % (suma, len('lipoescultura')))
if hoja['coincide'] or nueva['coincide']:
    raise SystemExit('esta combinación se reconoce por requiere, no por '
                     'coincide: un término suelto se la robaría a la lipo '
                     'de cuerpo o a la receta de facelift')

# 7. Idempotencia: que correr la cadena dos veces no duplique nada.
if len([h for h in ind['hojas'] if h['id'] == ID]) != 1:
    raise SystemExit('la hoja quedó duplicada')
if len([p for p in rec['plantillas'] if p['id'] == ID]) != 1:
    raise SystemExit('la receta quedó duplicada')

# ---------------------------------------------------------------------------
# VERSIONES
# ---------------------------------------------------------------------------
hoja['version'] = hashlib.sha256(json.dumps(
    {k: v for k, v in hoja.items() if k != 'version'},
    ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]
ind['version'] = hashlib.sha256(json.dumps(
    {'hojas': ind['hojas']}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
ind['generado'] = datetime.date.today().isoformat()
with open(RUTA_IND, 'w', encoding='utf-8') as f:
    json.dump(ind, f, ensure_ascii=False, indent=1)

for p in rec['plantillas']:
    p['version'] = hashlib.sha256(json.dumps(
        {k: v for k, v in p.items() if k != 'version'},
        ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]
rec['version'] = hashlib.sha256(json.dumps(
    {'plantillas': rec['plantillas'], 'hojas': rec['hojas'],
     'horas': rec.get('horas')}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
rec['generado'] = datetime.date.today().isoformat()
with open(RUTA_REC, 'w', encoding='utf-8') as f:
    json.dump(rec, f, ensure_ascii=False, indent=1)

print('hoja    %s %s · faja 7 días · dieta blanda 14 · sin sutura'
      % (ID, hoja['version']))
print('receta  %s %s · %d renglones, clon de implantes de pómulo'
      % (ID, [p for p in rec['plantillas'] if p['id'] == ID][0]['version'],
         len(nombres)))
print('catálogos: hojas %s (%d) · recetas %s (%d)'
      % (ind['version'], len(ind['hojas']), rec['version'],
         len(rec['plantillas'])))
