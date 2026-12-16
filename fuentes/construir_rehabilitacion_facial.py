#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GUÍA DE REHABILITACIÓN FACIAL FRENTE AL ESPEJO (16-dic-2026)
=============================================================

Nace de una paciente a las 4 semanas de un Deep Plane con paresia parcial de
la rama cigomática y algo de la marginal. Se le armó a mano una guía de
ejercicios y el médico pidió llevarla al expediente así: «en nuestro
expediente clínico con un desplegable de qué ramas están afectadas y ahí se
decide qué ejercicios se realizan», y que «pueda incluir todas las
combinaciones posibles».

CÓMO SE CONSIGUEN TODAS LAS COMBINACIONES

No hay una hoja por combinación. Hay UNA hoja con preguntas, el mismo
mecanismo que ya usan el tubo y el plano del implante:

  · lado afectado (izquierdo, derecho, ambos)
  · cinco ramas —frontal, cigomática, bucal, marginal mandibular, cervical—,
    cada una «sin afectación», «paresia parcial» o «parálisis completa»
  · cierre ocular incompleto (lagoftalmos) sí/no
  · resequedad de boca por la glándula submandibular sí/no
  · grado House-Brackmann, que se guarda en el expediente y NO se imprime

Cada bloque de ejercicios cuelga de UNA sola respuesta, así que las
3 × 3⁵ × 2 × 2 = 2,916 combinaciones salen solas, sin escribir ninguna.

DOS REGLAS CLÍNICAS QUE LA HOJA RESPETA

  · Parálisis COMPLETA: no van ejercicios activos de esa zona —todavía no
    hay movimiento que entrenar—. Van masaje y movimiento con ayuda, y una
    nota que pide avisar al primer movimiento para entregarle los activos.
    Es decir: cuando la zona pasa a parcial, se vuelve a imprimir la guía.
  · Rama cervical: lleva su propio texto, porque cuando es la afectada el
    labio inferior se ve débil sin que la rama marginal esté lesionada.

LO QUE NO VA EN EL PAPEL DE LA PACIENTE

La toxina botulínica contralateral, la EMG y el grado House-Brackmann son
plan médico: van en la nota, no aquí (regla 4 del README).

QUÉ ES NUEVO Y QUÉ SALE DE LA GUÍA QUE ÉL YA REVISÓ

  · Copiado de la guía que el médico revisó el 15-dic-2026 (cigomática y
    marginal en parcial, reglas, el truco del dedo, «Su avance», «Evite»):
    sin marca. «Cerrar los ojos suavemente» lo quitó él para una paciente
    que cerraba bien; aquí sólo sale cuando hay lagoftalmos.
  · Escrito desde cero: frontal, bucal y cervical; todos los ejercicios de
    parálisis completa; el cuidado del ojo; la boca seca.            ←NUEVO
  · Pendiente de que él confirme:                                   ←CONFIRMAR
      - la cinta microporosa nocturna para el ojo con lagoftalmos;
      - que la rama cervical «suele recuperarse antes»;
      - «Tensar el cuello» como ejercicio después de un Deep Plane de cuello.

Uso:  python3 construir_rehabilitacion_facial.py [indicaciones.json]
      (va al final de la cadena; no copia renglones de otras hojas)
"""

import datetime
import hashlib
import json
import re
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'indicaciones.json'
cat = json.load(open(RUTA, encoding='utf-8'))

WA = '55 7215 5958'

# ------------------------------------------------------------------
# Dibujos. Una cara de línea, la misma en todos, y lo que cambia es el
# gesto y las flechas. Se dibujan aquí, no se pegan a mano, para que los
# veinte tengan exactamente el mismo trazo.
# ------------------------------------------------------------------
NEGRO, TAUPE, CREMA = '#030707', '#8C7F72', '#F4F2F1'


def svg(cuerpo, ancho=120, marcador=True):
    defs = ''
    if marcador:
        defs = ('<defs><marker id="fl" viewBox="0 0 10 10" refX="5" refY="5" '
                'markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
                '<path d="M0 0 L10 5 L0 10 z" fill="%s"/></marker></defs>' % TAUPE)
    return ('<svg viewBox="0 0 %d 140" width="%d" height="140" '
            'xmlns="http://www.w3.org/2000/svg" aria-hidden="true">%s%s</svg>'
            % (ancho, ancho, defs, cuerpo))


def cara(cx=60):
    return ('<ellipse cx="%d" cy="72" rx="42" ry="54" fill="%s" stroke="%s" '
            'stroke-width="2"/>' % (cx, CREMA, NEGRO))


def nariz(cx=60):
    return ('<path d="M%d 64 L%d 82 L%d 84" fill="none" stroke="%s" '
            'stroke-width="1.6" stroke-linecap="round"/>'
            % (cx, cx - 4, cx + 2, NEGRO))


def ojos(cx=60, cerrados=False):
    if cerrados:
        return ''.join('<path d="M%d 58 Q%d 63 %d 58" fill="none" stroke="%s" '
                       'stroke-width="2" stroke-linecap="round"/>'
                       % (x - 7, x, x + 7, NEGRO) for x in (cx - 16, cx + 16))
    return ''.join('<circle cx="%d" cy="58" r="3" fill="%s"/>' % (x, NEGRO)
                   for x in (cx - 16, cx + 16))


def cejas(forma='normal', cx=60):
    if forma == 'arriba':
        ds = ['M%d 42 Q%d 36 %d 42' % (cx - 25, cx - 16, cx - 7),
              'M%d 42 Q%d 36 %d 42' % (cx + 7, cx + 16, cx + 25)]
    elif forma == 'juntas':
        ds = ['M%d 46 L%d 51' % (cx - 25, cx - 7),
              'M%d 51 L%d 46' % (cx + 7, cx + 25)]
    else:
        ds = ['M%d 48 Q%d 45 %d 48' % (cx - 24, cx - 16, cx - 8),
              'M%d 48 Q%d 45 %d 48' % (cx + 8, cx + 16, cx + 24)]
    return ''.join('<path d="%s" fill="none" stroke="%s" stroke-width="2" '
                   'stroke-linecap="round"/>' % (d, NEGRO) for d in ds)


def boca(forma='neutra', cx=60):
    trazo = 'fill="none" stroke="%s" stroke-width="2.2" stroke-linecap="round"' % NEGRO
    relleno = 'fill="#FFFFFF" stroke="%s" stroke-width="2" stroke-linejoin="round"' % NEGRO
    dientes = 'fill="#D9D3CD"'
    if forma == 'sonrisa':
        return '<path d="M%d 99 Q%d 110 %d 99" %s/>' % (cx - 16, cx, cx + 16, trazo)
    if forma == 'dientes_arriba':
        return ('<path d="M%d 96 Q%d 90 %d 96 Q%d 114 %d 96 Z" %s/>'
                '<path d="M%d 96.5 Q%d 92 %d 96.5 L%d 101 Q%d 98 %d 101 Z" %s/>'
                % (cx - 18, cx, cx + 18, cx, cx - 18, relleno,
                   cx - 15, cx, cx + 15, cx + 14, cx, cx - 14, dientes))
    if forma == 'dientes_abajo':
        return ('<path d="M%d 97 Q%d 101 %d 97 Q%d 117 %d 97 Z" %s/>'
                '<path d="M%d 99.5 Q%d 103 %d 99.5 L%d 104 Q%d 107.5 %d 104 Z" %s/>'
                % (cx - 16, cx, cx + 16, cx, cx - 16, relleno,
                   cx - 13, cx, cx + 13, cx + 12, cx, cx - 12, dientes))
    if forma == 'triste':
        return '<path d="M%d 106 Q%d 95 %d 106" %s/>' % (cx - 16, cx, cx + 16, trazo)
    if forma == 'iii':
        return ('<path d="M%d 99 Q%d 103 %d 99 Q%d 108 %d 99 Z" %s/>'
                % (cx - 20, cx, cx + 20, cx, cx - 20, relleno))
    if forma == 'uuu':
        return ('<ellipse cx="%d" cy="101" rx="7" ry="8" %s/>' % (cx, relleno))
    if forma == 'beso':
        return ('<ellipse cx="%d" cy="101" rx="6" ry="5" %s/>'
                '<path d="M%d 101 H%d" stroke="%s" stroke-width="1.4"/>'
                % (cx, relleno, cx - 5, cx + 5, NEGRO))
    if forma == 'nariz':
        return ('<path d="M%d 99 Q%d 94 %d 97 Q%d 94 %d 99 Q%d 105 %d 99 Z" %s/>'
                % (cx - 14, cx - 7, cx, cx + 7, cx + 14, cx, cx - 14, relleno))
    return '<path d="M%d 101 Q%d 104 %d 101" %s/>' % (cx - 12, cx, cx + 12, trazo)


def flecha(x1, y1, x2, y2, punteada=False):
    return ('<path d="M%s %s L%s %s" stroke="%s" stroke-width="2.4" '
            '%smarker-end="url(#fl)"/>'
            % (x1, y1, x2, y2, TAUPE, 'stroke-dasharray="4 3" ' if punteada else ''))


def dedo(x, y, giro=0):
    """La yema de un dedo, para los ejercicios con ayuda y los masajes."""
    return ('<rect x="%s" y="%s" width="10" height="28" rx="5" fill="#E9E4DF" '
            'stroke="%s" stroke-width="1.6" transform="rotate(%s %s %s)"/>'
            % (x - 5, y, NEGRO, giro, x, y))


def mejillas_infladas():
    return ''.join('<path d="M%s 82 Q%s 96 %s 110" fill="none" stroke="%s" '
                   'stroke-width="1.5" stroke-dasharray="3 3"/>'
                   % (x, x + d, x, TAUPE) for x, d in ((26, -8), (94, 8)))


def arrugas_nariz():
    return ('<path d="M55 70 Q60 68 65 70" fill="none" stroke="%s" stroke-width="1.3" '
            'stroke-linecap="round"/><path d="M54 74 Q60 72 66 74" fill="none" '
            'stroke="%s" stroke-width="1.3" stroke-linecap="round"/>' % (NEGRO, NEGRO))


def rostro(cej='normal', ojo=False, bo='neutra', extra=''):
    return svg(cara() + cejas(cej) + ojos(cerrados=ojo) + nariz() + boca(bo) + extra)


# El lado afectado de los dibujos es siempre el derecho del dibujo (el
# izquierdo de la cara dibujada). No pretende ser el de la paciente: las
# flechas y el dedo enseñan el movimiento, el lado lo dice el texto.
DIB = {
    'cejas_arriba': rostro('arriba', extra=flecha(44, 34, 44, 22) + flecha(76, 34, 76, 22)),
    'cejas_juntas': rostro('juntas', extra=flecha(34, 40, 46, 46) + flecha(86, 40, 74, 46)),
    'masaje_frente': rostro(extra=flecha(76, 44, 76, 24, True) + flecha(86, 46, 88, 28, True)
                            + dedo(92, 22, 15)),
    'ceja_ayuda': rostro('arriba', extra=dedo(80, 18, 0) + flecha(70, 38, 70, 26)),

    'sonrisa_cerrada': rostro(bo='sonrisa', extra=flecha(42, 97, 31, 86) + flecha(78, 97, 89, 86)),
    'sonrisa_dientes': rostro(bo='dientes_arriba', extra=flecha(40, 94, 33, 82) + flecha(80, 94, 87, 82)),
    'arrugar_nariz': rostro(bo='nariz', extra=arrugas_nariz() + flecha(47, 101, 42, 89)
                            + flecha(73, 101, 78, 89)),
    'masaje_mejilla': rostro(extra=flecha(78, 100, 94, 62, True) + dedo(98, 56, 25)),
    'sonrisa_ayuda': rostro(bo='sonrisa', extra=dedo(86, 92, -40) + flecha(78, 97, 89, 86)),

    'inflar_mejillas': rostro(bo='beso', extra=mejillas_infladas()),
    'beso': rostro(bo='beso', extra=flecha(36, 101, 48, 101) + flecha(84, 101, 72, 101)),
    'pasar_aire': rostro(bo='beso', extra='<path d="M36 88 Q60 78 84 88" fill="none" '
                         'stroke="%s" stroke-width="2.4" marker-start="url(#fl)" '
                         'marker-end="url(#fl)"/>' % TAUPE),
    'masaje_labio_sup': rostro(extra='<path d="M66 92 m-7 0 a7 5 0 1 0 14 0 a7 5 0 1 0 -14 0" '
                               'fill="none" stroke="%s" stroke-width="2" stroke-dasharray="3 3"/>'
                               % TAUPE + dedo(86, 82, 30)),
    'beso_ayuda': rostro(bo='beso', extra=dedo(90, 92, 60) + flecha(84, 101, 72, 101)),

    'dientes_abajo': rostro(bo='dientes_abajo', extra=flecha(60, 114, 60, 129)),
    'iii_uuu': svg(cara(50)[:0] +
                   '<ellipse cx="50" cy="72" rx="38" ry="50" fill="%s" stroke="%s" stroke-width="2"/>'
                   % (CREMA, NEGRO) + ojos(50).replace('cy="58"', 'cy="60"') + nariz(50)
                   + boca('iii', 50)
                   + '<ellipse cx="160" cy="72" rx="38" ry="50" fill="%s" stroke="%s" stroke-width="2"/>'
                   % (CREMA, NEGRO) + ojos(160).replace('cy="58"', 'cy="60"') + nariz(160)
                   + boca('uuu', 160)
                   + '<path d="M95 72 L115 72" stroke="%s" stroke-width="2.4" '
                     'marker-start="url(#fl)" marker-end="url(#fl)"/>' % TAUPE
                   + '<text x="50" y="138" text-anchor="middle" font-size="15" '
                     'font-weight="600" fill="%s">«iii»</text>' % NEGRO
                   + '<text x="160" y="138" text-anchor="middle" font-size="15" '
                     'font-weight="600" fill="%s">«uuu»</text>' % NEGRO, ancho=210),
    'bajar_comisuras': rostro(bo='triste', extra=flecha(42, 109, 35, 119) + flecha(78, 109, 85, 119)),
    'masaje_labio_inf': rostro(extra=flecha(72, 104, 66, 122, True) + dedo(84, 108, 20)),
    'labio_inf_ayuda': rostro(bo='dientes_abajo', extra=dedo(76, 110, -15) + flecha(68, 114, 68, 128)),

    'tensar_cuello': svg(cara() + cejas('juntas') + ojos() + nariz() + boca('triste')
                         + '<path d="M38 118 L32 138 M82 118 L88 138" stroke="%s" '
                           'stroke-width="2"/>' % NEGRO
                         + flecha(48, 124, 44, 136) + flecha(72, 124, 76, 136)),
    'comisura_ayuda': rostro(bo='triste', extra=dedo(84, 104, -20) + flecha(78, 109, 85, 119)),

    'cerrar_ojos': rostro(ojo=True, extra='<path d="M34 46 Q44 41 54 46" fill="none" stroke="%s" '
                          'stroke-width="2" stroke-dasharray="3 3"/><path d="M66 46 Q76 41 86 46" '
                          'fill="none" stroke="%s" stroke-width="2" stroke-dasharray="3 3"/>'
                          % (TAUPE, TAUPE)),
    'parpado_ayuda': rostro(extra=dedo(80, 26, 0) + flecha(76, 50, 76, 60)),
}


def ej(dibujo, titulo, texto):
    return {'dibujo': DIB[dibujo], 'titulo': titulo, 'texto': texto}


SOSTENGA = 'Sostenga 5 segundos y relaje.'

# ------------------------------------------------------------------
# Preguntas
# ------------------------------------------------------------------
RAMAS = [('frontal', 'Rama frontal (frente y cejas)'),
         ('cigomatica', 'Rama cigomática (sonrisa y mejilla)'),
         ('bucal', 'Rama bucal (labio superior y mejillas)'),
         ('marginal', 'Rama marginal mandibular (labio inferior)'),
         ('cervical', 'Rama cervical (cuello y comisuras)')]
GRADOS = [['no', 'Sin afectación'],
          ['parcial', 'Paresia parcial — hay movimiento'],
          ['completa', 'Parálisis completa — sin movimiento']]

PREGUNTAS = [{
    'id': 'lado', 'etiqueta': 'Lado afectado', 'tipo': 'lista', 'obligatoria': True,
    'enPie': True,
    'opciones': [['izquierdo', 'Izquierdo'], ['derecho', 'Derecho'], ['ambos', 'Ambos lados']],
    'ayuda': 'Con un solo lado, la hoja lleva el truco de sostener el lado sano con un dedo; '
             'con los dos lados ese renglón no aplica y no sale.'}]
for i, (rid, etq) in enumerate(RAMAS):
    q = {'id': rid, 'etiqueta': etq, 'tipo': 'lista', 'obligatoria': True,
         'enPie': True, 'pieOmite': 'no', 'opciones': GRADOS}
    # La ayuda va sólo en la primera rama: repetida cinco veces es ruido.
    if i == 0:
        q['ayuda'] = ('Vale para las cinco ramas. Parcial: salen los ejercicios activos de '
                      'esa zona. Completa: salen masaje y movimiento con ayuda, sin '
                      'ejercicios activos, y se le pide a la paciente avisar al primer '
                      'movimiento para reimprimir la guía con esa rama en parcial.')
    PREGUNTAS.append(q)
PREGUNTAS += [{
    'id': 'ojo', 'etiqueta': 'Cierre ocular incompleto (lagoftalmos)', 'tipo': 'sino',
    'obligatoria': True, 'enPie': True, 'pieSi': 'con lagoftalmos', 'pieOmite': 'no',
    'ayuda': 'Agrega el cuidado del ojo —lágrimas de día, gel y cinta de noche— y el '
             'ejercicio de cierre palpebral. Con cierre completo no sale nada del ojo.'
}, {
    'id': 'boca', 'etiqueta': 'Resequedad de boca por la glándula submandibular',
    'tipo': 'sino', 'obligatoria': True, 'enPie': True, 'pieSi': 'con boca seca',
    'pieOmite': 'no',
    'ayuda': 'Agrega cómo usar el gel humectante o la saliva artificial. Es para el Deep '
             'Plane de cuello; no tiene que ver con el nervio, pero viaja en la misma hoja.'
}, {
    'id': 'hb', 'etiqueta': 'Grado House-Brackmann (se guarda en el expediente, no se imprime)',
    'tipo': 'lista',
    'opciones': [['', 'No registrado'], ['I', 'I — normal'], ['II', 'II — disfunción leve'],
                 ['III', 'III — disfunción moderada'],
                 ['IV', 'IV — disfunción moderadamente grave'],
                 ['V', 'V — disfunción grave'], ['VI', 'VI — parálisis total']]
}]

# ------------------------------------------------------------------
# Bloques
# ------------------------------------------------------------------
B = []


def h(x, si=None, **k):
    b = {'t': 'h', 'x': x}
    b.update(k)
    if si: b['si'] = si
    B.append(b)


def p(x, si=None):
    b = {'t': 'p', 'x': x}
    if si: b['si'] = si
    B.append(b)


def ul(x, si=None, **k):
    b = {'t': 'ul', 'x': x}
    b.update(k)
    if si: b['si'] = si
    B.append(b)


def nota(x, si=None, **k):
    b = {'t': 'nota', 'x': x}
    b.update(k)
    if si: b['si'] = si
    B.append(b)


def ejercicios(lista, si=None):
    b = {'t': 'ejercicios', 'x': lista}
    if si: b['si'] = si
    B.append(b)


h('Cómo hacer sus ejercicios')
ul(['Haga sus ejercicios 3 veces al día, 10 repeticiones de cada uno.',
    'Siéntese frente a un espejo, con buena luz, para ver los dos lados de su cara.',
    'Despacio: 3 segundos para llegar, 5 para sostener y 3 para relajar.',
    'Movimientos pequeños y parejos: importa que los dos lados se muevan igual, no la fuerza.',
    'No deben doler ni causar cansancio. Si eso pasa, descanse y siga en la siguiente sesión.'])
nota('Truco para que los dos lados trabajen igual: si al hacer un ejercicio el lado sano se '
     'mueve mucho más, apoye suavemente la yema de un dedo sobre ese lado. Así el lado que '
     'se está recuperando hace el trabajo.', si={'lado': ['izquierdo', 'derecho']})

# Parálisis completa en cualquier rama: la explicación va UNA vez, aquí, y no
# repetida en cada zona (con las cinco completas eran diez párrafos iguales y
# la hoja se iba a cinco páginas con la firma sola en la última).
nota('En las zonas donde todavía no hay movimiento, sus ejercicios son de masaje y con '
     'ayuda: mantienen el músculo y le enseñan el camino al nervio. En cuanto note el primer '
     'movimiento en alguna de ellas, avísenos por el WhatsApp de seguimiento (%s): le '
     'entregaremos los ejercicios que siguen.' % WA)
B[-1]['siAlguna'] = {r: 'completa' for r in ('frontal', 'cigomatica', 'bucal',
                                              'marginal', 'cervical')}

# --- frontal
h('Frente y cejas', si={'frontal': ['parcial', 'completa']})
ejercicios([ej('cejas_arriba', 'Levantar las cejas',
               'Levante las dos cejas despacio, como en un gesto de sorpresa. ' + SOSTENGA),
            ej('cejas_juntas', 'Juntar las cejas',
               'Junte las cejas hacia el centro, como al concentrarse, sin apretar los ojos. '
               + SOSTENGA)], si={'frontal': 'parcial'})
ejercicios([ej('masaje_frente', 'Masaje de la frente',
               'Con la yema de los dedos, deslice la piel desde la ceja del lado afectado hacia '
               'arriba, hasta el nacimiento del cabello. 10 veces, con presión suave.'),
            ej('ceja_ayuda', 'Ceja con ayuda',
               'Con un dedo, suba suavemente la ceja del lado afectado mientras intenta levantar '
               'las dos cejas. ' + SOSTENGA)], si={'frontal': 'completa'})

# --- cigomática (los tres activos son los de la guía revisada el 15-dic)
h('Sonrisa y mejilla', si={'cigomatica': ['parcial', 'completa']})
ejercicios([ej('sonrisa_cerrada', 'Sonrisa con labios cerrados',
               'Con los labios juntos, lleve las comisuras hacia arriba y hacia las orejas. '
               + SOSTENGA),
            ej('sonrisa_dientes', 'Sonrisa mostrando los dientes de arriba',
               'Sonría despacio hasta enseñar los dientes de arriba. Busque que los dos lados '
               'suban igual. Sostenga 5 segundos.'),
            ej('arrugar_nariz', 'Arrugar la nariz',
               'Arrugue la nariz levantando un poco el labio de arriba, como al sentir un olor '
               'fuerte. ' + SOSTENGA)], si={'cigomatica': 'parcial'})
ejercicios([ej('masaje_mejilla', 'Masaje de la mejilla',
               'Con la yema de los dedos, deslice la piel desde la comisura de la boca hacia la '
               'sien del lado afectado, en diagonal hacia arriba. 10 veces, con presión suave.'),
            ej('sonrisa_ayuda', 'Sonrisa con ayuda',
               'Con un dedo, suba la comisura del lado afectado hacia la oreja mientras intenta '
               'sonreír. ' + SOSTENGA)], si={'cigomatica': 'completa'})

# --- bucal
h('Labio superior y mejillas', si={'bucal': ['parcial', 'completa']})
ejercicios([ej('inflar_mejillas', 'Inflar las mejillas',
               'Llene de aire las mejillas con los labios cerrados, sin que se escape el aire. '
               'Sostenga 5 segundos y suelte.'),
            ej('beso', 'Labios de beso',
               'Junte los labios hacia el frente, como para dar un beso. ' + SOSTENGA),
            ej('pasar_aire', 'Pasar el aire',
               'Con la boca cerrada, pase el aire de una mejilla a la otra, despacio, 5 veces '
               'por sesión.')], si={'bucal': 'parcial'})
ejercicios([ej('masaje_labio_sup', 'Masaje del labio superior',
               'Con la yema de los dedos, haga círculos pequeños sobre el labio superior y la '
               'mejilla del lado afectado, de la comisura hacia la nariz. 10 veces.'),
            ej('beso_ayuda', 'Beso con ayuda',
               'Con dos dedos, lleve suavemente la comisura del lado afectado hacia el centro '
               'mientras intenta juntar los labios. Sostenga 5 segundos.')],
           si={'bucal': 'completa'})

# --- marginal (los tres activos son los de la guía revisada el 15-dic)
h('Labio inferior', si={'marginal': ['parcial', 'completa']})
ejercicios([ej('dientes_abajo', 'Mostrar los dientes de abajo',
               'Baje el labio inferior para enseñar los dientes de abajo. ' + SOSTENGA),
            ej('iii_uuu', 'Decir «iii» y «uuu»',
               'Diga «iii» estirando los labios y luego «uuu» llevándolos al frente. Alterne '
               'despacio.'),
            ej('bajar_comisuras', 'Bajar las comisuras',
               'Baje las esquinas de la boca, como en un gesto de tristeza. ' + SOSTENGA)],
           si={'marginal': 'parcial'})
ejercicios([ej('masaje_labio_inf', 'Masaje del labio inferior',
               'Con la yema de los dedos, deslice la piel desde la comisura del lado afectado '
               'hacia abajo, hacia la barbilla. 10 veces, con presión suave.'),
            ej('labio_inf_ayuda', 'Labio inferior con ayuda',
               'Con un dedo, baje suavemente el labio inferior del lado afectado mientras '
               'intenta mostrar los dientes de abajo. Sostenga 5 segundos.')],
           si={'marginal': 'completa'})

# --- cervical                                                    ←NUEVO
h('Cuello y comisuras', si={'cervical': ['parcial', 'completa']})
p('Esta rama mueve un músculo delgado del cuello que también baja las comisuras. Cuando es la '
  'afectada, el labio inferior puede verse débil aunque su propio nervio esté bien, y suele '
  'recuperarse antes que las demás.',                                     # ←CONFIRMAR
  si={'cervical': ['parcial', 'completa']})
ejercicios([ej('tensar_cuello', 'Tensar el cuello',                       # ←CONFIRMAR
               'Baje las comisuras y tense la piel del cuello, como en un gesto de esfuerzo. '
               + SOSTENGA)], si={'cervical': 'parcial'})
ejercicios([ej('comisura_ayuda', 'Comisura con ayuda',
               'Con un dedo, baje suavemente la comisura del lado afectado mientras intenta el '
               'gesto de esfuerzo. Sostenga 5 segundos.')], si={'cervical': 'completa'})

# --- ojo                                                          ←NUEVO
h('Cuidado de su ojo', si={'ojo': True})
p('Mientras el párpado no cierre por completo, el ojo se seca con facilidad y hay que '
  'protegerlo todos los días.', si={'ojo': True})
ul(['Durante el día, póngase lágrimas artificiales en ese ojo cada vez que lo sienta seco o '
    'arenoso.',
    'Por la noche, aplíquese gel o ungüento lubricante y cierre el párpado con una tira de cinta '
    'microporosa, sin presionar el ojo.',                                 # ←CONFIRMAR
    'Afuera, use lentes oscuros, también en días nublados, para protegerlo del aire y del polvo.',
    'No se talle el ojo.'], si={'ojo': True})
ejercicios([ej('cerrar_ojos', 'Cerrar los ojos suavemente',
               'Cierre los ojos despacio, sin apretar, y ábralos. Observe que el párpado del lado '
               'afectado baje lo más posible.'),
            ej('parpado_ayuda', 'Párpado con ayuda',
               'Con la yema de un dedo, baje suavemente el párpado de arriba del lado afectado '
               'hasta cerrarlo, sin presionar el ojo. Sostenga 5 segundos.')], si={'ojo': True})
nota('Si el ojo se pone rojo, le duele o empieza a ver borroso, llame de inmediato al teléfono '
     'de urgencias: eso no espera a su cita.', si={'ojo': True}, alarma=True)

# --- boca seca                                                    ←NUEVO
h('Si siente la boca seca', si={'boca': True})
p('Después de la cirugía de cuello es frecuente sentir la boca seca por algunas semanas. Es '
  'temporal: las demás glándulas de saliva compensan poco a poco.', si={'boca': True})
ul(['Use un gel humectante para boca seca o saliva artificial en spray, sin alcohol. Del gel, '
    'ponga en la lengua una tira de aproximadamente 1 cm y extiéndala por toda la boca: encías, '
    'paladar y la parte de adentro de las mejillas.',
    'Úselo cada vez que sienta la boca seca; cada aplicación dura hasta 4 horas.',
    'Aplíquelo siempre antes de dormir, que es cuando más se reseca la boca.',
    'Si se lava los dientes o se enjuaga, póngalo después, para que no se retire.',
    'Tome sorbos de agua con frecuencia y, si puede, use un humidificador en su recámara.',
    'No use enjuagues con alcohol: resecan más.',
    'Mientras siga su dieta para la glándula submandibular, no use chicles ni dulces ácidos '
    'para producir saliva.',
    'Si el gel le irrita la boca, suspéndalo y avísenos.'], si={'boca': True})

# --- siempre
h('Su avance')
ul(['La recuperación se mide en semanas, no en días.',
    'Cada 2 semanas grabe un video corto haciendo sus ejercicios frente a la cámara y envíelo '
    'al WhatsApp de seguimiento (%s): así usted y su médico verán cómo va mejorando.' % WA])
h('Evite')
ul(['Forzar los gestos o hacerlos rápido.',
    'Mascar chicle como ejercicio.',
    'Aparatos eléctricos o de estimulación en la cara.',
    'Tratamientos en la cara que no le haya indicado su médico.'])
nota('Escríbanos al WhatsApp de seguimiento (%s) si nota menos movimiento que antes, si aparece '
     'en otra zona de la cara o si tiene dolor. Estamos para atenderle.' % WA)
h('Constancia de entrega')
p('Recibí esta guía de ejercicios y me explicaron cómo hacerlos.')
B.append({'t': 'firmas', 'x': ['Paciente', 'Médico que entrega']})

HOJA = {
    'id': 'rehabilitacion_facial',
    'nombre': 'Rehabilitación facial — ejercicios frente al espejo',
    'titulo': 'Ejercicios faciales frente al espejo',
    'coincide': [],
    'entrada': ('Uno o más de los nervios que mueven su cara están inflamados. El movimiento '
                'regresa poco a poco, y estos ejercicios ayudan a que regrese de forma correcta '
                'y pareja entre los dos lados. Esta guía trae sólo los ejercicios de las zonas '
                'que lo necesitan en su caso.'),
    'etiquetaFecha': 'Fecha de la cirugía',
    'alMenosUna': {'preguntas': [r for r, _ in RAMAS], 'distinto': 'no',
                   'etiqueta': 'al menos una rama afectada'},
    'preguntas': PREGUNTAS,
    'bloques': B,
}

# ------------------------------------------------------------------
# Comprobaciones: truenan en vez de publicar algo mal armado
# ------------------------------------------------------------------
ids = {q['id'] for q in PREGUNTAS}
for b in B:
    for k, v in list((b.get('si') or {}).items()) + list((b.get('siAlguna') or {}).items()):
        if k not in ids:
            raise SystemExit('un bloque pregunta por «%s», que no está en las preguntas' % k)
for rid, _ in RAMAS:
    for g in ('parcial', 'completa'):
        if not any(b['t'] == 'ejercicios' and b.get('si', {}).get(rid) == g for b in B):
            raise SystemExit('la rama %s en %s no tiene ejercicios' % (rid, g))
plano = re.sub(r'<svg.*?</svg>', '', json.dumps(HOJA, ensure_ascii=False))
tus = re.findall(r'\b(tienes|puedes|debes|haz|levanta|sonríe|tu cara|tus)\b', plano, re.I)
if tus:
    raise SystemExit('hay tuteo: %s' % set(tus))
if re.search(r'urgencias del hospital|acuda a urgencias|911|cruz roja', plano, re.I):
    raise SystemExit('la hoja manda a la paciente a otro servicio')
if re.search(r'toxina|botul|electromiograf|EMG|House', json.dumps(B, ensure_ascii=False)):
    raise SystemExit('se coló plan médico al papel de la paciente')

HOJA['version'] = hashlib.sha256(json.dumps(
    {k: v for k, v in HOJA.items() if k != 'version'},
    ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:8]

cat['hojas'] = [x for x in cat['hojas'] if x['id'] != HOJA['id']]
cat['hojas'].append(HOJA)
if len(cat['hojas']) < 30:
    raise SystemExit('el catálogo encogió: %d hojas' % len(cat['hojas']))
cat['version'] = hashlib.sha256(json.dumps(
    {'hojas': cat['hojas']}, ensure_ascii=False, sort_keys=True
).encode('utf-8')).hexdigest()[:16]
cat['generado'] = datetime.date.today().isoformat()
with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

print('hoja rehabilitacion_facial    %s · %d bloques · %d ejercicios'
      % (HOJA['version'], len(B),
         sum(len(b['x']) for b in B if b['t'] == 'ejercicios')))
print('catálogo de indicaciones      %s · %d hojas' % (cat['version'], len(cat['hojas'])))
