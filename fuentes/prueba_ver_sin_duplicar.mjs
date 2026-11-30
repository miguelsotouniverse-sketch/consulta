/* ============================================================
   PRUEBA PERMANENTE — VER UNA HOJA NO CREA UN DOCUMENTO

   El 29-nov-2026 el médico lo describió así: «cada vez que quiero ver sus
   indicaciones, entro, para verlas necesito darle imprimir y sale un mensaje
   de guardando antes de imprimir, y pues se duplican y es 0 funcional». Lo
   mandó con la prueba: una paciente con CINCO «Indicaciones de alta» del
   mismo día, ninguna entregada, todas creadas por entrar a leer.

   Eran dos caminos al mismo daño:
     · para VER una hoja había que imprimirla, e imprimir guarda;
     · y escoger la hoja ensuciaba el documento, así que el guardado
       automático y el de salir de la pantalla lo escribían igual.

   Lo que esta prueba defiende:

     · QUE «VER» NO GUARDE NADA. Ni documento, ni llamada al gateway.
     · QUE ESCOGER UNA HOJA NO CREE UN DOCUMENTO: mientras no se imprima, una
       hoja que aún no existe no entra al expediente.
     · QUE IMPRIMIR SÍ LO CREE. Si se pasa de frenada y tampoco guarda al
       imprimir, la paciente se lleva una hoja que el expediente no registra,
       que es peor que la duplicada.
     · QUE UNA HOJA QUE YA EXISTE SE SIGA GUARDANDO. Ahí sí hay algo que
       conservar: la respuesta a una pregunta de la hoja, por ejemplo.

   Uso: node prueba_ver_sin_duplicar.mjs [index.html]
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

const nav = await chromium.launch();
const pag = await nav.newPage({ viewport: { width: 1100, height: 900 } });
await pag.route('**/*', (r) =>
  r.request().url().startsWith('file://') ? r.continue() : r.abort());
await pag.goto('file://' + HTML);

const r = await pag.evaluate(async ({ esquema, ind, constantes }) => {
  const out = { llamadas: [] };
  ESQUEMA = esquema; CONSTANTES = constantes;
  INDICACIONES = ind; INDICACIONES_AL = Date.now();
  FOLIO = 'P-0142'; CORREO = 'x@y.mx'; PENDIENTE_DICTADO = {};
  PACIENTE = { Paciente: 'María Prueba', Paciente_ID: 'P-0142' };
  EXPEDIENTE = { paciente: PACIENTE, documentos: [] };

  /* Se espía el gateway: cualquier intento de guardar queda anotado. */
  pide = function(accion, cuerpo){
    out.llamadas.push(accion);
    if (accion === 'documentoGuardar') return Promise.resolve({ doc_id: 'nuevo1' });
    return Promise.resolve({});
  };
  window.print = function(){ out.imprimio = (out.imprimio || 0) + 1; };

  document.getElementById('portada').classList.add('oculto');
  document.getElementById('app').classList.remove('oculto');

  /* --- 1. abre una hoja de indicaciones nueva y escoge una --- */
  TIPO = DOCUMENTOS.filter(d => d.id === 'indicaciones_alta')[0];
  DOC_ID = '';
  VALORES = { expediente_folio:'P-0142', paciente_nombres:'María',
              paciente_apellido_paterno:'Prueba', proc_fecha:'2026-11-20' };
  HOJA = INDICACIONES.hojas.filter(h => h.id === 'rinoplastia')[0];
  VALORES['indicaciones_hoja'] = HOJA.id;
  VALORES['indicaciones_version'] = HOJA.version;
  VALORES['ind_tubo'] = 'Sí';
  sucio = true;

  /* --- 2. VER --- */
  out.existeBotonVer = !!document.getElementById('bVer');
  document.getElementById('bVer').click();
  out.previaVisible = document.getElementById('impresion')
    .classList.contains('enPantalla');
  out.barra = !!document.getElementById('barraPrevia');
  out.previaTexto = document.getElementById('impresion').innerText.slice(0, 600);
  out.llamadasTrasVer = out.llamadas.slice();
  out.docIdTrasVer = DOC_ID;

  /* cerrar */
  document.querySelector('#barraPrevia .cerrar').click();
  out.cerro = !document.getElementById('impresion').classList.contains('enPantalla')
              && !document.getElementById('barraPrevia');

  /* --- 3. el guardado automático y el de salir NO deben crear nada --- */
  await guarda(true);
  out.llamadasTrasGuardado = out.llamadas.slice();
  out.docIdTrasGuardado = DOC_ID;
  out.sucioTrasGuardado = sucio;

  /* --- 4. IMPRIMIR sí crea el documento --- */
  document.getElementById('bImprimir').click();
  await new Promise(res => setTimeout(res, 400));
  out.llamadasTrasImprimir = out.llamadas.slice();
  out.docIdTrasImprimir = DOC_ID;

  /* --- 5. una hoja que YA existe se sigue guardando --- */
  out.llamadas.length = 0;
  DOC_ID = 'yaexiste';
  sucio = true;
  await guarda(true);
  out.llamadasConDocExistente = out.llamadas.slice();
  return out;
}, { esquema, ind, constantes });

revisa('el botón Ver existe en la barra del documento', r.existeBotonVer, '');
revisa('Ver enseña la hoja en pantalla', r.previaVisible, '');
revisa('con su barra, que dice que no se guardó nada',
  r.barra === true, '');
revisa('y lo que enseña es la hoja de verdad, con su título y su membrete',
  /RINOPLASTIA/i.test(r.previaTexto || '') &&
  /Miguel Soto/i.test(r.previaTexto || ''),
  (r.previaTexto || '').slice(0, 80));
revisa('VER NO LLAMA AL GATEWAY NI UNA VEZ',
  (r.llamadasTrasVer || []).length === 0,
  (r.llamadasTrasVer || []).join(', '));
revisa('y no crea documento', !r.docIdTrasVer, r.docIdTrasVer);
revisa('se cierra y deja la pantalla como estaba', r.cerro, '');

revisa('EL GUARDADO AUTOMÁTICO NO CREA LA HOJA',
  (r.llamadasTrasGuardado || []).indexOf('documentoGuardar') < 0,
  'así nacieron las cinco duplicadas');
revisa('y el documento sigue sin existir', !r.docIdTrasGuardado,
  r.docIdTrasGuardado);
revisa('y deja de estar sucio, para que no insista cada 25 segundos',
  r.sucioTrasGuardado === false, String(r.sucioTrasGuardado));

revisa('IMPRIMIR SÍ GUARDA LA HOJA',
  (r.llamadasTrasImprimir || []).indexOf('documentoGuardar') >= 0,
  'una hoja entregada que el expediente no registra es peor que una duplicada');
revisa('y el documento ya existe', r.docIdTrasImprimir === 'nuevo1',
  r.docIdTrasImprimir);
revisa('y la impresión queda registrada',
  (r.llamadasTrasImprimir || []).indexOf('impresion') >= 0, '');
revisa('se mandó a la impresora una sola vez', r.imprimio === 1,
  String(r.imprimio));

revisa('UNA HOJA QUE YA EXISTE SE SIGUE GUARDANDO',
  (r.llamadasConDocExistente || []).indexOf('documentoGuardar') >= 0,
  'se perderían las respuestas corregidas de una hoja ya entregada');

await nav.close();
console.log(fallas ? `\n${fallas} caso(s) mal`
  : '\nVer no guarda nada, escoger una hoja no crea documento, e imprimir ' +
    'sigue creándolo y registrándolo.');
process.exit(fallas ? 1 : 0);
