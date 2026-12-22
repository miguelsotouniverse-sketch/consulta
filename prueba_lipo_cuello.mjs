/* ============================================================
   PRUEBA PERMANENTE — LIPOESCULTURA DE CUELLO (CON O SIN BICHECTOMÍA)

   Formato nuevo del 22-dic-2026. Antes de esto la bichectomía sólo existía
   como una PREGUNTA dentro de las recetas de facelift —decidía la
   clorhexidina y el texto del procedimiento— y la lipo de cuello no existía
   en ninguna forma.

   LO QUE MOTIVA LA MITAD DE ESTA PRUEBA: la primera versión del formato
   cubría sólo la combinación, y «lipoescultura de cuello» a secas seguía
   cayendo en la receta de contorno corporal, que lleva RIVAROXABÁN 10 días.
   El médico lo corrigió el mismo día: «lipoescultura de cuello no lleva
   rivaroxabán». Un anticoagulante de más en una lipo de papada no se nota
   hasta que sangra.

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

     · QUE LA LIPO DE CUELLO SOLA GANE a «lipoescultura», que mide 13 y es
       la del cuerpo. Por eso los términos de `coincide` son todos más
       largos que eso.
     · QUE UNA LIPO DE CUERPO QUE INCLUYA EL CUELLO NO CAIGA AQUÍ. Ésa sí
       lleva rivaroxabán, y quitárselo es el error peligroso. Lo resuelve
       `excluye`, que index.html estrena con este formato: si el
       procedimiento nombra una zona del cuerpo —o una cirugía de mama, donde
       va montelukast—, esta plantilla se hace a un lado.
     · QUE NO LE ROBE EL CASO A NADIE MÁS. Body360, Deep Plane y la lipo de
       cuerpo siguen proponiendo lo suyo.

   Las constantes del consultorio van inventadas y dentro de este archivo:
   no están en el repositorio, que es público.

   Uso: node prueba_lipo_cuello.mjs [index.html]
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

const ID = 'lipo_cuello';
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
  const clor = RX.medicamentos.filter(m => /Clorhexidina/.test(m.nombre))[0];
  revisa('lleva la clorhexidina del abordaje intraoral', !!clor, '');
  revisa('PERO SÓLO SI HUBO BICHECTOMÍA',
    clor && JSON.stringify(clor.si) === JSON.stringify({ bichat: true }),
    'sin herida en la boca no hay nada que enjuagar');
  revisa('y nada más depende de esa pregunta',
    RX.medicamentos.filter(m => m.si && m.si.bichat !== undefined).length === 1,
    'el antibiótico y los analgésicos van en los dos casos');
  revisa('la receta pregunta por las bolas de Bichat, y es obligatoria',
    (RX.preguntas || []).some(q => q.id === 'bichat' && q.obligatoria), '');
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
  revisa('el procedimiento impreso cambia con la respuesta',
    /^Lipoescultura de cuello$/.test(RX.procedimiento || '') &&
    /Bichat/.test(RX.procedimientoBichat || ''),
    RX.procedimiento + ' | ' + RX.procedimientoBichat);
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
  revisa('la hoja pregunta por las bolas de Bichat, y es obligatoria',
    (H.preguntas || []).some(q => q.id === 'bichat' && q.obligatoria), '');
  revisa('la boca: clorhexidina dos veces al día',
    t.includes('clorhexidina al 0.12 %'), '');
  revisa('la boca: dieta blanda 14 días',
    t.includes('Días 1 a 14: dieta blanda') &&
    t.includes('Desde el día 15'), '');
  revisa('la boca: nada de popote',
    t.includes('No use popote durante 14 días'), '');
  /* Y, lo que importa: que NADA de eso le salga a una paciente que no tuvo
     bichectomía. Una hoja que le manda enjuagarse una herida que no tiene
     la deja preguntándose qué le hicieron. */
  const BOCA = ['clorhexidina', 'popote', 'bolas de bichat', 'dieta blanda',
                'dentro de la boca', 'cepíllese'];
  const sueltos = (H.bloques || []).filter(b => {
    const x = JSON.stringify(b.x || '').toLowerCase();
    return BOCA.some(k => x.includes(k)) &&
           JSON.stringify(b.si || null) !== JSON.stringify({ bichat: true });
  });
  revisa('TODO LO DE LA BOCA DEPENDE DE LA PREGUNTA',
    sueltos.length === 0,
    sueltos.map(b => JSON.stringify(b.x).slice(0, 70)).join(' // '));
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
  'Lipoescultura de cuello',
  'Lipoescultura de cuello + bichectomía',
  'lipo de cuello y bichat',
  'Bichectomía + lipoescultura de cuello',
  'Liposuccion de papada',
  'Lipoescultura submentoniana',
];
const AJENOS = {
  'Body360': 'body360',
  'Deep Plane Facelift': 'deep_plane',
  'Lipoescultura': 'lipoescultura',
  'Rinoplastia': 'rinoplastia',
  /* los que descalifica `excluye`: el cuerpo lleva rivaroxabán y la mama
     lleva montelukast, y esta plantilla no tiene ninguno de los dos */
  'Lipoescultura de cuello y abdomen': 'lipoescultura',
  'Lipoescultura de cuello, abdomen y espalda': 'lipoescultura',
  'Lipoescultura de cuello y mamoplastia de aumento': 'mamoplastia_aumento',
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
  HOJA = ind.hojas.filter(h => h.id === 'lipo_cuello')[0];
  const base = { expediente_folio: 'P-1', paciente_nombres: 'María',
                 paciente_apellido_paterno: 'Prueba', doc_fecha: '2026-12-22',
                 indicaciones_hoja: 'lipo_cuello' };
  ['si', 'no'].forEach(function(v){
    VALORES = Object.assign({}, base, { ind_bichat: v });
    try { armaImpresion();
      out['papel_' + v] = document.getElementById('impresion').innerText; }
    catch (e) { out['papel_' + v] = 'ERROR: ' + e.message; }
  });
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

revisa('la hoja se imprime con bichectomía',
  !String(r.papel_si).startsWith('ERROR'), String(r.papel_si).slice(0, 140));
revisa('la hoja se imprime sin bichectomía',
  !String(r.papel_no).startsWith('ERROR'), String(r.papel_no).slice(0, 140));

revisa('con bichectomía: faja, boca y «no hay puntos»',
  /los primeros 7 días/.test(r.papel_si) &&
  /clorhexidina/i.test(r.papel_si) &&
  /bolas de Bichat/.test(r.papel_si) &&
  /No hay puntos que retirar/.test(r.papel_si), '');

/* El papel de la lipo sola: mismo cuello, sin una sola palabra de la boca. */
revisa('SIN BICHECTOMÍA: NI UNA PALABRA DE LA BOCA EN EL PAPEL',
  !/clorhexidina/i.test(r.papel_no) &&
  !/popote/i.test(r.papel_no) &&
  !/dieta blanda/i.test(r.papel_no) &&
  !/bolas de Bichat/i.test(r.papel_no),
  'le estaría mandando curarse una herida que no tiene');
/* «No hay puntos que retirar» vive en la sección de la boca y se va con
   ella; lo que tiene que quedar es el del cuello, que es el que aplica. */
revisa('pero conserva la faja, el frío y el «no hay puntos» del cuello',
  /los primeros 7 días/.test(r.papel_no) &&
  /Frío local/.test(r.papel_no) &&
  /NO llevan puntos de sutura/.test(r.papel_no) &&
  /No hay puntos que quitar/.test(r.papel_no), '');
revisa('y el título del procedimiento cambia con la respuesta',
  /Lipoescultura de cuello y lipectomía de bolas de Bichat/.test(r.papel_si) &&
  !/bolas de Bichat/.test(r.papel_no), '');

await nav.close();
console.log(fallas ? `\n${fallas} caso(s) mal`
  : '\nLa combinación tiene hoja y receta, gana por nombre sin robarle a ' +
    'nadie, y el papel dice lo que él decidió.');
process.exit(fallas ? 1 : 0);
