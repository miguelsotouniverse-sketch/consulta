/* ============================================================
   PRUEBA PERMANENTE — LA VENDA DEL FACELIFT

   El 1-nov-2026 la hoja del Deep Plane pasó a decir que la venda «se queda
   puesta toda la primera semana. No se la quite, no la afloje y no la moje…
   si se le afloja, no intente acomodarla usted». De ahí se dedujeron otras
   dos cosas: que el baño y el lavado de cabello esperaran al día 8, y que
   las incisiones las curáramos nosotros en las citas.

   El 17-dic-2026 el médico desmintió la premisa: «la venda no se queda
   puesta toda la semana, las pacientes la quitan para poner las cremas y
   también para ajustarla, y eso deberá quedar en todas las hojas en
   realidad», y «las pacientes pueden bañarse en día 3».

   Una indicación que nadie cumple no es una indicación: le enseña a la
   paciente que algunos renglones de la hoja no van en serio, y no hay forma
   de que distinga cuáles.

   Lo que esta prueba defiende:

     · QUE LA FRASE DESMENTIDA NO VUELVA, en ninguna hoja. No sólo en las
       tres que se corrigieron: la hoja del lifting de ceja llegó a tenerla
       sin que nadie la escribiera ahí, porque se clonó de la del facelift.
     · QUE LA VENDA DIGA QUE ELLA SE LA QUITA Y SE LA VUELVE A PONER.
     · QUE EL BAÑO SEA AL DÍA 3 y las incisiones las cure ella desde el día 1.
     · QUE LOS 21 DÍAS DE COMPRESIÓN NO SE MUEVAN. Lo que cambió es cómo se
       trae la venda, no cuánto dura la compresión; la faja sigue del día 8
       al 21 y la del día 8 sigue siendo la que cubre el retiro de la malla.
     · QUE DEEP PLANE + CO₂ YA TENGA COMPRESIÓN. Esa hoja no mencionaba
       venda ni faja en ninguna parte, y aun así pedía «acuda con su faja
       puesta» a las citas: una faja que la hoja nunca le había mandado usar.
     · QUE LA COMBINADA FACIAL SIGA SIN VENDA. Ahí el Deep Plane es de
       cuello: sin malla hemostática y sin incisión delante de la oreja, no
       hay nada que esa compresión esté cuidando.
     · QUE LA HOJA SE IMPRIMA con todo eso dentro.

   Las constantes del consultorio van inventadas y dentro de este archivo a
   propósito: no están en el repositorio —son datos del consultorio, y el
   repositorio es público— y esta prueba no debe depender de ellas.

   Uso: node prueba_venda_facelift.mjs [index.html]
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

const CONST = {
  medico_nombre: 'Dr. Ejemplo de Prueba',
  medico_especialidad: 'Cirugía Plástica',
  medico_cedula_prof: '0000000', medico_cedula_esp: '0000000',
  estab_nombre: 'Consultorio de prueba', estab_tipo: 'Consultorio',
  estab_domicilio: 'Calle de prueba 1', estab_licencia: 'SIN LICENCIA',
  seg_telefono: '55 0000 0000', seg_telefono_urgencias: '55 0000 0001',
  seg_whatsapp: '55 0000 0002',
};

let fallas = 0;
function revisa(nombre, bien, detalle){
  console.log((bien ? '✓ ' : '✗ ') + nombre + (bien ? '' : '   → ' + (detalle || '')));
  if (!bien) fallas++;
}

const H = {};
ind.hojas.forEach(function(h){ H[h.id] = h; });
const texto = (id) => JSON.stringify(H[id] || {});

/* ---------------- 1. la frase desmentida, en NINGUNA hoja ---------------- */
const RETIRADAS = [
  'No se la quite, no la afloje',
  'no intente acomodarla usted',
  'lavado de cabello empiezan el día 8',
  'Mientras traiga la venda no toque las incisiones',
];
for (const frase of RETIRADAS){
  const vivas = ind.hojas.filter(h => JSON.stringify(h).includes(frase))
                         .map(h => h.id);
  revisa('ninguna hoja dice «' + frase.slice(0, 42) + '…»',
    vivas.length === 0, vivas.join(', '));
}
/* «Acuda con su faja puesta» no se retira de todas partes, sólo de las hojas
   que ahora empiezan con venda: en la combinada facial la faja va desde el
   día 1 y la frase es correcta. La primera versión de esta prueba la
   prohibía en todas y marcaba esa hoja como error. */
{
  const vivas = ['deep_plane', 'lifting_ceja', 'deep_plane_co2']
    .filter(id => texto(id).includes('Acuda con su faja puesta'));
  revisa('ninguna hoja con venda manda traer la faja la primera semana',
    vivas.length === 0, vivas.join(', '));
}

/* ---------------- 2. las tres hojas con venda ---------------- */
const CON_VENDA = ['deep_plane', 'lifting_ceja', 'deep_plane_co2'];
for (const id of CON_VENDA){
  const t = texto(id);
  revisa(id + ': existe', !!H[id], '');
  if (!H[id]) continue;
  revisa(id + ': la venda se la quita ella',
    t.includes('sí se la puede quitar usted'), '');
  revisa(id + ': y se la vuelve a poner ajustada',
    t.includes('acomódela usted misma') &&
    t.includes('una venda floja no comprime'), '');
  revisa(id + ': baño y cabello al día 3',
    t.includes('A partir del día 3 (72 horas) puede bañarse'), '');
  revisa(id + ': las incisiones las cura ella desde el día 1',
    t.includes('Limpie las incisiones 2 veces al día desde el primer día'), '');
}

/* ---------------- 3. la compresión no se acortó ---------------- */
for (const id of ['deep_plane', 'deep_plane_co2']){
  const t = texto(id);
  revisa(id + ': la faja sigue del día 8 al 21',
    t.includes('Faja facial: empieza el día 8') &&
    t.includes('el día 21 se suspende'),
    'lo que cambió es cómo se trae la venda, no cuánto dura la compresión');
}
revisa('el lifting de ceja sigue sin faja facial',
  !texto('lifting_ceja').includes('Faja facial'), '');

/* ---------------- 4. Deep Plane + CO₂: compresión y cremas conviven ------- */
{
  const t = texto('deep_plane_co2');
  revisa('DEEP PLANE + CO₂ YA TIENE VENDA Y FAJA',
    t.includes('Venda: tráigala puesta'), 'antes no mencionaba ninguna');
  revisa('y dice que la venda sale para cada crema',
    t.includes('La venda y las cremas no compiten'),
    'era la contradicción que dejó pendiente el script de noviembre');
  revisa('sin aflojar el cuidado del láser',
    t.includes('no debe quedar seca ni un momento') &&
    t.includes('cada 12 horas durante 7 días'), '');
  const nota = (H['deep_plane_co2'].bloques || [])
    .filter(b => b.t === 'nota' && String(b.x || '').includes('SÓLO PUEDE LEER'))[0];
  revisa('la nota de cabecera la menciona',
    !!nota && nota.x.includes('La venda se la quita para curarse'), '');
  const nums = !nota ? [] : (nota.x.match(/(?<![\d.])\d+\)/g) || []).map(s => parseInt(s));
  revisa('y queda bien numerada',
    nums.length > 0 && nums.every((n, k) => n === k + 1), nums.join(', '));
}

/* ---------------- 5. la combinada facial NO lleva venda ---------------- */
revisa('la combinada facial sigue sin venda: su Deep Plane es de cuello',
  !texto('facial_combinada').includes('Venda:'),
  'sin malla ni incisión preauricular, no hay qué comprimir así');
revisa('y conserva su propia faja desde el día 1',
  texto('facial_combinada').includes('las 24 horas durante los primeros 7 días'),
  '');

/* ---------------- 6. que la hoja se imprima ---------------- */
const nav = await chromium.launch();
const pag = await nav.newPage({ viewport: { width: 1100, height: 900 } });
await pag.route('**/*', (r) =>
  r.request().url().startsWith('file://') ? r.continue() : r.abort());
await pag.goto('file://' + HTML);

const papel = await pag.evaluate(({ esquema, ind, CONST }) => {
  ESQUEMA = esquema; CONSTANTES = CONST;
  INDICACIONES = ind; INDICACIONES_AL = Date.now();
  FOLIO = 'P-0142'; CORREO = 'x@y.mx'; PENDIENTE_DICTADO = {};
  PACIENTE = { Paciente: 'María Prueba', Paciente_ID: 'P-0142' };
  EXPEDIENTE = { paciente: PACIENTE, documentos: [] };
  document.getElementById('portada').classList.add('oculto');
  document.getElementById('app').classList.remove('oculto');
  TIPO = DOCUMENTOS.filter(d => d.hoja)[0];
  DOC_ID = '';
  HOJA = ind.hojas.filter(h => h.id === 'deep_plane_co2')[0];
  VALORES = { expediente_folio: 'P-0142', paciente_nombres: 'María',
              paciente_apellido_paterno: 'Prueba', doc_fecha: '2026-12-17',
              indicaciones_hoja: 'deep_plane_co2', ind_tubo: 'si' };
  try { armaImpresion(); return document.getElementById('impresion').innerText; }
  catch (e) { return 'ERROR: ' + e.message; }
}, { esquema, ind, CONST });

revisa('la hoja de Deep Plane + CO₂ se imprime',
  !papel.startsWith('ERROR'), papel.slice(0, 160));
revisa('y el papel trae la venda que se quita',
  /sí se la puede quitar usted/.test(papel), '');
revisa('y la faja del día 8 al 21', /Faja facial: empieza el día 8/.test(papel), '');
revisa('y el baño al día 3', /A partir del día 3 \(72 horas\)/.test(papel), '');
revisa('y ya no promete que nosotros curamos las incisiones',
  !/las curamos nosotros en cada cita/.test(papel), '');

await nav.close();
console.log(fallas ? `\n${fallas} caso(s) mal`
  : '\nLa venda se la quita la paciente, el baño es al día 3, la compresión ' +
    'sigue siendo de 21 días y Deep Plane + CO₂ ya la tiene.');
process.exit(fallas ? 1 : 0);
