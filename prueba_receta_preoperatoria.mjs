/* ============================================================
   PRUEBA PERMANENTE — RECETA PREOPERATORIA

   El 2-dic-2026 el médico pidió «un formato para imprimir las recetas de los
   medicamentos que toman mis pacientes el día antes del Deep Plane»:
   amlodipino, y valaciclovir cuando además lleva láser CO₂.

   Los dos medicamentos YA estaban dentro de las recetas posoperatorias, y sus
   textos ya decían que empiezan antes de la cirugía. Lo que fallaba era el
   momento de entrega: esa receta se da al alta, cuando el día anterior ya
   pasó, así que la paciente no tenía con qué surtirlos a tiempo.

   Lo que esta prueba defiende:

     · QUE EL DOCUMENTO EXISTA Y SE IMPRIMA, con su propio título.
     · QUE EL VALACICLOVIR SALGA SÓLO SI HAY LÁSER. La profilaxis antiviral
       es del láser ablativo; sin láser, ese renglón no aplica.
     · QUE EL AMLODIPINO VAYA SIEMPRE, sin condición.
     · QUE NO SE COLE EL METOPROLOL, que en su protocolo arranca el día del
       alta y no antes.
     · QUE LOS DOS RENGLONES AVISEN QUE SE REPITEN EN LA RECETA DE ALTA. Es
       el riesgo propio de este documento: dos recetas con el mismo
       antihipertensivo pueden leerse como dos tratamientos, y eso es una
       doble dosis.
     · QUE EL SELECTOR NO MEZCLE MOMENTOS. Dentro del documento
       preoperatorio sólo debe ofrecerse la plantilla preoperatoria, y dentro
       de la receta de alta sólo las de alta: veinticinco opciones de las que
       veinticuatro están mal es una trampa, no una ayuda.
     · QUE CAPTURAR «DEEP PLANE» SIGA PROPONIENDO SU RECETA DE ALTA y no la
       preoperatoria.

   Uso: node prueba_receta_preoperatoria.mjs [index.html]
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
const rec = JSON.parse(dondeEste('recetas.json'));
let constantes = JSON.parse(dondeEste('constantes.json'));
if (constantes.campos) constantes = constantes.campos;

let fallas = 0;
function revisa(nombre, bien, detalle){
  console.log((bien ? '✓ ' : '✗ ') + nombre + (bien ? '' : '   → ' + (detalle || '')));
  if (!bien) fallas++;
}

/* ---------------- el catálogo ---------------- */
const PRE = rec.plantillas.filter(p => p.id === 'preoperatoria')[0];
revisa('la plantilla preoperatoria existe', !!PRE, '');
if (PRE){
  const n = PRE.medicamentos.map(m => m.nombre).join(' | ');
  revisa('lleva exactamente dos renglones', PRE.medicamentos.length === 2, n);
  revisa('amlodipino', /Amlodipino/.test(n), n);
  revisa('valaciclovir', /Valaciclovir/.test(n), n);
  revisa('NO lleva metoprolol: arranca el día del alta',
    !/Metoprolol/.test(n), n);
  const vala = PRE.medicamentos.filter(m => /Valaciclovir/.test(m.nombre))[0];
  const amlo = PRE.medicamentos.filter(m => /Amlodipino/.test(m.nombre))[0];
  revisa('el valaciclovir depende del láser CO₂',
    vala && vala.si && vala.si.co2 === true, JSON.stringify(vala && vala.si));
  revisa('el amlodipino va siempre, sin condición', amlo && !amlo.si, '');
  revisa('la receta pregunta por el láser, y es obligatoria',
    (PRE.preguntas || []).some(q => q.id === 'co2' && q.obligatoria), '');
  revisa('AMBOS AVISAN QUE SE REPITEN EN LA RECETA DE ALTA',
    PRE.medicamentos.every(m => /no una dosis adicional/.test(m.indicacion)),
    'dos recetas con el mismo antihipertensivo se leen como dos tratamientos');
  revisa('el amlodipino conserva el «la mañana anterior»',
    /MAÑANA ANTERIOR/.test(amlo.indicacion), '');
  revisa('el valaciclovir conserva el «el día antes»',
    /día ANTES/.test(vala.indicacion), '');
  revisa('no se propone sola por el procedimiento',
    !(PRE.coincide || []).length && !(PRE.requiere || []).length, '');
  revisa('el título impreso la distingue de la receta de alta',
    /antes de la cirugía/.test(PRE.sufijoTitulo || ''),
    'las dos se titularían «RECETA» y traerían amlodipino');
  revisa('y le dice a la paciente qué hacer con el papel',
    /NO son dosis adicionales/.test(PRE.paraPaciente || ''), '');
}
revisa('todas las demás recetas están marcadas como posoperatorias',
  rec.plantillas.filter(p => (p.momento || 'post') === 'post').length ===
  rec.plantillas.length - 1,
  rec.plantillas.filter(p => !p.momento).map(p => p.id).join(', '));
revisa('el catálogo de tipos nombra la receta preoperatoria',
  (esquema.catalogos.tipo_documento || []).indexOf('Receta preoperatoria') >= 0,
  '');

/* ---------------- la aplicación ---------------- */
const nav = await chromium.launch();
const pag = await nav.newPage({ viewport: { width: 1100, height: 900 } });
await pag.route('**/*', (r) =>
  r.request().url().startsWith('file://') ? r.continue() : r.abort());
await pag.goto('file://' + HTML);

const r = await pag.evaluate(async ({ esquema, rec, constantes }) => {
  const out = {};
  const espera = (ms) => new Promise(res => setTimeout(res, ms));
  ESQUEMA = esquema; CONSTANTES = constantes;
  RECETAS = rec; RECETAS_AL = Date.now();
  FOLIO = 'P-0142'; CORREO = 'x@y.mx'; PENDIENTE_DICTADO = {};
  PACIENTE = { Paciente: 'María Prueba', Paciente_ID: 'P-0142' };
  EXPEDIENTE = { paciente: PACIENTE, documentos: [] };
  document.getElementById('portada').classList.add('oculto');
  document.getElementById('app').classList.remove('oculto');

  const D = DOCUMENTOS.filter(d => d.id === 'receta_preop')[0];
  out.existe = !!D;
  if (!D) return out;
  out.nombre = D.nombre;
  out.firmaDigital = !!D.firmaDigital;
  out.momento = D.momento;

  /* el selector dentro del documento preoperatorio */
  TIPO = D; DOC_ID = '';
  VALORES = { expediente_folio:'P-0142', paciente_nombres:'María',
              paciente_apellido_paterno:'Prueba', paciente_sexo:'Femenino',
              paciente_edad:'46', doc_fecha:'2026-12-02',
              /* los hereda `heredaProcedimiento()` del consentimiento */
              proc_nombre:'Deep Plane Facelift + láser CO₂',
              proc_fecha:'2026-12-10' };
  armaReceta();
  await espera(200);
  let sel = document.querySelector('#formulario select');
  out.opcionesPre = sel ? [...sel.options].map(o => o.value).filter(Boolean) : [];

  /* se escoge y se arman los renglones, sin láser.
     Ojo: armaReceta() reconstruye VALORES, así que el procedimiento heredado
     se vuelve a poner aquí tal como lo deja heredaProcedimiento(). */
  VALORES['proc_nombre'] = 'Deep Plane Facelift + láser CO₂';
  VALORES['proc_fecha'] = '2026-12-10';
  VALORES['rx_plantilla'] = 'preoperatoria';
  VALORES['rx_co2'] = 'no';
  PLANTILLA = rec.plantillas.filter(p => p.id === 'preoperatoria')[0];
  VALORES['rx_renglones'] = renglonesDe(PLANTILLA, estadoReceta());
  out.sinLaser = VALORES['rx_renglones'].map(m => m.nombre);
  try { armaImpresion();
    out.papelSinLaser = document.getElementById('impresion').innerText; }
  catch (e) { out.papelSinLaser = 'ERROR: ' + e.message; }

  /* y con láser */
  VALORES['rx_co2'] = 'si';
  VALORES['rx_renglones'] = renglonesDe(PLANTILLA, estadoReceta());
  out.conLaser = VALORES['rx_renglones'].map(m => m.nombre);
  try { armaImpresion();
    out.papelConLaser = document.getElementById('impresion').innerText; }
  catch (e) { out.papelConLaser = 'ERROR: ' + e.message; }

  /* sin contestar el láser, la receta no se imprime */
  delete VALORES['rx_co2'];
  out.faltaLaser = sinContestar().join(' | ');

  /* el selector dentro de la receta de alta */
  TIPO = DOCUMENTOS.filter(d => d.id === 'receta_post')[0];
  DOC_ID = '';
  VALORES = { expediente_folio:'P-0142', paciente_nombres:'María',
              paciente_apellido_paterno:'Prueba' };
  armaReceta();
  await espera(200);
  sel = document.querySelector('#formulario select');
  out.opcionesPost = sel ? [...sel.options].map(o => o.value).filter(Boolean) : [];

  /* y lo que se propone al capturar un Deep Plane, en cada documento */
  VALORES = { proc_nombre: 'Deep Plane Facelift' };
  TIPO = DOCUMENTOS.filter(d => d.id === 'receta_post')[0];
  let p = plantillaSugerida(); out.sugierePost = p ? p.id : null;
  TIPO = DOCUMENTOS.filter(d => d.id === 'receta_preop')[0];
  p = plantillaSugerida(); out.sugierePre = p ? p.id : null;
  return out;
}, { esquema, rec, constantes });

revisa('el documento «Receta preoperatoria» existe en la aplicación',
  r.existe, '');
revisa('y se firma como las demás recetas que salen en digital',
  r.firmaDigital === true, '');

revisa('EL SELECTOR DEL DOCUMENTO PREOPERATORIO OFRECE SÓLO LA SUYA',
  r.opcionesPre && r.opcionesPre.length === 1 &&
  r.opcionesPre[0] === 'preoperatoria',
  (r.opcionesPre || []).join(', '));
revisa('y el de la receta de alta no la ofrece',
  (r.opcionesPost || []).indexOf('preoperatoria') < 0 &&
  (r.opcionesPost || []).length > 20,
  (r.opcionesPost || []).length + ' opciones');

revisa('SIN LÁSER: sólo el amlodipino',
  (r.sinLaser || []).length === 1 && /Amlodipino/.test(r.sinLaser[0]),
  (r.sinLaser || []).join(' | '));
revisa('CON LÁSER: amlodipino y valaciclovir',
  (r.conLaser || []).length === 2 &&
  (r.conLaser || []).some(x => /Valaciclovir/.test(x)),
  (r.conLaser || []).join(' | '));
revisa('sin contestar el láser la receta no se imprime',
  /láser/i.test(r.faltaLaser || ''), r.faltaLaser);

revisa('EL PAPEL SE TITULA DISTINTO QUE LA RECETA DE ALTA',
  /RECETA — ANTES DE LA CIRUGÍA/i.test(r.papelConLaser || ''),
  (r.papelConLaser || '').replace(/\n/g, ' ⏎ ').slice(0, 220));
revisa('y el papel advierte que no se duplique la dosis',
  /no una dosis adicional/.test(r.papelConLaser || ''), '');
revisa('y le dice a la paciente que surta hoy',
  /Surta estos medicamentos HOY/.test(r.papelConLaser || ''), '');
revisa('sin decirle que la conserve hasta terminar el tratamiento',
  !/Consérvela hasta terminar/.test(r.papelConLaser || ''),
  'ésa es la línea de la receta de alta');
revisa('el papel sin láser no menciona el valaciclovir',
  !/Valaciclovir/i.test(r.papelSinLaser || ''), '');
/* La ficha. La preoperatoria es la única receta sin procedimiento escrito en
   la plantilla —sirve para la cirugía que diga el expediente—, así que el
   renglón tiene que caer al nombre heredado del consentimiento en vez de
   imprimir «—». Y la fecha de la cirugía va porque la indicación dice «la
   MAÑANA ANTERIOR»: sin la fecha, eso no es una instrucción. */
revisa('la ficha nombra la cirugía heredada del consentimiento',
  /Deep Plane Facelift/.test(r.papelConLaser || '') &&
  !/Procedimiento\s*—/.test(r.papelConLaser || ''), '');
revisa('Y TRAE LA FECHA DE LA CIRUGÍA, que es el «anterior a qué día»',
  /Fecha de la cirugía\s*10 de diciembre de 2026/.test(
    (r.papelConLaser || '').replace(/\n/g, ' ')), '');

revisa('«Deep Plane» en la receta de alta sigue proponiendo la suya',
  r.sugierePost === 'deep_plane', String(r.sugierePost));
revisa('y en la preoperatoria no propone ninguna plantilla de alta',
  r.sugierePre === null, String(r.sugierePre));

await nav.close();
console.log(fallas ? `\n${fallas} caso(s) mal`
  : '\nLa receta preoperatoria existe, el valaciclovir depende del láser, y ' +
    'los dos momentos no se mezclan.');
process.exit(fallas ? 1 : 0);
