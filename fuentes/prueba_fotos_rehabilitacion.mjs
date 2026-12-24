/* ===========================================================================
   LAS FOTOGRAFÍAS DE LA GUÍA DE REHABILITACIÓN FACIAL
   ===========================================================================

   Qué cuida esta prueba

   1. Que los doce gestos activos traigan su fotografía y su foco, y que los
      once masajes y maniobras con ayuda NO la traigan: ahí el dibujo explica
      mejor dónde va la mano.
   2. Que ningún ejercicio haya perdido su dibujo. La foto se suma, no
      sustituye: si el gateway no sirve las imágenes, la hoja se imprime igual.
   3. Que al imprimir CON imágenes salga la foto y no el dibujo, y que al
      imprimir SIN imágenes salga el dibujo y no se rompa nada. Esto último
      es lo que de verdad importa: una paciente enfrente y la red caída.
   4. Que el recorte de cada foto se centre donde está el gesto. Una foto de
      frente recortada al centro deja la boca fuera, y en un ejercicio de boca
      eso la vuelve inútil.
   5. Que el nombre de la foto no pueda colarse como ruta ni como etiqueta.

   Uso:  node fuentes/prueba_fotos_rehabilitacion.mjs [index.html]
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
let constantes = {};
try { constantes = JSON.parse(dondeEste('constantes.json')); } catch(e){}
if (constantes.campos) constantes = constantes.campos;

let fallas = 0;
function revisa(nombre, bien, detalle){
  console.log((bien ? '✓ ' : '✗ ') + nombre + (bien ? '' : '   → ' + (detalle || '')));
  if (!bien) fallas++;
}

const H = catIND.hojas.find(h => h.id === 'rehabilitacion_facial');
if (!H){ console.log('✗ no está la hoja'); process.exit(1); }

const CON_FOTO = [
  'Levantar las cejas', 'Juntar las cejas', 'Cerrar los ojos suavemente',
  'Sonrisa con labios cerrados', 'Sonrisa mostrando los dientes de arriba',
  'Arrugar la nariz', 'Inflar las mejillas', 'Labios de beso', 'Pasar el aire',
  'Mostrar los dientes de abajo', 'Decir «iii» y «uuu»', 'Bajar las comisuras' ];
const SIN_FOTO = [
  'Masaje de la frente', 'Ceja con ayuda', 'Párpado con ayuda',
  'Masaje de la mejilla', 'Sonrisa con ayuda', 'Masaje del labio superior',
  'Beso con ayuda', 'Masaje del labio inferior', 'Labio inferior con ayuda',
  'Tensar el cuello', 'Comisura con ayuda' ];

/* ---------- 1. El catálogo ---------- */
const EJ = {};
H.bloques.filter(b => b.t === 'ejercicios').forEach(b => (b.x || []).forEach(e => { EJ[e.titulo] = e; }));

revisa('están los 23 ejercicios', Object.keys(EJ).length === 23, Object.keys(EJ).length + '');

const faltanFoto = CON_FOTO.filter(t => !EJ[t] || !EJ[t].foto);
revisa('los doce gestos activos traen fotografía', faltanFoto.length === 0, faltanFoto.join(', '));

const sobranFoto = SIN_FOTO.filter(t => EJ[t] && EJ[t].foto);
revisa('los masajes y maniobras con ayuda se quedan con dibujo',
  sobranFoto.length === 0, sobranFoto.join(', '));

const sinDibujo = Object.keys(EJ).filter(t => !String(EJ[t].dibujo || '').startsWith('<svg'));
revisa('ninguno perdió su dibujo de respaldo', sinDibujo.length === 0, sinDibujo.join(', '));

const focoMal = CON_FOTO.filter(t => {
  const k = EJ[t] && EJ[t].foco;
  return !(Number.isInteger(k) && k >= 0 && k <= 100);
});
revisa('cada fotografía dice dónde recortarse', focoMal.length === 0, focoMal.join(', '));

/* El gesto de las cejas se recorta arriba y el de la boca abajo. Si alguien
   los empareja, la mitad de las fotos dejan de enseñar lo que importa. */
revisa('las cejas se recortan más arriba que la boca',
  EJ['Levantar las cejas'].foco < EJ['Labios de beso'].foco - 20,
  EJ['Levantar las cejas'].foco + ' vs ' + EJ['Labios de beso'].foco);

const nombreMal = CON_FOTO.filter(t => !/^[a-z0-9_]+$/.test(String(EJ[t].foto)));
revisa('el nombre de la foto es sólo un nombre', nombreMal.length === 0, nombreMal.join(', '));

/* ---------- 2. La impresión ---------- */
const PIXEL = 'data:image/jpeg;base64,/9j/4AAQSkZJRgABAQEAYABgAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsL'
            + 'DBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/wAALCAABAAEBAREA/8QAFAABAAAAAA'
            + 'AAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AKp//2Q==';

const nav = await chromium.launch();
const pag = await nav.newPage({ viewport: { width: 816, height: 1056 } });
await pag.route('**/*', r => r.request().url().startsWith('file://') ? r.continue() : r.abort());
await pag.goto('file://' + HTML);

async function imprime(conImagenes){
  return await pag.evaluate(({ esquema, cat, constantes, imgs }) => {
    ESQUEMA = esquema; INDICACIONES = cat; CONSTANTES = constantes;
    TIPO = DOCUMENTOS.filter(d => d.id === 'indicaciones_alta')[0];
    HOJA = cat.hojas.filter(h => h.id === 'rehabilitacion_facial')[0];
    IMAGENES_GUIA = imgs;
    VALORES = { expediente_folio:'P-PRUEBA', paciente_nombres:'Prueba',
                paciente_apellido_paterno:'De', paciente_apellido_materno:'Fotos',
                proc_fecha:'2026-10-10', indicaciones_hoja:'rehabilitacion_facial',
                ind_lado:'derecho', ind_frontal:'parcial', ind_cigomatica:'parcial',
                ind_bucal:'parcial', ind_marginal:'parcial', ind_cervical:'parcial',
                ind_ojo:'si', ind_boca:'no' };
    PENDIENTE_DICTADO = {}; FOLIO='P-PRUEBA'; DOC_ID='ffff'; CORREO='x@y.mx';
    armaImpresion();
    const i = document.getElementById('impresion');
    const tarjetas = [...i.querySelectorAll('.ejHoja .ej')].map(t => ({
      titulo: (t.querySelector('b') || {}).textContent || '',
      foto:   !!t.querySelector('.fot img'),
      dibujo: !!t.querySelector('.dib svg'),
      pos:    t.querySelector('.fot img') ? t.querySelector('.fot img').style.objectPosition : ''
    }));
    return { tarjetas, alto: i.scrollHeight };
  }, { esquema, cat: catIND, constantes, imgs: conImagenes });
}

const todas = {};
CON_FOTO.forEach(t => { todas[EJ[t].foto] = PIXEL; });

const con = await imprime(todas);
const conFoto = con.tarjetas.filter(t => t.foto).map(t => t.titulo);
const conDib  = con.tarjetas.filter(t => t.dibujo).map(t => t.titulo);

revisa('con imágenes: los doce activos salen con fotografía',
  CON_FOTO.every(t => conFoto.includes(t)),
  CON_FOTO.filter(t => !conFoto.includes(t)).join(', '));
revisa('con imágenes: ninguna tarjeta trae foto Y dibujo a la vez',
  con.tarjetas.every(t => !(t.foto && t.dibujo)), '');
revisa('con imágenes: las maniobras siguen con dibujo',
  SIN_FOTO.filter(t => conFoto.includes(t)).length === 0, '');
revisa('con imágenes: el recorte se aplica',
  con.tarjetas.filter(t => t.foto).every(t => /^center \d+%$/.test(t.pos)), '');

const sin = await imprime({});
const sinFoto = sin.tarjetas.filter(t => t.foto);
revisa('sin imágenes: no sale ninguna fotografía', sinFoto.length === 0, '');
revisa('sin imágenes: TODAS las tarjetas salen con su dibujo',
  sin.tarjetas.length > 0 && sin.tarjetas.every(t => t.dibujo),
  sin.tarjetas.filter(t => !t.dibujo).map(t => t.titulo).join(', '));
revisa('sin imágenes la hoja se imprime igual de completa',
  sin.tarjetas.length === con.tarjetas.length,
  sin.tarjetas.length + ' vs ' + con.tarjetas.length);

/* Una imagen que no sea una imagen no debe llegar al documento. */
const basura = {}; CON_FOTO.forEach(t => { basura[EJ[t].foto] = 'javascript:alert(1)'; });
const mala = await imprime(basura);
revisa('una «imagen» que no es imagen se ignora y sale el dibujo',
  mala.tarjetas.every(t => !t.foto && t.dibujo), '');

await nav.close();
console.log(fallas ? '\n' + fallas + ' fallas.' : '\nTodo en orden.');
process.exit(fallas ? 1 : 0);
