/* ============================================================
   PRUEBA PERMANENTE — LA GUÍA DE REHABILITACIÓN FACIAL

   El 16-dic-2026 el médico pidió la guía de ejercicios faciales en el
   expediente «con un desplegable de qué ramas están afectadas» y que «pueda
   incluir todas las combinaciones posibles». Lo que esta prueba defiende:

     · que la hoja no se imprima con alguna pregunta en blanco, NI con las
       cinco ramas en «sin afectación» —una guía sin ejercicios, con membrete
       y firma, se lee como un error del consultorio—
     · las 2,916 combinaciones, una por una: cada rama parcial trae SUS
       ejercicios activos y ninguno pasivo; cada rama completa trae masaje y
       ayuda y ningún activo; una rama sana no trae nada suyo; el ojo y la
       boca seca salen sólo cuando se contestan que sí; el truco del lado
       sano no sale con los dos lados afectados
     · que ningún ejercicio salga dos veces en la misma hoja
     · que en el papel salgan los dibujos y que el pie diga qué ramas, sin
       llenarse de «sin afectación»
     · que el grado House-Brackmann se guarde y NO se imprima
     · que la explicación de los ejercicios con ayuda salga UNA vez si hay
       alguna rama completa, y ninguna si no hay
     · que el peor caso —las cinco ramas completas, ojo y boca— no pase de
       cuatro hojas: la primera versión repetía esa explicación en cada zona
       y se iba a cinco, con la firma sola en la última

   Uso: node prueba_rehabilitacion_facial.mjs [index.html] [salida.pdf]
   ============================================================ */
import playwright from '/opt/npm-tools/node_modules/playwright/index.js';
const { chromium } = playwright;
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

function dondeEste(n){
  for (const s of [n, '../' + n, '/home/claude/' + n, '/mnt/user-data/outputs/' + n]){
    try { return readFileSync(resolve(s), 'utf8'); } catch(e){}
  }
  throw new Error('No encuentro ' + n);
}

const HTML = resolve(process.argv[2] || '../index.html');
const PDF  = process.argv[3] ? resolve(process.argv[3]) : null;
const esquema = JSON.parse(dondeEste('campos.json'));
const catIND  = JSON.parse(dondeEste('indicaciones.json'));
let constantes = {};
try { constantes = JSON.parse(dondeEste('constantes.json')); } catch(e){}
if (constantes.campos) constantes = constantes.campos;

let fallas = 0;
function revisa(nombre, bien, detalle){
  console.log((bien ? '✓ ' : '✗ ') + nombre + (bien ? '' : '   → ' + (detalle || '')));
  if (!bien) fallas++;
}

const H = catIND.hojas.find(h => h.id === 'rehabilitacion_facial');
revisa('la hoja existe en el catálogo', !!H, '');
if (!H){ process.exit(1); }

const RAMAS = ['frontal','cigomatica','bucal','marginal','cervical'];
const ACTIVOS = {
  frontal:   ['Levantar las cejas','Juntar las cejas'],
  cigomatica:['Sonrisa con labios cerrados','Sonrisa mostrando los dientes de arriba','Arrugar la nariz'],
  bucal:     ['Inflar las mejillas','Labios de beso','Pasar el aire'],
  marginal:  ['Mostrar los dientes de abajo','Decir «iii» y «uuu»','Bajar las comisuras'],
  cervical:  ['Tensar el cuello'] };
const PASIVOS = {
  frontal:   ['Masaje de la frente','Ceja con ayuda'],
  cigomatica:['Masaje de la mejilla','Sonrisa con ayuda'],
  bucal:     ['Masaje del labio superior','Beso con ayuda'],
  marginal:  ['Masaje del labio inferior','Labio inferior con ayuda'],
  cervical:  ['Comisura con ayuda'] };
const OJO = ['Cerrar los ojos suavemente','Párpado con ayuda'];

/* ---------- 1. El catálogo ---------- */
const P = {}; (H.preguntas || []).forEach(q => P[q.id] = q);
revisa('pregunta el lado, obligatorio y en el pie',
  P.lado && P.lado.obligatoria && P.lado.enPie && P.lado.tipo === 'lista', '');
RAMAS.forEach(r => revisa('pregunta la rama ' + r + ' con sus tres grados, obligatoria',
  P[r] && P[r].obligatoria && P[r].tipo === 'lista' &&
  JSON.stringify(P[r].opciones.map(o => o[0])) === '["no","parcial","completa"]', ''));
revisa('ojo y boca son sí/no obligatorios',
  P.ojo && P.ojo.obligatoria && P.boca && P.boca.obligatoria, '');
revisa('House-Brackmann se pregunta pero no es obligatorio ni va al pie',
  P.hb && !P.hb.obligatoria && !P.hb.enPie, '');
const papelTexto = JSON.stringify(H.bloques).replace(/<svg.*?<\/svg>/g, '');
revisa('el papel no lleva plan médico (toxina, EMG, House-Brackmann)',
  !/toxina|botul|electromiograf|\bEMG\b|House/i.test(papelTexto), '');
revisa('el papel no manda a otro servicio',
  !/urgencias del hospital|acuda a urgencias|\b911\b|cruz roja/i.test(papelTexto), '');
revisa('todos los dibujos son SVG sin código',
  H.bloques.filter(b => b.t === 'ejercicios').every(b => b.x.every(e =>
    /^<svg[\s>]/.test(e.dibujo) && !/<script|on\w+\s*=|javascript:/i.test(e.dibujo))), '');
revisa('la hoja no se propone sola para ningún procedimiento',
  !(H.coincide || []).length && !(H.requiere || []).length, '');

/* ---------- 2. En el navegador ---------- */
const nav = await chromium.launch();
const pag = await nav.newPage({ viewport: { width: 816, height: 1056 } });
await pag.route('**/*', (r) =>
  r.request().url().startsWith('file://') ? r.continue() : r.abort());
await pag.goto('file://' + HTML);

const r = await pag.evaluate(async ({ esquema, constantes, catIND, RAMAS, ACTIVOS, PASIVOS, OJO }) => {
  const out = { errores: [] };
  const espera = (ms) => new Promise(s => setTimeout(s, ms));
  window.fetch = function(url){
    if (String(url).indexOf('indicaciones.json') >= 0){
      return Promise.resolve({ ok: true, json: () => Promise.resolve(catIND) });
    }
    return Promise.resolve({ text: () => Promise.resolve(
      JSON.stringify({ doc_id: 'DOC-X', guardado: '16/12/2026 10:00' })) });
  };
  window.print = function(){ window.__imprimio = (window.__imprimio || 0) + 1; };

  ESQUEMA = esquema; CONSTANTES = constantes; CRED = 'x'; CORREO = 'x@y.mx';
  PACIENTE = { 'Paciente': 'María Prueba', 'Paciente_ID': 'P-001', 'Edad': '50' };
  FOLIO = 'P-001'; COMO_SE_IDENTIFICO = 'por su número';
  EXPEDIENTE = { paciente: PACIENTE, documentos: [] };
  VALORES = { paciente_nombres: 'María', paciente_apellido_paterno: 'Prueba',
              proc_fecha: '2026-11-17' }; DOC_ID = '';
  TIPO = DOCUMENTOS.filter(t => t.hoja)[0];

  armaHoja();
  await espera(60);
  const sel = document.querySelector('[data-campo="indicaciones_hoja"]');
  sel.value = 'rehabilitacion_facial';
  sel.dispatchEvent(new Event('change', { bubbles: true }));
  await espera(40);

  const ctl = id => document.querySelector('[data-campo="ind_' + id + '"]');
  const pon_ = async (id, v) => { const c = ctl(id); c.value = v;
    c.dispatchEvent(new Event('change', { bubbles: true })); await espera(10); };
  const intentaImprimir = async () => {
    window.__imprimio = 0; document.getElementById('bImprimir').click();
    await espera(300); return window.__imprimio; };

  out.ochoDesplegables = ['lado','frontal','cigomatica','bucal','marginal','cervical','ojo','boca','hb']
    .every(id => !!ctl(id));
  out.ramaArrancaVacia = ctl('frontal').value === '';
  out.imprimeSinContestar = await intentaImprimir();

  // todo contestado y ninguna rama afectada
  await pon_('lado', 'izquierdo');
  for (const rm of RAMAS) await pon_(rm, 'no');
  await pon_('ojo', 'no'); await pon_('boca', 'no');
  out.estadoTodoSano = document.getElementById('estado').textContent;
  out.imprimeTodoSano = await intentaImprimir();

  // el caso de la paciente del 15-dic: cigomática y marginal parciales
  await pon_('cigomatica', 'parcial'); await pon_('marginal', 'parcial');
  await pon_('hb', 'III');
  out.estadoCaso = document.getElementById('estado').textContent;
  armaImpresion();
  const imp = document.getElementById('impresion');
  out.papelCaso = imp.innerText;
  out.dibujosCaso = imp.querySelectorAll('.ejHoja svg').length;
  out.pieCaso = (imp.querySelector('.pieimp .f') || {}).textContent || '';
  out.imprimeCaso = await intentaImprimir();
  out.hbGuardado = VALORES['ind_hb'];

  /* ---- las 2,916 combinaciones ---- */
  const titulos = () => bloquesDeHoja().filter(b => b.t === 'ejercicios')
    .flatMap(b => b.x.map(e => e.titulo));
  const encabezados = () => bloquesDeHoja().filter(b => b.t === 'h').map(b => b.x);
  const truco = () => bloquesDeHoja().some(b => /Truco para que los dos lados/.test(b.x || ''));
  let n = 0;
  const G = ['no','parcial','completa'];
  for (const lado of ['izquierdo','derecho','ambos'])
  for (let k = 0; k < 243; k++)
  for (const ojo of ['no','si'])
  for (const boca of ['no','si']){
    n++;
    VALORES['ind_lado'] = lado; VALORES['ind_ojo'] = ojo; VALORES['ind_boca'] = boca;
    let kk = k; const g = {};
    RAMAS.forEach(rm => { g[rm] = G[kk % 3]; kk = Math.floor(kk / 3); VALORES['ind_' + rm] = g[rm]; });
    const t = titulos(), hs = encabezados();
    const tag = lado + ' ' + JSON.stringify(g) + ' ojo=' + ojo + ' boca=' + boca;
    RAMAS.forEach(rm => {
      const act = ACTIVOS[rm].every(x => t.includes(x)), algunAct = ACTIVOS[rm].some(x => t.includes(x));
      const pas = PASIVOS[rm].every(x => t.includes(x)), algunPas = PASIVOS[rm].some(x => t.includes(x));
      if (g[rm] === 'parcial' && !(act && !algunPas)) out.errores.push(tag + ': ' + rm + ' parcial mal');
      if (g[rm] === 'completa' && !(pas && !algunAct)) out.errores.push(tag + ': ' + rm + ' completa mal');
      if (g[rm] === 'no' && (algunAct || algunPas)) out.errores.push(tag + ': ' + rm + ' sana con ejercicios');
    });
    const conOjo = OJO.every(x => t.includes(x)) && hs.includes('Cuidado de su ojo');
    if ((ojo === 'si') !== conOjo) out.errores.push(tag + ': ojo mal');
    if ((boca === 'si') !== hs.includes('Si siente la boca seca')) out.errores.push(tag + ': boca mal');
    if ((lado !== 'ambos') !== truco()) out.errores.push(tag + ': truco del lado sano mal');
    if (new Set(t).size !== t.length) out.errores.push(tag + ': ejercicio repetido');
    const algunaCompleta = RAMAS.some(rm => g[rm] === 'completa');
    const notaCompleta = bloquesDeHoja().filter(b => /todavía no hay movimiento/.test(b.x || '')).length;
    if (notaCompleta !== (algunaCompleta ? 1 : 0)) out.errores.push(tag + ': aviso de parálisis completa sale ' + notaCompleta + ' veces');
    const sanas = RAMAS.every(rm => g[rm] === 'no');
    if (sanas !== (sinContestarHoja().length > 0)) out.errores.push(tag + ': candado de rama afectada mal');
    if (out.errores.length > 20) break;
  }
  out.combinaciones = n;

  // el peor caso, para medirlo en papel
  VALORES['ind_lado'] = 'izquierdo';
  RAMAS.forEach(rm => VALORES['ind_' + rm] = 'completa');
  VALORES['ind_ojo'] = 'si'; VALORES['ind_boca'] = 'si';
  armaImpresion();
  imp.style.display = 'block';
  return out;
}, { esquema, constantes, catIND, RAMAS, ACTIVOS, PASIVOS, OJO });

revisa('los nueve desplegables aparecen', r.ochoDesplegables, '');
revisa('cada rama arranca en blanco', r.ramaArrancaVacia, '');
revisa('no imprime con preguntas en blanco', r.imprimeSinContestar === 0, r.imprimeSinContestar);
revisa('con las cinco ramas sanas NO imprime y lo dice',
  r.imprimeTodoSano === 0 && /al menos una rama afectada/.test(r.estadoTodoSano),
  r.imprimeTodoSano + ' · ' + r.estadoTodoSano);
revisa('caso real (cigomática + marginal parciales) queda lista para imprimir',
  /lista para imprimir/.test(r.estadoCaso), r.estadoCaso);
revisa('caso real: sale la sonrisa y el labio inferior',
  /Sonrisa con labios cerrados/.test(r.papelCaso) && /Mostrar los dientes de abajo/.test(r.papelCaso), '');
revisa('caso real: NO salen frente, ojo ni boca seca',
  !/Levantar las cejas|Cuidado de su ojo|boca seca|Cerrar los ojos/i.test(r.papelCaso), '');
revisa('caso real: salen los seis dibujos', r.dibujosCaso === 6, r.dibujosCaso);
revisa('caso real: el pie dice lado y ramas, sin «sin afectación»',
  /Lado afectado: izquierdo/.test(r.pieCaso) && /cigomática.*parcial/i.test(r.pieCaso) &&
  /marginal.*parcial/i.test(r.pieCaso) && !/frontal|no\b ·|sin afectaci/i.test(r.pieCaso), r.pieCaso);
revisa('House-Brackmann se guarda y no se imprime',
  r.hbGuardado === 'III' && !/House|Brackmann/.test(r.papelCaso), r.hbGuardado);
revisa('caso real: imprime', r.imprimeCaso === 1, r.imprimeCaso);
revisa('las 2,916 combinaciones dan lo que deben',
  r.combinaciones === 2916 && !r.errores.length,
  r.combinaciones + ' combinaciones · ' + r.errores.slice(0, 5).join(' | '));

/* ---------- 3. El peor caso, en papel de verdad ---------- */
await pag.emulateMedia({ media: 'print' });
const tarjetas = await pag.evaluate(() => {
  const a = [...document.querySelectorAll('#impresion .ejHoja .ej')];
  return a.length;
});
const pdf = await pag.pdf({ format: 'Letter', printBackground: true,
  margin: { top: '8mm', right: '4mm', bottom: '12mm', left: '4mm' } });
if (PDF) writeFileSync(PDF, pdf);
const paginas = (pdf.toString('latin1').match(/\/Type\s*\/Page[^s]/g) || []).length;
revisa('peor caso: ' + tarjetas + ' tarjetas en ' + paginas + ' hojas (máximo 4)',
  tarjetas === 11 && paginas >= 1 && paginas <= 4, tarjetas + ' / ' + paginas);

await nav.close();
console.log(fallas ? '\n' + fallas + ' FALLAS' : '\nTodo en orden.');
process.exit(fallas ? 1 : 0);
