/* ===========================================================================
   EL STERIMAR EN LAS CUATRO HOJAS DE RINOPLASTIA
   ===========================================================================

   Qué cuida esta prueba

   1. Que el Sterimar esté en las CUATRO hojas que llevan rinoplastia y en sus
      cuatro recetas, y en ninguna otra. Una hoja de lipoescultura o de
      facelift que mande atomizar la nariz no tiene sentido.
   2. Que el renglón del hisopo humedecido en agua SIGA ahí. El médico decidió
      el 28-dic-2026 que el Sterimar se suma y no sustituye: el hisopo es para
      la costra visible de la orilla, el Sterimar para la de adentro.
   3. Que el Sterimar vaya DESPUÉS del hisopo y en el mismo bloque, para que
      herede su misma condición de impresión. Si alguien lo mete suelto en un
      bloque sin condición, aparecería en una paciente a la que esa sección
      no le toca.
   4. Que la pauta impresa sea la que el médico fijó: 2 atomizaciones en cada
      fosa, 4 veces al día, 3 semanas, desde el día siguiente. Una hoja que
      dice una cosa y una receta que dice otra es peor que no decir nada.
   5. Que el texto no se contradiga con la prohibición de meter nada en la
      nariz: tiene que decir que la punta del frasco NO se introduce.
   6. Que al imprimir de verdad salgan los dos renglones, en las cuatro hojas,
      y que el medicamento salga en el pliego de los generales y no en el de
      antibióticos o controlados.

   Uso:  node fuentes/prueba_sterimar_rinoplastia.mjs [index.html]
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

const CON_RINO = ['rinoplastia', 'rino_blefaro', 'lipo_rino', 'facial_combinada'];
const HISOPO = 'Orillas de las fosas nasales: retire las costras de la entrada';

/* ---------- 1. El catálogo de indicaciones ---------- */
const conSteri = catIND.hojas
  .filter(h => JSON.stringify(h).indexOf('Sterimar') >= 0).map(h => h.id).sort();
revisa('el Sterimar está exactamente en las cuatro hojas de rinoplastia',
  JSON.stringify(conSteri) === JSON.stringify([...CON_RINO].sort()),
  conSteri.join(', '));

CON_RINO.forEach(id => {
  const h = catIND.hojas.find(x => x.id === id);
  let pos = null, bloque = null;
  (h.bloques || []).forEach((b, bi) => {
    if (b.t !== 'ul') return;
    (b.x || []).forEach((li, j) => {
      if (typeof li === 'string' && li.indexOf('Sterimar') === 0){ pos = j; bloque = bi; }
    });
  });
  const b = bloque === null ? null : h.bloques[bloque];
  const antes = b && typeof b.x[pos - 1] === 'string' && b.x[pos - 1].startsWith(HISOPO);
  revisa(id + ': el Sterimar va justo después del hisopo y en su mismo bloque',
    !!antes, 'bloque ' + bloque + ', renglón ' + pos);

  revisa(id + ': el renglón del hisopo con agua sigue vivo',
    JSON.stringify(h).indexOf(HISOPO) >= 0, '');
});

/* La pauta, tal como la fijó el médico. Se revisa en el texto impreso, no en
   una variable, porque es lo que la paciente va a leer. */
const PAUTA = [
  ['2 atomizaciones en cada fosa', /2 atomizaciones en cada fosa nasal/],
  ['4 veces al día',               /4 veces al día/],
  ['3 semanas',                    /durante 3 semanas/],
  ['empieza al día siguiente',     /d[ií]a siguiente de su cirug[ií]a/],
  ['no se introduce la punta',     /sin introducirla/],
];

CON_RINO.forEach(id => {
  const h = catIND.hojas.find(x => x.id === id);
  const li = JSON.stringify(h);
  const mal = PAUTA.filter(p => !p[1].test(li)).map(p => p[0]);
  revisa(id + ': la hoja dice la pauta completa', mal.length === 0, mal.join(', '));
});

/* ---------- 2. El catálogo de recetas ---------- */
const recSteri = catREC.plantillas
  .filter(p => p.medicamentos.some(m => m.nombre.indexOf('Sterimar') >= 0))
  .map(p => p.id).sort();
revisa('el Sterimar está exactamente en las cuatro recetas de rinoplastia',
  JSON.stringify(recSteri) === JSON.stringify([...CON_RINO].sort()),
  recSteri.join(', '));

CON_RINO.forEach(id => {
  const p = catREC.plantillas.find(x => x.id === id);
  const i = p.medicamentos.findIndex(m => m.nombre.indexOf('Sterimar') >= 0);
  const m = p.medicamentos[i];
  const av = p.medicamentos.findIndex(x => x.nombre.indexOf('fluticasona') >= 0);
  revisa(id + ': el Sterimar va junto al Avamys, con lo nasal', i === av + 1,
    'Sterimar ' + i + ', Avamys ' + av);
  revisa(id + ': el Sterimar va en el pliego de los generales', m.hoja === 'general', m.hoja);
  revisa(id + ': no es un rescate, es una indicación fija', !m.rescate, '');
  revisa(id + ': no depende de ninguna respuesta del quirófano', !m.si, JSON.stringify(m.si));

  const horas = (m.horario && m.horario.h) || [];
  revisa(id + ': las cuatro tomas existen en el catálogo de horas',
    horas.length === 4 && horas.every(x => catREC.horas.indexOf(x) >= 0),
    horas.join(' '));

  const mal = PAUTA.filter(x => !x[1].test(m.indicacion)).map(x => x[0]);
  revisa(id + ': la receta dice la misma pauta que la hoja', mal.length === 0, mal.join(', '));
});

/* ---------- 3. La impresión de verdad ---------- */
const nav = await chromium.launch();
const pag = await nav.newPage({ viewport: { width: 816, height: 1056 } });
await pag.route('**/*', r => r.request().url().startsWith('file://') ? r.continue() : r.abort());
await pag.goto('file://' + HTML);

for (const id of CON_RINO){
  const texto = await pag.evaluate(({ esquema, cat, constantes, id }) => {
    ESQUEMA = esquema; INDICACIONES = cat; CONSTANTES = constantes;
    TIPO = DOCUMENTOS.filter(d => d.id === 'indicaciones_alta')[0];
    HOJA = cat.hojas.filter(h => h.id === id)[0];
    VALORES = { expediente_folio:'P-PRUEBA', paciente_nombres:'Prueba',
                paciente_apellido_paterno:'De', paciente_apellido_materno:'Nariz',
                proc_fecha:'2026-12-28', indicaciones_hoja:id, ind_tubo:'si' };
    PENDIENTE_DICTADO = {}; FOLIO='P-PRUEBA'; DOC_ID='ffff'; CORREO='x@y.mx';
    armaImpresion();
    return document.getElementById('impresion').innerText;
  }, { esquema, cat: catIND, constantes, id });

  revisa(id + ': impreso, sale el renglón del Sterimar',
    texto.indexOf('Sterimar') >= 0, '');
  revisa(id + ': impreso, sale también el renglón del hisopo con agua',
    texto.indexOf('retire las costras de la entrada') >= 0, '');
  revisa(id + ': impreso, el Sterimar aparece una sola vez',
    (texto.match(/Sterimar/g) || []).length === 1,
    (texto.match(/Sterimar/g) || []).length + ' veces');
}

/* Una hoja que NO lleva nariz no debe imprimir nada de esto, aunque comparta
   bloques con las de rinoplastia. */
const ajena = catIND.hojas.find(h => h.id === 'lipoescultura') ? 'lipoescultura'
            : catIND.hojas.find(h => h.id === 'deep_plane') ? 'deep_plane' : null;
if (ajena){
  const texto = await pag.evaluate(({ esquema, cat, constantes, id }) => {
    ESQUEMA = esquema; INDICACIONES = cat; CONSTANTES = constantes;
    TIPO = DOCUMENTOS.filter(d => d.id === 'indicaciones_alta')[0];
    HOJA = cat.hojas.filter(h => h.id === id)[0];
    VALORES = { expediente_folio:'P-PRUEBA', paciente_nombres:'Prueba',
                paciente_apellido_paterno:'Sin', paciente_apellido_materno:'Nariz',
                proc_fecha:'2026-12-28', indicaciones_hoja:id };
    PENDIENTE_DICTADO = {}; FOLIO='P-PRUEBA'; DOC_ID='ffff'; CORREO='x@y.mx';
    try { armaImpresion(); } catch(e){ return 'ERROR ' + e.message; }
    return document.getElementById('impresion').innerText;
  }, { esquema, cat: catIND, constantes, id: ajena });
  revisa(ajena + ': una hoja sin nariz no menciona el Sterimar',
    texto.indexOf('Sterimar') < 0, '');
}

/* El renglón de la receta, como lo arma el documento. */
for (const id of CON_RINO){
  const r = await pag.evaluate(({ cat, id }) => {
    RECETAS = cat;
    const p = cat.plantillas.filter(x => x.id === id)[0];
    const renglones = renglonesDe(p, { tubo:'si', rino:true });
    const s = renglones.filter(x => x.nombre.indexOf('Sterimar') >= 0);
    return { cuantos: s.length, hoja: s[0] && s[0].hoja,
             ind: (s[0] && s[0].indicacion) || '', fuera: !!(s[0] && s[0].fuera) };
  }, { cat: catREC, id });
  revisa(id + ': la receta arma el renglón del Sterimar encendido',
    r.cuantos === 1 && r.hoja === 'general' && !r.fuera,
    JSON.stringify(r).slice(0, 120));
  revisa(id + ': el renglón armado conserva la pauta',
    /4 veces al d[ií]a/.test(r.ind) && /3 semanas/.test(r.ind), r.ind.slice(0, 80));
}

await nav.close();
console.log(fallas ? '\n' + fallas + ' fallas.' : '\nTodo en orden.');
process.exit(fallas ? 1 : 0);
