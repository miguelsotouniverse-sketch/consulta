/* ===========================================================================
   LA COMBINADA DE CUERPO Y ROSTRO
   ===========================================================================

   Qué cuida esta prueba

   Una hoja que fusiona siete procedimientos falla de una sola manera: se
   contradice a sí misma. La paciente lee dos renglones que no pueden ser
   ciertos los dos, escoge el que le acomoda, y nadie se entera hasta la
   consulta. Así que esto revisa, una por una, las decisiones del médico del
   30-dic-2026 y los cuatro choques que hubo que resolver.

   1. Lo que él decidió: banda SÓLO en cuello y papada —nada amarrado sobre
      la frente ni la ceja, y por eso tampoco la venda de cabeza del lifting
      de ceja—, gel de silicón para TODAS las cicatrices, y sin montelukast
      porque los implantes se retiraron.
   2. Que el relajante muscular cuelgue de la pregunta del plano y que su
      texto hable de un implante que se SACÓ, no de uno que se colocó. Si se
      copia tal cual de la hoja de mastopexia, la paciente lee en su receta
      que trae un implante retromuscular que ya no tiene.
   3. Que el Clobesol salga con su tope de 7 días y su prohibición en los
      párpados: es un esteroide de potencia muy alta y ella trae los párpados
      operados.
   4. Que el protector solar diga día 15 en todas partes. Las hojas faciales
      lo mandan desde que cierra la herida y el láser lo prohíbe antes del
      día 15; si queda una sola frase sin la regla, manda la equivocada.
   5. Que siga siendo una hoja de contorno corporal: rivaroxabán sí, y la faja
      y el brasier con sus esquemas de siempre.
   6. Que al imprimir salga de verdad —hoja completa y receta repartida en
      pliegos, cada uno con su firma—, porque una receta cuyo pliego se
      desborda deja la firma en la hoja siguiente y la farmacia no la surte.

   Uso:  node fuentes/prueba_combinada_cuerpo_rostro.mjs [index.html]
   =========================================================================== */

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

const HTML = resolve(process.argv[2] || '../index.html');
const esquema = JSON.parse(dondeEste('campos.json'));
const catIND  = JSON.parse(dondeEste('indicaciones.json'));
const catREC  = JSON.parse(dondeEste('recetas.json'));
let constantes = {};
try { constantes = JSON.parse(dondeEste('constantes.json')); } catch(e){}
if (constantes.campos) constantes = constantes.campos;

let fallas = 0;
function revisa(nombre, bien, detalle){
  console.log((bien ? '✓ ' : '✗ ') + nombre + (bien ? '' : '   → ' + (detalle || '')));
  if (!bien) fallas++;
}

const ID = 'combinada_cuerpo_rostro';
const H = catIND.hojas.find(h => h.id === ID);
const P = catREC.plantillas.find(p => p.id === ID);
revisa('existe la hoja', !!H, '');
revisa('existe la plantilla de receta', !!P, '');
if (!H || !P){ process.exit(1); }

const texto = JSON.stringify(H);
const bajo = texto.toLowerCase();

/* ---------- 1. Las decisiones del médico ---------- */
revisa('no quedó ninguna venda de cabeza', bajo.indexOf('venda') < 0, '');
revisa('la banda se acota al cuello y al mentón',
  /cuello y bajo el mentón/.test(texto) && /no la suba sobre la frente/i.test(texto), '');
revisa('la banda dura 2 semanas y sólo en casa',
  /2 semanas/.test(texto) && /MIENTRAS ESTÁ EN CASA/.test(texto), '');
revisa('el silicón es gel y no lámina',
  bajo.indexOf('gel de silicón') >= 0 && bajo.indexOf('lámina de silicón') < 0, '');
revisa('el gel cubre todas las cicatrices, de la ceja al abdomen',
  /de la ceja al abdomen/.test(texto), '');
revisa('la hoja no menciona montelukast', bajo.indexOf('montelukast') < 0, '');
revisa('la receta no lleva montelukast',
  !P.medicamentos.some(m => /montelukast/i.test(m.nombre)), '');
revisa('la receta tampoco pregunta por implantes colocados',
  !P.preguntas.some(q => q.id === 'implante'), '');

/* ---------- 2. El relajante ---------- */
const cic = P.medicamentos.filter(m => /Ciclobenzaprina/.test(m.nombre));
revisa('hay un solo relajante muscular', cic.length === 1, cic.length + '');
revisa('el relajante cuelga del plano del implante retirado',
  cic.length === 1 && (cic[0].si || {}).retro === true,
  JSON.stringify(cic[0] && cic[0].si));
revisa('el texto del relajante habla de un implante que se SACÓ',
  cic.length === 1 && /sacar el implante/.test(cic[0].indicacion)
  && !/quedó por detrás del músculo/.test(cic[0].indicacion),
  (cic[0] || {}).indicacion);
const retro = P.preguntas.find(q => q.id === 'retro');
revisa('la pregunta del plano está redactada en pasado, para un retiro',
  !!retro && /retirado/.test(retro.etiqueta), retro && retro.etiqueta);

/* ---------- 3. El Clobesol ---------- */
const clo = P.medicamentos.filter(m => /Clobetasol/.test(m.nombre));
revisa('el Clobesol lleva su tope de 7 días y la prohibición en párpados',
  clo.length === 1 && /7 días/.test(clo[0].indicacion)
  && /párpados/.test(clo[0].indicacion), '');
revisa('la hoja repite el orden Clobesol → Cicaplast → vaselina',
  /Primero el Clobesol/.test(texto)
  && texto.indexOf('Cicaplast') > texto.indexOf('Clobesol'), '');
revisa('la hoja separa la INCISIÓN de la PIEL TRATADA',
  /no va ni Clobesol ni Cicaplast/.test(texto), '');

/* ---------- 4. El protector solar ---------- */
const soles = (texto.match(/FPS 50/g) || []).length;
revisa('cada mención del protector solar trae la regla del día 15',
  soles > 0 && !/protector FPS 50 durante 12 meses\./.test(texto),
  soles + ' menciones');
revisa('la hoja dice que la regla del láser manda sobre las demás',
  /manda sobre cualquier otra/.test(texto), '');
const sol = P.medicamentos.find(m => /Protector solar/.test(m.nombre));
revisa('la receta del protector solar también dice día 15',
  !!sol && /DÍA 15/.test(sol.indicacion), '');

/* ---------- 5. Sigue siendo contorno corporal ---------- */
revisa('la receta lleva rivaroxabán',
  P.medicamentos.some(m => /Rivaroxabán/.test(m.nombre)), '');
for (const obliga of ['Faja etapa 1', 'Brasier postquirúrgico', 'semiflexionada',
                      'ombligo', 'cabeza por debajo del corazón']){
  revisa('la hoja conserva «' + obliga + '»', texto.indexOf(obliga) >= 0, '');
}
revisa('no se coló ningún drenaje', bajo.indexOf('drenaje') < 0, '');

/* ---------- 6. La impresión ---------- */
const nav = await chromium.launch();
const pag = await nav.newPage({ viewport: { width: 816, height: 1056 } });
await pag.route('**/*', r => r.request().url().startsWith('file://') ? r.continue() : r.abort());
await pag.goto('file://' + HTML);

const hoja = await pag.evaluate(({ esquema, cat, constantes, id }) => {
  ESQUEMA = esquema; INDICACIONES = cat; CONSTANTES = constantes;
  TIPO = DOCUMENTOS.filter(d => d.id === 'indicaciones_alta')[0];
  HOJA = cat.hojas.filter(h => h.id === id)[0];
  VALORES = { expediente_folio:'P-PRUEBA', paciente_nombres:'Prueba',
              paciente_apellido_paterno:'De', paciente_apellido_materno:'Combinada',
              proc_fecha:'2026-12-30', indicaciones_hoja:id, ind_tubo:'si' };
  PENDIENTE_DICTADO = {}; FOLIO='P-PRUEBA'; DOC_ID='ffff'; CORREO='x@y.mx';
  armaImpresion();
  const i = document.getElementById('impresion');
  return { txt: i.innerText, garganta: i.innerText.indexOf('Molestia de garganta') >= 0 };
}, { esquema, cat: catIND, constantes, id: ID });

for (const obliga of ['La banda del cuello', 'Cuidado de la piel tratada con láser',
                      'Ojos, ceja y heridas de la cara', 'Su abdomen',
                      'Gel de silicón', 'DÍA 15', 'Signos de alarma']){
  revisa('impreso, sale «' + obliga + '»', hoja.txt.indexOf(obliga) >= 0, '');
}
revisa('impreso, con tubo sale la molestia de garganta', hoja.garganta, '');
revisa('impreso, no aparece la palabra venda', hoja.txt.toLowerCase().indexOf('venda') < 0, '');
revisa('impreso, el Kitoscell se explica una sola vez',
  (hoja.txt.match(/Kitoscell Q gel: a partir del día 3/g) || []).length === 1,
  (hoja.txt.match(/Kitoscell Q gel: a partir del día 3/g) || []).length + ' veces');

const sinTubo = await pag.evaluate(({ id }) => {
  VALORES['ind_tubo'] = 'no';
  armaImpresion();
  const i = document.getElementById('impresion');
  return i.innerText.indexOf('Molestia de garganta') >= 0;
}, { id: ID });
revisa('impreso, sin tubo NO sale la molestia de garganta', !sinTubo, '');

const rx = await pag.evaluate(({ cat, id }) => {
  RECETAS = cat;
  TIPO = DOCUMENTOS.filter(d => d.id === 'receta_post')[0];
  PLANTILLA = cat.plantillas.filter(p => p.id === id)[0];
  const s = { tubo:'si', peni:'no', sulfa:false, renal:false, isrs:false,
              sintram:false, retro:true, c24:false };
  VALORES = { expediente_folio:'P-PRUEBA', paciente_nombres:'Prueba',
              paciente_apellido_paterno:'De', paciente_apellido_materno:'Receta',
              proc_fecha:'2026-12-30', rx_plantilla:id,
              rx_plantilla_version:PLANTILLA.version,
              rx_renglones: renglonesDe(PLANTILLA, s) };
  (PLANTILLA.preguntas || []).forEach(function(q){
    VALORES['rx_' + q.id] = q.tipo === 'sino' ? 'si'
                          : q.tipo === 'lista' ? q.opciones[0][0]
                          : q.tipo === 'casilla' ? false : '';
  });
  PENDIENTE_DICTADO = {}; FOLIO='P-PRUEBA'; DOC_ID='ffff'; CORREO='x@y.mx';
  armaImpresion();
  const pl = [...document.getElementById('impresion').querySelectorAll('.receta')];
  return { pliegos: pl.length,
           firmas: pl.every(h => /[Ff]irma/.test(h.innerText)),
           steri: pl.filter(h => /Rivaroxabán/.test(h.innerText)).length,
           laser: pl.filter(h => /Clobetasol/.test(h.innerText)).length };
}, { cat: catREC, id: ID });

revisa('la receta se reparte en pliegos', rx.pliegos >= 4, rx.pliegos + '');
revisa('cada pliego de la receta lleva su firma', rx.firmas, '');
revisa('el rivaroxabán sale una sola vez', rx.steri === 1, rx.steri + '');
revisa('el Clobesol sale una sola vez', rx.laser === 1, rx.laser + '');

await nav.close();
console.log(fallas ? '\n' + fallas + ' fallas.' : '\nTodo en orden.');
process.exit(fallas ? 1 : 0);
