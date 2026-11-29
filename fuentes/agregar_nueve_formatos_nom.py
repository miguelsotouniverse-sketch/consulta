#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LOS NUEVE FORMATOS QUE LA NOM-004 PIDE Y EL EXPEDIENTE NO TENÍA
================================================================

El 29-nov-2026, al cotejar la aplicación contra la NOM-004-SSA3-2012 quedaron
nueve documentos sin existir. No son de relleno: ocho de ellos son los que se
necesitan el día que algo sale del cauce ordinario —una paciente que se va
contra opinión médica, un tejido que hay que mandar a patología, un expediente
que un abogado pide por escrito— y ese es justo el día en que improvisar un
documento sale caro.

El noveno, el RESUMEN CLÍNICO, es de uso diario y se venía supliendo con la
nota médica de texto libre. La diferencia importa: la NOM-004 numeral 10.1.1
le fija un contenido mínimo —padecimiento actual, diagnósticos, tratamiento,
evolución, pronóstico y estudios de laboratorio y gabinete—, y una nota libre
no obliga a ninguno de los seis. Es el documento que la paciente lleva a su
clínica del ISSSTE o del IMSS para que ahí le resuelvan la incapacidad.

QUÉ AGREGA ESTE SCRIPT AL ESQUEMA

  1. Resumen clínico                     (10.1.1)
  2. CI para procedimiento en consultorio (10.1.1, para lo que no es quirófano)
  3. Nota de interconsulta               (6.3)
  4. Nota de referencia y traslado       (6.4)
  5. Servicios auxiliares de diagnóstico y tratamiento (7.1) — la que sirve
     para patología, que es la que de verdad le falta: lo que se extirpa se
     manda a estudio histopatológico y hoy no había con qué mandarlo
  6. Registro fotográfico clínico        (el registro, no el consentimiento,
     que ya existe como «Consentimiento de imagen»)
  7. Egreso voluntario y negativa a tratamiento (10.2)
  8. Notificación al Ministerio Público  (10.3)
  9. Solicitud de acceso al expediente   (5.5)

CÓMO SE DECIDIÓ EL CONTENIDO DE CADA UNO

No se inventó: cada campo obligatorio sale del numeral de la norma que lo
exige, y queda anotado en el propio campo. Donde la norma no dice nada, el
campo es libre y opcional. Tres documentos reaprovechan campos que ya existían
—`estudios_resultados` ya declaraba «Servicios auxiliares» en su columna de
formatos, e `imagen_usos` ya declaraba «Registro fotográfico»—: el esquema
llevaba tiempo esperándolos.

UN LÍMITE QUE SE RESPETA: la firma de todo esto sigue siendo autógrafa. Sólo
llevan firma estampada los que salen del consultorio en digital y no son nota
del expediente —resumen clínico y solicitud de servicios auxiliares—, que es
la misma regla que ya se aplicó a la nota médica.

Uso:  python3 agregar_nueve_formatos_nom.py [campos.json]
"""

import datetime
import hashlib
import json
import sys

RUTA = sys.argv[1] if len(sys.argv) > 1 else 'campos.json'
e = json.load(open(RUTA, encoding='utf-8'))
P = {c['id']: c for c in e['campos']}
ANTES = len(e['campos'])
MIOS = []          # los campos que declara este archivo, existieran o no


def campo(cid, etiqueta, grupo, control, aparece, **kw):
    """Un campo nuevo con la forma que ya tienen los 158 que había.

    Si el campo ya existe se REESCRIBE en su lugar, no se duplica ni se
    rechaza. Es lo que permite volver a correr toda la cadena de constructores
    sobre un esquema ya construido y obtener exactamente lo mismo: si este
    script se negara al encontrarse su propio trabajo, la cadena dejaría de
    ser repetible y con ella se perdería la única prueba de que el esquema
    publicado sale de estos archivos y no de una edición a mano.
    """
    c = {
        'id': cid,
        'etiqueta': etiqueta,
        'grupo': grupo,
        'control': control,
        'opciones': kw.get('opciones', []),
        'pista': kw.get('pista', ''),
        'sistema': kw.get('sistema', 'App expediente'),
        'captura': kw.get('captura', 'Teclado'),
        'obligatorio': kw.get('obligatorio', False),
        'aparece': aparece,
        'notas': kw.get('notas', ''),
        'valoracion': kw.get('valoracion', False),
    }
    if cid in P:
        e['campos'][e['campos'].index(P[cid])] = c
    else:
        e['campos'].append(c)
    P[cid] = c
    MIOS.append(cid)
    return c


def tambien(cid, formato):
    """Un campo que ya existe y que ahora también aparece en otro formato."""
    c = P.get(cid)
    if not c:
        raise SystemExit('no existe el campo %s' % cid)
    if formato not in c['aparece']:
        c['aparece'] = c['aparece'] + ', ' + formato


# ===========================================================================
# 1. RESUMEN CLÍNICO  (NOM-004 numeral 10.1.1)
# ===========================================================================
# El contenido mínimo que la norma exige ya existe repartido en el expediente:
# padecimiento, diagnósticos, tratamiento, evolución, pronóstico y estudios.
# Lo único que hace falta es para quién se expide, qué periodo cubre y —si él
# lo indica— el reposo, que es el dato del que depende la incapacidad.
for cid in ('pa_evolucion', 'pa_tratamientos_previos', 'diagnosticos',
            'plan_tratamiento', 'evolucion_cuadro', 'pronostico',
            'estudios_resultados', 'proc_nombre', 'proc_fecha'):
    tambien(cid, 'Resumen clínico')

campo('res_destinatario', 'Dirigido a', 'Resumen clínico', 'texto',
      'Resumen clínico',
      pista='A quien corresponda · Médico tratante del ISSSTE · Aseguradora…',
      notas='Si se deja vacío sale «A quien corresponda», que es lo correcto '
            'cuando la paciente aún no sabe quién se lo va a recibir.')
campo('res_periodo', 'Periodo de atención que cubre', 'Resumen clínico',
      'texto', 'Resumen clínico',
      pista='Del 12 de octubre de 2026 a la fecha',
      notas='NOM-004 10.1.1: el resumen se refiere a un periodo de atención, '
            'no a un momento.')
campo('res_reposo', 'Se indica reposo', 'Resumen clínico', 'sino',
      'Resumen clínico',
      notas='Si es sí, se piden los días y las fechas. Es el dato que el '
            'médico de la institución necesita para resolver una incapacidad; '
            'sin fechas el resumen no le sirve y la paciente regresa.')
campo('res_reposo_dias', 'Días de reposo indicados', 'Resumen clínico',
      'numero', 'Resumen clínico')
campo('res_reposo_del', 'Reposo desde', 'Resumen clínico', 'fecha',
      'Resumen clínico')
campo('res_reposo_al', 'Reposo hasta', 'Resumen clínico', 'fecha',
      'Resumen clínico')

# ===========================================================================
# 2. CI PARA PROCEDIMIENTO EN CONSULTORIO  (NOM-004 numeral 10.1.1)
# ===========================================================================
# El consentimiento quirúrgico existe, y existen los de toxina y rellenos.
# Falta el de todo lo demás que él hace fuera de quirófano: láser, Morpheus8,
# endolifting, infiltración de cicatrices, bioestimuladores.
for cid in ('proc_nombre', 'proc_anestesia', 'diagnosticos', 'ci_beneficios',
            'ci_riesgos_particulares', 'ci_alternativas', 'ci_testigo1',
            'ci_testigo2', 'representante_nombre', 'representante_parentesco'):
    tambien(cid, 'CI de consultorio')

campo('cic_sesiones', 'Número de sesiones previstas', 'Consentimiento',
      'texto', 'CI de consultorio',
      pista='Sesión única · 3 sesiones con 4 semanas entre cada una',
      notas='Un procedimiento de consultorio suele ser una serie, y el '
            'resultado depende de completarla. Decirlo antes evita el reclamo '
            'de quien se quedó a la mitad.')
campo('cic_cuidados', 'Cuidados que la paciente acepta cumplir',
      'Consentimiento', 'parrafo', 'CI de consultorio',
      captura='Dictado',
      pista='Protector solar diario, no exponerse al sol, no aplicar…',
      notas='En consultorio el resultado depende más del cuidado en casa que '
            'en quirófano. Lo que se acepta por escrito se cumple más.')

# ===========================================================================
# 3. NOTA DE INTERCONSULTA  (NOM-004 numeral 6.3)
# ===========================================================================
# La norma pide: criterios diagnósticos, plan de estudios, sugerencias
# diagnósticas y de tratamiento. En este consultorio se usa para PEDIRLA —él
# refiere a internista, bariatra, cardiólogo—, así que el documento se redacta
# como solicitud y carga los elementos que la norma exige.
for cid in ('diagnosticos', 'estudios_resultados', 'app_cronicos',
            'app_medicamentos_actuales', 'app_alergicos', 'proc_nombre',
            'proc_fecha'):
    tambien(cid, 'Interconsulta')

campo('ic_especialidad', 'Especialidad a la que se solicita',
      'Interconsulta', 'texto', 'Interconsulta', obligatorio=True,
      pista='Medicina interna · Cardiología · Nutrición clínica',
      notas='NOM-004 6.3.')
campo('ic_medico', 'Médico a quien se dirige', 'Interconsulta', 'texto',
      'Interconsulta',
      notas='Opcional: si se deja vacío sale «A quien corresponda».')
campo('ic_motivo', 'Motivo de la interconsulta', 'Interconsulta', 'parrafo',
      'Interconsulta', obligatorio=True, captura='Dictado',
      notas='NOM-004 6.3: criterios diagnósticos. Qué se quiere resolver, no '
            'sólo a quién se manda.')
campo('ic_plan_estudios', 'Plan de estudios propuesto', 'Interconsulta',
      'parrafo', 'Interconsulta', captura='Dictado',
      notas='NOM-004 6.3.')
campo('ic_sugerencias', 'Sugerencias diagnósticas y de tratamiento',
      'Interconsulta', 'parrafo', 'Interconsulta', captura='Dictado',
      notas='NOM-004 6.3. Se llena al recibir la respuesta del especialista, '
            'o al emitirla si el interconsultado es él.')

# ===========================================================================
# 4. NOTA DE REFERENCIA Y TRASLADO  (NOM-004 numeral 6.4)
# ===========================================================================
# La norma pide: establecimiento que envía, establecimiento receptor, resumen
# clínico con motivo de envío, impresión diagnóstica y terapéutica empleada.
for cid in ('diagnosticos', 'evolucion_cuadro', 'sv_ta', 'sv_fc', 'sv_fr',
            'sv_temp', 'sv_sato2', 'app_alergicos', 'proc_nombre',
            'proc_fecha', 'urgencia_nombre', 'urgencia_telefono'):
    tambien(cid, 'Referencia y traslado')

campo('ref_establecimiento', 'Establecimiento receptor',
      'Referencia y traslado', 'texto', 'Referencia y traslado',
      obligatorio=True,
      pista='Hospital Ángeles Lomas · Urgencias',
      notas='NOM-004 6.4. El que envía ya sale del membrete.')
campo('ref_medico', 'Médico receptor', 'Referencia y traslado', 'texto',
      'Referencia y traslado')
campo('ref_motivo', 'Motivo del envío', 'Referencia y traslado', 'parrafo',
      'Referencia y traslado', obligatorio=True, captura='Dictado',
      notas='NOM-004 6.4.')
campo('ref_terapeutica', 'Terapéutica empleada antes del traslado',
      'Referencia y traslado', 'parrafo', 'Referencia y traslado',
      obligatorio=True, captura='Dictado',
      notas='NOM-004 6.4: «si la hubo». Qué se le puso, a qué hora y cuánto; '
            'quien recibe no puede repetir una dosis a ciegas.')
campo('ref_medio', 'Medio de traslado', 'Referencia y traslado', 'lista',
      'Referencia y traslado',
      opciones=['Ambulancia con médico', 'Ambulancia con paramédico',
                'Vehículo particular', 'Por sus propios medios'],
      captura='Casilla')
campo('ref_acompana', 'Persona que la acompaña', 'Referencia y traslado',
      'texto', 'Referencia y traslado')

# ===========================================================================
# 5. SERVICIOS AUXILIARES DE DIAGNÓSTICO Y TRATAMIENTO  (NOM-004 numeral 7.1)
# ===========================================================================
# Ya existen la solicitud de laboratorios y la de gabinete. Lo que falta es la
# genérica, y sobre todo PATOLOGÍA: lo que se extirpa se manda a estudio
# histopatológico, y hoy no había con qué mandarlo ni dónde asentar el
# resultado.
tambien('estudios_resultados', 'Servicios auxiliares')  # ya lo declaraba
for cid in ('diagnosticos', 'proc_nombre', 'proc_fecha'):
    tambien(cid, 'Servicios auxiliares')

campo('aux_tipo', 'Tipo de servicio auxiliar', 'Servicios auxiliares',
      'lista', 'Servicios auxiliares', obligatorio=True, captura='Casilla',
      opciones=['Estudio histopatológico', 'Citología', 'Cultivo y '
                'antibiograma', 'Inmunohistoquímica', 'Otro estudio de '
                'laboratorio', 'Otro estudio de gabinete', 'Servicio de '
                'tratamiento'],
      notas='NOM-004 7.1.')
campo('aux_estudio', 'Estudio solicitado', 'Servicios auxiliares', 'parrafo',
      'Servicios auxiliares', obligatorio=True,
      pista='Estudio histopatológico de pieza de dermolipectomía',
      notas='NOM-004 7.1: hay que decir qué se pide, no sólo mandar la '
            'muestra.')
campo('aux_muestra', 'Muestra o pieza enviada', 'Servicios auxiliares',
      'parrafo', 'Servicios auxiliares',
      pista='Pieza única de 32 × 14 cm, marcada con sutura en el extremo '
            'derecho, en formol al 10 %',
      notas='Cómo viene marcada y en qué está fijada. Una pieza sin '
            'orientación no se puede informar por lados.')
campo('aux_problema', 'Problema clínico en estudio', 'Servicios auxiliares',
      'parrafo', 'Servicios auxiliares', obligatorio=True, captura='Dictado',
      notas='NOM-004 7.1: el patólogo informa distinto si sabe qué se '
            'sospecha.')

# ===========================================================================
# 6. REGISTRO FOTOGRÁFICO CLÍNICO
# ===========================================================================
# El consentimiento de imagen ya existe. Lo que faltaba es el REGISTRO: qué se
# fotografió, en qué etapa y dónde quedó resguardado. Es lo que convierte una
# foto en parte del expediente y no en un archivo suelto en un teléfono.
# OJO CON LA ETIQUETA. «Registro fotográfico», a secas, ya la usa el
# Consentimiento de imagen, que no declara lista propia de campos y los saca de
# esa columna: cualquier campo nuevo marcado así se habría colado dentro del
# consentimiento que firma la paciente. El registro nuevo usa una etiqueta
# distinta, «Registro fotográfico clínico», y el consentimiento se queda como
# estaba. La prueba permanente vigila que no vuelva a crecer.
FOTO = 'Registro fotográfico clínico'
for cid in ('imagen_usos', 'imagen_revocacion_fecha', 'proc_nombre',
            'proc_fecha'):
    tambien(cid, FOTO)

campo('foto_etapa', 'Etapa del registro', 'Imagen', 'lista',
      FOTO, obligatorio=True, captura='Casilla',
      opciones=['Preoperatorio', 'Transoperatorio', 'Posoperatorio inmediato',
                'Seguimiento', 'Control a distancia'])
campo('foto_regiones', 'Regiones fotografiadas', 'Imagen', 'parrafo',
      FOTO, obligatorio=True,
      pista='Rostro en cinco proyecciones; cuello lateral derecho e izquierdo')
campo('foto_numero', 'Número de imágenes', 'Imagen', 'numero', FOTO)
campo('foto_resguardo', 'Dónde quedan resguardadas', 'Imagen', 'texto',
      FOTO, obligatorio=True,
      pista='Sistema B&A del consultorio, expediente de la paciente',
      notas='Una foto clínica fuera de un resguardo nombrado no es parte del '
            'expediente: es un archivo suelto.')
campo('foto_consentimiento', 'Consentimiento de imagen firmado', 'Imagen',
      'sino', FOTO, obligatorio=True, captura='Casilla',
      notas='Si es no, el registro se puede asentar pero la imagen no se usa '
            'para nada que no sea la atención de la propia paciente.')

# ===========================================================================
# 7. EGRESO VOLUNTARIO Y NEGATIVA A TRATAMIENTO  (NOM-004 numeral 10.2)
# ===========================================================================
for cid in ('diagnosticos', 'representante_nombre',
            'representante_parentesco', 'ci_testigo1', 'ci_testigo2'):
    tambien(cid, 'Egreso voluntario')

campo('egr_tipo', 'Qué se documenta', 'Egreso voluntario', 'lista',
      'Egreso voluntario', obligatorio=True, captura='Casilla',
      opciones=['Egreso voluntario, contra opinión médica',
                'Negativa a recibir un tratamiento indicado',
                'Negativa a realizarse un estudio indicado',
                'Abandono del seguimiento posoperatorio'],
      notas='NOM-004 10.2.')
campo('egr_indicado', 'Lo que se le indicó y no acepta', 'Egreso voluntario',
      'parrafo', 'Egreso voluntario', obligatorio=True, captura='Dictado',
      notas='Textual y concreto. «Se le indicó» sin decir qué no protege a '
            'nadie.')
campo('egr_riesgos', 'Riesgos que se le explicaron', 'Egreso voluntario',
      'parrafo', 'Egreso voluntario', obligatorio=True, captura='Dictado',
      notas='NOM-004 10.2: el documento vale por los riesgos que consta que '
            'se explicaron, no por la firma.')
campo('egr_motivo', 'Motivo que la paciente expresa', 'Egreso voluntario',
      'parrafo', 'Egreso voluntario', captura='Dictado',
      notas='En sus palabras. Puede ser el dato que explique todo lo demás.')
campo('egr_puerta_abierta', 'Se le ofrece reingresar o retomar',
      'Egreso voluntario', 'sino', 'Egreso voluntario', captura='Casilla',
      notas='Por omisión sí. Una negativa de hoy no cierra la puerta, y que '
            'conste por escrito es lo que hace que vuelvan.')

# ===========================================================================
# 8. NOTIFICACIÓN AL MINISTERIO PÚBLICO  (NOM-004 numeral 10.3)
# ===========================================================================
for cid in ('diagnosticos', 'ef_regional', 'proc_fecha'):
    tambien(cid, 'Ministerio Público')

campo('mp_agencia', 'Agencia del Ministerio Público', 'Ministerio Público',
      'texto', 'Ministerio Público', obligatorio=True,
      notas='NOM-004 10.3.')
campo('mp_hechos', 'Hechos que refiere la paciente', 'Ministerio Público',
      'parrafo', 'Ministerio Público', obligatorio=True, captura='Dictado',
      notas='Lo que ELLA refiere, entrecomillado si se puede. El médico no '
            'califica el hecho ni presume quién lo cometió: describe.')
campo('mp_lesiones', 'Lesiones encontradas', 'Ministerio Público', 'parrafo',
      'Ministerio Público', obligatorio=True, captura='Dictado',
      notas='Descripción física: sitio, forma, tamaño. Sin adjetivar la '
            'causa.')
campo('mp_atencion', 'Atención otorgada', 'Ministerio Público', 'parrafo',
      'Ministerio Público', obligatorio=True, captura='Dictado')
campo('mp_hora_aviso', 'Hora en que se dio aviso', 'Ministerio Público',
      'hora', 'Ministerio Público', obligatorio=True,
      notas='NOM-004 10.3: la notificación es inmediata, y la hora es parte '
            'de lo que se notifica.')
campo('mp_quien_recibe', 'Quién recibe el aviso', 'Ministerio Público',
      'texto', 'Ministerio Público',
      pista='Nombre y cargo de quien contestó')

# ===========================================================================
# 9. SOLICITUD DE ACCESO AL EXPEDIENTE  (NOM-004 numeral 5.5)
# ===========================================================================
campo('acc_solicitante', 'Nombre de quien solicita', 'Acceso al expediente',
      'texto', 'Acceso al expediente', obligatorio=True)
campo('acc_caracter', 'Carácter con que solicita', 'Acceso al expediente',
      'lista', 'Acceso al expediente', obligatorio=True, captura='Casilla',
      opciones=['La propia paciente', 'Representante legal',
                'Familiar en caso de incapacidad de la paciente',
                'Autoridad judicial', 'Autoridad administrativa',
                'Autoridad sanitaria'],
      notas='NOM-004 5.5: el expediente se entrega a la paciente, a su '
            'representante legal o a la autoridad. A nadie más, aunque '
            'insista y aunque sea de la familia.')
campo('acc_identificacion', 'Identificación con que se acredita',
      'Acceso al expediente', 'texto', 'Acceso al expediente',
      obligatorio=True,
      pista='INE · Poder notarial número… · Oficio número…',
      notas='Sin acreditación no se entrega. Es el renglón que protege a la '
            'paciente de que su expediente lo recoja otra persona.')
campo('acc_documentos', 'Qué se solicita', 'Acceso al expediente', 'parrafo',
      'Acceso al expediente', obligatorio=True,
      pista='Resumen clínico · Copia simple del expediente completo · '
            'Fotografías clínicas')
campo('acc_forma_entrega', 'Forma de entrega', 'Acceso al expediente',
      'lista', 'Acceso al expediente', captura='Casilla',
      opciones=['Resumen clínico impreso', 'Copia simple impresa',
                'Copia simple en medio digital', 'Consulta en el consultorio',
                'Pendiente de entrega'],
      notas='NOM-004 5.5: la vía ordinaria es el resumen clínico. La copia '
            'del expediente completo se entrega cuando procede.')
campo('acc_fecha_entrega', 'Fecha de entrega', 'Acceso al expediente',
      'fecha', 'Acceso al expediente')
campo('acc_recibe', 'Firma de recibido — nombre', 'Acceso al expediente',
      'texto', 'Acceso al expediente',
      notas='Quien recoge firma al calce. Sin acuse, la entrega no está '
            'documentada.')

# ===========================================================================
# EL CATÁLOGO DE TIPOS DE DOCUMENTO, AL DÍA
# ===========================================================================
NUEVOS_TIPOS = [
    'Nota de interconsulta',
    'Nota de referencia y traslado',
    'Registro fotográfico clínico',
    'Egreso voluntario y negativa',
    'Notificación al Ministerio Público',
    'Solicitud de acceso al expediente',
]
cat = e['catalogos']['tipo_documento']
antes_cat = len(cat)
for t in NUEVOS_TIPOS:
    if t not in cat:
        cat.append(t)
dt = P['doc_tipo']
for t in NUEVOS_TIPOS:
    if t not in dt['opciones']:
        dt['opciones'].append(t)

# ===========================================================================
# REDES DE SEGURIDAD
# ===========================================================================
# 1. El esquema nunca encoge. El piso es un número fijo, no «más que antes»:
#    al volver a correr la cadena sobre un esquema ya construido no se agrega
#    nada, y una red escrita como «creció» convertiría la repetición en error.
if len(e['campos']) < 204:
    raise SystemExit('el esquema encogió: %d campos' % len(e['campos']))
if len(MIOS) != 46:
    raise SystemExit('este archivo debe declarar 46 campos y declaró %d'
                     % len(MIOS))
if len(e['campos']) != len(set(c['id'] for c in e['campos'])):
    raise SystemExit('hay identificadores repetidos en el esquema')

# 2. Cada uno de los nueve formatos tiene con qué llenarse. Un formato
#    declarado y sin campos es una pantalla en blanco: ya pasó con la Escala de
#    Caprini al revés —campos sin documento— y el efecto es el mismo.
MINIMOS = {
    'Resumen clínico': 10, 'CI de consultorio': 10, 'Interconsulta': 10,
    'Referencia y traslado': 14, 'Servicios auxiliares': 7,
    'Registro fotográfico clínico': 8, 'Egreso voluntario': 9,
    'Ministerio Público': 8, 'Acceso al expediente': 7,
}
for formato, minimo in MINIMOS.items():
    cuantos = len([c for c in e['campos'] if formato in str(c['aparece'])])
    if cuantos < minimo:
        raise SystemExit('«%s» se queda con %d campos, esperaba al menos %d'
                         % (formato, cuantos, minimo))

# 3. El contenido mínimo que la NOM-004 le exige a cada uno, campo por campo.
#    Esta red es la que impide que un formato quede «hecho» sin servir: un
#    resumen clínico sin pronóstico no es un resumen clínico, y una referencia
#    sin la terapéutica empleada hace que quien recibe repita una dosis.
EXIGE = {
    'Resumen clínico': ['diagnosticos', 'pronostico', 'plan_tratamiento',
                        'evolucion_cuadro', 'estudios_resultados'],
    'CI de consultorio': ['ci_riesgos_particulares', 'ci_alternativas',
                          'ci_beneficios', 'ci_testigo1', 'ci_testigo2'],
    'Interconsulta': ['ic_motivo', 'ic_plan_estudios', 'ic_sugerencias',
                      'diagnosticos'],
    'Referencia y traslado': ['ref_establecimiento', 'ref_motivo',
                              'ref_terapeutica', 'diagnosticos'],
    'Servicios auxiliares': ['aux_estudio', 'aux_problema',
                             'estudios_resultados'],
    'Registro fotográfico clínico': ['foto_etapa', 'foto_regiones',
                                    'foto_resguardo', 'foto_consentimiento'],
    'Egreso voluntario': ['egr_indicado', 'egr_riesgos', 'ci_testigo1',
                          'ci_testigo2'],
    'Ministerio Público': ['mp_agencia', 'mp_hechos', 'mp_lesiones',
                           'mp_atencion', 'mp_hora_aviso'],
    'Acceso al expediente': ['acc_solicitante', 'acc_caracter',
                             'acc_identificacion', 'acc_documentos'],
}
for formato, exigidos in EXIGE.items():
    for cid in exigidos:
        if formato not in str(P[cid]['aparece']):
            raise SystemExit('«%s» tiene que llevar %s y no lo lleva'
                             % (formato, cid))

# 4. Los dos documentos que se van con testigos los llevan de verdad.
for formato in ('CI de consultorio', 'Egreso voluntario'):
    for t in ('ci_testigo1', 'ci_testigo2'):
        if formato not in P[t]['aparece']:
            raise SystemExit('«%s» sin %s' % (formato, t))

# 5. El catálogo y la lista del campo siguen diciendo lo mismo.
if sorted(set(dt['opciones'])) != sorted(set(cat)):
    faltan = set(cat) - set(dt['opciones'])
    sobran = set(dt['opciones']) - set(cat)
    raise SystemExit('catálogo y doc_tipo no coinciden: faltan %s, sobran %s'
                     % (sorted(faltan)[:3], sorted(sobran)[:3]))

# 6. Lo que ya estaba no se tocó: la Caprini sigue completa y el correo sigue
#    pidiéndose en la historia clínica.
if len(e.get('puntos_caprini') or {}) < 30:
    raise SystemExit('la tabla de Caprini se dañó')
if 'Historia clínica' not in P['paciente_correo']['aparece']:
    raise SystemExit('se perdió el correo de la historia clínica')

# 7. Ningún campo NUEVO se quedó sin decir en qué formato aparece. Se revisan
#    sólo los nuevos: en el esquema viejo hay campos de identificación que no
#    declaran formato y se arrastran desde el alta de paciente; corregirlos
#    aquí movería documentos que hoy imprimen bien.
for cid in MIOS:
    if not str(P[cid].get('aparece') or '').strip():
        raise SystemExit('el campo %s no aparece en ningún formato' % cid)

e['generado'] = datetime.date.today().isoformat()
sin = {k: v for k, v in e.items() if k not in ('version', 'generado')}
e['version'] = hashlib.sha256(
    json.dumps(sin, ensure_ascii=False, sort_keys=True).encode('utf-8')
).hexdigest()[:16]

with open(RUTA, 'w', encoding='utf-8') as f:
    json.dump(e, f, ensure_ascii=False, indent=1)

print('campos del esquema   %d -> %d (%d de este archivo)'
      % (ANTES, len(e['campos']), len(MIOS)))
print('tipo_documento       %d -> %d' % (antes_cat, len(cat)))
for formato in sorted(MINIMOS):
    print('   %-24s %d campos'
          % (formato,
             len([c for c in e['campos'] if formato in str(c['aparece'])])))
print('esquema              %s' % e['version'])
