/* ============================================================
   PRUEBA PERMANENTE — KITOSCELL Q Y SILICÓN

   El 20-dic-2026 el médico pidió meter en TODOS sus procedimientos, en su
   expediente y en el de la Dra. Damián, el cuidado de la cicatriz:
   Kitoscell Q días 3 a 14 y silicón desde el día 14, mínimo 3 meses y
   hasta 6. Lo que esta prueba defiende:

     · cada hoja con heridas lo trae, y su receta también
     · la hoja y la receta dicen el MISMO día de inicio
     · donde la receta trae ungüento con antibiótico, el Kitoscell entra el
       día 8, cuando el ungüento termina, y no encima
     · ninguna hoja manda aplicar «el ungüento indicado en su receta» si la
       receta no trae ungüento
     · nadie sigue con la silicona «a partir del mes 1»
     · cara con gel, cuerpo con lámina
     · los procedimientos sin incisión (láser, Morpheus8, punciones, pómulo
       por boca) NO lo llevan

   Uso: node prueba_kitoscell.mjs   (desde la raíz del repositorio)
   ============================================================ */
import { readFileSync } from 'node:fs';

const IND = JSON.parse(readFileSync('indicaciones.json', 'utf8'));
const RX  = JSON.parse(readFileSync('recetas.json', 'utf8'));
const H = Object.fromEntries(IND.hojas.map(h => [h.id, h]));
const P = Object.fromEntries(RX.plantillas.map(p => [p.id, p]));

let fallas = 0;
function revisa(nombre, bien, detalle){
  console.log((bien ? '✓ ' : '✗ ') + nombre + (bien ? '' : '   → ' + (detalle || '')));
  if (!bien) fallas++;
}

// hoja -> [receta, silicón]
const CON = {
  deep_plane:['deep_plane','gel'], lifting_ceja:['lifting_ceja','gel'],
  deep_plane_co2:['deep_plane_co2','gel'], facial_combinada:['facial_combinada','gel'],
  otoplastia:['otoplastia','gel'], aloplastia:['aloplastia','gel'],
  mentoplastia:['mentoplastia','gel'], rinoplastia:['rinoplastia','gel'],
  blefaroplastia:['blefaroplastia','gel'], rino_blefaro:['rino_blefaro','gel'],
  lipoescultura:['body360','lámina'], lipoescultura_sola:['lipoescultura','lámina'],
  lipotransferencia_gluteos:['body360','lámina'], body500:['body360','lámina'],
  tummy360:['body360','lámina'], body360_ribxcar:['body360_ribxcar','lámina'],
  lipo_rino:['lipo_rino','lámina'], mastopexia:['mastopexia','lámina'],
  reduccion_mamaria:['reduccion_mamaria','lámina'],
  mamoplastia_aumento:['mamoplastia_aumento','lámina'],
  cambio_implantes:['cambio_implantes','lámina'],
  abdominoplastia:['abdominoplastia','lámina'], cuerpo_combinada:['cuerpo_combinada','lámina'],
};
const SIN_HOJA = ['ribxcar','implantes_pomulo','eco2','morpheus8','nanofat',
  'endolift_facial','endolift_co2','endolift_corporal','cellfina','preoperatorias'];
const SIN_RX = ['preoperatoria','ribxcar','implantes_pomulo','eco2','morpheus8',
  'nanofat','endolift','endolift_co2','cellfina'];

const texto = o => JSON.stringify(o);
const diaHoja = h => { const m = texto(h).match(/Kitoscell Q gel: a partir del día (\d+)/); return m ? +m[1] : null; };

for (const [hid, [pid, sil]] of Object.entries(CON)){
  const h = H[hid], p = P[pid];
  if (!h || !p){ revisa(hid + ' existe con su receta', false, 'falta ' + (!h ? hid : pid)); continue; }
  const dh = diaHoja(h);
  const k = p.medicamentos.find(m => m.nombre.includes('Kitoscell Q'));
  const dr = k ? +k.duracion.match(/Días (\d+)/)[1] : null;
  revisa(hid + ': la hoja trae Kitoscell Q', dh !== null);
  revisa(hid + ': la receta ' + pid + ' trae Kitoscell Q', !!k);
  revisa(hid + ': hoja y receta empiezan el mismo día', dh === dr, 'hoja ' + dh + ' · receta ' + dr);
  const ung = p.medicamentos.some(m => m.nombre.includes('ungüento'));
  if (ung) revisa(hid + ': con ungüento, el Kitoscell espera al día 8', dh === 8, 'día ' + dh);
  if (!ung) revisa(hid + ': no manda un ungüento que la receta no trae',
                   !texto(h).includes('ungüento indicado en su receta'));
  const siliconHoja = sil === 'gel' ? 'Gel de silicón' : 'Lámina de silicón';
  revisa(hid + ': silicón en ' + sil, texto(h).includes(siliconHoja) &&
         p.medicamentos.some(m => m.nombre.startsWith(siliconHoja)));
  revisa(hid + ': silicón mínimo 3 meses y hasta 6', /mínimo 3 meses[^"]*6 meses/.test(texto(h)));
}

for (const h of IND.hojas)
  revisa(h.id + ': sin la silicona del mes 1',
         !/inicie gel o parches de silicona|inicio de silicona/.test(texto(h)));
for (const hid of SIN_HOJA) if (H[hid])
  revisa(hid + ': sin incisión, no lleva Kitoscell', !texto(H[hid]).includes('Kitoscell'));
for (const pid of SIN_RX) if (P[pid])
  revisa('receta ' + pid + ': sin incisión, no lleva Kitoscell', !texto(P[pid]).includes('Kitoscell'));

console.log(fallas ? '\n' + fallas + ' FALLAS' :
  '\nKitoscell Q del día 3 (u 8) al 14 y silicón desde el 14, en todo lo que tiene herida.');
process.exit(fallas ? 1 : 0);
