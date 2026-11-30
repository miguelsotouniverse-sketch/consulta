/* ============================================================
   PRUEBA PERMANENTE — ABDOMINOPLASTIA SOLA, BODY 500 Y TUMMY 360

   El 29-nov-2026, al revisar doce meses de agenda, salieron tres huecos:
   10 abdominoplastias sin lipo ni mastopexia, y 11 casos agendados como
   «Body 500» o «Tummy 360», nombres que ninguna hoja reconocía.

   Lo que esta prueba defiende:

     · QUE NO SE PIERDA UN SIGNO DE ALARMA AL RECORTAR. La hoja de
       abdominoplastia se construye quitándole la mastopexia a la combinada
       de cuerpo, y la primera versión del script —que filtraba por palabra—
       se llevó «Falta de aire, dolor en el pecho, tos con sangre», que es
       el signo de EMBOLIA PULMONAR, por contener la palabra «pecho». Ese
       renglón se vigila por su nombre, para siempre.
     · QUE NO QUEDE NADA DE MASTOPEXIA en una hoja que va a una paciente que
       no fue operada de las mamas.
     · QUE LOS BRAZOS DIGAN LO CONTRARIO QUE EN LA COMBINADA. Ahí se prohíbe
       impulsarse con ellos, porque jalan el pecho; aquí son la única forma
       de levantarse sin hacer fuerza con el abdomen.
     · QUE BODY 500 Y TUMMY 360 SEAN LA MISMA HOJA CON OTRO NOMBRE, y que no
       anuncien «Body360» en ninguna parte: el médico lo pidió así para que
       la paciente no crea que le entregaron la hoja de alguien más.
     · QUE LAS PALABRAS DE BÚSQUEDA NO SE PISEN entre hojas.

   Uso: node prueba_abdomen_y_clones.mjs
   ============================================================ */
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

function dondeEste(n){
  for (const s of [n, '../' + n, '/home/claude/' + n, '/mnt/user-data/outputs/' + n]){
    try { return readFileSync(resolve(s), 'utf8'); } catch(e){}
  }
  throw new Error('No encuentro ' + n);
}
const ind = JSON.parse(dondeEste('indicaciones.json'));
let fallas = 0;
function revisa(nombre, bien, detalle){
  console.log((bien ? '✓ ' : '✗ ') + nombre + (bien ? '' : '   → ' + (detalle || '')));
  if (!bien) fallas++;
}
const H = {}; ind.hojas.forEach(h => H[h.id] = h);

/* ======================= ABDOMINOPLASTIA SOLA ======================= */
const A = H['abdominoplastia'];
revisa('la hoja de abdominoplastia sola existe', !!A, '');
if (A){
  const plano = JSON.stringify(A);
  const ren = [].concat(...A.bloques.filter(b => b.t === 'ul').map(b => b.x));

  /* --- los signos de alarma, completos --- */
  [['Falta de aire, dolor en el pecho', 'EMBOLIA PULMONAR'],
   ['pantorrilla', 'trombosis en la pierna'],
   ['Desmayo, confusión', 'desmayo'],
   ['bolsa de líquido', 'seroma'],
   ['morada oscura, gris o negra', 'necrosis de la piel'],
   ['Fiebre de 38', 'fiebre'],
   ['Una herida que se abre', 'dehiscencia']
  ].forEach(([clave, que]) =>
    revisa('CONSERVA EL SIGNO DE ALARMA DE ' + que.toUpperCase(),
      plano.indexOf(clave) >= 0,
      'un filtro por palabra ya se llevó éste una vez'));

  /* --- nada de mastopexia --- */
  ['brasier', 'pezón', 'areola', 'mastopexia', 'mamas', 'implante'].forEach(p =>
    revisa('no habla de «' + p + '», que no es de esta paciente',
      !new RegExp(p, 'i').test(plano), ''));

  /* --- los brazos --- */
  const lev = ren.filter(y => y.startsWith('Para levantarse'));
  revisa('hay un solo renglón de cómo levantarse', lev.length === 1, '');
  revisa('LOS BRAZOS SÍ SE USAN PARA LEVANTARSE',
    lev.length === 1 && /ayúdese con los brazos/.test(lev[0]), lev[0] || '');
  revisa('y no sobrevive la prohibición de la mastopexia',
    !/no se impulse con los brazos|Brazos pegados al cuerpo/i.test(plano), '');
  revisa('el calendario ya no restringe levantar los brazos',
    !A.bloques.some(b => b.t === 'tabla' &&
      b.x.some(f => String(f[0]).startsWith('Levantar los brazos'))), '');

  /* --- lo propio de la abdominoplastia --- */
  [['semiflexionada', 'caminar semiflexionada'],
   ['ombligo', 'el ombligo'],
   ['Faja etapa 1', 'el esquema de la faja'],
   ['Enderezarse por completo', 'cuándo enderezarse'],
   ['Abdominales', 'cuándo volver a los abdominales'],
   ['amlodipino', 'los medicamentos de la presión']
  ].forEach(([clave, que]) =>
    revisa('conserva ' + que, plano.indexOf(clave) >= 0, ''));
  revisa('no habla de drenajes, que él no usa', !/drenaje/i.test(plano), '');
  revisa('se propone sola al escribir «abdominoplastia»',
    (A.coincide || []).indexOf('abdominoplastia') >= 0, '');
  revisa('trae nombre, entrada y versión',
    !!A.nombre && !!A.entrada && !!A.version, '');
  revisa('la garganta sigue condicionada a la pregunta del tubo',
    A.bloques.filter(b => b.si && b.si.tubo === true).length === 4, '');
}

/* ======================= BODY 500 Y TUMMY 360 ======================= */
const L = H['lipoescultura'];
[['body500', 'Body 500'], ['tummy360', 'Tummy 360']].forEach(([id, nom]) => {
  const C = H[id];
  revisa('la hoja de ' + nom + ' existe', !!C, '');
  if (!C || !L) return;
  const plano = JSON.stringify(C);
  revisa(nom + ': se llama por su nombre, no «Body360»',
    C.nombre === nom && C.titulo.indexOf('Body360') < 0, C.titulo);
  revisa(nom + ': el renglón del procedimiento dice ' + nom,
    C.bloques[1].x[0][1].indexOf(nom) === 0, C.bloques[1].x[0][1]);
  /* el cuerpo es el mismo, salvo ese renglón */
  const norm = s => JSON.stringify(s).replace(/Body 500®|Tummy 360®/g,
    'Lipoescultura Body360® (4D / 5D)');
  revisa(nom + ': EL CUERPO ES EL MISMO QUE EL DE LIPOESCULTURA',
    norm(C.bloques) === JSON.stringify(L.bloques),
    'alguien editó una de las tres hojas por separado');
  revisa(nom + ': conserva el esquema de la faja',
    /Faja etapa 1/.test(plano), '');
  revisa(nom + ': conserva el renglón del corset para las de RibXcar',
    /RibXcar/.test(plano), '');
  revisa(nom + ': se propone sola con su propio nombre',
    (C.coincide || []).some(c => c.replace(' ', '') === id),
    (C.coincide || []).join(', '));
});

/* ============ CAMBIO O RETIRO DE IMPLANTES ============
   El médico dijo que los cuidados son «los mismos de mastopexia», y la hoja
   existe aparte por la misma razón que Body 500: una paciente a la que le
   retiraron los implantes no puede recibir un papel encabezado MASTOPEXIA. */
const CI = H['cambio_implantes'], M = H['mastopexia'];
revisa('la hoja de cambio o retiro de implantes existe', !!CI, '');
if (CI && M){
  const plano = JSON.stringify(CI);
  revisa('NO NOMBRA LA MASTOPEXIA EN NINGUNA PARTE',
    !/mastopexia/i.test(plano),
    'la paciente creería que le hicieron otra cirugía');
  revisa('su renglón de procedimiento lo dice con todas sus letras',
    CI.bloques[1].x[0][1] === 'Cambio o retiro de implantes mamarios',
    CI.bloques[1].x[0][1]);
  revisa('conserva el brasier postquirúrgico', /brasier/i.test(plano), '');
  revisa('conserva los signos del pezón y la areola',
    /pez[óo]n/i.test(plano) && /areola/i.test(plano), '');
  revisa('el cuerpo tiene los mismos bloques que la mastopexia',
    CI.bloques.length === M.bloques.length,
    CI.bloques.length + ' vs ' + M.bloques.length);
  revisa('y la hoja de mastopexia sigue intacta',
    M.nombre === 'Mastopexia' && /mastopexia/i.test(JSON.stringify(M)), '');
}

/* ---- ninguna palabra de búsqueda en dos hojas ---- */
const dueño = {};
let choques = [];
ind.hojas.forEach(h => (h.coincide || []).forEach(c => {
  if (dueño[c] && dueño[c] !== h.id) choques.push(c + ': ' + dueño[c] + ' y ' + h.id);
  dueño[c] = h.id;
}));
revisa('ninguna palabra de búsqueda la usan dos hojas', choques.length === 0,
  choques.join(' / '));

/* ---- las hojas de origen no se tocaron ---- */
revisa('la combinada de cuerpo sigue completa, con sus mamas',
  !!H['cuerpo_combinada'] && /brasier/i.test(JSON.stringify(H['cuerpo_combinada'])), '');
revisa('la hoja de lipoescultura sigue llamándose Body360',
  L.nombre === 'Lipoescultura Body360', L.nombre);

console.log(fallas ? `\n${fallas} caso(s) mal`
  : '\nAbdominoplastia sola sin rastro de mastopexia y con sus signos de ' +
    'alarma completos; Body 500 y Tummy 360 son la misma hoja con su nombre.');
process.exit(fallas ? 1 : 0);
