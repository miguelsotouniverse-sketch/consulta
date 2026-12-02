/* ============================================================
   PRUEBA PERMANENTE — LA FIRMA VISUAL

   El médico pidió poder mandar una receta en digital, ya firmada, sin
   imprimir-firmar-escanear. Y pidió que NO siempre: que el sistema deje
   escoger documento por documento.

   Esta prueba comprueba que:
     · sin encender nada, el documento sale como siempre: línea en blanco y
       el pie dice «Firma autógrafa»  ← lo de hoy no se rompe;
     · encendida, aparece la firma dibujada ENCIMA de la línea;
     · encendida, el pie ya NO dice «Firma autógrafa», porque no lo es;
     · la decisión se guarda en `doc_estado_firma`, que ya existía en el
       esquema — no en una columna nueva;
     · si no hay firma cargada en las constantes, no pasa nada y todo sigue
       siendo manual;
     · y DÓNDE NO EXISTE. El 15-nov-2026 el médico lo acotó: «la firma digital
       únicamente sirve para mandar un documento digital a un paciente, digamos
       una receta. Pero no sirve para mi expediente clínico del consultorio.
       Los del consultorio siempre se deben firmar en papel a mano.» Así que
       una nota clínica NO se puede estampar —ni aunque traiga guardado el
       valor «Firmado» de antes, de cuando la casilla salía en todos lados— y
       la casilla no se le ofrece siquiera.

   Uso: node prueba_firma_visual.mjs [index.html] [recetas.json]
   ============================================================ */
import playwright from '/opt/npm-tools/node_modules/playwright/index.js';
const { chromium } = playwright;
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

function dondeEste(nombre){
  const sitios = [nombre, '../' + nombre, '/home/claude/' + nombre,
                  '/mnt/user-data/outputs/' + nombre];
  for (const s of sitios){ try { return readFileSync(resolve(s), 'utf8'); } catch(e){} }
  throw new Error('No encuentro ' + nombre);
}

const HTML = resolve(process.argv[2] || 'index.html');
const REC  = resolve(process.argv[3] || 'recetas.json');
const esquema = JSON.parse(dondeEste('campos.json'));
const cat = JSON.parse(dondeEste('recetas.json'));
let constantes = JSON.parse(dondeEste('constantes.json'));
if (constantes.campos) constantes = constantes.campos;

const nav = await chromium.launch();
const pag = await nav.newPage({ viewport: { width: 816, height: 1056 } });
await pag.route('**/*', (r) =>
  r.request().url().startsWith('file://') ? r.continue() : r.abort());
await pag.goto('file://' + HTML);

let fallas = 0;
function revisa(nombre, bien, detalle){
  console.log((bien ? '✓ ' : '✗ ') + nombre + (bien ? '' : '   → ' + detalle));
  if (!bien) fallas++;
}

revisa('las constantes traen una firma cargada',
  !!constantes['medico_firma'] && /^data:image\//.test(constantes['medico_firma']),
  String(constantes['medico_firma']).slice(0, 40));

const r = await pag.evaluate(async ({ esquema, cat, constantes }) => {
  const base = function(con){
    ESQUEMA = esquema; CONSTANTES = con;
    RECETAS = cat; RECETAS_AL = Date.now();
    TIPO = DOCUMENTOS.filter(function(d){ return d.id === 'receta_post'; })[0];
    PLANTILLA = cat.plantillas.filter(function(p){ return p.id === 'deep_plane'; })[0];
    VALORES = {
      expediente_folio:'P-PRUEBA', paciente_nombres:'María Fernanda',
      paciente_apellido_paterno:'Hernández', paciente_apellido_materno:'Villaseñor',
      paciente_sexo:'Femenino', paciente_edad:'48',
      rx_plantilla:'deep_plane', rx_peni:'no', rx_sulfa:'no', rx_bichat:'no',
      rx_blefaro:'no', rx_renal:'no', rx_sintram:'',
      rx_renglones: renglonesDe(PLANTILLA, estadoReceta())
    };
    PENDIENTE_DICTADO = {}; FOLIO='P-PRUEBA'; DOC_ID='ffff'; CORREO='x@y.mx';
  };
  const imprime = function(){
    armaImpresion();
    const i = document.getElementById('impresion');
    return { texto: i.innerText,
             rubricas: i.querySelectorAll('img.rubrica').length,
             firmas: i.querySelectorAll('.firma').length };
  };

  const out = {};

  /* --- 1. apagada: como siempre --- */
  base(constantes);
  out.apagadaEstado = VALORES['doc_estado_firma'];
  const a = imprime();
  out.apagadaRubricas = a.rubricas;
  out.apagadaDiceAutografa = /Firma autógrafa/.test(a.texto);
  out.apagadaFirmas = a.firmas;

  /* --- 2. encendida --- */
  VALORES['doc_estado_firma'] = 'Firmado';
  const b = imprime();
  out.encendidaRubricas = b.rubricas;
  out.encendidaDiceAutografa = /Firma autógrafa/.test(b.texto);
  out.encendidaPie = /medio electrónico/.test(b.texto);
  out.unaRubricaPorFirma = (b.rubricas === b.firmas);

  /* --- 3. la rúbrica va ENCIMA de la línea --- */
  const f = document.querySelector('#impresion .firma');
  const hijos = [...f.children].map(function(x){ return x.className || x.tagName; });
  out.ordenDentroDeLaFirma = hijos;

  /* --- 4. sin firma en las constantes, nada cambia --- */
  const sinFirma = JSON.parse(JSON.stringify(constantes));
  delete sinFirma['medico_firma'];
  base(sinFirma);
  VALORES['doc_estado_firma'] = 'Firmado';
  const c = imprime();
  out.sinConstanteRubricas = c.rubricas;
  out.sinConstanteDiceAutografa = /Firma autógrafa/.test(c.texto);

  /* --- 5. una nota clínica: NO se estampa, pase lo que pase --- */
  base(constantes);
  TIPO = DOCUMENTOS.filter(function(d){ return d.id === 'nota_evolucion'; })[0];
  PLANTILLA = null;
  VALORES['doc_estado_firma'] = 'Firmado';   /* valor guardado de antes */
  arma(); vuelca();
  const d = imprime();
  out.notaRubricas = d.rubricas;
  out.notaDiceAutografa = /Firma autógrafa/.test(d.texto);
  pinta();
  out.notaCasillaOculta = $('etqFirmar').classList.contains('oculto');

  /* --- 6. una solicitud de gabinete y una receta: ahí sí --- */
  base(constantes);
  TIPO = DOCUMENTOS.filter(function(d){ return d.id === 'estudios_gabinete'; })[0];
  PLANTILLA = null;
  VALORES['doc_estado_firma'] = 'Firmado';
  arma(); vuelca();
  out.gabineteRubricas = imprime().rubricas;
  pinta();
  out.gabineteCasillaVisible = !$('etqFirmar').classList.contains('oculto');

  base(constantes);   /* receta_post */
  pinta();
  out.recetaCasillaVisible = !$('etqFirmar').classList.contains('oculto');

  /* --- 7. el reparto completo, documento por documento --- */
  out.conFirma = DOCUMENTOS.filter(function(x){ return x.firmaDigital; })
    .map(function(x){ return x.id; });
  out.expedienteSinFirma = ['hoja_frontal','historia_clinica','nota_evolucion',
    'nota_procedimiento','nota_preoperatoria','ci_quirurgico','ci_rellenos',
    'ci_toxina','ci_imagen','aviso_privacidad','convenio']
    .filter(function(id){
      const t = DOCUMENTOS.filter(function(x){ return x.id === id; })[0];
      return t && t.firmaDigital;
    });

  return out;
}, { esquema, cat, constantes });

revisa('apagada, el documento arranca sin estado de firma',
  !r.apagadaEstado, String(r.apagadaEstado));
revisa('apagada, no se estampa ninguna firma', r.apagadaRubricas === 0,
  r.apagadaRubricas + ' rúbricas');
revisa('apagada, el pie sigue diciendo «Firma autógrafa»', r.apagadaDiceAutografa,
  'cambió el pie de un documento sin firmar');
revisa('encendida, la firma se estampa en cada pliego',
  r.encendidaRubricas > 0 && r.unaRubricaPorFirma,
  r.encendidaRubricas + ' rúbricas para ' + r.apagadaFirmas + ' firmas');
revisa('encendida, el pie ya NO dice «Firma autógrafa»', !r.encendidaDiceAutografa,
  'seguía afirmando que era autógrafa');
revisa('encendida, el pie dice que se emitió por medio electrónico', r.encendidaPie,
  'falta la aclaración');
revisa('la firma va ENCIMA de la línea',
  r.ordenDentroDeLaFirma[0] === 'rubrica' && r.ordenDentroDeLaFirma[1] === 'linea',
  r.ordenDentroDeLaFirma.join(' → '));
revisa('sin firma en las constantes no se estampa nada',
  r.sinConstanteRubricas === 0, r.sinConstanteRubricas + ' rúbricas');
revisa('sin firma en las constantes el pie vuelve a «Firma autógrafa»',
  r.sinConstanteDiceAutografa, 'el pie quedó mal');
/* El expediente del consultorio se firma a mano, sobre papel. Estas tres son
   las que impiden que una nota clínica salga con la rúbrica estampada. */
revisa('una NOTA CLÍNICA no se estampa, ni con «Firmado» guardado de antes',
  r.notaRubricas === 0, r.notaRubricas + ' rúbricas en la nota de evolución');
revisa('y su pie sigue diciendo «Firma autógrafa», que es la verdad',
  r.notaDiceAutografa, 'el pie afirmaba firma electrónica en una nota de papel');
revisa('y a la nota clínica ni siquiera se le ofrece la casilla',
  r.notaCasillaOculta, 'la casilla salía en un documento del expediente');

revisa('la solicitud de gabinete sí se puede mandar firmada',
  r.gabineteRubricas === 1, r.gabineteRubricas + ' rúbricas');
revisa('y ahí la casilla sí aparece', r.gabineteCasillaVisible, '');
revisa('en la receta también', r.recetaCasillaVisible, '');
revisa('ningún documento del expediente permite firma digital',
  r.expedienteSinFirma.length === 0, r.expedienteSinFirma.join(', '));
/* Nueve, y cada uno sale del consultorio en digital: las tres recetas, la
   solicitud de gabinete, la orden y la constancia que se mandan por correo,
   —desde el 28-nov-2026, a petición expresa del médico— la nota médica de
   texto libre, que nació de una constancia para un trámite y se manda igual,
   y —desde el 29-nov-2026, con los nueve formatos de la NOM-004— el resumen
   clínico y la solicitud de servicios auxiliares, que viajan por correo a la
   institución y al laboratorio de patología, y —desde el 2-dic-2026— la
   receta preoperatoria, que por definición se entrega antes de la cirugía y
   casi siempre se manda por correo en la consulta previa: si tuviera que
   recogerse firmada en el consultorio, el día anterior ya habría pasado.

   Los otros siete formatos nuevos NO están aquí, y es a propósito: la
   interconsulta, la referencia y el registro fotográfico son notas del
   expediente, y el consentimiento de consultorio, el egreso voluntario, la
   notificación al Ministerio Público y el acuse del expediente llevan firma
   de la paciente o de testigos sobre el papel. La regla no se movió.

   Si algún día son diez, que sea a propósito y no por descuido. */
const DEBEN_LLEVARLA = ['receta', 'receta_post', 'receta_preop',
  'estudios_gabinete', 'orden_internamiento', 'constancia_acompanante',
  'nota_libre', 'resumen_clinico', 'servicios_auxiliares'];
revisa('la lista de los que sí es corta y explícita',
  r.conFirma.length === DEBEN_LLEVARLA.length &&
  DEBEN_LLEVARLA.every(id => r.conFirma.indexOf(id) >= 0),
  r.conFirma.join(', '));
revisa('y los formatos nuevos que se firman a mano no se colaron en ella',
  !['ci_consultorio', 'egreso_voluntario', 'notificacion_mp',
    'acceso_expediente', 'nota_interconsulta', 'nota_referencia',
    'registro_fotografico'].some(id => r.conFirma.indexOf(id) >= 0),
  r.conFirma.join(', '));

await nav.close();
console.log(fallas ? `\n${fallas} caso(s) mal`
                   : '\nFirma visual: se enciende documento por documento.');
process.exit(fallas ? 1 : 0);
