/* ============================================================
   PRUEBA PERMANENTE — LIPOESCULTURA DE CUELLO + BICHECTOMÍA

   Formato nuevo del 22-dic-2026. Antes de esto la bichectomía sólo existía
   como una PREGUNTA dentro de las recetas de facelift —decidía la
   clorhexidina y el texto del procedimiento— y la lipo de cuello no existía
   en ninguna forma.

   Lo que el médico decidió, y que esta prueba defiende renglón por renglón:

     · RECETA: la de implantes de pómulo tal cual, su plantilla de abordaje
       intraoral. Ocho renglones, SIN antihipertensivos —su regla es que las
       lipos no los llevan— y SIN rivaroxabán, que sólo da en contorno
       corporal.
     · SEDACIÓN AMBULATORIA: sin tubo no hay molestia posintubación, así que
       la hoja no lleva esa sección ni la receta el spray. Sí lleva la
       sección del día de la sedación.
     · FAJA 24 h los primeros 7 días y sólo para dormir del 8 al 21.
     · NO HAY SUTURA, dicho con esas palabras. La hoja no puede prometer
       ningún retiro de puntos: una paciente que espera que se los quiten y
       nadie se los quita llama preocupada, o se hurga la herida buscando
       hilos.
     · LA BOCA: clorhexidina y dieta blanda 14 días, porque la herida de las
       bolas de Bichat va por dentro.

   Y dos cosas del motor de reconocimiento:

     · QUE LA COMBINACIÓN GANE, escriba como escriba el procedimiento. Se
       reconoce por `requiere` de tres términos porque «lipoescultura» sola
       mide 13 y le ganaría: la paciente acabaría con la receta de contorno
       corporal, que lleva un anticoagulante.
     · QUE NO LE ROBE EL CASO A NADIE. Body360, Deep Plane y la lipo de
       cuerpo siguen proponiendo lo suyo.

   Las constantes del consultorio van inventadas y dentro de este archivo:
   no están en el repositorio, que es público.

   Uso: node prueba_lipo_cuello_bichat.mjs [index.html]
   ============================================================ */
import playwright from '/opt/npm-tools/node_modules/playwright/index.js';
const { chromium } = playwright;
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

function dondeEste(n){
  for (const s of [n, '../' + n, '/home/claude/' + n]){
    try { return readFileSync(resolve(s), 'utf8'); } catch (e) {}
  }
  throw new Error('No encuentro ' + n);
}
const HTML = resolve(process.argv[2] || 'index.html');
const esquema = JSON.parse(dondeEste('campos.json'));
const ind = JSON.parse(dondeEste('indicaciones.json'));
const rec = JSON.parse(dondeEste('recetas.json'));

const CONST = {
  medico_nombre: 'Dr. Ejemplo de Prueba',
  medico_especialidad: 'Cirugía Plástica',
  medico_cedula_prof: '0000000', medico_cedula_esp: '0000000',
  estab_nombre: 'Consultorio de prueba', estab_tipo: 'Consultorio',
  estab_domicilio: 'Calle de prueba 1', estab_licencia: 'SIN LICENCIA',
  seg_telefono: '55 0000 0000', seg_telefono_urgencias: '55 0000 0001',
  seg_whatsapp: '55 0000 0002', seg_horario: 'L-V 8-17',
};

const ID = 'lipo_cuello_bichat';
let fallas = 0;
function revisa(nombre, bien, detalle){
  console.log((bien ? '✓ ' : '✗ ') + nombre + (bien ? '' : '   → ' + (detalle || '')));
  if (!bien) fallas++;
}

/* ---------------- la receta ---------------- */
const RX = rec.plantillas.filter(p => p.id === ID)[0];
const POM = rec.plantillas.filter(p => p.id === 'implantes_pomulo')[0];
revisa('la receta existe', !!RX, '');
if (RX && POM){
  const mios = RX.medicamentos.map(m => m.nombre).sort();
  const suyos = POM.medicamentos.map(m => m.nombre).sort();
  revisa('ES la de implantes de pómulo, renglón por renglón',
    JSON.stringify(mios) === JSON.stringify(suyos),
    mios.filter(n => suyos.indexOf(n) < 0).join(' | ') || 'faltan renglones');
  revisa('lleva la clorhexidina del abordaje intraoral',
    mios.some(n => /Clorhexidina/.test(n)), '');
  revisa('SIN antihipertensivos: las lipos no los llevan',
    !mios.some(n => /Amlodipino|Metoprolol|Captopril/.test(n)), mios.join(' | '));
  revisa('SIN rivaroxabán, que es sólo de contorno corporal',
    !mios.some(n => /Rivaroxab/.test(n)), '');
  revisa('SIN el spray de garganta: fue sedación, no intubación',
    !mios.some(n => /encidamina|Vantal/.test(n)), '');
  revisa('pregunta las alergias y la función renal antes de armarse',
    ['peni', 'sulfa', 'renal'].every(q =>
      (RX.preguntas || []).some(x => x.id === q)),
    (RX.preguntas || []).map(q => q.id).join(', '));
  revisa('el procedimiento impreso nombra las dos cirugías',
    /[Ll]ipoescultura de cuello/.test(RX.procedimiento || '') &&
    /Bichat/.test(RX.procedimiento || ''), RX.procedimiento);
}

/* ---------------- la hoja ---------------- */
const H = ind.hojas.filter(h => h.id === ID)[0];
revisa('la hoja existe', !!H, '');
const t = JSON.stringify(H || {});
if (H){
  revisa('FAJA 24 h los 7 primeros días y sólo para dormir del 8 al 21',
    t.includes('las 24 horas durante los primeros 7 días') &&
    t.includes('Del día 8 al 21'), '');
  revisa('DICE EN VOZ ALTA QUE NO HAY PUNTOS QUE QUITAR',
    t.includes('NO llevan puntos de sutura') &&
    t.includes('No hay puntos que retirar'), '');
  revisa('y no promete ningún retiro de puntos',
    !/retiro de (los )?puntos|retirar los puntos/i.test(t), '');
  revisa('lleva la sección del día de la sedación',
    t.includes('llevó sedación') && t.includes('no se quede sola'), '');
  revisa('sin la sección de molestia posintubación',
    !/Molestia de garganta|bencidamina|Vantal|ronquera/i.test(t),
    'fue sedación: ese texto sobraría');
  revisa('PERO SÍ CONSERVA EL SIGNO DE ALARMA DE LA VÍA AÉREA',
    t.includes('aprieta la garganta'),
    'en una lipo de cuello es el que avisa de un hematoma comprimiendo');
  revisa('la boca: clorhexidina dos veces al día',
    t.includes('clorhexidina al 0.12 %'), '');
  revisa('la boca: dieta blanda 14 días',
    t.includes('Días 1 a 14: dieta blanda') &&
    t.includes('Desde el día 15'), '');
  revisa('la boca: nada de popote',
    t.includes('No use popote durante 14 días'), '');
  revisa('no habla de medicamentos que su receta no trae',
    !/amlodipino|metoprolol|captopril|baumanómetro/i.test(t),
    'es justo lo que le pasa hoy a la hoja de implantes de pómulo');
  revisa('cierra con la constancia que firma la paciente',
    (H.bloques || []).some(b => b.t === 'firmas' &&
      (b.x || []).indexOf('Paciente') >= 0), '');
}

/* ---------------- el motor de reconocimiento ---------------- */
const nav = await chromium.launch();
const pag = await nav.newPage({ viewport: { width: 1100, height: 900 } });
await pag.route('**/*', (r) =>
  r.request().url().startsWith('file://') ? r.continue() : r.abort());
await pag.goto('file://' + HTML);

const MIOS = [
  'Lipoescultura de cuello + bichectomía',
  'lipo de cuello y bichat',
  'Bichectomía + lipoescultura de cuello',
  'Lipoescultura de cuello, bichectomia y mentoplastia',
];
const AJENOS = {
  'Body360': 'body360',
  'Deep Plane Facelift': 'deep_plane',
  'Lipoescultura': 'lipoescultura',
  'Rinoplastia': 'rinoplastia',
};

const r = await pag.evaluate(({ esquema, rec, ind, MIOS, AJENOS, CONST }) => {
  ESQUEMA = esquema; CONSTANTES = CONST;
  RECETAS = rec; RECETAS_AL = Date.now();
  INDICACIONES = ind; INDICACIONES_AL = Date.now();
  FOLIO = 'P-1'; CORREO = 'x@y.mx'; PENDIENTE_DICTADO = {};
  PACIENTE = { Paciente: 'María Prueba', Paciente_ID: 'P-1' };
  EXPEDIENTE = { paciente: PACIENTE, documentos: [] };
  document.getElementById('portada').classList.add('oculto');
  document.getElementById('app').classList.remove('oculto');

  const out = { mios: {}, ajenos: {} };
  function propone(p){
    VALORES = { proc_nombre: p };
    TIPO = { id: 'receta_post', momento: 'post' };
    const x = plantillaSugerida(), h = hojaSugerida();
    return [h ? h.id : null, x ? x.id : null];
  }
  MIOS.forEach(p => { out.mios[p] = propone(p); });
  Object.keys(AJENOS).forEach(p => { out.ajenos[p] = propone(p); });

  /* y que la hoja se imprima */
  TIPO = DOCUMENTOS.filter(d => d.hoja)[0]; DOC_ID = '';
  HOJA = ind.hojas.filter(h => h.id === 'lipo_cuello_bichat')[0];
  VALORES = { expediente_folio: 'P-1', paciente_nombres: 'María',
              paciente_apellido_paterno: 'Prueba', doc_fecha: '2026-12-22',
              indicaciones_hoja: 'lipo_cuello_bichat' };
  try { armaImpresion(); out.papel = document.getElementById('impresion').innerText; }
  catch (e) { out.papel = 'ERROR: ' + e.message; }
  return out;
}, { esquema, rec, ind, MIOS, AJENOS, CONST });

for (const p of MIOS){
  const [h, x] = r.mios[p];
  revisa('«' + p + '» propone las dos suyas',
    h === ID && x === ID, 'hoja ' + h + ' · receta ' + x);
}
for (const p of Object.keys(AJENOS)){
  const [, x] = r.ajenos[p];
  revisa('«' + p + '» sigue proponiendo la suya, no la mía',
    x === AJENOS[p], String(x));
}

revisa('la hoja se imprime', !String(r.papel).startsWith('ERROR'),
  String(r.papel).slice(0, 140));
revisa('y el papel trae la faja, la boca y el «no hay puntos»',
  /los primeros 7 días/.test(r.papel) &&
  /clorhexidina/i.test(r.papel) &&
  /No hay puntos que retirar/.test(r.papel), '');

await nav.close();
console.log(fallas ? `\n${fallas} caso(s) mal`
  : '\nLa combinación tiene hoja y receta, gana por nombre sin robarle a ' +
    'nadie, y el papel dice lo que él decidió.');
process.exit(fallas ? 1 : 0);
