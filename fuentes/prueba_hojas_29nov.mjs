/* ============================================================
   PRUEBA PERMANENTE — LAS CINCO HOJAS DEL 29-NOV-2026

   Mamoplastia de aumento, reducción mamaria o de pezón, lipotransferencia a
   glúteos, Cellfina e infiltración de cicatrices.

   Lo que esta prueba defiende, hoja por hoja:

     · QUE NINGUNA NOMBRE LA CIRUGÍA DE LA QUE SE COPIÓ. Es la única razón por
       la que existen aparte: «debe haber hojas diferentes para que la
       paciente no crea que nos equivocamos». Una paciente de reducción que
       recibe un papel encabezado MASTOPEXIA supone que le hicieron otra cosa.
     · QUE LA BANDA DE LA MAMOPLASTIA DE AUMENTO SÓLO SALGA SI LOS IMPLANTES
       QUEDARON RETROMUSCULARES. En plano subglandular esa indicación no
       aplica, y una paciente que la recibe va a usar seis semanas una prenda
       que no le tocaba.
     · QUE EL RENGLÓN DEL «NO MASAJE» ESTÉ ESCRITO. Media internet lo
       recomienda y otras pacientes se lo van a decir: el silencio no basta.
     · QUE LA RESTRICCIÓN DE LOS GLÚTEOS ESTÉ COMPLETA Y CON SU PLAZO. La
       hoja de lipoescultura remitía a «la indicación específica de no
       apoyarse sobre ellos» y esa indicación no existía en ninguna parte. El
       29-nov-2026 él fijó el plazo: ocho semanas, y sentarse únicamente
       sobre el cojín de BBL.
     · QUE LAS DE CONSULTORIO NO ARRASTREN NADA DE QUIRÓFANO: ni los
       medicamentos para la presión, ni la faja, ni el spray de la garganta,
       que supone una intubación que ahí no hubo.
     · QUE LOS SIGNOS DE ALARMA DE EMBOLIA Y TROMBOSIS SIGAN EN LAS DE
       QUIRÓFANO. Un filtro por palabras ya borró una vez el renglón de la
       embolia pulmonar de una hoja.
     · QUE NINGUNA HOJA LE ROBE LA SUGERENCIA A OTRA: si dos coinciden con el
       mismo procedimiento, la aplicación no propone ninguna.
     · QUE TODO ESTÉ ESCRITO DE USTED.

   Uso: node prueba_hojas_29nov.mjs [index.html]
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
const NUEVAS = ['mamoplastia_aumento', 'reduccion_mamaria',
                'lipotransferencia_gluteos', 'cellfina',
                'infiltracion_cicatrices'];

/* El catálogo sólo crece. El piso se sube a mano cada vez que entra una hoja
   nueva, para que una hoja que desaparezca sin que nadie lo note rompa aquí. */
revisa('el catálogo no baja de 34 hojas', ind.hojas.length >= 34,
  String(ind.hojas.length));
for (const id of NUEVAS) revisa('existe la hoja «' + id + '»', !!H[id], '');

/* --- ninguna nombra su hoja de origen --- */
const ORIGEN = {
  mamoplastia_aumento: /mastopexi/i,
  reduccion_mamaria: /mastopexi/i,
  lipotransferencia_gluteos: /body\s*360|lipoescultura body/i,
};
/* Se revisa dónde importa: el título, el nombre y el renglón «Procedimiento».
   Una referencia cruzada dentro del cuerpo —«sus indicaciones del corset
   vienen en su hoja de Body360 5D»— es legítima y útil; lo que no puede pasar
   es que el encabezado le diga a la paciente que le hicieron otra cosa. */
for (const [id, mal] of Object.entries(ORIGEN)){
  const h = H[id] || {};
  const filas = (h.bloques || []).filter(b => b.t === 'tabla')
    .flatMap(b => b.x).filter(f => f && f[0] === 'Procedimiento');
  const donde = [h.titulo, h.nombre, ...filas.map(f => f[1])].join(' | ');
  revisa('«' + id + '» no nombra en su encabezado la cirugía de la que se copió',
    !mal.test(donde), donde);
}

/* --- la mamoplastia de aumento --- */
const A = H['mamoplastia_aumento'] || {};
const tA = JSON.stringify(A);
revisa('la de aumento pregunta el plano del implante',
  (A.preguntas || []).some(q => q.id === 'retro'), '');
const banda = (A.bloques || []).filter(b =>
  JSON.stringify(b.x || '').toLowerCase().includes('banda'));
revisa('y TODOS los renglones de la banda dependen de esa respuesta',
  banda.length > 0 && banda.every(b => b.si && b.si.retro === true),
  banda.filter(b => !(b.si && b.si.retro === true)).length + ' sueltos');
revisa('la banda trae su esquema de 6 y 6 semanas',
  /Semanas 1–6/.test(tA) && /Semanas 7–12/.test(tA), '');
revisa('y dice que va ENCIMA del brasier, no en lugar de él',
  /por encima del brasier/i.test(tA), '');
revisa('EL «NO MASAJE A LOS IMPLANTES» ESTÁ ESCRITO',
  /No se dé masaje a los implantes/.test(tA),
  'otras pacientes se lo van a recomendar');

/* --- la de glúteos --- */
const G = H['lipotransferencia_gluteos'] || {};
const tG = JSON.stringify(G);
revisa('la de glúteos ya no remite a una indicación que no existe',
  !/siga la indicación específica/.test(tG), '');
for (const [clave, que] of [
  ['COJÍN DE BBL', 'que el único asiento permitido es el cojín de BBL'],
  ['Duerma boca abajo o de lado', 'cómo dormir'],
  ['DURANTE 8 SEMANAS', 'cuánto dura la restricción'],
  ['OCHO SEMANAS', 'el plazo otra vez, en la nota destacada']]){
  revisa('  y dice ' + que, tG.indexOf(clave) >= 0, '');
}
/* El plazo es de él, no mío. Si un día alguien lo mueve, que rompa aquí. */
revisa('  el plazo sigue siendo de 8 semanas',
  /8 SEMANAS/.test(tG) &&
  !/\b(?:4|6|12)\s+semanas[^.]{0,30}(?:sentar|gl[úu]teo)/i.test(tG),
  'el plazo que él fijó cambió sin avisar');
revisa('  y ya no remite el plazo a la consulta',
  !/hasta que el Dr\. Soto se lo autorice/.test(tG),
  'eso era de cuando él no había fijado el plazo');

/* --- las dos de consultorio --- */
const C = H['cellfina'] || {}, I = H['infiltracion_cicatrices'] || {};
/* Siguen siendo la misma hoja, con UNA diferencia autorizada el 30-nov-2026:
   Cellfina lleva receta y la infiltración no, así que el renglón que abre los
   medicamentos no puede decir lo mismo en las dos. Mandar a la paciente de
   infiltración a buscar «los medicamentos de su receta» la deja buscando un
   papel que no existe. */
const ABRE = /Tome exclusivamente los medicamentos de su receta[^"]*/;
const cuerpoC = JSON.stringify(C.bloques || [])
  .replace('Cellfina® — tratamiento de celulitis', 'X').replace(ABRE, 'R');
const cuerpoI = JSON.stringify(I.bloques || [])
  .replace('Infiltración de cicatrices / Fibrosis Big', 'X')
  .replace(/Para este procedimiento no se entrega receta[^"]*/, 'R');
revisa('Cellfina e infiltración siguen siendo la misma hoja en todo lo demás',
  cuerpoC === cuerpoI && cuerpoC.length > 100,
  'él dijo: «las recomendaciones son las mismas»');
revisa('LA DE INFILTRACIÓN NO MANDA A BUSCAR UNA RECETA QUE NO EXISTE',
  !ABRE.test(JSON.stringify(I)) &&
  /no se entrega receta/.test(JSON.stringify(I)), '');
revisa('y la de Cellfina sí remite a la suya, porque sí la lleva',
  ABRE.test(JSON.stringify(C)), '');
for (const [id, h] of [['cellfina', C], ['infiltracion_cicatrices', I]]){
  const t = JSON.stringify(h).toLowerCase();
  for (const sobra of ['amlodipino', 'metoprolol', 'bencidamina', 'faja',
                       'brasier']){
    revisa('«' + id + '» no arrastra «' + sobra + '», que es de quirófano',
      t.indexOf(sobra) < 0, '');
  }
  revisa('«' + id + '» manda llamar al consultorio, no a otro servicio',
    /no acuda a otro servicio/i.test(t), '');
}

/* --- lo que ninguna puede perder --- */
for (const id of ['mamoplastia_aumento', 'reduccion_mamaria',
                  'lipotransferencia_gluteos']){
  const t = JSON.stringify(H[id] || {});
  revisa('«' + id + '» conserva la alarma de embolia pulmonar',
    /tos con sangre/.test(t), 'un filtro por palabras ya borró una');
  revisa('«' + id + '» conserva la de trombosis en la pantorrilla',
    /pantorrilla/.test(t), '');
  revisa('«' + id + '» conserva el WhatsApp de seguimiento',
    /55 7215 5958/.test(t), '');
}

/* --- nadie le roba la sugerencia a nadie --- */
function plano(t){
  return String(t || '').toLowerCase().normalize('NFD')
    .replace(/[̀-ͯ]/g, '').trim();
}
const CASOS = [
  ['Mamoplastia de aumento', 'mamoplastia_aumento'],
  ['Aumento mamario', 'mamoplastia_aumento'],
  ['Reducción mamaria', 'reduccion_mamaria'],
  ['Reducción de pezón', 'reduccion_mamaria'],
  ['Mastopexia', 'mastopexia'],
  ['Cambio de implantes', 'cambio_implantes'],
  ['Lipotransferencia a glúteos', 'lipotransferencia_gluteos'],
  ['Lipoescultura Body360', 'lipoescultura'],
  ['Cellfina', 'cellfina'],
  ['Infiltración de cicatrices', 'infiltracion_cicatrices'],
  ['Fibrosis Big', 'infiltracion_cicatrices'],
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

/* --- de usted, nunca de tú --- */
for (const id of NUEVAS){
  const t = JSON.stringify(H[id] || {});
  const tus = t.match(/\b(tienes|puedes|debes|tu cita|tus citas|tu cirugía)\b/gi);
  revisa('«' + id + '» está escrita de usted', !tus, (tus || []).join(', '));
}

/* ============================================================
   Y QUE SE IMPRIMAN DE VERDAD
   ============================================================ */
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

    /* y la de aumento otra vez, con el plano subglandular */
    if (id === 'mamoplastia_aumento'){
      VALORES['ind_retro'] = 'no';
      try { armaImpresion();
        out['aumento_sin_banda'] = document.getElementById('impresion').innerText; }
      catch (e) { out['aumento_sin_banda'] = 'ERROR: ' + e.message; }
      VALORES['ind_retro'] = 'si';
      try { armaImpresion();
        out['aumento_con_banda'] = document.getElementById('impresion').innerText; }
      catch (e) { out['aumento_con_banda'] = 'ERROR: ' + e.message; }
    }
  });
  return out;
}, { esquema, ind, constantes, NUEVAS });

for (const id of NUEVAS){
  const p = r[id] || '';
  revisa('«' + id + '» se imprime',
    !/^ERROR/.test(p) && p.length > 500, p.slice(0, 90));
  revisa('  con su propio título', !/^ERROR/.test(p) &&
    p.toUpperCase().indexOf((H[id].nombre || '').toUpperCase()) >= 0,
    p.slice(0, 120));
}
revisa('IMPRESA EN PLANO SUBGLANDULAR, LA BANDA NO SALE',
  !/Banda compresiva superior/i.test(r['aumento_sin_banda'] || 'x'),
  'la paciente usaría 6 semanas una prenda que no le tocaba');
revisa('y en plano retromuscular sí sale',
  /Banda compresiva superior/i.test(r['aumento_con_banda'] || ''), '');
revisa('el «no masaje» sale impreso en las dos',
  /No se dé masaje a los implantes/.test(r['aumento_sin_banda'] || '') &&
  /No se dé masaje a los implantes/.test(r['aumento_con_banda'] || ''), '');

await nav.close();
console.log(fallas ? `\n${fallas} caso(s) mal`
  : '\nLas cinco hojas existen con lo suyo, se imprimen con su nombre, y ' +
    'ninguna propone la hoja de otra cirugía.');
process.exit(fallas ? 1 : 0);
