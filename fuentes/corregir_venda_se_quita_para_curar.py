#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LA VENDA SÍ SE LA QUITA LA PACIENTE, Y EL BAÑO VUELVE AL DÍA 3
===============================================================

Lo que cambia y por qué
-----------------------
`cambiar_venda_y_faja_deep_plane.py` escribió, el 1-nov-2026, que la venda
«se queda puesta toda la primera semana. No se la quite, no la afloje y no la
moje… si se le afloja o se le recorre en casa, no intente acomodarla usted».
Ese script dejó dos preguntas marcadas ←CONFIRMAR. El médico las contestó el
17-dic-2026, y las dos resultaron en contra de lo escrito:

  1. «La venda no se queda puesta toda la semana: las pacientes la quitan
     para poner las cremas y también para ajustarla, y eso deberá quedar en
     todas las hojas en realidad.»
  2. «Las pacientes pueden bañarse en día 3.»

Así que la hoja estaba prohibiéndole a la paciente exactamente lo que de
hecho hace, y mandándola una semana sin lavarse el cabello sin necesidad.
Una indicación que nadie cumple no es una indicación: enseña a la paciente a
decidir por su cuenta cuáles renglones de la hoja van en serio.

Lo que arrastra
---------------
Al poder quitarse la venda, se caen las tres consecuencias que el script
anterior dedujo de que no pudiera:

    antes                                  ahora
    venda intocable 7 días                 se la quita para curar y ajustar
    baño y cabello hasta el día 8          baño y cabello desde el día 3
    incisiones las curamos nosotros        las cura ella 2 veces al día

La faja NO se mueve: sigue empezando el día 8 y terminando el día 21. Lo que
cambia es cómo se trae la venda esa primera semana, no cuántos días dura la
compresión.

Dónde se aplica
---------------
En las tres hojas de la familia del facelift con malla:

  · `deep_plane`     — tenía el texto del script anterior
  · `lifting_ceja`   — lo heredó al clonarse de deep_plane
  · `deep_plane_co2` — NO tenía venda: se le pone ahora

En `deep_plane_co2` esto cierra la segunda pregunta ←CONFIRMAR del script
anterior, que decía: «una venda ocluida una semana sobre esa piel contradice
de frente el protocolo del láser, y no me toca a mí decidir cuál de las dos
indicaciones gana». Ya no hay que elegir: la venda sale cada vez que toca
crema y se vuelve a poner. El médico lo confirmó el 17-dic-2026, cuando
contestó que esa combinación lleva la misma compresión que el Deep Plane solo.

Dónde NO se aplica
------------------
`facial_combinada` se queda con su faja desde el día 1 y sin venda. No es
descuido: ahí el Deep Plane es DE CUELLO (contorno cervical), que no lleva
malla hemostática ni incisión delante de la oreja, y por eso tampoco lleva la
compresión que existe para cuidar una malla que ahí no hay.

Uso:  python3 corregir_venda_se_quita_para_curar.py [indicaciones.json]
      (después de construir_hoja_lifting_ceja.py, que clona deep_plane)
"""

import datetime
import re
import hashlib
import json
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'indicaciones.json'

CON_VENDA = ['deep_plane', 'lifting_ceja', 'deep_plane_co2']
SIN_VENDA = ['facial_combinada']

# --------------------------------------------------------------------------
# LOS TEXTOS
# --------------------------------------------------------------------------

VIEJA_VENDA = (
    'Venda: se queda puesta toda la primera semana. No se la quite, no la '
    'afloje y no la moje. En sus citas se la abrimos para revisarla y hacer '
    'lo que toque, y se la volvemos a poner nosotros: eso es parte del '
    'tratamiento y no significa que algo vaya mal. Si se le afloja o se le '
    'recorre en casa, no intente acomodarla usted: avísenos.')

VENDA = (
    'Venda: tráigala puesta toda la primera semana, y sí se la puede quitar '
    'usted. Retírela cada vez que toque curarse —las curaciones, las cremas, '
    'el baño— y vuelva a ponérsela enseguida, firme pero sin que le marque '
    'la piel. Si durante el día se le afloja o se le recorre, acomódela '
    'usted misma: no espere a la cita, porque una venda floja no comprime. '
    'En sus citas se la abrimos nosotros para revisarla y se la volvemos a '
    'poner. Avísenos si no logra ajustarla, si le lastima o si le deja marca.')

# La del láser lleva un renglón más: es la hoja donde la compresión y el
# cuidado de la piel tratada podrían leerse como contradictorios.
VENDA_LASER = (
    'La venda y las cremas no compiten: se alternan. Quítese la venda cada '
    'vez que toque aplicar el Clobesol, el Cicaplast o la vaselina, haga la '
    'curación con calma y vuelva a ponérsela. La piel tratada no debe quedar '
    'seca ni un momento, y la compresión no debe quedar floja: las dos cosas '
    'caben si la venda sale y entra tantas veces como haga falta.')

FAJA = (
    'Faja facial: empieza el día 8, al retirarse la venda. Úsela las 24 '
    'horas del día durante toda la segunda semana —sólo se la quita para '
    'bañarse—. La tercera semana úsela únicamente para dormir, y al terminar '
    'el día 21 se suspende. La compresión no se suelta cuando sale la malla: '
    'ahí es cuando más se necesita.')

VIEJA_FAJA_CO2 = (
    'Faja facial: úsela las 24 horas durante los primeros 7 días; solo se '
    'retira para bañarse. Del día 8 al 21 úsela únicamente para dormir.')

VIEJO_BANO_8 = (
    'Mientras traiga la venda —toda la primera semana— báñese de la cintura '
    'para abajo y no se moje la cabeza. El baño completo y el lavado de '
    'cabello empiezan el día 8, al retirarse la venda, con agua tibia '
    '—nunca caliente— y champú de bebé. No frote las incisiones; deje correr '
    'el agua y seque con toques suaves con una toalla limpia.')

VIEJO_BANO_3 = (
    'Puede bañarse y lavarse el cabello a partir del día 3 (72 horas), con '
    'agua tibia —nunca caliente— y champú de bebé. No frote las incisiones; '
    'deje correr el agua y seque con toques suaves con una toalla limpia.')

BANO = (
    'Los dos primeros días báñese de la cintura para abajo y no se moje la '
    'cabeza. A partir del día 3 (72 horas) puede bañarse y lavarse el '
    'cabello: quítese la venda, use agua tibia —nunca caliente— y champú de '
    'bebé, seque bien el cabello con aire frío y vuelva a ponerse la venda al '
    'terminar. No frote las incisiones; deje correr el agua y seque con '
    'toques suaves con una toalla limpia.')

VIEJA_INCISION_8 = (
    'Mientras traiga la venda no toque las incisiones ni meta nada debajo: '
    'las revisamos y las curamos nosotros en cada cita. A partir del día 8, '
    'al retirarse la venda, límpielas usted 2 veces al día con agua y jabón '
    'neutro, seque con gasa y aplique una capa delgada del ungüento indicado '
    'en su receta, hasta el retiro de todos los puntos.')

VIEJA_INCISION_1 = (
    'Limpie las incisiones 2 veces al día con agua y jabón neutro, seque con '
    'gasa y aplique una capa delgada del ungüento indicado en su receta, '
    'hasta el retiro de todos los puntos.')

INCISION = (
    'Limpie las incisiones 2 veces al día desde el primer día: quítese la '
    'venda, lave con agua y jabón neutro, seque con gasa, aplique una capa '
    'delgada del ungüento indicado en su receta y vuelva a ponerse la venda. '
    'Así hasta el retiro de todos los puntos. Hágalo siempre con las manos '
    'recién lavadas.')

VIEJO_CITAS_FAJA = (
    'Todas son obligatorias. Recepción agenda y confirma cada cita con usted '
    'por WhatsApp. Acuda con su faja puesta y con un acompañante a las citas '
    'de las primeras 2 semanas.')

CITAS = (
    'Todas son obligatorias. Recepción agenda y confirma cada cita con usted '
    'por WhatsApp. Acuda con lo que traiga puesto esa semana —la venda la '
    'primera, la faja después— y con un acompañante a las citas de las '
    'primeras 2 semanas.')

# La nota de cabecera va numerada, así que meter un punto obliga a correr
# los que siguen. Se sustituye el tramo completo, no sólo el punto 5, para
# que la numeración no quede con dos «6)» —y la red de abajo lo comprueba.
VIEJA_NOTA_CO2 = (
    '5) No se baña hasta el día 3; la cara sí se lava desde hoy. '
    '6) Tome su presión cada 2 horas y repórtela. '
    '7) Acompañada por un adulto día y noche las primeras 72 horas.')
NUEVA_NOTA_CO2 = (
    '5) No se baña hasta el día 3; la cara sí se lava desde hoy. '
    '6) La venda se la quita para curarse y se la vuelve a poner enseguida; '
    'nunca la deje floja. '
    '7) Tome su presión cada 2 horas y repórtela. '
    '8) Acompañada por un adulto día y noche las primeras 72 horas.')

cat = json.load(open(RUTA, encoding='utf-8'))
H = {h['id']: h for h in cat['hojas']}


def en_ul(hoja, viejo, nuevos):
    """Cambia un renglón de lista por uno o varios. Devuelve cuántas veces."""
    n = 0
    for b in hoja['bloques']:
        if b.get('t') != 'ul':
            continue
        for k, x in enumerate(list(b['x'])):
            if x == viejo:
                b['x'][k:k + 1] = list(nuevos)
                n += 1
    return n


def en_texto(hoja, tipo, viejo, nuevo):
    n = 0
    for b in hoja['bloques']:
        if b.get('t') == tipo and b.get('x') == viejo:
            b['x'] = nuevo
            n += 1
    return n


def exige(n, esperado, que, hid):
    if n != esperado:
        raise SystemExit('en %s encontré %d %s y esperaba %d'
                         % (hid, n, que, esperado))


for hid in CON_VENDA:
    if hid not in H:
        raise SystemExit('falta la hoja ' + hid)
    h = H[hid]
    if VENDA in json.dumps(h, ensure_ascii=False):
        raise SystemExit('ya estaba aplicado en ' + hid)

    if hid == 'deep_plane_co2':
        # Esta hoja nunca tuvo venda: entra ahora, en el lugar de la faja
        # vieja, y arrastra consigo el esquema de faja del facelift.
        exige(en_ul(h, VIEJA_FAJA_CO2, [VENDA, VENDA_LASER, FAJA]), 1,
              'renglones de faja', hid)
        exige(en_ul(h, VIEJO_BANO_3, [BANO]), 1, 'renglones de baño', hid)
        exige(en_ul(h, VIEJA_INCISION_1, [INCISION]), 1,
              'renglones de incisiones', hid)
        exige(en_texto(h, 'p', VIEJO_CITAS_FAJA, CITAS), 1,
              'párrafos de citas', hid)
        # La nota de cabecera cambia por dentro, no entera: es un párrafo
        # numerado del que sólo se reescribe un punto.
        n = 0
        for b in h['bloques']:
            if b.get('t') == 'nota' and VIEJA_NOTA_CO2 in str(b.get('x', '')):
                b['x'] = b['x'].replace(VIEJA_NOTA_CO2, NUEVA_NOTA_CO2)
                n += 1
        exige(n, 1, 'notas de cabecera', hid)
    else:
        exige(en_ul(h, VIEJA_VENDA, [VENDA]), 1, 'renglones de venda', hid)
        exige(en_ul(h, VIEJO_BANO_8, [BANO]), 1, 'renglones de baño', hid)
        exige(en_ul(h, VIEJA_INCISION_8, [INCISION]), 1,
              'renglones de incisiones', hid)

    # ---- redes de seguridad, por hoja ----
    todo = json.dumps(h, ensure_ascii=False)

    # 1. Que no sobreviva ninguna frase del esquema que el médico desmintió.
    for frase in ('No se la quite, no la afloje',
                  'no intente acomodarla usted',
                  'lavado de cabello empiezan el día 8',
                  'Mientras traiga la venda no toque las incisiones',
                  'las 24 horas durante los primeros 7 días',
                  'Acuda con su faja puesta'):
        if frase in todo:
            raise SystemExit('quedó viva en %s la frase «%s»' % (hid, frase))

    # 2. Que lo nuevo esté, de verdad y completo.
    for frase in ('sí se la puede quitar usted',
                  'A partir del día 3 (72 horas) puede bañarse',
                  'Limpie las incisiones 2 veces al día desde el primer día'):
        if frase not in todo:
            raise SystemExit('falta en %s la frase «%s»' % (hid, frase))

    # 3. La nota de cabecera va numerada y nadie la lee de corrido al
    #    revisarla: si una sustitución dejó dos puntos con el mismo número,
    #    que se vea aquí y no en el papel que recibe la paciente.
    for b in h['bloques']:
        if b.get('t') == 'nota' and 'SÓLO PUEDE LEER' in str(b.get('x', '')):
            nums = re.findall(r'(?<![\d.])(\d+)\)', b['x'])
            if nums != [str(k + 1) for k in range(len(nums))]:
                raise SystemExit('la nota de cabecera de %s quedó numerada '
                                 '%s' % (hid, ', '.join(nums)))

    # 4. La compresión sigue siendo de 21 días donde la había, y de una
    #    semana en la ceja, que no lleva faja.
    if hid == 'lifting_ceja':
        if 'Faja facial' in todo:
            raise SystemExit('el lifting de ceja no lleva faja facial')
    else:
        if 'Faja facial: empieza el día 8' not in todo:
            raise SystemExit('se perdió la faja del día 8 al 21 en ' + hid)
        if 'el día 21 se suspende' not in todo:
            raise SystemExit('se perdió el fin de la compresión en ' + hid)

    antes = h['version']
    h['version'] = hashlib.sha256(json.dumps(
        {k: v for k, v in h.items() if k != 'version'},
        ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]
    print('%-16s %s -> %s' % (hid, antes, h['version']))

# ---- red de seguridad global ----
# 5. La combinada facial NO se tocó. Si algún día alguien le mete la venda
#    por simetría, que falle aquí: ese Deep Plane es de cuello y no lleva
#    malla hemostática ni incisión delante de la oreja.
for hid in SIN_VENDA:
    if hid not in H:
        continue
    if 'Venda:' in json.dumps(H[hid], ensure_ascii=False):
        raise SystemExit('%s no lleva venda: su Deep Plane es de cuello, sin '
                         'malla ni incisión preauricular' % hid)

# 6. Y que la frase desmentida no haya quedado viva en NINGUNA hoja, ni en
#    una que nadie mencionó. Fue exactamente lo que pidió el médico: «eso
#    deberá quedar en todas las hojas en realidad».
vivas = [h['id'] for h in cat['hojas']
         if 'No se la quite, no la afloje' in json.dumps(h, ensure_ascii=False)]
if vivas:
    raise SystemExit('la venda intocable sigue viva en: ' + ', '.join(vivas))

cat['version'] = hashlib.sha256(json.dumps(
    {'hojas': cat['hojas']}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()

with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

print('catálogo  %s · venda que se quita para curar · baño al día 3 · '
      'Deep Plane + CO₂ estrena compresión' % cat['version'])
