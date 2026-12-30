# Fuentes — de dónde salen `indicaciones.json` y `recetas.json`

Esta carpeta **no la usa el sitio**. El sistema lee `indicaciones.json` y
`recetas.json` de la raíz del repositorio y nada más. Lo que hay aquí es el
material con el que esos dos archivos se construyen, para que una corrección
futura no tenga que hacerse a mano sobre miles de líneas de JSON.

## Por qué existe

Las hojas de recomendaciones y las recetas se editaron durante un tiempo
directamente sobre el JSON. Eso funciona una vez. A la tercera corrección ya
nadie sabe por qué un renglón dice lo que dice, y una frase que vive en dos
hojas se corrige en una y se olvida en la otra —ya pasó, con la regla de los
aretes y con el texto de a dónde llamar.

Aquí cada cambio es un script con nombre, con su explicación arriba de por qué
se hizo, y con una afirmación que falla ruidosamente si el texto que esperaba
encontrar ya no está. Los catálogos se **regeneran**, no se parchan.

## Cómo reconstruir todo, desde cero

```bash
python3 fuentes/construir_indicaciones.py     # las 8 hojas originales
python3 fuentes/construir_recetas.py          # las 4 plantillas originales

python3 fuentes/corregir_drenajes.py
python3 fuentes/corregir_dieta_submandibular.py
python3 fuentes/corregir_a_donde_llamar.py
python3 fuentes/agregar_antiviral_preop.py
python3 fuentes/corregir_medicamentos_preop.py
python3 fuentes/construir_hoja_combinada.py
python3 fuentes/construir_receta_combinada.py
python3 fuentes/construir_eco2.py
python3 fuentes/agregar_prednisona.py
python3 fuentes/construir_receta_mastopexia.py
python3 fuentes/construir_hoja_deep_co2.py
python3 fuentes/construir_receta_deep_co2.py
python3 fuentes/construir_hoja_otoplastia.py
python3 fuentes/construir_receta_otoplastia.py
python3 fuentes/agregar_amlodipino_recetas.py
python3 fuentes/corregir_usted_preop.py
python3 fuentes/cambiar_antihipertensivos.py
python3 fuentes/cambiar_esteroide_dexametasona.py
python3 fuentes/agregar_rescates_presion_ansiedad.py
python3 fuentes/corregir_whatsapp_seguimiento.py
python3 fuentes/corregir_cita_24h_deep_plane.py
python3 fuentes/cambiar_venda_y_faja_deep_plane.py
python3 fuentes/construir_hoja_ribxcar.py
python3 fuentes/construir_receta_ribxcar.py
python3 fuentes/construir_hoja_morpheus8.py
python3 fuentes/construir_receta_morpheus8.py
python3 fuentes/construir_hoja_nanofat.py
python3 fuentes/construir_receta_nanofat.py
python3 fuentes/agregar_molestia_garganta.py
python3 fuentes/preguntar_plano_mastopexia.py
python3 fuentes/construir_receta_cuerpo_combinada.py
python3 fuentes/construir_hoja_cuerpo_combinada.py
python3 fuentes/corregir_dia_corset_5d.py
python3 fuentes/construir_hoja_body360_ribxcar.py
python3 fuentes/construir_receta_endolift.py
python3 fuentes/construir_hojas_endolift.py
python3 fuentes/construir_hoja_vitalia.py
python3 fuentes/unificar_protector_solar.py
python3 fuentes/construir_hoja_rino_blefaro.py
python3 fuentes/construir_hoja_abdominoplastia.py
python3 fuentes/construir_hojas_body500_tummy360.py
python3 fuentes/construir_hoja_cambio_implantes.py
python3 fuentes/construir_receta_rino_blefaro.py
python3 fuentes/corregir_cremas_y_protector_dia15.py
python3 fuentes/construir_recetas_abdomen_implantes.py
python3 fuentes/montelukast_y_recetas_mama.py
python3 fuentes/recetas_consultorio_y_ceja.py
python3 fuentes/receta_preoperatoria.py
python3 fuentes/construir_hojas_mama_aumento_reduccion.py
python3 fuentes/construir_hoja_lipotransferencia_gluteos.py
python3 fuentes/construir_hojas_consultorio.py
python3 fuentes/construir_hoja_lifting_ceja.py
python3 fuentes/construir_hojas_implantes_faciales.py
python3 fuentes/agregar_nueve_formatos_nom.py
python3 fuentes/completar_caprini.py
python3 fuentes/reconocer_procedimientos.py
python3 fuentes/agregar_pregabalina_ribxcar.py
python3 fuentes/receta_body360_5d.py
python3 fuentes/lipoescultura_y_combinadas_11dic.py
python3 fuentes/construir_rehabilitacion_facial.py
python3 fuentes/corregir_horario_rivaroxaban.py
python3 fuentes/corregir_venda_se_quita_para_curar.py
python3 fuentes/construir_lipo_cuello_bichat.py
python3 fuentes/agregar_kitoscell_silicon.py
python3 fuentes/fotos_rehabilitacion.py
python3 fuentes/sterimar_rinoplastia.py
python3 fuentes/construir_combinada_cuerpo_rostro.py
```

Ya no hay ningún `cp` en la cadena: las dos mitades arrancan de un constructor
en Python, no de un respaldo. Los `_base.json` se quedan sólo como testigo de
que el constructor reproduce lo que había.

**El orden importa.** Los constructores copian renglones ya aprobados de las
hojas y plantillas anteriores —por índice o por nombre, nunca retecleados—, así
que si corre uno antes de tiempo copia una versión vieja. `construir_eco2.py`
copia de la hoja combinada; `construir_receta_mastopexia.py` copia de la receta
de Deep Plane **ya con la prednisona dentro**; `agregar_amlodipino_recetas.py`
va hasta el final porque necesita que existan las siete plantillas.

Los scripts son idempotentes en el sentido útil: si el cambio ya está hecho, se
niegan a duplicarlo y lo dicen. No son acumulativos: siempre se arranca de los
dos constructores.

Al terminar, los dos archivos de la raíz deben quedar con el **mismo contenido**
que los publicados —mismo catálogo, mismas versiones de hoja—. Si no quedan,
algo cambió y hay que averiguar qué antes de subir nada.

Hoy la cadena produce: indicaciones `197c5a9dc79a2cb8` (38 hojas) y recetas
`7c03558c71b641da` (29 plantillas, 4 pliegos).

**Corra la cadena completa, siempre.** Si se salta un paso, el catálogo que
suba no trae esa corrección y el texto viejo vuelve a producción sin que nadie
lo note. Ya pasó una vez, con `corregir_usted_preop.py`: una reconstrucción que
lo omitió devolvió al sitio dos títulos escritos de tú. El catálogo de arriba
es la manera de darse cuenta: si lo que reconstruyó no da esa versión, le falta
un paso o le sobra un cambio.

## Los archivos

### El punto de partida

`construir_indicaciones.py` tiene el texto de las **ocho hojas originales**
—Deep Plane, lipoescultura, mastopexia, rinoplastia, blefaroplastia, faja,
preoperatorias y laboratorios— escrito como código, con un ayudante por tipo de
bloque (`h`, `h2`, `p`, `ul`, `tabla`, `citas`, `nota`, `firmas`).
`construir_recetas.py` hace lo mismo con las **cuatro plantillas originales**
—Deep Plane, Body360, blefaroplastia y rinoplastia—, con un ayudante `med()`
por renglón de medicamento y un `al()` por signo de alarma. **Ésos son los dos
archivos que se editan cuando hay que corregir algo original.**

Ninguno se transcribió a mano. Los emitieron `generar_constructor.py` y
`generar_constructor_recetas.py` leyendo los respaldos, y en los dos casos se
comprobó que lo que producen tiene exactamente el mismo contenido y las mismas
versiones que el original. Se corrieron una vez y se guardan sólo como prueba
de procedencia; no se vuelven a correr.

Que el texto se **emita** y no se teclee no es un lujo de programador: son 51
renglones de medicamento con sus dosis y sus condiciones, y una tarde de
transcripción es una tarde de oportunidades de convertir un «cada 8 horas» en
un «cada 12» sin que nadie lo note.

| archivo | qué es |
|---|---|
| `construir_indicaciones.py` | las 8 hojas originales, editables · catálogo `e9cd69b0cedb662c` |
| `construir_recetas.py` | las 4 plantillas originales, editables · catálogo `d52a8784e7313b41` |
| `indicaciones_base.json` | el JSON del que se emitió el primero, como testigo. No se toca |
| `recetas_base.json` | el JSON del que se emitió el segundo, como testigo. No se toca |
| `generar_constructor.py` | emitió `construir_indicaciones.py`. Ya corrió |
| `generar_constructor_recetas.py` | emitió `construir_recetas.py`. Ya corrió |

Una advertencia que importa: el original de las indicaciones tenía el orden de
llaves inconsistente —en unos bloques de alarma `alarma` iba antes de `x` y en
otros después—. El constructor lo normaliza. El contenido y todas las versiones
son idénticos; lo único que cambia es el orden en que se escriben catorce
bloques, cosa que el sistema no mira porque lee JSON, no bytes.

### Correctores — arreglan texto que ya estaba y estaba mal

| script | qué corrige |
|---|---|
| `corregir_drenajes.py` | los drenajes salen por gasto y características, no a las 24 h |
| `corregir_dieta_submandibular.py` | la dieta es de glándula submandibular, y se dice así |
| `corregir_a_donde_llamar.py` | la paciente llama al consultorio, nunca a urgencias de otro hospital |
| `agregar_antiviral_preop.py` | el antiviral del láser se avisa en la hoja preoperatoria, que es cuando da tiempo de comprarlo |
| `corregir_medicamentos_preop.py` | **la hoja decía que el consultorio entrega los medicamentos. Es falso**: entrega recetas, y la paciente compra |
| `agregar_prednisona.py` | prednisona 20 mg × 14 días, que no estaba en ninguna plantilla |
| `agregar_amlodipino_recetas.py` | el amlodipino de la víspera, que se indicaba de palabra y no estaba impreso en ninguna receta |
| `corregir_usted_preop.py` | dos títulos de la hoja preoperatoria que se habían quedado de tú. Va al final, después de todo lo que toca esa hoja |
| `cambiar_antihipertensivos.py` | **el metoprolol no existía en el sistema** y el amlodipino estaba escrito como dosis única de la víspera. Deja los dos como antihipertensivos de base de 10 días y los nombra en las hojas de alta |
| `cambiar_esteroide_dexametasona.py` | dexametasona 4 mg × 10 días en lugar de prednisona 20 mg × 14, en las nueve plantillas |
| `corregir_cita_24h_deep_plane.py` | la «cita de las 24 h» no existe: **todo lo que lleva Deep Plane duerme en la clínica** —facelift, facelift con CO₂ y combinada facial— y esa revisión es el pase de visita antes del alta. La frase de cuál es la primera cita se lee de la tabla, no se escribe a mano: en la combinada no hay malla y es el día 5 |
| `corregir_whatsapp_seguimiento.py` | el grupo de WhatsApp dejó de existir: ahora es el número 55 7215 5958 de seguimiento postoperatorio, en los once renglones donde se mencionaba |
| `agregar_rescates_presion_ansiedad.py` | la regla para suspender los antihipertensivos, el captopril sublingual de rescate, el clonazepam **en pliego propio** y la toma de presión en casa en las ocho hojas |
| `cambiar_venda_y_faja_deep_plane.py` | la compresión firme caía antes de que saliera la malla hemostática. Ahora: **venda toda la semana 1, faja 24 h la semana 2, faja nocturna la semana 3**. Arrastra el baño (completo desde el día 8), el cuidado de incisiones y el «acuda con su faja puesta». Sólo en `deep_plane` |
| `construir_hoja_ribxcar.py` | la hoja de **RibXcar sola** (percutánea, ambulatoria, corset desde el día 1 hasta el mes 6). Copia de lipoescultura todo lo ya aprobado y agrega lo propio del tórax: respirar hondo, abrazar la almohada al toser, el enfisema subcutáneo. Además **le quita `ribxcar` a la hoja de lipoescultura**, que hasta entonces se le proponía a esas pacientes |
| `construir_receta_ribxcar.py` | la receta de RibXcar sola: la de Body360 menos rivaroxabán, amlodipino, metoprolol, captopril y clonazepam. Le quita `ribxcar` a la plantilla de Body360 |
| `construir_hoja_morpheus8.py` | la hoja de **Morpheus8 facial**, que no existía. Copia de la del eCO₂ lo que aplica y deja fuera lo del láser ablativo —los 12 meses de protector solar, el maquillaje al día 14, la piel «en carne viva»—. Sin antiviral ni Clobesol, por decisión del médico. Pregunta `sedacion`, porque ahí la anestesia varía de una paciente a otra |
| `construir_receta_morpheus8.py` | la receta de Morpheus8: la del eCO₂ menos valaciclovir y Clobesol. Quedan Cicaplast, vaselina, protector solar y la dexametasona apagada por omisión |
| `agregar_estudios_gabinete.py` | el grupo y los cinco campos de la **solicitud de estudios de gabinete** en `campos.json`. Es el «por separado» que la hoja de laboratorios ya prometía. Las casillas se marcan en la app y salen impresas como texto: la regla de no imprimir casillas en blanco, fijada para laboratorios, sigue en pie |
| `construir_hoja_abdominoplastia.py` | la hoja de **abdominoplastia sola**, pendiente declarado desde el 24-nov-2026 y 10 casos en doce meses de agenda. Sale de la combinada de cuerpo quitándole la mastopexia renglón por renglón, y cambia lo único que no se puede copiar: en la combinada está prohibido impulsarse con los brazos —jalan el pecho—, y aquí los brazos son la única forma de levantarse sin hacer fuerza con el abdomen. La primera versión filtraba por palabra y se llevó el signo de **embolia pulmonar** («dolor en el pecho»): por eso ahora los renglones se quitan nombrados, uno por uno |
| `construir_hojas_body500_tummy360.py` | las hojas de **Body 500** y **Tummy 360**: 11 casos agendados con nombres que ninguna hoja reconocía. Son la hoja de lipoescultura con su propio título, su propio renglón de procedimiento y sus propias palabras de búsqueda —el médico lo pidió así «para que la paciente no crea que nos equivocamos»—, generadas por la misma función para que no puedan separarse |
| `construir_receta_rino_blefaro.py` | la **receta combinada de rinoplastia + blefaroplastia**. Las dos recetas sueltas comparten dieciséis medicamentos idénticos: entregadas en el mismo sobre, la paciente ve el paracetamol y el celecoxib dos veces y o toma el doble —un AINE más un esteroide es un sangrado— o se detiene a decidir cuál obedecer. Sale de la de rinoplastia más las lágrimas artificiales de la de párpados, con los avisos y los signos de alarma unidos sin repetir |
| `corregir_cremas_y_protector_dia15.py` | dos decisiones del 29-nov-2026 sobre las tres hojas de láser ablativo: **el Clobesol va antes que el Cicaplast** —la lista los enumeraba al revés, y con el emoliente puesto primero llega menos esteroide a la piel y se corre hacia los párpados, donde está prohibido— y **el protector solar empieza el día 15**, en lugar de «cuando la piel esté completamente cerrada». Sus palabras: «no puede ser adivinanza». Cambia hojas y recetas a la vez, y no toca Morpheus8 ni nanofat, donde la piel nunca se abre |
| `construir_hoja_cambio_implantes.py` | la hoja de **cambio o retiro de implantes mamarios**, 11 casos en el año. El médico confirmó que los cuidados son «los mismos de mastopexia», así que es esa hoja con otro título, otro renglón de procedimiento y la frase del tabaco redactada sin nombrar una cirugía que esta paciente no tuvo |
| `construir_hoja_rino_blefaro.py` | la hoja de **rinoplastia + blefaroplastia**, que no existía aunque es de las combinaciones que más opera: hasta el 29-nov-2026 se entregaban las dos hojas sueltas, con seis secciones repetidas y tres contradicciones —los anteojos, el frío sobre la nariz y el plazo de los moretones—. Las resuelve escribiendo el tercer camino en vez de escoger una de las dos hojas |
| `construir_recetas_abdomen_implantes.py` | las dos recetas que se quedaron sin hoja gemela el 29-nov-2026. **Abdominoplastia sola**: la combinada de cuerpo sin el relajante del pectoral ni los signos de alarma de la mama, que ahí sobran. **Cambio o retiro de implantes**: la de mastopexia con nombre propio, por la regla que él fijó ese día —«los cuidados son los mismos» y aun así documento aparte, «para que la paciente no crea que nos equivocamos»—. Y cierra un hueco callado: **Body 500 y Tummy 360 no disparaban ninguna sugerencia de receta** porque ninguna plantilla tenía esos nombres, así que se capturaba el procedimiento y la receta salía en blanco. Dos supuestos quedan marcados en el encabezado del archivo, a falta de que él los confirme: que la abdominoplastia sola conserva el rivaroxabán, y que Body 500 y Tummy 360 usan la receta de Body360 tal cual |
| `receta_preoperatoria.py` | la **receta que se entrega ANTES de la cirugía** (2-dic-2026): amlodipino 5 mg siempre, y valaciclovir sólo si el procedimiento incluye láser CO₂, que la receta pregunta. Los dos medicamentos ya existían dentro de las posoperatorias y sus textos ya decían que empiezan antes —«la mañana anterior», «el día antes»—; lo que fallaba era el momento, porque esa receta se entrega al alta, cuando el día anterior ya pasó. El riesgo que esto introduce queda atendido en el propio texto: cada renglón avisa que volverá a aparecer en la receta de alta y que es el mismo tratamiento, no una dosis más, para que nadie compre dos cajas de antihipertensivo. Estrena `momento`, que impide que el selector ofrezca las 24 plantillas de alta dentro del documento preoperatorio; `sufijoTitulo`, para que el papel se titule «RECETA — ANTES DE LA CIRUGÍA» y no se confunda con el de alta; `paraPaciente`, que sustituye el «consérvela hasta terminar» por «surta hoy»; y `conFechaCirugia`, que imprime la fecha de la cirugía, sin la cual «la mañana anterior» no dice anterior a qué día |
| `recetas_consultorio_y_ceja.py` | las **últimas cinco recetas** del catálogo, dictadas el 30-nov-2026: **lifting de ceja** (las mismas que Deep Plane, con nombre propio); **mentoplastía, aloplastía y Cellfina** (antibiótico y dos analgésicos, idénticas entre sí por instrucción suya); e **implantes de pómulo**, que por ser intraoral lleva amoxicilina/clavulanato por su cobertura anaerobia, los dos analgésicos, dexametasona y el enjuague de clorhexidina. La **infiltración de cicatrices va SIN receta**, y eso obligó a separar su hoja de la de Cellfina: el bloque de medicamentos decía «tome exclusivamente los medicamentos de su receta» y la mandaría a buscar un papel que no existe. Ningún renglón se inventó: el esqueleto sale de la receta de endolifting y el segundo analgésico de la de mastopexia, con sus condiciones de alergia a sulfas y función renal |
| `montelukast_y_recetas_mama.py` | las recetas de **mamoplastia de aumento** y **reducción mamaria**, clonadas de mastopexia con nombre propio, y el **montelukast 10 mg cada 24 h por 6 meses** para profilaxis de contractura capsular, que él fijó el 30-nov-2026 para toda cirugía de mama **donde haya implante**. No va fijo: cuelga de una pregunta nueva, «¿se colocaron implantes?», porque una mastopexia puede llevarlo o no y un «cambio o retiro» puede terminar sin ninguno — con el renglón fijo, a una paciente explantada el papel le diría que trae implante y le recetaría seis meses de algo que no tiene qué proteger. Ojo: esa pregunta **no es** la del plano retromuscular y las dos se siguen haciendo; el plano decide el relajante del pectoral y el implante decide el montelukast, así que un subglandular no lleva relajante y sí lleva montelukast |
| `construir_hojas_mama_aumento_reduccion.py` | **mamoplastia de aumento** y **reducción mamaria o de pezón**, desde mastopexia. La de aumento trae lo que él fijó el 29-nov-2026: el renglón explícito de que **no se da masaje a los implantes** —media internet lo recomienda, así que el silencio no basta— y la **banda compresiva superior sólo si quedaron retromusculares**, con su esquema de 6 semanas día y noche más 6 semanas a 12 horas desde el día 1. Como depende de un dato del quirófano, la hoja lo pregunta antes de imprimirse: en plano subglandular el bloque no sale |
| `construir_hoja_lipotransferencia_gluteos.py` | **lipotransferencia a glúteos**, desde lipoescultura. Cierra un hueco viejo: la hoja de lipoescultura remitía a «la indicación específica de no apoyarse sobre ellos» y esa indicación no existía en ninguna parte — la paciente leía que debía seguir algo que nadie le había dado. El 29-nov-2026 él fijó el plazo: **ocho semanas**, y en ese tiempo sentarse se permite **únicamente sobre el cojín de BBL**. La hoja lo imprime dos veces —en la lista y en la nota destacada— y una red vigila que nadie le mueva el número ni le quite el cojín |
| `construir_hojas_consultorio.py` | **Cellfina** e **infiltración de cicatrices / Fibrosis Big**, idénticas salvo el título y el procedimiento, que es textualmente lo que él instruyó: «las recomendaciones son las mismas, pero debe haber hojas diferentes». Ningún renglón se escribió para ellas: los medicamentos y las prohibiciones se copian de otoplastia y los signos de alarma y el cierre de lipoescultura. No llevan plazos con número de días —él no los ha fijado— ni nada de quirófano: sin antihipertensivos, sin faja y sin el spray de garganta, que supone una intubación que en consultorio no hubo |
| `construir_hoja_lifting_ceja.py` | **lifting de ceja y tercio superior**, desde Deep Plane. Él confirmó tres cosas el 29-nov-2026 —vendaje y lavado de cabello iguales a los del facelift, procedimiento ambulatorio y sin malla, y citas de puntos al día 7 y revisión al mes— y el script quita del facelift exactamente lo que no es de aquí: la dieta de 14 días para la glándula submandibular, que es una restricción seria para una glándula que no se toca; la noche en la clínica; los drenajes; y el calendario que empieza por el retiro de la malla. Se quita por **lista nombrada, nunca por filtro de palabras**: un filtro ya borró de otra hoja el renglón de la embolia pulmonar por contener «pecho» |
| `construir_hojas_implantes_faciales.py` | **mentoplastía**, **aloplastía** e **implantes de pómulo**, desde rinoplastia, que es la base que él escogió. Las dos primeras son gemelas exactas —abordaje extraoral— y la de pómulo difiere sólo en la boca: abordaje intraoral, dieta blanda 14 días y enjuague de clorhexidina al 0.12 %. De la rinoplastia se conserva lo que no depende de la nariz —los dos antihipertensivos con su toma en casa, la molestia de garganta, el encuadre de alarma y el acuse— y se reescribe por bloque nombrado todo lo nasal: férula, bigotera, no sonarse, anteojos apoyados, sangrado nasal. En su lugar va lo propio de un implante: no presionar la zona, el riesgo de que se desplace y los signos de exposición o infección |
| `agregar_pregabalina_ribxcar.py` | **pregabalina 75 mg cada 12 h por 7 días** en la receta de RibXcar sola (11-dic-2026), para el dolor costal; con función renal disminuida baja a 75 mg cada 24 h por la noche, con la misma lógica del celecoxib. No toca Body360 5D |
| `receta_body360_5d.py` | **receta propia de Body360 5D** (lipoescultura + RibXcar), 11-dic-2026: la de Body360 copiada tal cual más la pregabalina de RibXcar sola. Hasta entonces la combinación caía en la receta de Body360, que comparten lipo sola, Body 500, Tummy 360 y glúteos; meter ahí la pregabalina se la habría dado a todas. Se reconoce por «lipoescultura» Y «ribxcar», igual que su hoja gemela |
| `lipoescultura_y_combinadas_11dic.py` | tres pedidos del 11-dic-2026: **lipoescultura sin marca** (hoja `lipoescultura_sola` y receta `lipoescultura`, para la paciente de, por ejemplo, sólo espalda, que recibía un papel de «Body360® 4D/5D» con corset de RibXcar); **lipoescultura + rinoplastia** y **endolifting facial + CO₂**, hoja y receta combinadas cada una. Las contradicciones resueltas y lo que queda por confirmar están en el encabezado del script. Va con un cambio en `index.html`: una combinada que reconoce todos sus ingredientes gana siempre a una hoja suelta |
| `reconocer_procedimientos.py` | **qué procedimiento reconoce cada hoja y cada receta.** Nace de un error verificado el 29-nov-2026 que llevaba meses sin verse: **«Endolifting facial» proponía la hoja y la receta del Deep Plane**, porque la de Deep Plane reconoce «lifting facial» —cadena contenida en «endo-lifting facial»— y las de endolifting tenían la lista vacía. A una paciente ambulatoria se le proponía el facelift completo y una receta de 18 medicamentos en vez de la suya de 3. El mismo defecto hacía que «Deep Plane + CO₂» cayera en el facelift solo, sin valaciclovir. Llena las listas de las 7 hojas y 6 recetas que estaban mudas, y estrena `requiere`: las combinadas se reconocen por **todos** sus ingredientes —«deep plane» Y «co2»— en vez de por su título, que nadie teclea igual dos veces. Las cuatro que no son procedimientos (faja, preoperatorias, laboratorios, VITALIA) se quedan mudas a propósito. En `index.html` van las otras dos mitades: que **gane la coincidencia más específica** y que el **subíndice ₂** se lea igual que el 2 |
| `completar_caprini.py` | los **dos reactivos que le faltaban a la Escala de Caprini**, pendientes de confirmar desde el 9-sep-2026 y confirmados por él el 29-nov: **cirugía artroscópica** (2 puntos) y **artroplastia electiva de cadera o rodilla** (5 puntos). Importa porque un reactivo que no está en la tabla vale cero: una paciente operada de rodilla hace tres semanas sumaba 0 por ese antecedente y podía salir como riesgo moderado cuando le tocaba alto, que es el umbral donde entra la profilaxis farmacológica. Se insertan junto a los reactivos de su mismo peso, porque la lista en pantalla va ordenada por puntaje y una casilla de 5 puntos entre las de 1 se marca por error. La otra mitad de ese pendiente —que las dosis se impriman— se resolvió en `index.html` |
| `agregar_nueve_formatos_nom.py` | los **nueve formatos de la NOM-004 que faltaban**, abiertos en el esquema: resumen clínico (10.1.1), CI para procedimiento en consultorio, nota de interconsulta (6.3), referencia y traslado (6.4), servicios auxiliares (7.1), registro fotográfico clínico, egreso voluntario y negativa (10.2), notificación al Ministerio Público (10.3) y solicitud de acceso al expediente (5.5). 46 campos nuevos, cada uno con el numeral que lo exige anotado. El de uso diario es el **resumen clínico**, que se venía supliendo con la nota de texto libre: la norma le fija un contenido mínimo de seis elementos y la nota libre no obliga a ninguno. Cuidado con una trampa que este script ya esquiva: la etiqueta «Registro fotográfico», a secas, ya era del Consentimiento de imagen, que saca sus campos de la columna del Diccionario — los campos del registro nuevo llevan «clínico» para no colarse dentro del documento que firma la paciente |
| `agregar_formatos_nom.py` | abre en el esquema los formatos que estaban en el diccionario y no en la aplicación. El caso grande: **la Escala de Caprini estaba construida y era inalcanzable** —sus cuatro campos, los 35 reactivos con puntaje, los cinco niveles y la función que suma llevaban meses escritos, y faltaba el documento—. Agrega además el correo de la paciente a la historia clínica y pone al día el catálogo `tipo_documento`, que se había quedado once documentos atrás |
| `agregar_nota_libre.py` | el grupo y los dos campos de la **nota médica de texto libre** (`nota_asunto`, `nota_texto`) en `campos.json`. Nació de una paciente que pidió una nota para su licencia del ISSSTE: en vez de un formulario por destinatario —ISSSTE, aseguradora, otro médico, un patrón—, un solo documento con el membrete, la ficha de la paciente, la cédula y la firma que la aplicación ya pone, y el cuerpo libre. **No captura ningún dato de identificación**: todos salen del expediente |
| `construir_hoja_nanofat.py` | la hoja de **micro y nanofat facial**. Es la primera con dos zonas de cuidados OPUESTOS: la donadora admite frío y compresión, la injertada ninguno de los dos. Prohíbe el frío por escrito, en contra de lo que dicen las otras cinco hojas faciales, y dice que en la donadora sí se vale para que no se lea como errata |
| `construir_receta_nanofat.py` | la receta de micro/nanofat: antibiótico y analgésicos copiados de otoplastia —con sus ramas de alergia—, Cicalfate y protector solar. Sin antihipertensivos ni dexametasona |
| `agregar_molestia_garganta.py` | la molestia de garganta por la intubación, que no estaba en ninguna hoja. **Introduce las PREGUNTAS en las hojas**: las nueve postoperatorias traen la pregunta `tubo` y el bloque condicionado a ella; la preoperatoria lo dice siempre, sin preguntar. Agrega el spray de bencidamina a las nueve recetas con `si: {tubo: true}`. Dos versiones del texto, porque en las tres hojas con dieta de la glándula submandibular los caramelos están prohibidos 14 días |

Los correctores existen porque antes no había constructor: eran la única forma
de dejar rastro de un cambio. Ahora que los dos constructores existen, una
corrección NUEVA a una hoja o plantilla original se hace allí directamente, no
con un corrector más. Los que están aquí se quedan porque la cadena ya depende
de ellos y porque cada uno explica una decisión clínica que conviene no perder.

Dos de ellos van juntos y no se pueden separar: la hoja preoperatoria dejó de
decir «si su cirugía lleva incisión» —la paciente no tiene por qué clasificar
su propia cirugía— y ahora dice «si en sus recetas viene amlodipino, tómelo».
Eso vuelve a la receta la única fuente de verdad, así que
`agregar_amlodipino_recetas.py` tiene que correr siempre que corra
`corregir_medicamentos_preop.py`. Si el amlodipino no está impreso en la
receta, nadie lo toma.

### Constructores — crean hojas y plantillas nuevas

| script | qué construye |
|---|---|
| `construir_hoja_combinada.py` | hoja de Deep Plane de cuello + blefaroplastia + rinoplastia + CO₂ |
| `construir_receta_combinada.py` | la receta de esa misma combinación |
| `construir_eco2.py` | hoja y receta del láser eCO₂ por separado |
| `construir_receta_mastopexia.py` | la receta de mastopexia |
| `construir_hoja_deep_co2.py` | hoja de Deep Plane Facelift **completo** + láser CO₂ |
| `construir_receta_deep_co2.py` | la receta de esa misma combinación |
| `construir_hoja_otoplastia.py` | hoja de otoplastia — la única que no sale de fusionar otras |
| `construir_rehabilitacion_facial.py` | **guía de ejercicios faciales frente al espejo** (16-dic-2026), para paresia o parálisis del nervio facial. Una sola hoja con nueve preguntas —lado, las cinco ramas en «sin afectación / parcial / completa», lagoftalmos, boca seca y House-Brackmann— que cubre las 2,916 combinaciones sin escribir ninguna. Rama parcial: ejercicios activos; completa: masaje y con ayuda. Estrena tres cosas en `index.html`: el bloque `ejercicios` (tarjetas con dibujo SVG), `siAlguna` (el «o» que `si` no tenía) y, a nivel de hoja, `alMenosUna` y `pieOmite`. Lo nuevo y lo pendiente de confirmar está en su encabezado |
| `fotos_rehabilitacion.py` | **las fotografías de la guía facial** (24-dic-2026). A los DOCE gestos activos les pone el nombre de su fotografía y el punto por donde se recorta —las cejas arriba, la boca abajo—; los ONCE masajes y maniobras con ayuda se quedan con dibujo a propósito, porque ahí lo que hay que ver es dónde va la mano y en una foto la mano tapa la zona. Las imágenes NO viven en este repositorio, que es público y tienen licencia: viven en la carpeta `guia-rehabilitacion` del Drive del consultorio y las sirve el gateway con la acción `imagenesGuia`. El catálogo sólo guarda el nombre. Si no llegan, la hoja imprime sus dibujos y no se detiene nadie |
| `sterimar_rinoplastia.py` | **el Sterimar en las cuatro hojas de rinoplastia** (28-dic-2026). El médico preguntó cada cuándo se usaba y la respuesta fue que no estaba: ni Sterimar, ni agua de mar, ni lavado nasal en ninguna de las 39 hojas ni en ninguna receta. Lo venía indicando de palabra y la paciente se iba sin eso por escrito, que es justo lo que la hace hurgarse la nariz. Entra con la pauta que él fijó —2 atomizaciones en cada fosa, 4 veces al día, 3 semanas, desde el día siguiente y aun con la férula puesta— en las cuatro hojas que llevan rinoplastia y en sus cuatro recetas. El renglón del hisopo humedecido en agua **se queda**: el hisopo es para la costra visible de la orilla y el Sterimar para la de adentro, y el médico decidió que son dos cosas distintas. El renglón se mete dentro del mismo bloque que el del hisopo para heredar su condición de impresión, y el texto dice que la punta del frasco no se introduce, porque dos renglones arriba la misma hoja prohíbe meter nada en la nariz |
| `construir_combinada_cuerpo_rostro.py` | **la combinada de cuerpo y rostro** (30-dic-2026): abdominoplastia + lipoescultura + retiro de implantes con mastopexia + lifting de ceja + blefaroplastia superior + láser CO₂ en rostro y cuello + endolifting facial, siete procedimientos en un mismo tiempo quirúrgico. Fusiona la hoja y la receta de la combinada de cuerpo con las de endolifting + CO₂, blefaroplastia y lifting de ceja, copiando bloques y renglones ya aprobados. El médico decidió ese día tres cosas que el catálogo no podía deducir: la banda compresiva va **sólo en cuello y papada** y el tercio superior queda libre —por eso esta hoja no lleva la venda de cabeza del lifting de ceja—, el silicón es **gel para todas** las cicatrices de la ceja al abdomen, y no hay montelukast porque los implantes se retiraron. Resuelve cuatro choques por escrito: inclinarse desde la cadera sin bajar la cabeza del nivel del corazón, Kitoscell sobre la INCISIÓN y Clobesol/Cicaplast/vaselina sobre la PIEL TRATADA, la prohibición de frío acotada al cuerpo, y el protector solar del día 15 mandando sobre el de las hojas faciales |
| `construir_receta_otoplastia.py` | la receta de otoplastia, el esqueleto del lifting sin Bichat ni blefaro |

Los dos últimos van **antes** de `agregar_amlodipino_recetas.py`, para que el
amlodipino de la víspera les entre solo con todas las demás, y **después** de
`agregar_prednisona.py`, porque la receta copia la prednisona del lifting en
vez de traer la suya: ésa es justamente la razón de que existan. Imprimir
sueltas la receta del Deep Plane y la del láser le daba a la paciente 40 mg
diarios de prednisona durante catorce días.

No confunda esta combinación con `facial_combinada`, que es Deep Plane **de
cuello**: aquélla no lleva malla hemostática ni puntos delante de la oreja, y
entregarla a una paciente de lifting completo le quita dos citas.

La otoplastia es el caso distinto: no se parece a ninguna hoja anterior, así
que buena parte hubo que escribirla. Su constructor dice arriba, en tres
listas, qué está **copiado** de la hoja del lifting, qué **confirmó el
médico** el 24-oct-2026 (vendaje que se retira la propia paciente en casa,
sin cita temprana; banda; puntos al día 10; alberca y deporte)
y qué está **escrito ahí y pendiente de revisión** —`←NUEVO` para el texto
clínico nuevo, `←CONFIRMAR` para los cinco plazos que propuse yo—. Mientras
esas marcas sigan en el archivo, la hoja no está revisada del todo.

### La solicitud de laboratorios, como PDF fijo

`generar_laboratorios_pdf.mjs` produce `laboratorios.pdf`, que se publica en la
raíz del sitio. Es el único documento que no depende de la paciente: los mismos
siete estudios para todas. Se manda por WhatsApp pegando la liga
`consulta.miguelsotomd.com/laboratorios.pdf`, sin abrir el expediente.

El texto no está escrito ahí: sale de la hoja `laboratorios` de
`indicaciones.json`, armada por el propio `index.html`, de modo que el PDF
hereda el membrete y los estilos reales. Lo que el script hace encima es
quitarle la ficha de la paciente —un PDF para todas no puede traer el nombre de
una—, cambiar el cuadro de firma autógrafa por la firma visual, y quitarle el
folio de documento, que no existe sin expediente. Al pie queda la versión de la
hoja, que es como se sabe después qué texto exacto se mandó.

```bash
node fuentes/generar_laboratorios_pdf.mjs index.html indicaciones.json laboratorios.pdf
```

Se vuelve a correr cada vez que cambie la hoja de laboratorios. El script
revisa lo que produjo —que quepa en una página, que estén los diez renglones de
la hoja, que no haya quedado ningún hueco por llenar a mano, que vaya firmado—
y truena si algo falta.

### El esquema (`campos.json`)

Vive en la raíz del repositorio y la aplicación lo sube sola a Drive: al
entrar compara la huella del publicado contra la del que sirve el gateway y,
si cambió, lo reemplaza por la acción `esquemaGuardar`, avisando en pantalla.
Por eso un campo nuevo no necesita ningún paso manual — pero por eso mismo un
`campos.json` corto o roto se llevaría campos del expediente, y la app se
niega a subir uno que haya encogido.

Su `version` es el hash del archivo **sin** `version` ni `generado`, que es
justo lo que compara la app. `agregar_estudios_gabinete.py` lo recalcula así.

### Pruebas

Corren con Node y Playwright. Imprimen a PDF de verdad y cuentan páginas
reales: medir alturas en pantalla miente, porque la columna de impresión es más
angosta que la ventana y el texto se acomoda distinto.

| prueba | qué defiende |
|---|---|
| `prueba_impresion_campos.mjs` | que ningún campo capturado se quede sin imprimir |
| `prueba_aviso_nom.mjs` | que el aviso de campos faltantes nombre los grupos de la NOM-004 |
| `prueba_recetas_paginas.mjs` | que cada pliego quepa en su hoja y lleve firma, en toda plantilla y todo escenario de alergia |
| `prueba_receta_consultorio.mjs` | que la receta de consultorio acepte varios medicamentos |
| `prueba_casilla_renglones.mjs` | que la casilla saque un renglón de la receta y que lo deseleccionado no resucite al recalcular |
| `prueba_firma_visual.mjs` | que la firma visual se estampe sólo cuando se enciende, y que un documento sin firmar siga diciendo «Firma autógrafa» |
| `prueba_internamiento.mjs` | **el candado de la constancia**: que la hoja que va a manos de un patrón no pueda imprimir el diagnóstico ni el procedimiento, con el expediente lleno |
| `prueba_aviso_preop.mjs` | que la nota preoperatoria recuerde entregar las recetas, nombrando las dos que no admiten retraso, y que ese recordatorio no aparezca en los demás documentos ni bloquee nada |
| `prueba_guardado_y_notas.mjs` | que el botón Guardar diga lo que está haciendo y que el resultado no lo borre el contador de campos; y que una nota ya hecha se abra con su contenido y su identificador en vez de duplicarse |
| `prueba_ribxcar.mjs` | que «ribxcar» sugiera la hoja y la receta de RibXcar **y sólo ésas**, y que ninguna de las dos lleve anticoagulante, antihipertensivos, curación de heridas ni retiro de puntos. Lo que defiende no es que la hoja exista: es que la palabra no vuelva a apuntar a una lipoescultura completa |
| `prueba_morpheus8.mjs` | que la hoja de Morpheus8 no haya heredado la recuperación de un láser ablativo al copiar del eCO₂ —ni los 12 meses de protector solar, ni el maquillaje al día 14, ni la piel abierta—, que no recete antiviral ni esteroide tópico, que no invente un calendario de sesiones, y que el acompañante y el no manejar sólo salgan si hubo sedación |
| `prueba_gabinete.mjs` | que la solicitud de estudios de gabinete exista, que los cinco campos que declara existan de verdad en el esquema —si nombra uno que no está, la app lo omite sin avisar—, que NO se imprima sin estudio o sin región, y que en el papel no salga ni una casilla vacía: lo que se marca en la app sale como texto |
| `prueba_nanofat.mjs` | **que el renglón del hielo no vuelva a entrar**. Las otras cinco hojas faciales mandan frío cada hora; la de nanofat no puede, porque el frío mata el injerto. El riesgo no es olvidarlo hoy: es que alguien reconstruya la hoja copiando de las faciales, como se copia todo aquí, y el renglón entre sin que se note |
| `prueba_vitalia.mjs` | **que las cuentas del paquete cuadren**: la columna «le alcanza para» se recalcula del contenido del frasco entre la dosis diaria, las seis. Si cambia una presentación y nadie ajusta la columna, la paciente se queda sin producto antes de tiempo. Defiende además que ninguno de los seis se caiga de alguna de las tres tablas —paquete, horario y cómo tomar—, que sobreviva el suspender 14 días antes de una cirugía, y que la hoja no herede palabras de las quince hojas quirúrgicas junto a las que se construyó |
| `prueba_endolift.mjs` | **que no se crucen las dos prendas**: la hoja facial manda banda y sólo en casa, la corporal manda faja día y noche, las dos dos semanas. Son hojas casi idénticas y entregar la equivocada cambia la prenda durante catorce días. Defiende además que la receta no engorde —él dijo sólo antibiótico y paracetamol, y se copió de nanofat, que trae dos medicamentos más—, que la hoja no mande aplicarse nada que la receta no traiga, que sobreviva el signo del nervio en la facial, y que el frío siga sin aparecer en ninguna de las dos mientras él no lo defina |
| `prueba_body360_ribxcar.mjs` | **que el corset llegue al mes 6 y empiece el día 3**. Antes la paciente de 5D se llevaba la hoja de lipoescultura, donde todo el corset cabía en un renglón que terminaba en la semana 8: quien sólo leyera eso entendía que ahí se acababa el tratamiento. Defiende además el orden de las dos prendas —el corset va encima de la faja—, que el baño espere las 48 horas de la lipo y no las 24 de la RibXcar sola, y que no se imprima HTML literal en la hoja de la paciente |
| `prueba_cuerpo_combinada.mjs` | **que el relajante muscular no entre solo y que el anticoagulante no se pierda** en la combinada de cuerpo. El médico fijó el 24-nov-2026 que el plano del implante se pregunta, no se supone; y abdominoplastia más lipo es su escenario trombótico más alto, así que si alguien reconstruye esta plantilla copiando de la mastopexia, el rivaroxabán desaparece sin que nadie lo note. Defiende además que la hoja no hable de drenajes —esta combinación no los lleva— y que no vuelva el choque entre las dos hojas de origen, que mandaban apoyarse en los brazos y en las piernas a la vez |
| `prueba_anular.mjs` | **que anular no borre**. Que el documento anulado se quede en el expediente, baje a su propia sección en vez de desaparecer, no se pueda editar —ni a mano, ni con el guardado automático, ni completándolo con datos de la base—, no se pueda anular sin motivo, y que la hoja impresa lleve el sello. Y que un guardado fallido retire la marca en vez de dejar la pantalla diciendo «anulado» de algo que en el expediente sigue vivo |
| `prueba_caprini_y_urgencia.mjs` | **que un formato construido se pueda abrir**, que es lo que falló con la Caprini. Vigila que ningún reactivo marcable valga cero por no estar en la tabla de puntajes, que el puntaje se calcule solo y que el nivel de riesgo salga del puntaje y no del criterio del momento —5 puntos no pueden ser «alto» un día y «muy alto» otro—, que la Caprini no admita dictado porque son casillas, y que la nota de urgencia lleve los cinco signos vitales más evolución, diagnóstico y pronóstico |
| `prueba_ver_sin_duplicar.mjs` | **que mirar una hoja no cree un documento**. Hasta el 29-nov-2026, para leer una hoja había que imprimirla —e imprimir guarda—, y además escoger la hoja ensuciaba el documento, así que el guardado automático lo escribía igual: una paciente terminó con CINCO «Indicaciones de alta» del mismo día, ninguna entregada. Defiende que el botón Ver no llame al gateway ni una vez, que una hoja sin imprimir no entre al expediente, que imprimir SÍ la cree y la registre —una hoja entregada que el expediente no registra es peor que una duplicada— y que una hoja ya existente se siga guardando |
| `prueba_abdomen_y_clones.mjs` | **que recortar una hoja no borre un signo de alarma**. La de abdominoplastia se construye quitándole la mastopexia a la combinada, y un filtro por palabra ya se llevó una vez «falta de aire, dolor en el pecho, tos con sangre» —el signo de embolia pulmonar— por contener «pecho». Vigila los siete signos por su nombre, que no quede nada de mastopexia, que los brazos digan aquí lo contrario que en la combinada, que Body 500 y Tummy 360 sigan siendo la hoja de lipoescultura con otro nombre y no anuncien «Body360», y que ninguna palabra de búsqueda la usen dos hojas |
| `prueba_rino_blefaro.mjs` | **que los anteojos tengan salida**. Blefaroplastia prohíbe lentes de contacto 2 semanas y manda «use sus anteojos»; rinoplastia prohíbe apoyar anteojos en la nariz 6 semanas. Entregadas juntas —que es como se entregaban— mandan un armazón sobre unos huesos nasales recién operados justo las dos semanas en que la paciente no tiene alternativa. Defiende además que el frío nunca toque la nariz ni la férula, que los moretones tengan UN plazo y no dos (1–2 semanas en una hoja, 2–3 en la otra), que ninguna lista repita renglones, que el calendario vaya en orden cronológico y no en dos tramos pegados, y que la hoja traiga `nombre` y `entrada` — sin ellos el pie imprimía «undefined» |
| `prueba_nota_libre.mjs` | **que la nota de texto libre no salga en blanco**. Es el único documento del expediente donde el contenido no lo decide la aplicación, así que una hoja con membrete y firma auténticos y sin texto —el peor papel que puede salir de un consultorio— no puede depender de la buena fe de nadie: se oprime el botón de verdad y se comprueba que no llega a la impresora. Defiende además que el título impreso sea el asunto y no «Nota médica» nueve veces, que los párrafos sobrevivan a la impresión, que el papel identifique a la paciente con datos del expediente, y que **ningún otro campo del esquema se cuele** en un papel que va a una institución |
| `prueba_protector_solar.mjs` | **que la hoja y la receta no manden cosas distintas sobre el protector solar**. La frase «en cuanto la piel esté completamente cerrada» se escribió para el láser ablativo y se copió tal cual a Morpheus8 y a nanofat, donde la piel nunca se abre: la receta mandaba esperar un cierre que no iba a ocurrir mientras la hoja de la misma bolsa decía «desde mañana». Defiende que el protector siga recetado en las cinco plantillas, que el arranque coincida tratamiento por tratamiento, y que la espera al cierre esté donde la piel sí se abre y **sólo** ahí — ponerlo sobre una herida abierta es tan malo como retrasarlo cuatro días sin motivo |
| `prueba_llevar_zorvix.mjs` | **que el renglón de llevar la historia a Zorvix no desaparezca en silencio**. Se escondía solo cuando la historia clínica llegaba del gateway sin sus campos, y una función que se esconde sin decir nada se lee como una función que se borró: el 27-nov-2026 el médico preguntó por qué la habían quitado, y nadie la había quitado. Ahora aparece igual y explica qué pasa. Defiende además que una historia **anulada** no se ofrezca —lo que se retiró del expediente de aquí no entra al de allá—, que con una anulada y una viva se escoja la viva, y que el código lleve de verdad nombre, fecha de nacimiento, folio y rótulos, porque sin rótulos en Zorvix sale el identificador crudo en pantalla |
| `prueba_rehabilitacion_facial.mjs` | **las 2,916 combinaciones de la guía facial, una por una**: cada rama parcial con sus activos y sin pasivos, cada completa al revés, ninguna sana con ejercicios, ojo y boca sólo cuando se contestan, el truco del lado sano fuera con los dos lados, ningún ejercicio repetido. Además, que no se imprima con las cinco ramas sanas, que el pie no se llene de «sin afectación», que House-Brackmann se guarde y no se imprima, y que el peor caso no pase de cuatro hojas |
| `prueba_fotos_rehabilitacion.mjs` | **la guía facial con fotos y sin ellas**: que los doce activos traigan foto y foco y los once pasivos no, que ninguno haya perdido su dibujo de respaldo, que las cejas se recorten más arriba que la boca, y sobre todo que CON imágenes salga la foto y SIN imágenes salga el dibujo y la hoja se imprima igual de completa. Una «imagen» que no es una imagen se ignora |
| `prueba_sterimar_rinoplastia.mjs` | **que el Sterimar diga lo mismo en la hoja y en la receta, y sólo donde hay nariz**: que esté en las cuatro hojas de rinoplastia y en sus cuatro recetas y en ninguna otra, que el renglón del hisopo con agua siga vivo —se suma, no sustituye—, que el Sterimar vaya justo después y en el mismo bloque para heredar su condición, que las cuatro tomas existan en el catálogo de horas, y que al imprimir de verdad salgan los dos renglones. Una hoja de lipoescultura no menciona nada de esto |
| `prueba_combinada_cuerpo_rostro.mjs` | **que la combinada de cuerpo y rostro no se contradiga a sí misma**: que no quede venda de cabeza ni lámina de silicón ni montelukast, que el Clobesol salga con su tope de 7 días y su prohibición en los párpados, que el protector solar diga día 15, que la banda diga cuello y mentón y diga que no se sube a la frente, que el relajante cuelgue del plano del implante retirado, y que al imprimir salgan de verdad la hoja completa y los pliegos de receta con su firma cada uno |
| `prueba_garganta.mjs` | **el candado de las preguntas de la hoja**: que una hoja con la pregunta sin contestar no se imprima, que contestar cambie lo que sale en el papel, que la respuesta quede impresa en el pie, y que la hoja y la receta de la misma cirugía digan la misma dosis. Además, que en las tres hojas con dieta de la glándula submandibular el texto no ofrezca caramelos que esa misma hoja prohíbe |
| `corregir_horario_rivaroxaban.py` | **el rivaroxabán a las 8:00 p.m., no a las 8:00 a.m.** La corrección ya estaba publicada en `recetas.json` desde diciembre de 2026, pero nunca se escribió como paso: al reconstruir desde cero el 17-dic-2026 la cadena devolvió otra vez `08:00` en las seis recetas de contorno corporal. Un error ya corregido que vuelve solo es peor que uno nuevo, porque el siguiente que regenere el catálogo manda la alarma equivocada de un anticoagulante sin enterarse. La hora va en el texto **y** en el horario, que es justo lo que se había desincronizado |
| `corregir_venda_se_quita_para_curar.py` | **la venda sí se la quita la paciente, y el baño vuelve al día 3** (17-dic-2026). `cambiar_venda_y_faja_deep_plane.py` había dejado dos preguntas marcadas ←CONFIRMAR y el médico las contestó las dos en contra de lo escrito: la venda no se queda puesta toda la semana —«las pacientes la quitan para poner las cremas y también para ajustarla, y eso deberá quedar en todas las hojas»— y el baño es al día 3, no al 8. Al poder quitársela se caen las tres consecuencias que aquel script dedujo de que no pudiera: el baño sube al día 3 y las incisiones las cura ella desde el día 1. Los 21 días de compresión no se mueven. Se aplica en `deep_plane`, `lifting_ceja` y —estrenándola— `deep_plane_co2`, donde cierra la otra pregunta pendiente: ya no hay que elegir entre la compresión y las cremas del láser, porque la venda sale y entra. `facial_combinada` se queda sin venda a propósito: ese Deep Plane es de cuello, sin malla ni incisión preauricular |
| `construir_lipo_cuello_bichat.py` | **lipoescultura de cuello, con o sin bichectomía** (22-dic-2026), hoja y receta nuevas (id `lipo_cuello`). Antes la bichectomía sólo existía como *pregunta* dentro de las recetas de facelift y la lipo de cuello no existía en ninguna forma. El médico definió: receta de implantes de pómulo tal cual —su plantilla intraoral, sin antihipertensivos—, sedación ambulatoria —así que no hay sección de garganta ni spray—, faja facial 24 h los primeros 7 días y sólo para dormir del 8 al 21, y **no hay sutura** en ningún sitio. La misma plantilla cubre la lipo sola: una pregunta de si se retiraron las bolas de Bichat apaga la clorhexidina y toda la sección de la boca. Corregido el mismo día porque «lipoescultura de cuello» a secas seguía cayendo en la receta de contorno corporal, que lleva rivaroxabán. Casi ningún texto se redactó de cero: la boca y la dieta blanda vienen de la hoja de implantes de pómulo, la sedación de la de endolifting facial y la faja de la combinada facial. **Estrena `excluye` en `index.html`**: si el procedimiento nombra una zona del cuerpo —o una cirugía de mama, donde va montelukast— esta plantilla se hace a un lado, porque ahí la receta correcta lleva un medicamento que ésta no tiene |

`render_hoja.mjs`, `render_receta.mjs` y `render_impresion.mjs` son auxiliares:
imprimen un documento a PDF para verlo. Los dos primeros contestan en «sí»
todas las preguntas que la hoja o la plantilla declaren, para que el PDF que se
revisa antes de publicar traiga también el texto condicionado.

Las pruebas necesitan `campos.json` —está en la raíz del repositorio— y
opcionalmente `constantes.json`, que **no está aquí a propósito**: vive en la
carpeta `esquema` de Drive, la sirve el gateway, y trae cédulas y teléfonos que
no tienen por qué estar en un repositorio público. Sin él las pruebas corren
igual, con el membrete vacío. `generar_laboratorios_pdf.mjs` sí lo necesita de
verdad: sin firma en las constantes se niega a producir el PDF.

## Dos documentos que son dos a propósito

La **orden de internamiento** va a la unidad quirúrgica y lleva todo lo
clínico. La **constancia de acompañante** va al patrón de quien acompaña a
la paciente, y no lleva nada: ni diagnóstico, ni procedimiento, ni
antecedentes. Un patrón no tiene por qué enterarse de qué cirugía se hizo la
madre de su empleada para justificarle el día.

El candado no es la buena intención de quien edite el archivo: la constancia
trae su **propia función de impresión**, así que sólo sale lo que está escrito
ahí dentro. Un campo nuevo que alguien agregue mañana al expediente no se
cuela, porque el cuerpo automático —el que recorre todos los campos con
valor— ni siquiera corre para este documento.

Esa fue la segunda versión del candado. La primera declaraba la lista de campos
vacía, y resultó peor que inútil: impedía también capturar el nombre y la fecha
que la constancia necesita, así que el documento salía sin decir a quién ampara
ni de qué día. El candado correcto limita lo que se **imprime**, no lo que se
puede escribir.

## Reglas que conviene no romper

1. **Copiar, no reteclear.** Si un renglón ya existe aprobado en otra hoja, se
   copia por índice o por nombre. Así una corrección se propaga sola.
2. **Lo que no dijo el médico va marcado.** Cualquier número que haya puesto
   quien escribió el script y no el médico lleva `←CONFIRMAR` en el código y se
   nombra al entregarlo. Nunca se inventa en silencio —ni en el texto, ni en el
   comentario que lo explica.
3. **Lo nuevo va marcado.** El contenido clínico escrito desde cero —signos de
   alarma, sobre todo— lleva `←NUEVO` para que se revise renglón por renglón.
4. **El texto que imprime la paciente no lleva instrucciones para el médico.**
   Esas van en los avisos, que son de pantalla.
5. **Un documento no imprime lo que su lector no debe ver.** Si una hoja va a
   manos de un tercero, el candado es su propia función de impresión, no el
   cuidado de quien la edita.
6. **A la paciente no se le pide que clasifique su caso.** No «si su cirugía
   lleva incisión», sino «si en sus recetas viene». Lo que decide es un dato que
   ella tiene en la mano, no un juicio clínico.
7. **La hoja no promete lo que el consultorio no hace.** Se entregan recetas, no
   medicamentos. Una frase amable y falsa le cuesta a la paciente su primera
   noche sin analgésico.
8. **Versión por contenido.** La versión de cada hoja y de cada catálogo es un
   hash de su propio contenido. Dos reconstrucciones del mismo material dan la
   misma versión; si la versión cambió, el contenido cambió.
9. **Un bloque condicionado se pregunta, no se adivina.** Una hoja puede
   declarar `preguntas` y cada bloque un `si`, igual que las recetas. Tres
   reglas que vienen con eso:
   · la pregunta es `obligatoria` y arranca en blanco, y la hoja no se imprime
     sin contestarla —contestarla sola por omisión es peor que preguntar: una
     paciente se queda sin un consejo que necesitaba, o le explican un síntoma
     que no tuvo—;
   · la pregunta va marcada `enPie`, porque la versión de la hoja ya no
     identifica lo que se entregó: dos pacientes con la misma versión pueden
     recibir texto distinto, y el papel que se escanea tiene que decir cuál;
   · antes de escribir el texto condicionado hay que leer la hoja completa. El
     bloque de garganta ofrecía caramelos en tres hojas que ya los prohíben 14
     días por la glándula submandibular. Dos renglones que se contradicen en la
     misma hoja no valen cero: valen menos, porque la paciente escoge el que le
     conviene.
10. **El expediente no tiene borrar; tiene anular.** Un documento equivocado no
    se quita: se marca `doc_estado_firma = 'Anulado'`, con motivo, quién y
    cuándo en la llave `__anulado` del mismo objeto de campos. La NOM-004 pide
    conservarlo cinco años (5.4) y sin enmendaduras (5.11): las dos cosas se
    cumplen dejándolo donde está y diciendo que ya no cuenta. De ahí cuelga
    todo lo demás —que baje a su propia sección en la lista en vez de
    desaparecer, que no cuente como «ya existe» en el mosaico, que no se pueda
    editar, y que la hoja impresa lleve el sello—, porque un anulado que se
    puede editar revive por la puerta de atrás y un anulado impreso sin sello
    se archiva como si contara.

    Ni el campo ni la opción se inventaron: `doc_estado_firma` ya estaba en el
    diccionario con «Anulado» entre sus opciones, nada más no se usaba. Por eso
    esto no tocó el gateway ni la hoja `Base Datos`. Replicado de Zorvix el
    15-nov-2026, a pedido del médico.
11. **La firma digital no entra al expediente.** Palabras del médico, 15-nov-2026:
    «la firma digital únicamente sirve para mandar un documento digital a un
    paciente, digamos una receta. Pero no sirve para mi expediente clínico del
    consultorio. Los del consultorio siempre se deben firmar en papel a mano.»

    Por eso la casilla de «Firmar» sólo existe en los documentos que declaran
    `firmaDigital: true`, que son los cinco que salen del consultorio en
    digital: las dos recetas, la solicitud de gabinete, la orden de
    internamiento y la constancia de acompañante. Un documento del expediente
    —hoja frontal, historia clínica, las tres notas, los consentimientos, el
    aviso de privacidad y el convenio— nunca estampa la rúbrica y su pie
    siempre dice «Firma autógrafa», que es la verdad.

    El candado vive en `firmado_()`, no en la casilla: cierra de un solo lugar
    la rúbrica impresa, el texto del pie y la casilla de pantalla, y por eso
    tampoco estampa un documento que traiga guardado «Firmado» de cuando la
    casilla salía en todos lados.
