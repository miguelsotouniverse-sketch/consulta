/**
 * ALTA DE PACIENTE DESDE EL EXPEDIENTE
 * =====================================
 *
 * Por qué existe
 * --------------
 * Hasta hoy, cuando una paciente llegaba a consulta sin estar en la base, el
 * expediente se abría con un folio provisional (`PROV-Nombre`) y le pedía al
 * médico que le dijera a recepción que la diera de alta. Mientras eso no
 * pasaba, esa paciente no existía para el resto del ecosistema: ni cobros, ni
 * fotos, ni Michelle, ni Vista 360. Y pasaba seguido: entre el 19 y el 22 de
 * diciembre de 2026 había cuatro expedientes provisionales vivos.
 *
 * El 22-dic-2026 el médico pidió que el alta la haga el sistema solo, al
 * abrir. Escogió también que la escriba ESTE gateway directamente, en vez de
 * pedírsela a la app de AltaPacientes, porque este gateway ya abre la misma
 * hoja —la propiedad HOJA_BASE_DATOS, pestaña `Base Datos`— para buscar
 * pacientes.
 *
 * El riesgo que eso introduce, y cómo queda atendido
 * --------------------------------------------------
 * Pasan a ser DOS programas escribiendo en la tabla maestra de pacientes:
 * la app de AltaPacientes y éste. Lo que puede salir mal es que dos altas
 * simultáneas tomen el mismo ID. Por eso:
 *
 *   1. CANDADO de script mientras se lee el último ID y se escribe el renglón.
 *   2. DEDUPE POR TELÉFONO antes de escribir: si ya existe, no se da de alta,
 *      se devuelve la que ya estaba. Es la misma llave que usa AltaPacientes.
 *   3. VERIFICACIÓN DESPUÉS de escribir: se vuelve a leer la columna ID y se
 *      confirma que el nuevo aparece UNA sola vez. Si aparece dos, se avisa
 *      en la respuesta en vez de quedarse callado.
 *
 * El candado no alcanza al otro programa —son proyectos distintos y
 * LockService no cruza—, por eso la verificación posterior no sobra.     ←OJO
 *
 * Los formatos NO se inventaron: se midieron sobre la hoja el 22-dic-2026.
 *   · ID               entero, 1..3109, 2 991 únicos, cero repetidos
 *   · Paciente_ID      'P-' + AAAAMMDDHHMMSS + '-' + 6 hex en mayúscula
 *   · Timestamp_Alta   2026-12-22T09:43:50-06:00
 *   · Telefono_Norm    los 10 dígitos finales
 *   · Estatus          las altas recientes entran como 'Valorado'
 */

var ALTA_HOJA = 'Base Datos';

/** Los 10 dígitos finales. Es la llave con la que la base evita duplicados. */
function altaTel_(v) {
  var d = String(v == null ? '' : v).replace(/\D/g, '');
  return d.length > 10 ? d.slice(-10) : d;
}

/** 'P-20261222094347-B05A43', el formato que ya usa la app de AltaPacientes. */
function altaPacienteId_(cuando) {
  function dd(n, a) { var s = String(n); while (s.length < (a || 2)) s = '0' + s; return s; }
  var t = cuando || new Date();
  var sello = t.getFullYear() + dd(t.getMonth() + 1) + dd(t.getDate()) +
              dd(t.getHours()) + dd(t.getMinutes()) + dd(t.getSeconds());
  var hex = '';
  for (var i = 0; i < 6; i++) hex += '0123456789ABCDEF'.charAt(Math.floor(Math.random() * 16));
  return 'P-' + sello + '-' + hex;
}

/** '2026-12-22T09:43:50-06:00' */
function altaSello_(t) {
  return Utilities.formatDate(t || new Date(),
    Session.getScriptTimeZone(), "yyyy-MM-dd'T'HH:mm:ssXXX");
}

/**
 * Da de alta a un paciente en la tabla maestra y devuelve sus dos llaves.
 * No escribe si el teléfono ya existe: en ese caso devuelve la fila de antes,
 * que es justo lo que el expediente necesita para amarrarse a ella.
 */
function altaPaciente_(datos, correoQuienCaptura, permitirIncompleto) {
  var p = datos || {};
  var nombre = String(p['Paciente'] || '').trim();
  var tel = altaTel_(p['Teléfono']);
  var correo = String(p['Correo'] || '').trim();
  var fdn = String(p['Fecha de nacimiento'] || '').trim();
  var como = String(p['Cómo nos ha conocido'] || '').trim();

  // Los cinco que el médico fijó como indispensables. Si falta uno, el alta
  // no sirve para el resto del ecosistema y es mejor no escribir nada.
  //
  // `permitirIncompleto` lo usa SÓLO la migración de los expedientes
  // provisionales que ya existían, donde los datos son los que son y no se
  // pueden pedir otra vez. Para el alta de todos los días la regla no se
  // afloja: ahí la ficha de apertura los exige antes de abrir.
  var faltan = [];
  if (permitirIncompleto) faltan = (nombre.length < 4) ? ['nombre completo'] : [];
  else {
  if (nombre.length < 4) faltan.push('nombre completo');
  if (tel.length !== 10) faltan.push('teléfono de 10 dígitos');
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(correo)) faltan.push('correo electrónico');
  if (!/^\d{4}-\d{2}-\d{2}$/.test(fdn)) faltan.push('fecha de nacimiento');
  if (!como) faltan.push('cómo nos ha conocido');
  }
  if (faltan.length) return { ok: false, faltan: faltan };

  var id = prop_('HOJA_BASE_DATOS');
  if (!id) return { ok: false, error: 'No está configurada la hoja de pacientes.' };

  var candado = LockService.getScriptLock();
  try { candado.waitLock(30000); }
  catch (e) { return { ok: false, error: 'La base está ocupada. Intenta otra vez.' }; }

  try {
    var hoja = SpreadsheetApp.openById(id).getSheetByName(ALTA_HOJA);
    if (!hoja) return { ok: false, error: 'No encuentro la pestaña ' + ALTA_HOJA + '.' };

    var ancho = hoja.getLastColumn();
    var alto = hoja.getLastRow();
    var enc = hoja.getRange(1, 1, 1, ancho).getValues()[0]
                  .map(function (x) { return String(x).trim(); });

    function col(nombreCol) { return enc.indexOf(nombreCol) + 1; }  // 1-based, 0 = no está

    var cID = col('ID'), cPac = col('Paciente'), cTel = col('Teléfono');
    var cNorm = col('Telefono_Norm'), cPacID = col('Paciente_ID');
    if (!cID || !cPac || !cPacID) {
      return { ok: false, error: 'La hoja no tiene las columnas que esperaba.' };
    }

    var datosHoja = alto > 1 ? hoja.getRange(2, 1, alto - 1, ancho).getValues() : [];

    // ---- 1. ¿ya existe ese teléfono? ----
    for (var i = 0; i < datosHoja.length; i++) {
      var f = datosHoja[i];
      var t1 = cNorm ? altaTel_(f[cNorm - 1]) : '';
      var t2 = cTel ? altaTel_(f[cTel - 1]) : '';
      if (tel && (t1 === tel || t2 === tel)) {
        return {
          ok: true, duplicado: true,
          id: String(f[cID - 1]).replace(/,/g, '').trim(),
          paciente_id: String(f[cPacID - 1] || '').trim(),
          paciente: String(f[cPac - 1] || '').trim(),
          fila: i + 2
        };
      }
    }

    // ---- 2. el ID nuevo: máximo + 1, como viene haciéndose ----
    var maxID = 0;
    for (var j = 0; j < datosHoja.length; j++) {
      var v = String(datosHoja[j][cID - 1]).replace(/,/g, '').trim();
      if (/^\d+$/.test(v)) { var n = parseInt(v, 10); if (n > maxID) maxID = n; }
    }
    var nuevoID = maxID + 1;

    var ahora = new Date();
    var pacID = altaPacienteId_(ahora);

    // ---- 3. el renglón, escrito por NOMBRE de encabezado ----
    // Se escribe CELDA POR CELDA, no la fila entera de un golpe.
    //
    // Varias columnas de esta hoja tienen listas de validación —`Asesor`
    // sólo acepta los nombres del equipo, por ejemplo—. Un `setValues` de
    // toda la fila le mete un '' a cada columna que no uso, y basta con que
    // una de ellas rechace el valor para que Google tire la escritura
    // completa y el alta se pierda. Pasó en la primera corrida de la
    // migración: murió en la columna Asesor.
    //
    // Escribiendo sólo las celdas que de verdad lleno, las columnas con
    // lista que no me interesan ni se tocan. Y de paso no se pisa ninguna
    // fórmula que alguien tenga puesta en esa fila.
    var aEscribir = [];
    function pon(nombreCol, valor) {
      var c = col(nombreCol);
      if (c && valor !== '' && valor !== null && valor !== undefined) {
        aEscribir.push([c, valor, nombreCol]);
      }
    }
    pon('ID', nuevoID);
    pon('Paciente', nombre);
    pon('Teléfono', tel);
    pon('Telefono_Norm', tel);
    pon('Correo', correo);
    pon('Fecha de nacimiento', fdn);
    pon('Cómo nos ha conocido', como);
    pon('Estatus', p['Estatus'] || 'Valorado');
    pon('Timestamp_Alta', altaSello_(ahora));
    pon('Paciente_ID', pacID);
    // `Asesor` NO se escribe: su lista de validación sólo admite los nombres
    // del equipo, y aquí lo que se tiene es un correo o el rastro de la
    // migración. Quién capturó queda en Comentarios, que es texto libre.
    pon('Procedimiento(s) de interés', String(p['Procedimiento(s) de interés'] || '').trim());
    pon('Género', String(p['Género'] || '').trim());
    pon('Ciudad de donde nos visita', String(p['Ciudad de donde nos visita'] || '').trim());
    var coment = String(p['Comentarios'] || '').trim() ||
                 'Alta automática desde el expediente clínico.';
    if (correoQuienCaptura) coment += ' (Capturó: ' + correoQuienCaptura + ')';
    pon('Comentarios', coment);

    // Las que identifican a la paciente van PRIMERO, y cada celda se escribe
    // dentro de su propio try. Si una columna con lista de validación rechaza
    // un valor, se pierde ESA celda y nada más: la fila nunca queda a medias
    // sin ID ni sin Paciente_ID, que es como quedó la fila 3110 el 22-dic-2026
    // cuando la columna Asesor tiró la escritura completa.
    var CRITICAS = { 'ID': 1, 'Paciente': 1, 'Paciente_ID': 1, 'Timestamp_Alta': 1 };
    aEscribir.sort(function (a, b) {
      return (CRITICAS[a[2]] ? 0 : 1) - (CRITICAS[b[2]] ? 0 : 1);
    });

    var renglon = alto + 1;
    var rechazadas = [];
    aEscribir.forEach(function (par) {
      try { hoja.getRange(renglon, par[0]).setValue(par[1]); }
      catch (e) { rechazadas.push(par[2]); }
    });
    SpreadsheetApp.flush();

    if (rechazadas.indexOf('Paciente_ID') >= 0 || rechazadas.indexOf('ID') >= 0) {
      return {
        ok: false,
        error: 'La hoja no aceptó las columnas ' + rechazadas.join(', ') +
               ' en el renglón ' + renglon + '. Revísalo a mano.'
      };
    }

    // ---- 4. verificar que el ID no quedó repetido ----
    var revisa = hoja.getRange(2, cID, hoja.getLastRow() - 1, 1).getValues();
    var veces = 0;
    for (var k = 0; k < revisa.length; k++) {
      if (String(revisa[k][0]).replace(/,/g, '').trim() === String(nuevoID)) veces++;
    }

    return {
      ok: true, duplicado: false,
      id: String(nuevoID), paciente_id: pacID, paciente: nombre,
      fila: renglon,
      repetido: veces !== 1,
      rechazadas: rechazadas,
      aviso: [
        veces !== 1
          ? 'El ID ' + nuevoID + ' quedó ' + veces + ' veces en la hoja. ' +
            'Probablemente otra alta entró al mismo tiempo: revísalo.'
          : '',
        rechazadas.length
          ? 'La hoja no aceptó estas columnas: ' + rechazadas.join(', ') +
            '. El alta quedó bien, pero esos datos no se guardaron.'
          : ''
      ].filter(function (x) { return x; }).join(' ')
    };
  } finally {
    candado.releaseLock();
  }
}
