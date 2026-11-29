/* ============================================================
   PRUEBA PERMANENTE — HOJA COMBINADA DE RINOPLASTIA + BLEFAROPLASTIA

   El 29-nov-2026 el médico pidió la hoja de la combinación que más opera y
   que no existía. Hasta ese día se entregaban las dos hojas sueltas, y ahí
   estaba el problema: donde se contradicen, escogía la paciente.

   Lo que esta prueba defiende, en orden de gravedad:

     · LOS ANTEOJOS. Blefaroplastia prohíbe lentes de contacto 2 semanas y
       manda «use sus anteojos»; rinoplastia prohíbe apoyar anteojos en la
       nariz 6 semanas. Juntas, mandan un armazón sobre unos huesos nasales
       recién operados, justo las dos semanas en que la paciente no tiene
       alternativa. La hoja tiene que dar la tercera salida, escrita.
     · EL FRÍO NUNCA SOBRE LA NARIZ. La hoja de párpados manda compresas
       sobre los ojos; copiada sola, esa compresa acaba sobre la férula.
     · UN SOLO PLAZO POR COSA. Los moretones decían 1–2 semanas en una hoja y
       2–3 en la otra. Dos plazos impresos en la misma página no informan:
       la paciente se queda con el corto, que es el que no se cumple.
     · QUE NO HAYA RENGLONES REPETIDOS. Es una hoja hecha de dos, y un signo
       de alarma impreso dos veces se lee como dos signos distintos.
     · QUE EL CALENDARIO VAYA EN ORDEN. Dos tablas pegadas una tras otra
       saltan de la semana 8 al día 3, y en un calendario el orden ES la
       instrucción.
     · QUE NO SE CAIGA NADA DE NINGUNA DE LAS DOS CIRUGÍAS.

   Uso: node prueba_rino_blefaro.mjs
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
const C = H['rino_blefaro'];
revisa('la hoja combinada existe', !!C, 'no está en el catálogo');
if (!C) { console.log('\n1 caso(s) mal'); process.exit(1); }

const plano = JSON.stringify(C.bloques);
const listas = C.bloques.filter(b => b.t === 'ul');
const renglones = [].concat(...listas.map(b => b.x));
const tablas = C.bloques.filter(b => b.t === 'tabla');
const cal = tablas.filter(b => (b.cols || [])[0] === 'Actividad')[0];

/* ---- 1. los anteojos ---- */
const anteojos = renglones.filter(y => /ANTEOJOS Y LENTES DE CONTACTO/.test(y));
revisa('LA HOJA RESUELVE EL CHOQUE DE LOS ANTEOJOS', anteojos.length === 1,
  anteojos.length + ' renglones de anteojos');
if (anteojos.length === 1){
  revisa('dice que nada se apoya en la nariz 6 semanas',
    /6 semanas/.test(anteojos[0]), anteojos[0].slice(0, 80));
  revisa('dice que los lentes de contacto esperan 2 semanas',
    /2 primeras|semana 2/i.test(anteojos[0]), '');
  revisa('y da la salida para esas dos semanas: pegados a la frente',
    /péguelos con cinta a la frente|soporte de frente/.test(anteojos[0]), '');
}
revisa('NO sobrevive el «use sus anteojos de graduación» suelto',
  !/use sus anteojos de graduación/.test(plano),
  'ese renglón manda el armazón sobre la nariz operada');
revisa('los lentes oscuros tampoco se apoyan en la nariz',
  renglones.some(y => /Lentes oscuros/.test(y) && /no se apoyan en la nariz|tampoco se apoyan/.test(y)),
  'los lentes oscuros también se apoyan en la nariz');

/* ---- 2. el frío ---- */
const frio = renglones.filter(y => /^Compresas frías/.test(y));
revisa('hay un solo renglón de compresas frías', frio.length === 1,
  frio.length + '');
revisa('EL FRÍO NUNCA VA SOBRE LA NARIZ NI SOBRE LA FÉRULA',
  frio.length === 1 && /NUNCA sobre la nariz/.test(frio[0]) &&
  /férula/i.test(frio[0]), frio[0] || '');

/* ---- 3. un solo plazo por cosa ---- */
const moret = renglones.filter(y => /^Moretones/.test(y));
revisa('los moretones se describen una sola vez', moret.length === 1,
  moret.length + ' renglones de moretones');
revisa('y con el plazo largo, 2 a 3 semanas',
  moret.length === 1 && /2 a 3 semanas/.test(moret[0]), moret[0] || '');
revisa('no queda el plazo corto de la hoja de nariz',
  !/Desaparecen en 1–2 semanas/.test(plano),
  'dos plazos para el mismo moretón');

/* ---- 4. nada repetido ---- */
listas.forEach((b, i) => {
  const vistos = new Set(b.x);
  revisa('la lista ' + (i + 1) + ' no repite renglones',
    vistos.size === b.x.length,
    b.x.filter((y, k) => b.x.indexOf(y) !== k).join(' / ').slice(0, 90));
});
const infec = renglones.filter(y => /^Enrojecimiento que se extiende/.test(y));
revisa('la infección es un solo signo de alarma, no dos', infec.length === 1,
  infec.length + '');
const actividades = cal.x.map(f => f[0]);
revisa('el calendario no repite actividades',
  new Set(actividades).size === actividades.length, '');
revisa('y no quedaron dos renglones de tratamientos faciales',
  cal.x.filter(f => /ratamientos faciales/.test(f[0])).length === 1, '');

/* ---- 5. el calendario, en orden ---- */
function dias(c){
  const t = String(c).toLowerCase().replace('–', '-');
  const n = (t.match(/\d+/g) || []).map(Number);
  if (!n.length) return 9999;
  const m = t.startsWith('mes') ? 30 : (t.startsWith('semana') ? 7 : 1);
  return n[0] * m;
}
const orden = cal.x.map(f => dias(f[1]));
revisa('EL CALENDARIO VA EN ORDEN CRONOLÓGICO',
  orden.every((v, i) => i === 0 || orden[i - 1] <= v),
  cal.x.map(f => f[1]).join(' → '));

/* ---- 6. los plazos que tienen que ganar ---- */
const fila = a => cal.x.filter(f => f[0].indexOf(a) === 0)[0];
revisa('el ejercicio completo espera 4–6 semanas, el plazo de la nariz',
  (fila('Ejercicio completo') || [])[1] === 'Semana 4–6',
  JSON.stringify(fila('Ejercicio completo')));
revisa('la alberca espera el plazo de la nariz, no el de los párpados',
  (fila('Nadar') || [])[1] === 'Semana 4–6',
  JSON.stringify(fila('Nadar')));
revisa('la cabeza elevada son 1–2 semanas, el plazo largo',
  renglones.some(y => /^Cabeza elevada/.test(y) && /1–2 semanas/.test(y)), '');
revisa('siguen los deportes de contacto hasta la semana 8–12',
  (fila('Deportes de contacto') || [])[1] === 'Semana 8–12', '');

/* ---- 7. no se cayó nada de ninguna de las dos cirugías ---- */
[['Férula y cintas', 'el cuidado de la férula'],
 ['No se suene la nariz', 'no sonarse la nariz'],
 ['columela', 'la herida de la columela'],
 ['Estornudar con la boca abierta', 'estornudar con la boca abierta'],
 ['bigotera', 'la gasa bajo la nariz'],
 ['No se frote ni se talle los ojos', 'no frotarse los ojos'],
 ['Reposo visual', 'el reposo visual'],
 ['Maquillaje en los ojos', 'el maquillaje de ojos'],
 ['amlodipino', 'el amlodipino'],
 ['metoprolol', 'el metoprolol'],
 ['captopril', 'el captopril de rescate'],
 ['baumanómetro', 'la toma de presión en casa'],
 ['55 7215 5958', 'el WhatsApp de seguimiento']
].forEach(([clave, que]) =>
  revisa('conserva ' + que, plano.indexOf(clave) >= 0, ''));

/* ---- 8. los signos de alarma propios de cada ojo y de la nariz ---- */
[['Golpe fuerte en la nariz', 'el golpe en la nariz'],
 ['líquido claro y aguado por la nariz', 'la fuga de líquido claro'],
 ['se abulta o se sale hacia adelante', 'el ojo que se abulta'],
 ['visión doble', 'la visión doble'],
 ['Dolor intenso en un ojo', 'el dolor intenso de un ojo']
].forEach(([clave, que]) =>
  revisa('conserva el signo de alarma de ' + que, plano.indexOf(clave) >= 0, ''));

/* ---- 9. higiene de la hoja ---- */
revisa('la garganta sigue colgando de la pregunta del tubo',
  C.bloques.filter(b => b.si && b.si.tubo === true).length === 4,
  C.bloques.filter(b => b.si).length + ' bloques condicionados');
revisa('pregunta por el tubo, que decide esa sección',
  (C.preguntas || []).some(q => q.id === 'tubo'), '');
revisa('no se propone sola: la combinación la escoge el médico',
  (C.coincide || []).length === 0, (C.coincide || []).join(', '));
revisa('no imprime HTML literal', !/<b>|<\/b>|<i>|<br/.test(plano), '');
revisa('lleva constancia de entrega con firma',
  C.bloques.some(b => b.t === 'firmas'), '');
['faja', 'malla hemostática', 'Clobesol', 'drenaje', 'corset'].forEach(x =>
  revisa('no habla de «' + x + '», que es de otra cirugía',
    !new RegExp(x, 'i').test(plano), ''));

/* ---- 10. las llaves que el papel necesita ----
   Faltaban `nombre` y `entrada`: el pie de cada página imprimía «undefined»
   y la hoja salía sin el párrafo de apertura que llevan las otras
   diecinueve. No se vio en el código; se vio leyendo el PDF. */
['nombre', 'entrada', 'titulo', 'version'].forEach(k =>
  revisa('la hoja trae su «' + k + '»', !!C[k], 'el pie imprimiría undefined'));
revisa('tiene las mismas llaves que sus dos hojas de origen',
  Object.keys(H['rinoplastia']).every(k => k in C) &&
  Object.keys(H['blefaroplastia']).every(k => k in C),
  Object.keys(H['rinoplastia']).filter(k => !(k in C)).join(', '));
revisa('el párrafo de entrada es el mismo de las demás hojas',
  C.entrada === H['rinoplastia'].entrada, '');

/* ---- 11. las dos hojas de origen siguen intactas ---- */
revisa('la hoja de rinoplastia sola sigue existiendo', !!H['rinoplastia'], '');
revisa('la de blefaroplastia también', !!H['blefaroplastia'], '');
revisa('y la combinada no les robó la búsqueda',
  (H['rinoplastia'].coincide || []).indexOf('rinoplastia') >= 0 &&
  (H['blefaroplastia'].coincide || []).indexOf('blefaroplastia') >= 0, '');

console.log(fallas ? `\n${fallas} caso(s) mal`
  : '\nRino + blefaro: los anteojos tienen salida, el frío no toca la nariz, ' +
    'ningún renglón se repite y el calendario va en orden.');
process.exit(fallas ? 1 : 0);
