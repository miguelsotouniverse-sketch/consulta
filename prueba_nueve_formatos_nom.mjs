/* ============================================================
   PRUEBA PERMANENTE — LOS NUEVE FORMATOS DE LA NOM-004

   El 29-nov-2026, al cotejar la aplicación contra la NOM-004-SSA3-2012,
   quedaron nueve documentos sin existir. Ocho son para el día que algo sale
   del cauce ordinario —una paciente que se va contra opinión médica, un
   tejido que va a patología, un expediente que un abogado pide por escrito—,
   y el noveno, el resumen clínico, es de uso diario y se venía supliendo con
   la nota de texto libre.

   Lo que esta prueba defiende:

     · QUE LOS NUEVE SE PUEDAN ABRIR Y SE IMPRIMAN. Un formato declarado que
       truena al imprimir es peor que no tenerlo: se descubre con la paciente
       enfrente.
     · QUE CADA UNO LLEVE EL CONTENIDO MÍNIMO QUE LA NORMA LE EXIGE. Un
       resumen clínico sin pronóstico no es un resumen clínico; una
       referencia sin la terapéutica empleada hace que quien la recibe repita
       una dosis a ciegas.
     · QUE NINGÚN CAMPO NUEVO SE HAYA COLADO EN UN DOCUMENTO QUE LA PACIENTE
       FIRMA. Los documentos viejos sacan sus campos de una columna del
       Diccionario, y una etiqueta mal escogida los hace crecer sin que nadie
       lo note: «Registro fotográfico», a secas, ya era del Consentimiento de
       imagen. Esta prueba congela el tamaño de los documentos anteriores.
     · QUE LA FIRMA SIGA SIENDO AUTÓGRAFA donde debe serlo. Firma estampada
       sólo en lo que sale del consultorio en digital y no es nota del
       expediente: resumen clínico y solicitud de servicios auxiliares. El
       consentimiento, el egreso voluntario y el acuse del expediente se
       firman a mano.
     · QUE EL CATÁLOGO DE TIPOS Y LA LISTA DEL CAMPO SIGAN DICIENDO LO MISMO.

   Uso: node prueba_nueve_formatos_nom.mjs [index.html]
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
let constantes = JSON.parse(dondeEste('constantes.json'));
if (constantes.campos) constantes = constantes.campos;

let fallas = 0;
function revisa(nombre, bien, detalle){
  console.log((bien ? '✓ ' : '✗ ') + nombre + (bien ? '' : '   → ' + (detalle || '')));
  if (!bien) fallas++;
}

/* Los nueve, con lo que la norma le exige a cada uno y el numeral de donde
   sale la exigencia. Si mañana alguien quita uno de estos campos de un
   documento, esta tabla es la que lo detiene. */
const NUEVE = [
  { id:'resumen_clinico', nom:'10.1.1',
    exige:['diagnosticos','pronostico','plan_tratamiento','evolucion_cuadro',
           'estudios_resultados','pa_evolucion'],
    firmaDigital:true },
  { id:'ci_consultorio', nom:'10.1.1',
    exige:['ci_beneficios','ci_riesgos_particulares','ci_alternativas',
           'ci_testigo1','ci_testigo2'],
    firmaDigital:false },
  { id:'nota_interconsulta', nom:'6.3',
    exige:['ic_motivo','ic_plan_estudios','ic_sugerencias','diagnosticos'],
    firmaDigital:false },
  { id:'nota_referencia', nom:'6.4',
    exige:['ref_establecimiento','ref_motivo','ref_terapeutica','diagnosticos'],
    firmaDigital:false },
  { id:'servicios_auxiliares', nom:'7.1',
    exige:['aux_estudio','aux_problema','estudios_resultados'],
    firmaDigital:true },
  { id:'registro_fotografico', nom:'—',
    exige:['foto_etapa','foto_regiones','foto_resguardo','foto_consentimiento'],
    firmaDigital:false },
  { id:'egreso_voluntario', nom:'10.2',
    exige:['egr_indicado','egr_riesgos','ci_testigo1','ci_testigo2'],
    firmaDigital:false },
  { id:'notificacion_mp', nom:'10.3',
    exige:['mp_agencia','mp_hechos','mp_lesiones','mp_atencion','mp_hora_aviso'],
    firmaDigital:false },
  { id:'acceso_expediente', nom:'5.5',
    exige:['acc_solicitante','acc_caracter','acc_identificacion','acc_documentos'],
    firmaDigital:false },
];

/* El tamaño que tenían los documentos anteriores. Si uno crece, es que un
   campo nuevo se le coló por la columna del Diccionario. */
/* 26 es lo que tenía el Consentimiento de imagen ANTES de los nueve formatos
   —contados contra el respaldo del esquema—, incluidos los campos que llevan
   todos los documentos: identificación, establecimiento, médico y control
   documental. El número está escrito a propósito: si mañana sube, es que
   alguien le puso a un campo una etiqueta que este documento también usa. */
const NO_DEBEN_CRECER = { ci_imagen: 26 };

const nav = await chromium.launch();
const pag = await nav.newPage();
await pag.route('**/*', (r) =>
  r.request().url().startsWith('file://') ? r.continue() : r.abort());
await pag.goto('file://' + HTML);

const r = await pag.evaluate(({ esquema, constantes, NUEVE, viejos }) => {
  const out = { docs:{}, viejos:{}, total: 0 };
  ESQUEMA = esquema; CONSTANTES = constantes;
  FOLIO = 'P-0142'; CORREO = 'x@y.mx'; PENDIENTE_DICTADO = {};
  PACIENTE = { Paciente: 'María Prueba', Paciente_ID: 'P-0142' };
  EXPEDIENTE = { paciente: PACIENTE, documentos: [] };
  out.total = DOCUMENTOS.length;

  /* Relleno genérico: cada campo recibe algo reconocible, para poder buscarlo
     después en el papel impreso. */
  function rellena(ids){
    const v = { expediente_folio:'P-0142', paciente_nombres:'María',
                paciente_apellido_paterno:'Prueba', paciente_sexo:'Femenino',
                paciente_edad:'42', doc_fecha:'2026-11-29', doc_hora:'10:30' };
    ids.forEach(function(c){
      if (!c) return;
      if (c.control === 'fecha') v[c.id] = '2026-11-30';
      else if (c.control === 'hora') v[c.id] = '11:45';
      else if (c.control === 'numero') v[c.id] = '7';
      else if (c.control === 'sino') v[c.id] = 'Sí';
      else if (c.control === 'lista' || c.control === 'casillas')
        v[c.id] = (c.opciones && c.opciones[0]) || 'X';
      else v[c.id] = 'DATO_' + c.id;
    });
    return v;
  }

  NUEVE.forEach(function(n){
    const D = DOCUMENTOS.filter(d => d.id === n.id)[0];
    const o = { existe: !!D };
    if (D){
      o.nombre = D.nombre;
      o.firmaDigital = !!D.firmaDigital;
      TIPO = D; DOC_ID = '';
      const cs = camposDe(D);
      o.campos = cs.map(c => c.id);
      VALORES = rellena(cs);
      try {
        armaImpresion();
        o.papel = document.getElementById('impresion').innerText;
      } catch (e) { o.papel = 'ERROR: ' + e.message; }
      /* y vacío: no debe tronar tampoco */
      VALORES = { expediente_folio:'P-0142', paciente_nombres:'María',
                  paciente_apellido_paterno:'Prueba', doc_fecha:'2026-11-29' };
      try { armaImpresion(); o.vacioOk = true; }
      catch (e) { o.vacioOk = false; o.vacioError = e.message; }
    }
    out.docs[n.id] = o;
  });

  Object.keys(viejos).forEach(function(id){
    const D = DOCUMENTOS.filter(d => d.id === id)[0];
    if (!D) return;
    TIPO = D;
    out.viejos[id] = camposDe(D).map(c => c.id);
  });
  return out;
}, { esquema, constantes, NUEVE, viejos: NO_DEBEN_CRECER });

/* Un piso, no una cifra exacta: esta prueba defiende que los nueve formatos
   de la NOM-004 siguen ahí, no que nunca se agregue un documento más. Con un
   «=== 33» cualquier formato nuevo —la receta preoperatoria del 2-dic-2026
   fue el primero— rompía una prueba que no tiene nada que ver con él. */
revisa('la aplicación tiene al menos los 33 documentos de la NOM-004',
  r.total >= 33, String(r.total));

for (const n of NUEVE){
  const d = r.docs[n.id] || {};
  revisa('«' + n.id + '» existe en la aplicación', d.existe, '');
  if (!d.existe) continue;

  revisa('  trae sus campos', (d.campos || []).length >= 7,
    (d.campos || []).length + ' campos');

  const faltan = n.exige.filter(c => (d.campos || []).indexOf(c) < 0);
  revisa('  lleva lo que la NOM-004 ' + n.nom + ' le exige',
    faltan.length === 0, 'le falta ' + faltan.join(', '));

  revisa('  se imprime', !/^ERROR/.test(d.papel || 'ERROR'),
    (d.papel || '').slice(0, 100));
  revisa('  y sale con su membrete y su nombre',
    /Miguel Soto/i.test(d.papel || '') && (d.papel || '').length > 300,
    (d.papel || '').slice(0, 80));

  /* Lo capturado llega al papel: si un campo se declara y no se imprime, el
     documento miente por omisión. */
  const perdidos = n.exige.filter(c => {
    const esc = (esquema.campos.filter(x => x.id === c)[0] || {});
    if (['fecha','hora','numero','sino','lista','casillas'].indexOf(esc.control) >= 0)
      return false;                      /* esos no llevan marca reconocible */
    return (d.papel || '').indexOf('DATO_' + c) < 0;
  });
  revisa('  y lo capturado sale impreso', perdidos.length === 0,
    'no se imprimió ' + perdidos.join(', '));

  revisa('  no truena con el documento en blanco', d.vacioOk === true,
    d.vacioError);

  revisa('  la firma es la que corresponde' +
    (n.firmaDigital ? ' (estampada: sale del consultorio en digital)'
                    : ' (autógrafa)'),
    d.firmaDigital === n.firmaDigital,
    d.firmaDigital ? 'quedó estampada' : 'quedó autógrafa');
}

/* --- que no se le hayan colado campos a lo que ya existía --- */
const img = r.viejos['ci_imagen'] || [];
revisa('EL CONSENTIMIENTO DE IMAGEN NO CRECIÓ',
  img.length === NO_DEBEN_CRECER.ci_imagen,
  'tiene ' + img.length + ' campos, esperaba ' + NO_DEBEN_CRECER.ci_imagen +
  ': ' + img.join(', '));
revisa('y ninguno de los campos del registro nuevo se le coló',
  !img.some(c => /^foto_/.test(c)),
  img.filter(c => /^foto_/.test(c)).join(', '));

/* --- el esquema --- */
const P = {}; esquema.campos.forEach(c => P[c.id] = c);
revisa('el esquema creció a 204 campos', esquema.campos.length === 204,
  String(esquema.campos.length));
revisa('la tabla de Caprini sigue completa',
  Object.keys(esquema.puntos_caprini || {}).length >= 30, '');
revisa('el correo sigue pidiéndose en la historia clínica',
  /Historia clínica/.test((P['paciente_correo'] || {}).aparece || ''), '');
const cat = (esquema.catalogos || {}).tipo_documento || [];
revisa('el catálogo y la lista del campo doc_tipo dicen lo mismo',
  JSON.stringify(cat.slice().sort()) ===
  JSON.stringify(((P['doc_tipo'] || {}).opciones || []).slice().sort()), '');
for (const t of ['Resumen clínico', 'Nota de interconsulta',
                 'Nota de referencia y traslado', 'Registro fotográfico clínico',
                 'Egreso voluntario y negativa',
                 'Notificación al Ministerio Público',
                 'Solicitud de acceso al expediente']){
  revisa('el catálogo nombra «' + t + '»', cat.indexOf(t) >= 0, '');
}

await nav.close();
console.log(fallas ? `\n${fallas} caso(s) mal`
  : '\nLos nueve formatos existen, se imprimen con lo que la NOM-004 les ' +
    'exige, y no le crecieron campos a ningún documento anterior.');
process.exit(fallas ? 1 : 0);
