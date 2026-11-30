/* ============================================================
   PRUEBA PERMANENTE — ESCALA DE CAPRINI Y NOTA INICIAL DE URGENCIA

   El 29-nov-2026, al cotejar la aplicación contra su propio diccionario,
   salió que la Escala de Caprini estaba CONSTRUIDA Y ERA INALCANZABLE: sus
   cuatro campos, los 35 reactivos con su puntaje, los cinco niveles de
   riesgo y la función que suma y deriva el nivel llevaban meses escritos, y
   no existía el documento que los abriera. La nota inicial de urgencia tenía
   sus ocho campos etiquetados y tampoco existía.

   Lo que esta prueba defiende:

     · QUE LAS DOS SE PUEDAN ABRIR. Un formato que existe en el diccionario y
       no en la lista de documentos no existe para quien está en consulta.
     · QUE EL PUNTAJE SE CALCULE SOLO y que el nivel de riesgo salga del
       puntaje, no del criterio del momento: 5 puntos no pueden ser «alto»
       un día y «muy alto» otro.
     · QUE NINGÚN REACTIVO MARCABLE VALGA CERO por no estar en la tabla.
       El 29-nov-2026 él confirmó los dos que faltaban: cirugía artroscópica
       (2 puntos) y artroplastia electiva (5). Sin ellos, una paciente
       operada de rodilla hace tres semanas sumaba 0 por ese antecedente.
     · QUE LAS DOSIS DE PROFILAXIS LLEGUEN AL PAPEL. Llevaban meses escritas
       y sólo salían en el recuadro de la pantalla: el documento decía el
       puntaje y el riesgo y callaba qué hacer con ellos.
     · QUE LA PROPUESTA NO PISE LO QUE EL MÉDICO ESCRIBIÓ A MANO.
     · QUE LA CAPRINI NO SE DICTE: son casillas, y una casilla dictada es una
       casilla mal marcada.
     · QUE LA URGENCIA LLEVE SIGNOS VITALES, evolución, diagnóstico y
       pronóstico, que es lo que la NOM-004 le pide a una nota de urgencias.

   Uso: node prueba_caprini_y_urgencia.mjs [index.html]
   ============================================================ */
import playwright from '/opt/npm-tools/node_modules/playwright/index.js';
const { chromium } = playwright;
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

function dondeEste(n){
  for (const s of [n, '../' + n, '/home/claude/' + n, '/mnt/user-data/outputs/' + n]){
    try { return readFileSync(resolve(s), 'utf8'); } catch(e){}
  }
  throw new Error('No encuentro ' + n);
}
const HTML = resolve(process.argv[2] || 'index.html');
const esquema = JSON.parse(dondeEste('campos.json'));
let constantes = JSON.parse(dondeEste('constantes.json'));
if (constantes.campos) constantes = constantes.campos;

let fallas = 0;
function revisa(nombre, bien, detalle){
  console.log((bien ? '✓ ' : '✗ ') + nombre + (bien ? '' : '   → ' + (detalle || '')));
  if (!bien) fallas++;
}

/* ---- el esquema ---- */
const P = {}; esquema.campos.forEach(c => P[c.id] = c);
revisa('la tabla de puntajes de Caprini sigue completa',
  Object.keys(esquema.puntos_caprini || {}).length >= 37,
  Object.keys(esquema.puntos_caprini || {}).length + ' reactivos');
revisa('la cirugía artroscópica vale 2 puntos',
  (esquema.puntos_caprini || {})['Cirugía artroscópica'] === 2, '');
revisa('la artroplastia electiva vale 5 puntos',
  (esquema.puntos_caprini || {})['Artroplastia electiva de cadera o rodilla'] === 5,
  '');
const marcables = (P['caprini_factores'] || {}).opciones || [];
const sinPuntaje = marcables.filter(o => !(o in (esquema.puntos_caprini || {})));
revisa('NINGÚN REACTIVO MARCABLE VALE CERO', sinPuntaje.length === 0,
  sinPuntaje.join(' / '));
revisa('los cinco niveles de riesgo siguen ahí',
  ((esquema.catalogos || {}).caprini_riesgo || []).length === 5, '');
revisa('el correo de la paciente ya se pide en la historia clínica',
  /Historia clínica/.test((P['paciente_correo'] || {}).aparece || ''),
  (P['paciente_correo'] || {}).aparece);
revisa('el catálogo de tipos de documento nombra la orden de internamiento',
  ((esquema.catalogos || {}).tipo_documento || []).indexOf('Orden de internamiento') >= 0, '');
revisa('y la constancia de acompañante',
  ((esquema.catalogos || {}).tipo_documento || []).indexOf('Constancia de acompañante') >= 0, '');
revisa('el catálogo y la lista del campo doc_tipo dicen lo mismo',
  JSON.stringify(((esquema.catalogos || {}).tipo_documento || []).slice().sort()) ===
  JSON.stringify(((P['doc_tipo'] || {}).opciones || []).slice().sort()), '');

const nav = await chromium.launch();
const pag = await nav.newPage();
await pag.route('**/*', (r) =>
  r.request().url().startsWith('file://') ? r.continue() : r.abort());
await pag.goto('file://' + HTML);

const r = await pag.evaluate(({ esquema, constantes }) => {
  const out = {};
  ESQUEMA = esquema; CONSTANTES = constantes;
  FOLIO = 'P-0142'; CORREO = 'x@y.mx'; PENDIENTE_DICTADO = {};
  PACIENTE = { Paciente: 'María Prueba', Paciente_ID: 'P-0142' };
  EXPEDIENTE = { paciente: PACIENTE, documentos: [] };

  const C = DOCUMENTOS.filter(d => d.id === 'caprini')[0];
  const U = DOCUMENTOS.filter(d => d.id === 'nota_urgencia')[0];
  out.existeCaprini = !!C; out.existeUrgencia = !!U;
  if (!C || !U) return out;
  out.capriniSinDictado = C.dictado === false;
  out.urgenciaDicta = U.dictado === true;

  /* --- la Caprini abre con sus campos --- */
  TIPO = C; VALORES = {}; DOC_ID = '';
  const suyos = camposDe(C).map(c => c.id);
  out.capriniCampos = suyos.length;
  out.capriniTraeLosCuatro = ['caprini_factores','caprini_total','caprini_riesgo',
    'caprini_profilaxis'].every(id => suyos.indexOf(id) >= 0);
  out.capriniTraeImc = suyos.indexOf('sv_imc') >= 0;

  /* --- el cálculo --- */
  VALORES = { expediente_folio:'P-0142' };
  pon('caprini_factores', 'Edad de 41 a 60 años · Venas varicosas');
  out.total2 = VALORES['caprini_total']; out.riesgo2 = VALORES['caprini_riesgo'];
  out.profilaxis2 = VALORES['caprini_profilaxis'];
  pon('caprini_factores',
      'Edad de 61 a 74 años · Cirugía mayor (más de 45 minutos)');
  out.totalMedio = VALORES['caprini_total']; out.riesgoMedio = VALORES['caprini_riesgo'];
  out.profilaxisMedio = VALORES['caprini_profilaxis'];

  /* el reactivo nuevo de 5 puntos, solo, ya es riesgo muy alto */
  VALORES = { expediente_folio:'P-0142' };
  pon('caprini_factores', 'Artroplastia electiva de cadera o rodilla');
  out.totalArtro = VALORES['caprini_total'];
  out.riesgoArtro = VALORES['caprini_riesgo'];

  /* lo que el médico escribe a mano no se pisa */
  VALORES = { expediente_folio:'P-0142',
              caprini_profilaxis:'Nada: la paciente ya está anticoagulada.' };
  pon('caprini_factores', 'Edad de 41 a 60 años · Venas varicosas');
  out.profilaxisAMano = VALORES['caprini_profilaxis'];

  VALORES = { expediente_folio:'P-0142' };
  pon('caprini_factores', 'Edad de 41 a 60 años');
  pon('caprini_factores', '');
  out.totalVacio = VALORES['caprini_total'];
  out.profilaxisVacio = VALORES['caprini_profilaxis'];

  /* --- la urgencia --- */
  TIPO = U; VALORES = {}; DOC_ID = '';
  const suyosU = camposDe(U).map(c => c.id);
  out.urgenciaCampos = suyosU.length;
  out.urgenciaSignos = ['sv_ta','sv_fc','sv_fr','sv_temp','sv_sato2']
    .every(id => suyosU.indexOf(id) >= 0);
  out.urgenciaClinico = ['evolucion_cuadro','diagnosticos','pronostico']
    .every(id => suyosU.indexOf(id) >= 0);

  /* --- el papel --- */
  VALORES = { expediente_folio:'P-0142', paciente_nombres:'María',
              paciente_apellido_paterno:'Prueba', paciente_sexo:'Femenino',
              doc_fecha:'2026-11-29', sv_ta:'120/80', sv_fc:'78',
              evolucion_cuadro:'Acude por dolor en zona operada.',
              diagnosticos:'Seroma en resolución.', pronostico:'Favorable.' };
  armaImpresion();
  out.papelUrgencia = document.getElementById('impresion').innerText;

  TIPO = C;
  VALORES = { expediente_folio:'P-0142', paciente_nombres:'María',
              paciente_apellido_paterno:'Prueba', doc_fecha:'2026-11-29',
              caprini_factores:'Edad de 41 a 60 años · Venas varicosas',
              caprini_total:'2', caprini_riesgo:'Moderado (2)',
              caprini_profilaxis:'Medias de compresión y deambulación temprana.' };
  armaImpresion();
  out.papelCaprini = document.getElementById('impresion').innerText;
  return out;
}, { esquema, constantes });

revisa('LA ESCALA DE CAPRINI YA SE PUEDE ABRIR', r.existeCaprini,
  'estaba construida y era inalcanzable');
revisa('la nota inicial de urgencia también', r.existeUrgencia, '');

if (r.existeCaprini && r.existeUrgencia){
  revisa('la Caprini no se dicta: son casillas', r.capriniSinDictado, '');
  revisa('la urgencia sí se dicta', r.urgenciaDicta, '');
  revisa('la Caprini abre con sus cuatro campos propios',
    r.capriniTraeLosCuatro, r.capriniCampos + ' campos');
  revisa('y con el IMC, que alimenta el reactivo de obesidad',
    r.capriniTraeImc, '');

  revisa('EL PUNTAJE SE CALCULA SOLO: 1 + 1 = 2',
    r.total2 === '2', String(r.total2));
  revisa('y el nivel sale del puntaje, no del criterio del momento',
    r.riesgo2 === 'Moderado (2)', String(r.riesgo2));
  revisa('con reactivos de 2 puntos, 2 + 2 = 4',
    r.totalMedio === '4', String(r.totalMedio));
  revisa('y 4 puntos es riesgo alto', r.riesgoMedio === 'Alto (3-4)',
    String(r.riesgoMedio));
  revisa('sin factores marcados no queda un puntaje colgado',
    r.totalVacio === undefined, String(r.totalVacio));

  revisa('el reactivo nuevo de 5 puntos cuenta solo',
    r.totalArtro === '5', String(r.totalArtro));
  revisa('y por sí solo ya es riesgo muy alto',
    r.riesgoArtro === 'Muy alto (5-6)', String(r.riesgoArtro));

  revisa('LA PROFILAXIS SE PROPONE SOLA, para que llegue al papel',
    /compresión neumática/i.test(r.profilaxis2 || ''),
    String(r.profilaxis2));
  revisa('y cambia con el nivel de riesgo',
    /nadroparina|enoxaparina/i.test(r.profilaxisMedio || ''),
    String(r.profilaxisMedio));
  revisa('PERO NO PISA LO QUE EL MÉDICO ESCRIBIÓ A MANO',
    r.profilaxisAMano === 'Nada: la paciente ya está anticoagulada.',
    String(r.profilaxisAMano));
  revisa('y al desmarcar todo no queda una conducta huérfana',
    r.profilaxisVacio === undefined, String(r.profilaxisVacio));

  revisa('la urgencia lleva los cinco signos vitales', r.urgenciaSignos, '');
  revisa('y evolución, diagnóstico y pronóstico', r.urgenciaClinico, '');
  revisa('la nota de urgencia impresa trae lo capturado',
    /120\/80/.test(r.papelUrgencia || '') &&
    /Seroma/.test(r.papelUrgencia || ''), '');
  revisa('la Caprini impresa trae el puntaje y el nivel',
    /Venas varicosas/.test(r.papelCaprini || '') &&
    /Moderado/.test(r.papelCaprini || ''), '');
  revisa('y la profilaxis indicada',
    /compresión/i.test(r.papelCaprini || ''), '');
}

await nav.close();
console.log(fallas ? `\n${fallas} caso(s) mal`
  : '\nCaprini se abre y se calcula sola; la nota de urgencia existe con sus ' +
    'signos vitales y su cierre clínico.');
process.exit(fallas ? 1 : 0);
