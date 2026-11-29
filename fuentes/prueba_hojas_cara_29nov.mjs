/* ============================================================
   PRUEBA PERMANENTE — LIFTING DE CEJA E IMPLANTES FACIALES

   Cuatro hojas del 29-nov-2026: lifting de ceja y tercio superior,
   mentoplastía, aloplastía e implantes de pómulo.

   Las cuatro se armaron copiando una hoja suya ya aprobada y reescribiendo
   lo que pertenecía a la otra cirugía. Ahí está el riesgo que esta prueba
   vigila: que se quede dentro algo de la hoja de origen que aquí sería
   falso, o que al quitarlo se vaya por delante algo que hacía falta.

   Lo que defiende:

     · QUE EL LIFTING DE CEJA NO ARRASTRE EL FACELIFT. Sin malla hemostática
       —él dijo que no lleva—, sin la noche en la clínica —dijo ambulatoria—,
       sin drenajes, sin la dieta de 14 días para la glándula submandibular
       —una restricción seria para una glándula que aquí no se toca—, y sin
       la faja facial ni el drenaje linfático, que el 29-nov-2026 descartó
       para este procedimiento.
     · QUE SÍ CONSERVE LO QUE ÉL CONFIRMÓ: el vendaje y el lavado de cabello
       al día 8, iguales a los de su Deep Plane.
     · QUE SUS CITAS SEAN LAS QUE ÉL FIJÓ: puntos al día 7 y revisión al mes.
     · QUE LAS DE IMPLANTES NO HABLEN DE NARIZ. Una paciente de mentón a la
       que le indican no sonarse la nariz y no apoyar los anteojos deja de
       creerle al resto de la hoja.
     · QUE LOS CUIDADOS DE BOCA ESTÉN SÓLO EN LA DE PÓMULO, que es la única
       con abordaje intraoral, con sus 14 días de dieta blanda y su enjuague
       de clorhexidina al 0.12 %.
     · QUE MENTOPLASTÍA Y ALOPLASTÍA SEAN GEMELAS EXACTAS: mismo abordaje,
       mismos cuidados, distinto nombre.
     · QUE SOBREVIVAN LOS SIGNOS DE ALARMA, incluido «dolor en el pecho»: un
       filtro por palabras ya borró una vez el renglón de la embolia pulmonar
       de otra hoja por contener esa palabra.

   Uso: node prueba_hojas_cara_29nov.mjs [index.html]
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
let constantes = JSON.parse(dondeEste('constantes.json'));
if (constantes.campos) constantes = constantes.campos;

let fallas = 0;
function revisa(nombre, bien, detalle){
  console.log((bien ? '✓ ' : '✗ ') + nombre + (bien ? '' : '   → ' + (detalle || '')));
  if (!bien) fallas++;
}

const H = {}; ind.hojas.forEach(h => H[h.id] = h);
const NUEVAS = ['lifting_ceja', 'mentoplastia', 'aloplastia',
                'implantes_pomulo'];

revisa('el catálogo llega a 34 hojas', ind.hojas.length === 34,
  String(ind.hojas.length));
for (const id of NUEVAS) revisa('existe la hoja «' + id + '»', !!H[id], '');

/* ---------------- el lifting de ceja ---------------- */
const L = JSON.stringify(H['lifting_ceja'] || {});
for (const [sobra, porque] of [
  ['malla hemostática', 'él dijo que no lleva'],
  ['glándula submandibular', 'esa glándula no se toca en un lifting de ceja'],
  ['primera noche en la clínica', 'él dijo ambulatoria'],
  ['Drenajes: si se le colocaron', 'es ambulatoria y sin drenajes'],
  ['detrás de la oreja', 'las incisiones son del cuero cabelludo'],
  ['Faja facial', 'él dijo que aquí no lleva faja facial'],
  ['Drenaje linfático', 'él dijo que aquí no manda linfático']]){
  revisa('el lifting de ceja no arrastra «' + sobra + '»',
    L.toLowerCase().indexOf(sobra.toLowerCase()) < 0, porque);
}
revisa('EL VENDAJE Y EL LAVADO DE CABELLO SON LOS DE SU DEEP PLANE',
  /Mientras traiga la venda/.test(L) &&
  /El baño completo y el lavado de cabello empiezan el día 8/.test(L),
  'es lo único que él confirmó de esta hoja');
const citas = (H['lifting_ceja'].bloques || [])
  .filter(b => b.t === 'citas').flatMap(b => b.x);
revisa('sus citas son las que él fijó: puntos al día 7 y revisión al mes',
  citas.length === 2 && citas[0].cita === 'Día 7' && citas[1].cita === 'Mes 1',
  JSON.stringify(citas));
revisa('y dice que es ambulatoria', /procedimiento ambulatorio/.test(L), '');
revisa('y la compresión termina al retirarse la venda, sin faja después',
  !/faja/i.test(L), 'quedó una mención de faja');
revisa('la dieta de 14 días de la glándula se fue completa',
  !/dieta es parte del tratamiento/.test(L), '');
revisa('pero el alivio de la garganta se quedó, sin la restricción que '
  + 'dependía de esa dieta',
  /Lo frío alivia/.test(L) && !/los prohíbe durante 14 días/.test(L), '');

/* ---------------- los tres implantes ---------------- */
for (const id of ['mentoplastia', 'aloplastia', 'implantes_pomulo']){
  const t = JSON.stringify(H[id] || {});
  for (const sobra of ['férula', 'bigotera', 'fosas nasales', 'sonarse',
                       'columela', 'anteojos', 'olfato']){
    revisa('«' + id + '» no habla de «' + sobra + '»',
      t.toLowerCase().indexOf(sobra.toLowerCase()) < 0,
      'es de la hoja de rinoplastia');
  }
  revisa('«' + id + '» avisa de no presionar el implante',
    /no presione/i.test(t), '');
  revisa('«' + id + '» vigila que el implante no se mueva',
    /se sienta movido/i.test(t), '');
  revisa('«' + id + '» conserva los dos medicamentos para la presión',
    /amlodipino/.test(t) && /metoprolol/.test(t), '');
  revisa('«' + id + '» conserva «dolor en el pecho»',
    /dolor en el pecho/i.test(t),
    'un filtro por palabras ya borró este renglón de otra hoja');
}

/* la boca, sólo donde va */
for (const id of ['mentoplastia', 'aloplastia']){
  revisa('«' + id + '» NO lleva cuidados de boca (es extraoral)',
    !/clorhexidina/i.test(JSON.stringify(H[id] || {})), '');
}
const P = JSON.stringify(H['implantes_pomulo'] || {});
revisa('la de pómulo SÍ lleva cuidados de boca (es intraoral)',
  /clorhexidina/i.test(P), '');
revisa('  con el enjuague al 0.12 % que él indicó', /0\.12/.test(P), '');
revisa('  y la dieta blanda de 14 días', /14 DÍAS/.test(P), '');
revisa('  y la advertencia del popote', /popote/.test(P), '');

/* gemelas */
const a = JSON.stringify(H['mentoplastia'].bloques)
  .replace('Mentoplastía con implante (abordaje extraoral)', 'X');
const b = JSON.stringify(H['aloplastia'].bloques)
  .replace('Aloplastía facial con implante (abordaje extraoral)', 'X');
revisa('MENTOPLASTÍA Y ALOPLASTÍA SON GEMELAS EXACTAS', a === b,
  'mismo abordaje y mismos cuidados: si difieren, fue sin querer');

/* de usted */
for (const id of NUEVAS){
  const t = JSON.stringify(H[id] || {});
  const tus = t.match(/\b(tienes|puedes|debes|tu cita|tus citas)\b/gi);
  revisa('«' + id + '» está escrita de usted', !tus, (tus || []).join(', '));
}

/* nadie le roba la sugerencia a nadie */
function plano(t){
  return String(t || '').toLowerCase().normalize('NFD')
    .replace(/[̀-ͯ]/g, '').trim();
}
const CASOS = [
  ['Lifting de ceja', 'lifting_ceja'],
  ['Tercio superior endoscópico', 'lifting_ceja'],
  ['Mentoplastía', 'mentoplastia'],
  ['Aloplastía facial', 'aloplastia'],
  ['Implantes de pómulo', 'implantes_pomulo'],
  ['Rinoplastia', 'rinoplastia'],
  ['Deep Plane Facelift', 'deep_plane'],
  ['Otoplastia', 'otoplastia'],
];
let robos = [];
for (const [proc, espera] of CASOS){
  const hay = ind.hojas.filter(h =>
    (h.coincide || []).some(c => plano(proc).indexOf(plano(c)) >= 0));
  const sale = hay.length === 1 ? hay[0].id : null;
  revisa('«' + proc + '» propone la hoja correcta', sale === espera,
    'propone ' + sale);
  if (sale && sale !== espera) robos.push(proc + ' → ' + sale);
}
revisa('NINGÚN PROCEDIMIENTO PROPONE LA HOJA DE OTRA CIRUGÍA',
  robos.length === 0, robos.join(' / '));

/* ---------------- y que se impriman ---------------- */
const nav = await chromium.launch();
const pag = await nav.newPage({ viewport: { width: 1100, height: 900 } });
await pag.route('**/*', (r) =>
  r.request().url().startsWith('file://') ? r.continue() : r.abort());
await pag.goto('file://' + HTML);

const r = await pag.evaluate(({ esquema, ind, constantes, NUEVAS }) => {
  const out = {};
  ESQUEMA = esquema; CONSTANTES = constantes;
  INDICACIONES = ind; INDICACIONES_AL = Date.now();
  FOLIO = 'P-0142'; CORREO = 'x@y.mx'; PENDIENTE_DICTADO = {};
  PACIENTE = { Paciente: 'María Prueba', Paciente_ID: 'P-0142' };
  EXPEDIENTE = { paciente: PACIENTE, documentos: [] };
  TIPO = DOCUMENTOS.filter(d => d.id === 'indicaciones_alta')[0];
  NUEVAS.forEach(function(id){
    HOJA = ind.hojas.filter(h => h.id === id)[0];
    DOC_ID = '';
    VALORES = { expediente_folio:'P-0142', paciente_nombres:'María',
                paciente_apellido_paterno:'Prueba', proc_fecha:'2026-11-20',
                indicaciones_hoja: id, indicaciones_version: HOJA.version,
                ind_tubo: 'si' };
    try { armaImpresion();
      out[id] = document.getElementById('impresion').innerText; }
    catch (e) { out[id] = 'ERROR: ' + e.message; }
  });
  return out;
}, { esquema, ind, constantes, NUEVAS });

for (const id of NUEVAS){
  const p = r[id] || '';
  revisa('«' + id + '» se imprime',
    !/^ERROR/.test(p) && p.length > 500, p.slice(0, 90));
  revisa('  con su propio título',
    p.toUpperCase().indexOf((H[id].nombre || '').toUpperCase()) >= 0,
    p.slice(0, 120));
}
revisa('la de pómulo imprime el enjuague de clorhexidina',
  /clorhexidina/i.test(r['implantes_pomulo'] || ''), '');
revisa('la de mentoplastía impresa no menciona la boca',
  !/clorhexidina/i.test(r['mentoplastia'] || ''), '');
revisa('el lifting de ceja impreso trae el lavado de cabello del día 8',
  /lavado de cabello empiezan el día 8/.test(r['lifting_ceja'] || ''), '');

await nav.close();
console.log(fallas ? `\n${fallas} caso(s) mal`
  : '\nLas cuatro hojas se imprimen con lo suyo, sin arrastrar la cirugía ' +
    'de la que se copiaron, y la boca está sólo donde va.');
process.exit(fallas ? 1 : 0);
