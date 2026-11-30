/* ============================================================
   PRUEBA PERMANENTE — RECETA DE ABDOMINOPLASTIA Y DE CAMBIO DE IMPLANTES

   El 29-nov-2026 se armaron cinco hojas de indicaciones nuevas y dos se
   quedaron sin receta que proponerles. Lo que había en su lugar era peor que
   nada: a una abdominoplastia sola la aplicación le ofrecía la receta de la
   combinada de cuerpo, que lleva el relajante del pectoral y los signos de
   alarma de la mama. Y Body 500 y Tummy 360 no proponían ninguna, porque
   ninguna plantilla tenía esos nombres: se capturaba el procedimiento y la
   receta salía en blanco.

   Lo que esta prueba defiende:

     · QUE NINGÚN PROCEDIMIENTO PROPONGA LA RECETA DE OTRA CIRUGÍA. Que falte
       sugerencia se nota; que salga la equivocada, no. Es el caso grave.
     · QUE LA ABDOMINOPLASTIA NO LLEVE NADA DE MAMA: ni el relajante del
       pectoral, ni la pregunta del plano del implante, ni sus alarmas.
     · QUE SÍ LLEVE LO QUE SOSTIENE SU POSTOPERATORIO: los dos
       antihipertensivos con su rescate, el anticoagulante, el esteroide, y el
       aviso de sangrado que el anticoagulante obliga.
     · QUE EL CAMBIO DE IMPLANTES SIGA PREGUNTANDO EL PLANO. Él fijó que el
       relajante no se da por supuesto, se pregunta: en un recambio el plano
       puede no ser el de la cirugía anterior.
     · QUE LA EMBOLIA Y LA TROMBOSIS SIGAN EN LAS DOS. Un filtro por palabras
       ya borró una vez el renglón de la embolia pulmonar de una hoja.
     · QUE LAS DOS SE PUEDAN IMPRIMIR y salgan con su propio nombre, no con el
       de la cirugía de la que se copiaron.

   Uso: node prueba_recetas_abdomen_implantes.mjs [index.html]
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
const rec = JSON.parse(dondeEste('recetas.json'));
const ind = JSON.parse(dondeEste('indicaciones.json'));
let constantes = JSON.parse(dondeEste('constantes.json'));
if (constantes.campos) constantes = constantes.campos;

let fallas = 0;
function revisa(nombre, bien, detalle){
  console.log((bien ? '✓ ' : '✗ ') + nombre + (bien ? '' : '   → ' + (detalle || '')));
  if (!bien) fallas++;
}

const P = {}; rec.plantillas.forEach(p => P[p.id] = p);
const ABD = P['abdominoplastia'], IMP = P['cambio_implantes'];

revisa('la receta de abdominoplastia existe', !!ABD, '');
revisa('la de cambio o retiro de implantes también', !!IMP, '');

if (ABD && IMP){
  const medsA = ABD.medicamentos.map(m => m.nombre + ' ' + m.indicacion).join(' ');
  const medsI = IMP.medicamentos.map(m => m.nombre + ' ' + m.indicacion).join(' ');
  const alA = ABD.alarma.map(a => a.t).join(' ');
  const alI = IMP.alarma.map(a => a.t).join(' ');

  /* --- la abdominoplastia no arrastra nada de la mama --- */
  revisa('la abdominoplastia NO lleva el relajante del pectoral',
    !/Ciclobenzaprina/.test(medsA), 'es para el implante retromuscular');
  revisa('ni pregunta por el plano del implante',
    !ABD.preguntas.some(q => q.id === 'retro'), '');
  revisa('ni trae signos de alarma de la mama',
    !/(seno|mama|areola|pezón)/i.test(alA), alA.slice(0, 120));

  /* --- pero sí lleva lo suyo --- */
  for (const [farmaco, porque] of [
    ['Amlodipino', 'antihipertensivo de base'],
    ['Metoprolol', 'el segundo antihipertensivo'],
    ['Captopril', 'el rescate de presión'],
    ['Rivaroxabán', 'el anticoagulante del contorno corporal'],
    ['Dexametasona', 'el esteroide'],
    ['Clonazepam', 'el rescate de ansiedad']]){
    revisa('la abdominoplastia lleva ' + farmaco.toLowerCase() +
      ' (' + porque + ')', medsA.indexOf(farmaco) >= 0, '');
  }
  revisa('y avisa del sangrado que obliga el anticoagulante',
    /anticoagulante/.test(alA), '');
  revisa('la alarma del abdomen y el ombligo está',
    /ombligo/.test(alA), '');

  /* --- el cambio de implantes --- */
  revisa('el cambio de implantes SÍ pregunta el plano',
    IMP.preguntas.some(q => q.id === 'retro'),
    'él fijó que el relajante se pregunta, no se supone');
  const cic = IMP.medicamentos.filter(m => /Ciclobenzaprina/.test(m.nombre));
  revisa('y el relajante sigue atado a esa respuesta',
    cic.length === 1 && cic[0].si && cic[0].si.retro === true, '');
  revisa('la pregunta advierte que en un recambio el plano puede cambiar',
    /recambio/i.test((IMP.preguntas.filter(q => q.id === 'retro')[0] || {}).ayuda || ''), '');
  revisa('el cambio de implantes NO lleva anticoagulante',
    !/Rivaroxabán/.test(medsI), 'no es contorno corporal');
  revisa('ni signos de alarma del abdomen', !/ombligo/i.test(alI), '');
  revisa('trae los mismos renglones que mastopexia, que es la regla que él fijó',
    IMP.medicamentos.length === P['mastopexia'].medicamentos.length,
    IMP.medicamentos.length + ' vs ' + P['mastopexia'].medicamentos.length);

  /* --- lo que no se puede perder en ninguna de las dos --- */
  for (const [p, al] of [['abdominoplastia', alA], ['cambio de implantes', alI]]){
    revisa('la ' + p + ' conserva la alarma de embolia pulmonar',
      /tos con sangre/.test(al), 'un filtro por palabras ya la borró una vez');
    revisa('la ' + p + ' conserva la alarma de trombosis en la pantorrilla',
      /pantorrilla/.test(al), '');
    revisa('la ' + p + ' conserva la fiebre de 38 °C',
      /38/.test(al), '');
  }

  /* --- el antibiótico y la garganta siguen preguntando --- */
  for (const [p, obj] of [['abdominoplastia', ABD], ['cambio de implantes', IMP]]){
    const atb = obj.medicamentos.filter(m => m.hoja === 'antibiotico');
    revisa('la ' + p + ' sigue eligiendo antibiótico por la alergia a penicilina',
      atb.length === 2 && atb.every(m => m.si && m.si.peni), '');
    const van = obj.medicamentos.filter(m => /Bencidamina/.test(m.nombre));
    revisa('y el spray de garganta sigue atado a si hubo tubo',
      van.length === 1 && van[0].si && van[0].si.tubo === true, '');
  }
}

/* ============================================================
   NINGÚN PROCEDIMIENTO PROPONE LA RECETA DE OTRA CIRUGÍA
   ============================================================ */
const nav = await chromium.launch();
const pag = await nav.newPage();
await pag.route('**/*', (r) =>
  r.request().url().startsWith('file://') ? r.continue() : r.abort());
await pag.goto('file://' + HTML);

const CASOS = [
  ['Abdominoplastia',                    'abdominoplastia'],
  ['Abdominoplastía',                    'abdominoplastia'],
  ['Cambio de implantes mamarios',       'cambio_implantes'],
  ['Retiro de implantes',                'cambio_implantes'],
  ['Explante',                           'cambio_implantes'],
  ['Body 500',                           'body360'],
  ['Tummy 360',                          'body360'],
  ['Lipoescultura Body360',              'body360'],
  ['Mastopexia',                         'mastopexia'],
  ['Rinoplastia',                        'rinoplastia'],
  ['Otoplastia',                         'otoplastia'],
  ['Deep Plane Facelift',                'deep_plane'],
  /* La combinada SÍ se propone desde el 29-nov-2026: se reconoce por sus
     ingredientes —abdominoplastia Y mastopexia— y eso es más específico que
     cualquiera de sus partes, así que les gana. Antes callaba y había que
     escogerla a mano. */
  ['Abdominoplastia + lipoescultura + mastopexia con implantes',
   'cuerpo_combinada'],
];

const r = await pag.evaluate(async ({ esquema, rec, constantes, CASOS }) => {
  const out = { sug: [], papel: {} };
  ESQUEMA = esquema; CONSTANTES = constantes;
  RECETAS = rec; RECETAS_AL = Date.now();
  FOLIO = 'P-0142'; CORREO = 'x@y.mx'; PENDIENTE_DICTADO = {};
  PACIENTE = { Paciente: 'María Prueba', Paciente_ID: 'P-0142' };
  EXPEDIENTE = { paciente: PACIENTE, documentos: [] };

  for (const [proc] of CASOS){
    VALORES = { proc_nombre: proc };
    const p = plantillaSugerida();
    out.sug.push(p ? p.id : null);
  }

  /* las dos se imprimen y salen con su propio nombre */
  TIPO = DOCUMENTOS.filter(d => d.id === 'receta_post')[0];
  for (const id of ['abdominoplastia', 'cambio_implantes']){
    PLANTILLA = rec.plantillas.filter(p => p.id === id)[0];
    DOC_ID = '';
    VALORES = { expediente_folio:'P-0142', paciente_nombres:'María',
                paciente_apellido_paterno:'Prueba', paciente_sexo:'Femenino',
                paciente_edad:'42', doc_fecha:'2026-11-29',
                proc_nombre: PLANTILLA.procedimiento,
                rx_plantilla: id, rx_peni:'no', rx_sulfa:'no', rx_renal:'no',
                rx_tubo:'si', rx_retro:'si' };
    /* La receta se imprime de los renglones ya propuestos, no de la plantilla
       en crudo: es el mismo camino que recorre la pantalla. */
    VALORES['rx_renglones'] = renglonesDe(PLANTILLA, estadoReceta());
    out['renglones_' + id] = VALORES['rx_renglones'].length;
    try { armaImpresion(); out.papel[id] = document.getElementById('impresion').innerText; }
    catch (e) { out.papel[id] = 'ERROR: ' + e.message; }
  }
  return out;
}, { esquema, rec, constantes, CASOS });

CASOS.forEach(([proc, espera], i) => {
  const sale = r.sug[i];
  if (espera === null){
    revisa('«' + proc + '» no propone ninguna receta sola',
      sale === null, 'propone ' + sale);
  } else {
    revisa('«' + proc + '» propone la receta correcta',
      sale === espera, 'propone ' + sale + ' en vez de ' + espera);
  }
});
/* lo que nunca debe pasar, dicho aparte para que se vea en la salida */
const equivocadas = CASOS.filter(([p, e], i) =>
  r.sug[i] !== null && e !== null && r.sug[i] !== e);
revisa('NINGÚN PROCEDIMIENTO PROPONE LA RECETA DE OTRA CIRUGÍA',
  equivocadas.length === 0,
  equivocadas.map(([p]) => p).join(' / '));

revisa('la receta de abdominoplastia se imprime con sus renglones',
  !/^ERROR/.test(r.papel['abdominoplastia'] || 'ERROR') &&
  r['renglones_abdominoplastia'] > 10,
  (r.papel['abdominoplastia'] || '').slice(0, 90));
revisa('y sale con su propio nombre, sin arrastrar el de la mastopexia',
  /Abdominoplastia/i.test(r.papel['abdominoplastia'] || '') &&
  !/mastopexia/i.test(r.papel['abdominoplastia'] || ''),
  (r.papel['abdominoplastia'] || '').slice(0, 160));
revisa('y en el papel no aparece el relajante del pectoral',
  !/Ciclobenzaprina/i.test(r.papel['abdominoplastia'] || ''), '');
revisa('la del cambio de implantes se imprime con sus renglones',
  !/^ERROR/.test(r.papel['cambio_implantes'] || 'ERROR') &&
  r['renglones_cambio_implantes'] > 10,
  (r.papel['cambio_implantes'] || '').slice(0, 90));
revisa('y sale con su propio nombre, sin arrastrar el de la mastopexia',
  /implantes/i.test(r.papel['cambio_implantes'] || '') &&
  !/Mastopexia/i.test(r.papel['cambio_implantes'] || ''),
  (r.papel['cambio_implantes'] || '').slice(0, 160));
revisa('y con el plano retromuscular contestado sí trae el relajante',
  /Ciclobenzaprina/i.test(r.papel['cambio_implantes'] || ''), '');

/* cada hoja de indicaciones nueva tiene con qué recetar */
const hojas = {}; ind.hojas.forEach(h => hojas[h.id] = h);
for (const id of ['abdominoplastia', 'cambio_implantes']){
  revisa('la hoja de ' + id + ' y su receta existen juntas',
    !!hojas[id] && !!P[id], '');
}

await nav.close();
console.log(fallas ? `\n${fallas} caso(s) mal`
  : '\nLas dos recetas existen con lo suyo y sin lo ajeno, y ningún ' +
    'procedimiento propone la receta de otra cirugía.');
process.exit(fallas ? 1 : 0);
