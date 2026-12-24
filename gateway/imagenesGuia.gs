/**
 * IMÁGENES DE LA GUÍA DE REHABILITACIÓN FACIAL
 * =============================================
 *
 * Las fotos de los ejercicios NO viven en el repositorio: es público y son
 * material con licencia. Viven en una carpeta de Drive del consultorio y las
 * sirve este gateway, igual que los PDF de laboratorio, así que las ve quien
 * tiene acceso al expediente.
 *
 * Van TODAS en una sola respuesta. Trece viajes al gateway harían la
 * impresión insufrible; una respuesta de medio mega llega en un viaje y el
 * navegador la guarda mientras dure la sesión.
 *
 * El catálogo sólo guarda el NOMBRE del archivo. Si esta acción falla, la
 * hoja se imprime con los dibujos SVG que el catálogo siempre trae: nunca se
 * detiene una impresión por una fotografía.
 *
 * Instalación (una sola vez): se sube guia-imagenes.zip a la raíz y se
 * ejecuta instalarImagenesGuia().
 *
 * Despacho:  if (accion === 'imagenesGuia') return json(imagenesGuia_());
 */

var GUIA_CARPETA = 'guia-rehabilitacion';

/** Una sola vez: descomprime guia-imagenes.zip de la raíz en su carpeta. */
function instalarImagenesGuia(){
  var raiz = raiz_();
  var it = raiz.getFilesByName('guia-imagenes.zip');
  if (!it.hasNext()) { Logger.log('No encuentro guia-imagenes.zip en la raíz.'); return; }
  var zip = it.next();
  var destino = carpeta_(GUIA_CARPETA);
  var piezas = Utilities.unzip(zip.getBlob().setContentType('application/zip'));
  var puestas = [];
  piezas.forEach(function (b) {
    var n = b.getName().split('/').pop();
    if (!/\.(jpg|jpeg|png)$/i.test(n)) return;
    if (n.charAt(0) === '.') return;
    var ya = destino.getFilesByName(n);
    while (ya.hasNext()) ya.next().setTrashed(true);
    destino.createFile(b.setName(n));
    puestas.push(n);
  });
  Logger.log('Instaladas ' + puestas.length + ': ' + puestas.sort().join(', '));
}

function imagenesGuia_(){
  var destino = carpeta_(GUIA_CARPETA);
  var it = destino.getFiles();
  var out = {};
  var pesa = 0;
  while (it.hasNext()){
    var f = it.next();
    var n = f.getName();
    if (!/\.(jpg|jpeg|png)$/i.test(n)) continue;
    var clave = n.replace(/\.(jpg|jpeg|png)$/i, '');
    var b = f.getBlob();
    out[clave] = 'data:' + b.getContentType() + ';base64,' + Utilities.base64Encode(b.getBytes());
    pesa += out[clave].length;
  }
  return { imagenes: out, cuantas: Object.keys(out).length, bytes: pesa };
}

/** Para revisar desde el editor que están todas y cuánto pesan. */
function revisarImagenesGuia(){
  var r = imagenesGuia_();
  Logger.log('imagenes: ' + r.cuantas + ' | ' + Math.round(r.bytes / 1024) + ' KB en base64');
  Logger.log('claves: ' + Object.keys(r.imagenes).sort().join(', '));
}
