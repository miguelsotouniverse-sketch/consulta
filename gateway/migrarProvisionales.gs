/**
 * MIGRAR LOS EXPEDIENTES PROVISIONALES A SU FOLIO DEFINITIVO
 * ===========================================================
 *
 * Qué resuelve
 * ------------
 * El expediente amarra a la paciente por su `Paciente_ID`. Cuando no lo
 * encuentra abre un folio provisional `PROV-Nombre` y esa paciente queda
 * fuera del resto del ecosistema: cobros, fotos, Michelle, Vista 360.
 *
 * Al revisar los provisionales del 22-dic-2026 resultó que el problema NO era
 * el que parecía. La mayoría SÍ estaba en la base: lo que pasaba es que su
 * fila tenía el `Paciente_ID` VACÍO, y ése es el dato con el que se amarra.
 * Son 15 filas así en toda la base —el 0.5 %— y explicaban la mitad de los
 * expedientes provisionales.
 *
 * Qué hace, por cada expediente PROV- que encuentre
 * --------------------------------------------------
 *   1. Lee los datos de la paciente del PROPIO expediente.
 *   2. La busca en la base por teléfono.
 *      · si está y ya tiene Paciente_ID  → amarra a ése
 *      · si está y lo tiene vacío        → se lo genera y lo escribe
 *      · si no está                      → alta nueva
 *   3. Reescribe el expediente con el folio definitivo y renombra el archivo.
 *      Si ya existía uno con ese folio, le agrega los documentos en vez de
 *      pisarlo, y marca el provisional como migrado.
 *
 * El cuidado que no es obvio
 * --------------------------
 * Un expediente provisional puede traer el teléfono y el correo de OTRA
 * paciente, filtrados por el prellenado de la sesión anterior. Pasó: uno de
 * los cuatro de diciembre traía los de la paciente trabajada minutos antes.
 * Si se da de alta así, el dedupe por teléfono funde a las dos en una sola
 * ficha clínica.
 *
 * Por eso, antes de usar un teléfono, se comprueba que no pertenezca ya a
 * alguien con OTRO nombre. Si pertenece, se da de alta SIN teléfono ni
 * correo y el porqué queda escrito en sus Comentarios, con el nombre y el ID
 * de la paciente a la que sí le pertenecen, para que recepción lo resuelva.
 * Un renglón sin teléfono no se puede deduplicar ni contactar, pero es
 * mucho mejor que un renglón con el teléfono de otra persona.
 *
 * Cómo se usa
 * -----------
 *   simulacroProvisionales()   no escribe NADA, dice qué haría
 *   ejecutarProvisionales()    lo hace
 *
 * Primero el simulacro. Siempre.
 */

function simulacroProvisionales() { return migrarProvisionales_(false); }
function ejecutarProvisionales() { return migrarProvisionales_(true); }

/** Compara nombres sin acentos, sin mayúsculas y sin espacios de más. */
function mismoNombre_(a, b) {
  function llano(s) {
    return String(s || '').toLowerCase()
      .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
      .replace(/\s+/g, ' ').trim();
  }
  return llano(a) === llano(b);
}

/** Acepta '1991-04-06' y también 'Sat Apr 06 1991 00:00:00 GMT-0600'. */
function fechaISO_(v) {
  var s = String(v || '').trim();
  if (/^\d{4}-\d{2}-\d{2}$/.test(s)) return s;
  var d = new Date(s);
  if (!isNaN(d.getTime()) && d.getFullYear() > 1900 && d.getFullYear() < 2100) {
    function dd(n) { return (n < 10 ? '0' : '') + n; }
    return d.getFullYear() + '-' + dd(d.getMonth() + 1) + '-' + dd(d.getDate());
  }
  return '';
}

function migrarProvisionales_(deVerdad) {
  var idHoja = prop_('HOJA_BASE_DATOS');
  if (!idHoja) throw new Error('No está configurada HOJA_BASE_DATOS.');

  var hoja = SpreadsheetApp.openById(idHoja).getSheetByName('Base Datos');
  var ancho = hoja.getLastColumn(), alto = hoja.getLastRow();
  var enc = hoja.getRange(1, 1, 1, ancho).getValues()[0]
                .map(function (x) { return String(x).trim(); });
  function col(n) { return enc.indexOf(n) + 1; }
  var cID = col('ID'), cPac = col('Paciente'), cTel = col('Teléfono'),
      cNorm = col('Telefono_Norm'), cPacID = col('Paciente_ID');
  var filas = hoja.getRange(2, 1, alto - 1, ancho).getValues();

  /** Devuelve el índice de la fila con ese teléfono, o -1. */
  function porTelefono(tel) {
    if (!tel) return -1;
    for (var i = 0; i < filas.length; i++) {
      var t1 = altaTel_(filas[i][cTel - 1]);
      var t2 = cNorm ? altaTel_(filas[i][cNorm - 1]) : '';
      if (t1 === tel || t2 === tel) return i;
    }
    return -1;
  }

  var carpeta = carpetaExpedientes_();
  var archivos = carpeta.getFiles();
  var pendientes = [];
  while (archivos.hasNext()) {
    var f = archivos.next();
    var n = f.getName();
    if (n.indexOf('PROV-') === 0 && n.slice(-5) === '.json' &&
        n.indexOf('.MIGRADO.') < 0) pendientes.push(f);
  }

  var registro = [];

  pendientes.forEach(function (archivo) {
    var folioViejo = archivo.getName().replace(/\.json$/, '');
    var exp;
    try { exp = JSON.parse(archivo.getBlob().getDataAsString()); }
    catch (e) { registro.push({ folio: folioViejo, accion: 'no pude leerlo: ' + e.message }); return; }

    var pac = exp.paciente || {};
    // Lo que el expediente sepa de ella: primero su ficha, luego lo capturado.
    var campos = {};
    (exp.documentos || []).forEach(function (d) {
      var c = d.campos || {};
      for (var k in c) if (c[k] && !campos[k]) campos[k] = c[k];
    });

    var nombre = String(pac['Paciente'] || '').trim();
    var tel = altaTel_(pac['Teléfono'] || campos['paciente_telefono'] || '');
    var correo = String(pac['Correo'] || campos['paciente_correo'] || '').trim();
    var nac = fechaISO_(pac['Fecha de nacimiento'] || campos['paciente_fecha_nacimiento']);

    var linea = { folio: folioViejo, paciente: nombre, docs: (exp.documentos || []).length };

    // ---- ¿el teléfono es de alguien más? ----
    var dueno = porTelefono(tel);
    var ajeno = null;
    if (dueno >= 0 && !mismoNombre_(filas[dueno][cPac - 1], nombre)) {
      ajeno = {
        nombre: String(filas[dueno][cPac - 1]).trim(),
        id: String(filas[dueno][cID - 1]).replace(/,/g, '').trim()
      };
    }

    if (ajeno) {
      linea.aviso = 'su teléfono ya es de otra paciente (' + ajeno.nombre +
                    ', ID ' + ajeno.id + '): se da de alta sin teléfono ni correo';
      linea.estaba = 'no';
      if (deVerdad) {
        var r1 = altaPaciente_({
          'Paciente': nombre, 'Teléfono': '', 'Correo': '',
          'Fecha de nacimiento': nac, 'Cómo nos ha conocido': '',
          'Estatus': 'Valorado',
          'Comentarios': 'Alta desde el expediente clínico. Su expediente ' +
            'traía el teléfono y el correo de ' + ajeno.nombre + ' (ID ' +
            ajeno.id + '), que se dejaron fuera para no fundir dos ' +
            'pacientes. FALTA confirmar su teléfono y su correo.'
        }, 'migración del expediente', true);
        linea.accion = r1.ok ? 'alta nueva, sin teléfono' : 'NO se pudo: ' + (r1.error || (r1.faltan || []).join(', '));
        linea.paciente_id = r1.paciente_id || '';
        linea.id = r1.id || '';
      } else {
        linea.accion = 'alta nueva, sin teléfono';
        linea.paciente_id = '(al ejecutar)';
      }

    } else if (dueno >= 0) {
      var yaID = String(filas[dueno][cPacID - 1] || '').trim();
      linea.estaba = 'sí, ID ' + String(filas[dueno][cID - 1]).replace(/,/g, '').trim();
      if (yaID) {
        linea.accion = 'amarrar al Paciente_ID que ya tenía';
        linea.paciente_id = yaID;
      } else {
        var nuevo = altaPacienteId_(new Date());
        linea.accion = 'rellenar su Paciente_ID, que estaba vacío, y amarrar';
        linea.paciente_id = nuevo;
        if (deVerdad) hoja.getRange(dueno + 2, cPacID).setValue(nuevo);
      }

    } else {
      linea.estaba = 'no';
      if (deVerdad) {
        var r2 = altaPaciente_({
          'Paciente': nombre, 'Teléfono': tel, 'Correo': correo,
          'Fecha de nacimiento': nac, 'Cómo nos ha conocido': '',
          'Estatus': 'Valorado',
          'Comentarios': 'Alta desde el expediente clínico.'
        }, 'migración del expediente', true);
        linea.accion = r2.ok ? 'alta nueva' : 'NO se pudo: ' + (r2.error || (r2.faltan || []).join(', '));
        linea.paciente_id = r2.paciente_id || '';
        linea.id = r2.id || '';
        if (r2.aviso) linea.aviso = r2.aviso;
      } else {
        linea.accion = 'alta nueva';
        linea.paciente_id = '(al ejecutar)';
        linea.faltaria = [tel ? '' : 'teléfono', correo ? '' : 'correo',
                          nac ? '' : 'nacimiento'].filter(String).join(', ');
      }
    }

    if (linea.paciente_id && linea.paciente_id.indexOf('(') !== 0) {
      linea.expediente = deVerdad
        ? reFolio_(folioViejo, linea.paciente_id)
        : 'se renombraría a ' + linea.paciente_id + '.json';
    }
    registro.push(linea);
  });

  var salida = (deVerdad ? 'EJECUTADO' : 'SIMULACRO — no se escribió nada') +
    '\nExpedientes provisionales encontrados: ' + pendientes.length + '\n\n' +
    registro.map(function (l) {
      return '· ' + (l.paciente || '(sin nombre)') + '  [' + l.folio + ']\n' +
             '    documentos: ' + (l.docs === undefined ? '?' : l.docs) + '\n' +
             '    ya estaba en la base: ' + (l.estaba || '?') + '\n' +
             '    acción: ' + l.accion + '\n' +
             '    Paciente_ID: ' + (l.paciente_id || '—') + '\n' +
             '    expediente: ' + (l.expediente || '—') +
             (l.faltaria ? '\n    le faltan: ' + l.faltaria : '') +
             (l.aviso ? '\n    AVISO: ' + l.aviso : '');
    }).join('\n\n');

  Logger.log(salida);
  return salida;
}

/**
 * Reescribe el expediente con su folio definitivo y renombra el archivo.
 * No borra nada: si ya existe uno con el folio nuevo, le agrega los
 * documentos del provisional y marca el provisional como migrado.
 */
function reFolio_(folioViejo, folioNuevo) {
  var carpeta = carpetaExpedientes_();
  var viejos = carpeta.getFilesByName(folioViejo + '.json');
  if (!viejos.hasNext()) return 'no encontré ' + folioViejo + '.json';
  var archivo = viejos.next();

  var exp = JSON.parse(archivo.getBlob().getDataAsString());
  exp.folio = folioNuevo;
  exp.paciente = exp.paciente || {};
  exp.paciente['Paciente_ID'] = folioNuevo;
  exp.migrado_de = folioViejo;
  exp.migrado_el = altaSello_(new Date());

  var yaHay = carpeta.getFilesByName(folioNuevo + '.json');
  if (yaHay.hasNext()) {
    var destino = yaHay.next();
    var otro = JSON.parse(destino.getBlob().getDataAsString());
    otro.documentos = (otro.documentos || []).concat(exp.documentos || []);
    destino.setContent(JSON.stringify(otro));
    archivo.setName(folioViejo + '.MIGRADO.json');
    return 'sus ' + (exp.documentos || []).length +
           ' documento(s) se unieron al expediente que ya existía';
  }

  archivo.setContent(JSON.stringify(exp));
  archivo.setName(folioNuevo + '.json');
  return 'renombrado a ' + folioNuevo + '.json';
}
