/* ============================================================
   PRUEBA PERMANENTE — QUÉ HOJA Y QUÉ RECETA SE PROPONEN

   Ésta es la red que no existía, y por eso un error vivió meses sin que
   nadie lo viera desde adentro de la aplicación:

     «ENDOLIFTING FACIAL» PROPONÍA LA HOJA Y LA RECETA DEL DEEP PLANE.

   La de Deep Plane reconoce «lifting facial», y esa cadena está dentro de
   «endo-LIFTING FACIAL». Las de endolifting tenían su lista de
   reconocimiento vacía, así que ni siquiera competían. A una paciente
   ambulatoria de endolifting se le proponía la hoja del facelift completo
   —malla hemostática, noche en clínica, faja facial de 3 semanas, dieta de
   14 días para la glándula submandibular— y una receta de dieciocho
   medicamentos con dos antihipertensivos, en vez de la suya de tres.

   Y dos más de la misma familia: «Deep Plane + láser CO₂» proponía la del
   facelift solo, sin el valaciclovir ni el Clobesol; y el subíndice ₂ de
   «CO₂» —que no es un acento y no lo quita la normalización— hacía que esa
   escritura no encontrara nada.

   Lo que esta prueba defiende, procedimiento por procedimiento:

     · QUE NINGUNO PROPONGA LA HOJA O LA RECETA DE OTRA CIRUGÍA. Que falte
       sugerencia se nota; que salga la equivocada, no. Ése es el caso grave.
     · QUE GANE LA MÁS ESPECÍFICA: la combinada le gana a cada una de sus
       partes, y la de endolifting le gana a la que sólo reconoce «lifting».
     · QUE UNA COMBINADA NUNCA SE DISPARE CON UNA DE SUS PARTES SOLA.
     · QUE «CO₂» Y «CO2» SE RECONOZCAN IGUAL.
     · QUE LA FAJA, LAS PREOPERATORIAS, LOS LABORATORIOS Y VITALIA NO SE
       PROPONGAN NUNCA: no son procedimientos.

   Corre contra index.html de verdad, no contra una copia de la regla: si
   alguien cambia la forma de escoger en la aplicación, esto se entera.

   Uso: node prueba_reconocimiento.mjs [index.html]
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
const ind = JSON.parse(dondeEste('indicaciones.json'));
const rec = JSON.parse(dondeEste('recetas.json'));
let constantes = JSON.parse(dondeEste('constantes.json'));
if (constantes.campos) constantes = constantes.campos;

let fallas = 0;
function revisa(nombre, bien, detalle){
  console.log((bien ? '✓ ' : '✗ ') + nombre + (bien ? '' : '   → ' + (detalle || '')));
  if (!bien) fallas++;
}

/* [procedimiento tal como se teclea, hoja que debe salir, receta que debe salir] */
const CASOS = [
  ['Deep Plane Facelift',                      'deep_plane',        'deep_plane'],
  ['Deep Plane Facelift completo + láser CO₂', 'deep_plane_co2',    'deep_plane_co2'],
  ['Deep plane + CO2',                         'deep_plane_co2',    'deep_plane_co2'],
  ['Deep Plane de cuello + blefaroplastia',    'facial_combinada',  'facial_combinada'],
  ['Endolifting facial',                       'endolift_facial',   'endolift'],
  ['Endolift facial',                          'endolift_facial',   'endolift'],
  ['Endolifting corporal',                     'endolift_corporal', 'endolift'],
  ['Láser eCO₂',                               'eco2',              'eco2'],
  ['Láser eCO2',                               'eco2',              'eco2'],
  ['Rinoplastia',                              'rinoplastia',       'rinoplastia'],
  ['Rinoplastia + blefaroplastia',             'rino_blefaro',      'rino_blefaro'],
  ['Blefaroplastia',                           'blefaroplastia',    'blefaroplastia'],
  ['Lipoescultura Body360',                    'lipoescultura',     'body360'],
  ['Lipoescultura + RibXcar',                  'body360_ribxcar',   'body360_ribxcar'],
  ['Lipoescultura de espalda',                 'lipoescultura_sola', 'lipoescultura'],
  ['Lipoescultura + rinoplastia',              'lipo_rino',         'lipo_rino'],
  ['Endolifting facial + láser CO2',           'endolift_co2',      'endolift_co2'],
  ['RibXcar',                                  'ribxcar',           'ribxcar'],
  ['Body 500',                                 'body500',           'body360'],
  ['Tummy 360',                                'tummy360',          'body360'],
  ['Abdominoplastia',                          'abdominoplastia',   'abdominoplastia'],
  ['Abdominoplastia + lipoescultura + mastopexia con implantes',
                                               'cuerpo_combinada',  'cuerpo_combinada'],
  ['Mastopexia',                               'mastopexia',        'mastopexia'],
  ['Cambio de implantes',                      'cambio_implantes',  'cambio_implantes'],
  ['Mamoplastia de aumento',                   'mamoplastia_aumento', 'mamoplastia_aumento'],
  ['Reducción mamaria',                        'reduccion_mamaria', 'reduccion_mamaria'],
  ['Lipotransferencia a glúteos',              'lipotransferencia_gluteos', 'body360'],
  ['Otoplastia',                               'otoplastia',        'otoplastia'],
  ['Morpheus8',                                'morpheus8',         'morpheus8'],
  ['Nanofat',                                  'nanofat',           'nanofat'],
  ['Lifting de ceja',                          'lifting_ceja',      'lifting_ceja'],
  ['Mentoplastía',                             'mentoplastia',      'mentoplastia'],
  ['Aloplastía',                               'aloplastia',        'aloplastia'],
  ['Implantes de pómulo',                      'implantes_pomulo',  'implantes_pomulo'],
  ['Cellfina',                                 'cellfina',          'cellfina'],
  ['Infiltración de cicatrices',               'infiltracion_cicatrices', null],
  ['Fibrosis Big',                             'infiltracion_cicatrices', null],
];

/* Las que no son procedimientos: nunca deben salir propuestas por nada. */
const NO_PROPONEN = ['faja', 'preoperatorias', 'laboratorios', 'vitalia'];
/* La receta preoperatoria tampoco reconoce procedimientos, y es a propósito:
   vive en su propio documento y se escoge a mano. Si se propusiera por
   nombre, un «Deep Plane» capturado tendría dos candidatas —la de alta y
   ésta— y la aplicación, al empatar, no propondría ninguna. */
const SIN_RECONOCER = ['preoperatoria'];

const nav = await chromium.launch();
const pag = await nav.newPage();
await pag.route('**/*', (r) =>
  r.request().url().startsWith('file://') ? r.continue() : r.abort());
await pag.goto('file://' + HTML);

const r = await pag.evaluate(({ esquema, ind, rec, constantes, CASOS }) => {
  const out = { hojas: [], recetas: [], plano: {} };
  ESQUEMA = esquema; CONSTANTES = constantes;
  INDICACIONES = ind; INDICACIONES_AL = Date.now();
  RECETAS = rec; RECETAS_AL = Date.now();
  FOLIO = 'P-0142';
  for (const [proc] of CASOS){
    VALORES = { proc_nombre: proc };
    const h = hojaSugerida();
    const p = plantillaSugerida();
    out.hojas.push(h ? h.id : null);
    out.recetas.push(p ? p.id : null);
  }
  out.plano['CO₂'] = plano_('Láser CO₂');
  out.plano['CO2'] = plano_('Láser CO2');
  out.plano['acentos'] = plano_('Mentoplastía Ácida');
  VALORES = {};
  out.sinProcedimiento = [hojaSugerida(), plantillaSugerida()]
    .every(x => x === null);
  return out;
}, { esquema, ind, rec, constantes, CASOS });

let hojasMal = [], recetasMal = [];
CASOS.forEach(([proc, hojaOk, recetaOk], i) => {
  const h = r.hojas[i], p = r.recetas[i];
  revisa('«' + proc + '» → hoja ' + (hojaOk || 'ninguna'),
    h === hojaOk, 'propone ' + h);
  revisa('«' + proc + '» → receta ' + (recetaOk || 'ninguna'),
    p === recetaOk, 'propone ' + p);
  if (h !== null && hojaOk !== null && h !== hojaOk) hojasMal.push(proc + ' → ' + h);
  if (p !== null && recetaOk !== null && p !== recetaOk) recetasMal.push(proc + ' → ' + p);
  if (h !== null && hojaOk === null) hojasMal.push(proc + ' → ' + h);
  if (p !== null && recetaOk === null) recetasMal.push(proc + ' → ' + p);
});

revisa('NINGÚN PROCEDIMIENTO PROPONE LA HOJA DE OTRA CIRUGÍA',
  hojasMal.length === 0, hojasMal.join(' / '));
revisa('NINGÚN PROCEDIMIENTO PROPONE LA RECETA DE OTRA CIRUGÍA',
  recetasMal.length === 0, recetasMal.join(' / '));

/* el caso que originó todo esto, dicho con su nombre */
const iEndo = CASOS.findIndex(c => c[0] === 'Endolifting facial');
revisa('EL ENDOLIFTING YA NO RECIBE LA HOJA DEL FACELIFT',
  r.hojas[iEndo] === 'endolift_facial',
  'propone ' + r.hojas[iEndo]);
revisa('NI LA RECETA DEL FACELIFT',
  r.recetas[iEndo] === 'endolift',
  'una receta de 18 medicamentos para un procedimiento ambulatorio');

/* el subíndice */
revisa('«CO₂» y «CO2» se leen igual', r.plano['CO₂'] === r.plano['CO2'],
  r.plano['CO₂'] + ' contra ' + r.plano['CO2']);
revisa('y los acentos siguen quitándose', r.plano['acentos'] === 'mentoplastia acida',
  r.plano['acentos']);

/* lo que no es procedimiento */
const propuestas = new Set(r.hojas.filter(Boolean));
for (const id of NO_PROPONEN){
  revisa('«' + id + '» no se propone nunca: no es un procedimiento',
    !propuestas.has(id), '');
}
revisa('sin procedimiento capturado no se propone nada',
  r.sinProcedimiento, '');

/* y que nadie se quede mudo por descuido */
const mudasH = ind.hojas.filter(h => NO_PROPONEN.indexOf(h.id) < 0 &&
  !(h.coincide || []).length && !(h.requiere || []).length).map(h => h.id);
revisa('ninguna hoja de procedimiento se quedó sin reconocer nada',
  mudasH.length === 0, mudasH.join(', '));
const mudasR = rec.plantillas.filter(p => SIN_RECONOCER.indexOf(p.id) < 0 &&
  !(p.coincide || []).length && !(p.requiere || []).length).map(p => p.id);
revisa('ninguna receta se quedó sin reconocer nada',
  mudasR.length === 0, mudasR.join(', '));

await nav.close();
console.log(fallas ? `\n${fallas} caso(s) mal`
  : `\n${CASOS.length} procedimientos: cada uno encuentra lo suyo y ninguno ` +
    'recibe lo de otra cirugía.');
process.exit(fallas ? 1 : 0);
