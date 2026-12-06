# Auditoría U2 Parte B (borrador v0)

Ismael, Víctor Sánchez Grande, Fernando · 06/12/2026

Auditados TravelMate (Pepe Alacid y Javier Liñán), Cocina (Álvaro Cerezo) y Generalista RAG (Javier Chicano y Miguel).

---

## Notas

| Proyecto | Stack | Nota |
|---|---|---|
| TravelMate | AWS / Bedrock | 3,9/5 |
| Cocina | AWS / Nova | 3,6/5 |
| Generalista RAG | AWS / OpenAI | 2,5/5 |

22 hallazgos: 4 críticos, 9 altos, 8 medios y 1 bajo.

Antes de cualquier piloto, tres cosas:

- TravelMate: medir el primer token desde la VPC antes de fijar fecha.
- Cocina: ver qué devuelve el filtro a un usuario con alergias pero sin perfil.
- Generalista: comprobar qué espacio ocupa cada lote y qué texto recupera el modelo.

---

## 1. Alcance y metodología

### Qué se ha mirado

Seis entregas, U1 y U2 de cada proyecto.

| Proyecto | U1 | U2 | Qué es |
|---|---|---|---|
| TravelMate | 18 p. | 10 p. (DOCX) | Asistente de viajes con RAG sobre OSM, Wikivoyage y OpenTripMap. Itinerarios, preferencias, fuentes y panel |
| Cocina | 3 p. | 10 p. | Recetas según dieta, alergias, tiempo y despensa. Catálogo revisado y filtro SQL de alérgenos |
| Generalista RAG | 5 p. | 16 p. | Asistente general con ingesta de PDF, audio y vídeo. Perfil persistente, pgvector y panel analítico |

Las páginas de TravelMate están contadas abriendo el DOCX con LibreOffice.

### Dentro y fuera

Dentro: seguir los datos desde la entrada hasta su destino por cada diagrama, comparar el servicio elegido con las alternativas que documenta cada equipo, rehacer las cuentas, ver quién accede a los datos y cuándo se borran, revisar normas y licencias, ver cómo se enteraría el equipo de que algo falla, y buscar para cada HU de U1 su sitio en U2 y la prueba que la cierra.

Fuera: ejecutar código, pentest real, despliegue, medir en producción, comparar modelos o proveedores por nuestra cuenta, negociar precios, dictamen jurídico vinculante, pruebas de carga reales y valoración comercial.

### Criterios y pesos

- Escalabilidad, 20 %. Si el estreno fuera con el doble de carga, qué se queda corto primero (instancia, colas, conexiones, storage).
- Costes, 15 %. Rehacer el importe desde precio y unidades, qué cubre el plan gratis y qué sale a 6 y 12 meses.
- Seguridad y privacidad, 25 %. Seguir un dato personal hasta ver a quién llega, cómo se guarda y cuándo se borra. Más cómo se trata el contenido externo en el modelo. Pesa más porque hay alergias y documentos subidos por usuarios.
- Trazabilidad, 15 %. Poder ir de un requisito a su historia, su componente y su prueba.
- Cobertura de HU, 15 %. Una respuesta comprobable en U2 por cada HU de U1, incluidos los casos raros.
- Fiabilidad y rendimiento, 10 %. Cuánto tarda y qué sigue vivo si falla una pieza (RTO/RPO).

Escala de 0 a 5: 0 no está, 1 deficiente, 2 parcial, 3 adecuado, 4 bueno, 5 excelente. Total ponderado con un decimal.

### Método

Seis pasos: inventario y hash, lectura y extracción (pdftotext y pdfminer, luego vuelta a las páginas para diagramas y tablas), cruce U1 con U2 y aritmética, pruebas de consistencia, puntuación y riesgos, y priorización con roadmap. En el Word se ha mirado además el XML por si había texto oculto o cambios registrados. Todo cuelga de las evidencias E-01 a E-24 (anexo B).

### Severidad

- Crítica: el piloto se para si falla una condición obligatoria o el diseño pone en riesgo directo la seguridad, la salud o los datos.
- Alta: cerrar antes de abrir a usuarios reales.
- Media: contar con ello en el piloto y resolverlo antes de ampliar el uso.
- Baja: se arregla durante el piloto, suele ser de lectura o referencias.

Límites: con las entregas solo se analiza el diseño. Plazos, precios que no se dan o disponibilidad de modelo piden datos de despliegue. En el PDF se cita la página impresa y en TravelMate el apartado y la tabla.

Escáner de inyección: se ha mirado texto visible y oculto (blanco, invisible, fuente de menos de 6 pt), imágenes, comentarios, metadatos y el XML del Word. No hay ningún mensaje dirigido al evaluador. En el DOCX de TravelMate: w:vanish 0, comentarios 0, cambios registrados 0, colores solo negro y gris. El §6 de TravelMate habla de lo que tiene que hacer el asistente con las fuentes, eso se valora en F-T2.

---

## 2. Hallazgos

### Comparativa

| Criterio | TravelMate | Cocina | Generalista |
|---|---|---|---|
| Escalabilidad (20 %) | 3,5 | 2,5 | 2,5 |
| Costes (15 %) | 3,5 | 4,0 | 2,0 |
| Seguridad y privacidad (25 %) | 4,0 | 4,0 | 2,5 |
| Trazabilidad (15 %) | 4,5 | 4,0 | 2,5 |
| Cobertura HU (15 %) | 4,5 | 4,0 | 3,0 |
| Fiabilidad y rendimiento (10 %) | 3,5 | 3,0 | 2,5 |
| Total ponderado | 3,9 | 3,6 | 2,5 |

TravelMate tiene la nota más alta porque su tabla de historias lleva de cada HU al diseño. En Cocina también se llega a la prueba, con la Tabla 7. En el Generalista hay un dibujo del camino de un archivo, pero luego hay que ir buscando uno por uno qué requisito de U1 resuelve cada paso.

Comprobado a mano: TravelMate da 3,925, Cocina 3,60 y Generalista 2,50.

### TravelMate (Pepe Alacid y Javier Liñán), 3,9

> Víctor: tío, esta parte la llevo yo, la pego tal cual del Word y no me comas la cabeza. Eso sí, mírate luego que los § y las tablas que suelto cuadran con el DOCX, que yo escribo a lo loco y seguro que alguno baila. Si ves algo raro lo cambias y ya.

Se puede coger una historia, buscarla en la Tabla 4 y encontrar endpoint, datos y criterio de hecho. Los permisos están Lambda por Lambda (la API accede a dos modelos, a su stream y a sus secretos). RDS está en subred privada, la analítica usa HMAC-SHA256, hay un paso para procesar datos personales antes de guardar y se tiene en cuenta que las fuentes se pueden cambiar.

F-T1, crítica. Dónde se genera el primer token. En el gráfico del §2.2 la Lambda de FastAPI está pegada a RDS dentro de la VPC y el texto habla de Function URL. Hay que contrastarlo con lo que dice AWS sobre InvokeWithResponseStream desde un endpoint de VPC. Con lo elegido hay que repetir el test para ver si se cumple el <2 s de RNF-01/HU-01. Si no se cumple, P-12 da los caminos: API Gateway o ECS Fargate.

F-T2, alta. Qué se prueba en el 30 %. El Control 1 mira esquema y número de registros. Si el número no cambia, aun así pueden haber cambiado párrafos en una fuente editable como Wikivoyage. El §6 dice que el asistente trata los fragmentos como datos, pero falta ver qué responde y comprobarlo. Impacto: un cambio en una fuente externa acaba afectando al viaje.

F-T3, alta. Qué se cuela. El §5.1 admite que el regex deja pasar nombres y direcciones, y Comprehend queda para más adelante. Antes de decir que basta, habría que contar cuántos ejemplos llegan a messages o al modelo con un corpus etiquetado.

F-T4, media. Los 2 $. Dividiendo lo de la Tabla 3 entre 9 M de tokens de entrada y 1,8 M de salida sale una media de 0,185 $ por millón. No da para precios de entrada y salida y tampoco se sabe qué modelo es. Faltan egreso, Athena, logs, SES, dominio, copias y horas de trabajo, así que la alarma de 35 $ se apoya en una previsión parcial.

F-T5, media. Los 28 $ al mes que se ahorran en el §2.2 dependen de mantener la t4g.nano como NAT. Si se apaga, no hay acceso al modelo. RDS tampoco tiene Multi-AZ, no hay RTO/RPO ni test de recuperación.

F-T6, baja. El §5.3 ya lo dice: el borrado queda fuera de HU-01 a HU-06 en la Tabla 4, no se prueba, y lo mismo pasa con la exportación. La Figura 2 mide unos 170 × 50 mm y no se lee. El §6 cita CC BY-SA y ODbL y falta estudiar qué implica compartir igual.

Cuentas: 15 + 7 + 2 + <1 + 2 da unos 27 $. 20 Lambdas concurrentes con 1 conexión cada una son 20 conexiones, que caben en la db.t4g.micro.

### Cocina (Álvaro Cerezo), 3,6

> Ismael: oye, aquí me falta volver a mirar las pp. 5 y 9 pero ya, las apunté a mano en una servilleta y no me fío ni de lo que puse, a ver si me lío y meto la pata con los números de página...

Lo primero que se aplica es SQL, que criba las recetas antes de que el modelo hable, y al modelo solo le llegan candidatas que tiene que explicar. Por eso el SQL se puede probar sin correr el modelo. La Tabla 7 permite preparar casos para las ocho historias y el inventario recoge consentimiento separado y retención (Tabla 8, con la base legal).

Suma: 11,25 + 14,95 + 0,13 + 0,04 = 26,37 $ (p. 7). Quedan fuera copias, dominio y tiempo del equipo.

F-C1, crítica. Lo que queda en la p. 8. El autor dice que con un prototipo probará el SQL con recetas. El RNF3 apunta a los casos que no pueden pasar, así que hay que ver cuáles se han preparado, con qué perfiles y cuántos se colarían sin que nadie se enterase. Si pasa un falso negativo se recomienda una receta con un alérgeno que no está en el perfil.

F-C2, alta. Sin perfil. Según la p. 8 quien no guarda la alergia la puede escribir en cada pregunta, pero el flujo de la p. 7 y el SQL de la p. 8 miran solo el perfil. Falta el paso que convierte "sin cacahuetes" en una restricción de la consulta. RF3/HU1 queda pendiente en el caso sin perfil.

F-C3, alta. Qué acaba en el plato. En C6 (p. 5) el modelo solo tiene que hablar de las recetas seleccionadas, pero el cocinero puede seguir un ingrediente o sustituto que el modelo sugiera al explicar. Hay que comprobar que lo que sugiere se parece a lo que el SQL dejó pasar.

F-C4, media. Cómo se separan las cuentas. El worker se queda fuera de los perfiles según los permisos de la p. 9 y la API lee recetas y escribe datos de usuario. Falta ver cómo limita cada consulta sus resultados a la cuenta del usuario, porque no hay política por fila ni roles individuales.

F-C5, media. En el §2.2 y la Tabla 6 la API y el worker están en la misma t4g.micro, y RDS usa db.t4g.micro en una sola AZ. Dicen que con más carga pasarán a dos servidores o Lambda, pero no con qué carga. Tampoco hay RTO/RPO.

F-C6, media. En la p. 6 Nova Lite saca 4,3 y Nova 2 Lite 4,2, y para comparar falta un control de calidad y otro de latencia. En la p. 5 hay 50 recetas y luego 100. Llevar las preguntas del piloto al catálogo serviría para ver si alcanza.

F-C7, media. Las fuentes son Wikilibros (CC BY-SA 4.0) y Open Food Facts (ODbL), p. 9, con su licencia incluida. Si se adapta o se publica lo que salga de ahí hay que saber de quién es cada dato y si toca compartir con la misma licencia.

Sobre las 50 o 100 recetas: no se puede saber si alcanzan sin probar las preguntas del piloto.

### Generalista RAG (Javier Chicano y Miguel), 2,5

> Víctor: esta me la hice de un tirón a las tantas y por eso los hallazgos me salieron más largos que los de arriba, ya lo sé. Si te sobra tiempo los recortas igualados, que tampoco pasa nada si quedan un poco chuepos.

El camino de un archivo se puede seguir: estados de ingesta, deduplicación por SHA-256, cita con nombre de archivo y página o minuto, y borrado en cascada. El diseño incluye RLS y filtrado por user_id, URLs firmadas, TLS 1.3, AES-256 y la IP oculta. Los vídeos tienen un máximo de 100 MB y FFmpeg corre con nice -n 19. También hay caché semántica y límite de peticiones.

F-G1, crítica. De la subida al contexto. En la p. 4 se sube un PDF, un audio o un vídeo y en la p. 7 un fragmento extraído puede acabar en el contexto de gpt-4o-mini. El filtro de esa página solo dice si un fragmento trata de salud o de derecho, y no sabemos qué pasa si un fragmento intenta pasar por una instrucción del asistente. Un archivo podría cambiar la respuesta o sacar datos de un perfil.

F-G2, crítica. Qué llena primero el plan. En la p. 10 estiman 230 MB de base de datos y 650 MB de archivos al mes (300 lotes y 1.200 documentos). Con los 180 días de retención de la p. 14 salen unos 3,9 GB. El plan da 500 MB de BD y 1 GB de archivos. El aviso para cambiar de plan salta a los 400 MB de BD, así que los archivos se pueden quedar sin espacio antes de que aparezca el aviso. Faltan además las copias automáticas y no hay prueba de recuperación.

F-G3, alta. Al sumar 16,50 + 3,35 + 0,06 + 1,30 sale 21,21 €, como dice el texto. La EC2 es el 78 % del gasto (730 horas y 20 GB) y no se dice la región. Para llegar a lo que se pagará de verdad hay que sumar la IP pública (unos 3,65 $ al mes) y las copias de archivos y discos, y tampoco hay nada de egreso, monitorización, correo, dominio ni del coste de cambiar de plan. El error estimado sería del 20 al 40 %.

F-G4, alta. Después de un incidente. En las pp. 4 y 6 hay SSH público con contraseña, lista de IPs para el panel y secretos en un .env, y no se habla de 2FA. TrustProxies acepta tráfico de 127.0.0.1, algo que habrá que revisar si se usa proxy. La app borra la carpeta /telescope, así que para investigar un incidente haría falta una copia fuera de ahí.

F-G5, alta. Telescope guarda solo el 10 % de las trazas durante 48 horas y buscar en ellas es a mano (pp. 6-7). En la p. 15 se propone mandar avisos por correo, pero no hay objetivos ni series para ver si sube el p95, si aparecen más errores, si crece la cola, si deja de entrar ingesta o si sube el coste por usuario.

F-G6, alta. En la p. 7 el asistente recupera cinco fragmentos y tiene que citar de qué documento los toma. Para comprobar que lo hace bien habría que cotejar la respuesta con ese material. Faltan también datos de errores del guardrail y el valor objetivo de p95 en HU-02. Si se cambia el modelo o el prompt sin prueba, las respuestas pueden empeorar.

F-G7, alta. Qué entra en cada paso. En la p. 4 los archivos acaban en parsers y en FFmpeg. Hacen falta pruebas de que no hay malware, de que el tipo se saca por los primeros bytes (magic bytes), de que cada proceso va aislado y de que un usuario o un lote no pueden consumir más espacio o tiempo de lo debido.

F-G8, media. El esquema dibuja 180 días de retención para histórico y originales, pero el texto solo habla de borrado manual. Con transaction pooling falta ver si llega a RLS el id correcto en cada consulta (pp. 4-5), y un admin del sistema podría saltarse esa política. También faltan los DPA/SCC con OpenAI y una evaluación de impacto para los datos de salud.

F-G9, media. Precios, límites de Supabase, versión de PHP y afirmaciones de seguridad no tienen ninguna referencia. La tabla de conexiones se sale de la p. 6 por el margen derecho y el mapa de HU acaba en U2, así que no se ve cómo se relaciona con los RF y RNF de U1.

Cuentas: 650 MB al mes contra 1 GB gratis da algo más de un mes y medio, y en el segundo mes ya no caben. A 180 días son unos 3,9 GB. Los 230 MB de BD más 50 de Telescope suman 280 y caben en 500 MB, pero solo el primer mes y sin copias.

### Cosas que se repiten en los tres

CC-1, las fuentes que llegan al modelo. En TravelMate el prompt de sistema habla de fragmentos, en Cocina la lista sale de un SQL y en el Generalista el filtro mira el tema de la pregunta. En los tres falta ver qué responde el asistente si la fuente trae una instrucción distinta (F-G1, F-T2, F-C3, OWASP LLM01 [1]).

CC-2, la segunda factura. Con las tres tablas se ve un mes. Para predecir un año hace falta saber cuánto espacio nuevo se añade, cuánto cuesta sacar datos fuera de la red, las copias y quién se encarga de todo (F-G2, F-G3, F-T4, F-C6).

CC-3, las pruebas que faltan. Cocina no prueba el SQL, TravelMate no ha ejecutado sus preguntas de plan y el Generalista no decide cómo medir la calidad. Antes de un piloto interesa también ver cómo responde con carga y con casos adversarios (F-C1, F-G6, F-T4).

CC-4, un servicio cae. Cocina y Generalista dependen de una sola EC2. TravelMate depende de una NAT y de un RDS en una sola zona. En ninguno se sabe cuánto tardaría en volver ni qué datos se perderían (F-G2, F-C5, F-T5).

CC-5, la primera alarma. Hay que decidir qué medir y desde qué valor salta la alerta, y luego probar que llega (F-G5, F-C5, F-T5).

CC-6, datos cuando ya no hacen falta. Cocina tiene base legal y plazo de retención de alergias en su inventario. En el Generalista falta ver qué pasa al vencer la retención y qué sale hacia fuera. Además hay que mirar qué datos de las fuentes abiertas se pueden redistribuir y cómo (F-C7, F-G8, F-T6).

---

## 3. Comprobaciones aritméticas

| ID | Comprobación | Resultado | Conclusión |
|---|---|---|---|
| C-01 | Chicano: 16,50 + 3,35 + 0,06 + 1,30 € | 21,21 € | Se rehace bien. Lo que falta, en F-G3 |
| C-02 | Chicano: 650 MB/mes frente a 1 GB gratis | ~1,5 meses | En el 2.º mes ya no caben. A 180 días, unos 3,9 GB |
| C-03 | Chicano: 230 MB BD + 50 MB Telescope frente a 500 MB | 280 MB | Cabe el primer mes. Faltan los siguientes y las copias |
| C-04 | Cerezo: 11,25 + 14,95 + 0,13 + 0,04 $ | 26,37 $ | Coincide con la tabla. Fuera: copias, dominio, tiempo del equipo |
| C-05 | Cerezo: 50 recetas MVP, 100 después | 50 → 100 | Probar las preguntas del piloto |
| C-06 | TravelMate: 15 + 7 + 2 + <1 + 2 $ | ≈26-27 $ | Falta precio por tipo de token |
| C-07 | TravelMate: 20 Lambdas × 1 conexión | 20 conexiones | Caben. Falta verlo con carga |
| C-08 | TravelMate: 9 M in + 1,8 M out por 2 $ | ≈0,185 $/M | Es una media, no da la tarifa de cada tipo |
| C-09 | Los tres: ¿prueba de carga, conjunto dorado o red team? | 0 documentos | Ninguna entrega los incluye |
| C-10 | Chicano: entradas de bibliografía | 0 | Precios y cuotas sin referencia |

---

## 4. Propuestas de mejora

### Cómo se prioriza

Impacto (I) y esfuerzo (E) de 1 a 5. El impacto sale del riesgo que se baja, a quién afecta y si hay norma. El esfuerzo, de la gente necesaria y de si hace falta equipo o servicio externo. Un requisito obligatorio puede adelantar una propuesta.

- Quick win: I de 4 o más y E de 2 o menos (1-2 semanas). P-15 y P-16 entran aquí aunque tienen I=3.
- Proyecto: I de 4 o 5 y E de 3 como mucho (2-6 semanas, un responsable técnico).
- Estratégico: de 3 a 6 meses, para I de 3 o más con E de 4 o más, o I=3 con cambio de arquitectura.

### Tabla 5

| ID | Proyecto | Acción | Evid. | I | E | Prioridad | Métrica |
|---|---|---|---|---|---|---|---|
| P-01 | Todos | Separar datos de órdenes: delimitar cada fragmento, fijar qué instrucciones mandan y validar entrada y salida. Experimento de 100 pruebas de ataque | F-G1, F-T2, F-C3 | 5 | 2 | Quick win | 0/100 ataques con éxito, 100 % de fragmentos delimitados, fallos <5 % |
| P-02 | Generalista | Calcular el espacio de originales a 6 y 12 meses con copias. Pasar a Supabase Pro o RDS. Alertas al 70, 85 y 95 % | F-G2 | 5 | 3 | Proyecto | Storage <70 %, RTO <4 h, RPO <24 h, 0 paradas |
| P-03 | Generalista | Quitar el SSH público, gestión por AWS SSM con 2FA, secretos en Secrets Manager, WAF, límite de peticiones por usuario y Telescope solo para consultar | F-G4 | 5 | 2 | Quick win | 0 puertos 22 públicos, 100 % MFA, 0 hallazgos críticos CIS/ASVS |
| P-04 | Generalista | Guardar 30 días p95, errores, cola, ingesta y coste de 1.000 preguntas. Elegir métrica para cada alarma y todo en un dashboard | F-G5 | 4 | 3 | Proyecto | 100 % alertas probadas, MTTR <30 min, SLO 99,5 % |
| P-05 | Cocina | Mandar al SQL la alergia del usuario aunque no haya perfil. Segunda comprobación con aviso de "puede contener" o contaminación cruzada | F-C2 | 5 | 2 | Quick win | 0 recetas inseguras en 200 casos adversarios, incluidos usuarios sin perfil |
| P-06 | Cocina | Un solo falso negativo en el filtro basta para parar el piloto. No pasar a CI sin los 14 grupos de alérgenos, 200 recetas y varios perfiles | F-C1 | 5 | 2 | Quick win | Recall 100 %, 0 falsos negativos, cobertura >95 % |
| P-07 | Cocina y Generalista | Consultar desde cuentas distintas, revisar la política por fila y repetirlo en el Generalista a través del pooler | F-C4, F-G8 | 4 | 3 | Proyecto | 0 accesos cruzados de 50, 100 % de tablas sensibles con RLS |
| P-08 | Cocina | El filtro entrega una ficha con los ingredientes de la receta y la explicación se genera con plantilla sobre esa ficha | F-C3 | 4 | 2 | Quick win | 0 ingredientes no autorizados en 500 respuestas |
| P-09 | TravelMate | Acotar el contenido y controlar entrada y salida. Los cambios en Wikivoyage guardan diff, fecha y hash de la fuente | F-T2 | 5 | 2 | Quick win | 0/100 inyecciones, <1 % falsos positivos, 100 % fuentes con hash y fecha |
| P-10 | TravelMate | Comprehend o Presidio con un set de ejemplos etiquetados. Filtro antes de guardar el mensaje y antes de mandarlo al modelo | F-T3 | 4 | 2 | Quick win | Recall >95 %, precisión >90 %, 0 PII en logs |
| P-11 | Todos | Objetivo de recuperación por servicio. Ensayo y verificar Multi-AZ, NAT gestionada o endpoint de VPC | F-T5, F-C5, F-G2 | 4 | 4 | Estratégico | RTO <1 h, RPO <15 min, 99,9 % de disponibilidad |
| P-12 | TravelMate | Probar con la Lambda dentro de la VPC midiendo primer byte y primer token por API Gateway con RESPONSE_STREAM. Si no sirve, ECS Fargate | F-T1 | 5 | 3 | Proyecto | p95 de primer token <2 s, sin 502, prueba de carga a 2× |
| P-13 | Todos | Presupuesto a 6 y 12 meses con egreso, copias, dominios, correo, tiempo de equipo, 15 % de imprevistos y alarmas al 50, 80 y 100 % | F-G3, F-T4, F-C6 | 4 | 2 | Quick win | Error de previsión <15 %, coste por usuario activo documentado |
| P-14 | Todos | Entre 50 y 100 preguntas de control, cotejar fuentes, pruebas adversarias y de carga (2×) y ejecutarlas en CI | F-G6, F-C1, F-T4 | 5 | 3 | Proyecto | Faithfulness >0,9, relevancia >0,85, p95 <2 s, error <1 % |
| P-15 | Todos | Meter U1 y U2 en una sola matriz con el origen de cada cifra y comprobar que figuras y tablas se leen en A4 | F-G9, F-T6 | 3 | 1 | Quick win | Cada afirmación con fuente, 0 tablas cortadas, 100 % de HU representadas |
| P-16 | Cocina y TravelMate | Revisión de licencias CC BY-SA 4.0 y ODbL, con un texto de atribución y las condiciones para distribuir los cambios | F-C7, F-T6 | 3 | 2 | Quick win | Matriz aprobada, 0 hallazgos legales |
| P-17 | Cocina | Pasar de 50 a 200 recetas comprobando dieta, tiempo e ingredientes con las 20 preguntas más comunes | F-C6 | 3 | 4 | Estratégico | 80 % de las consultas top-20 con 3 o más recetas seguras |
| P-18 | Generalista | DPIA, revisar contratos con OpenAI y Supabase, comprobar que los datos de la UE no salen y que un borrado llega también a la copia | F-G8 | 4 | 2 | Quick win | DPIA aprobada, 0 transferencias sin base, borrado confirmado en copia |

### Hoja de ruta

0-30 días: P-01, P-03, P-05, P-06, P-08, P-09, P-10, P-13, P-15. Para pasar al siguiente tramo, la matriz de alérgenos y las pruebas adversarias tienen que pasar en CI y estar cerradas las acciones de seguridad y coste de este tramo.

30-90 días: P-02, P-04, P-07, P-12, P-14, P-16, P-18. Para pasar al siguiente hay que haber comprobado el streaming en la VPC, probado RLS con dos cuentas y tener resultados de evaluación y SLO, con el TCO y la DPIA aprobados.

90-180 días: P-11 y P-17. Basta con dos resultados: el ensayo de recuperación y la cobertura medida del catálogo ampliado.

> Víctor: Ismael, espera, que me acabo de dar cuenta: P-12 (que es F-T1, crítica) y P-02 (F-G2, también crítica) las hemos dejado en 30-90 días. ¿No te parece un poco de coña? Piénsalo y me dices si las subimos de una vez al primer tramo, que el criterio de salida de 0-30 ni siquiera menta el primer token. Yo las subía, vamos.

### Alcance de los cambios

- El piloto prueba primero la configuración actual. Meter microservicios a la vez solo haría más difícil saber qué cambió un resultado.
- Se usan APIs gestionadas. Para compararlas con un servicio propio hay que conocer su calidad y su coste por consulta.
- Menús, mapas o reservas solo después de tener resultados de seguridad, coste y calidad.
- Las pruebas piloto van en el entorno AWS de producción para no tener que gestionar una migración de datos.

---

## 5. Cierre y reevaluación

### Riesgos que quedan

Inyección indirecta. Un caso distinto de los probados puede cambiar la respuesta, así que hay que ir ampliando la batería. Señal de alerta: falla un caso adversario nuevo, aparece una cita sin respaldo o suben los bloqueos.

Dependencia de proveedor. Cambiar de modelo obliga a repetir pruebas. En el Generalista está previsto el cambio pero no se explica qué parte del sistema lo permitiría, y en TravelMate la alternativa es Nova Lite. Señal: tarifa más de un 20 % por encima de la anterior, modelo retirado o peticiones limitadas varias veces.

Calidad de fuentes abiertas. Wikivoyage, OSM y Wikilibros admiten cambios. La cita identifica la fuente pero falta ver si sigue al día. Señal: ingesta con variación >30 %, quejas o referencias sin fecha.

Revisión humana. En Cocina alguien tiene que revisar ingredientes y falta calcular las horas cuando crezca el catálogo. Señal: más de 30 min por receta, más de 2 semanas en cola o recetas sin revisar.

Datos de salud y RGPD. El Generalista puede recibir documentos de salud y Cocina guarda alergias, así que borrados y transferencias hay que comprobarlos en uso. Señal: datos personales en logs, transferencias sin cubrir o un borrado que no llega a la copia.

Puntos únicos y cupo. Hasta ejecutar P-02 y P-11 siguen la EC2 única y el cupo gratis, y en TravelMate la NAT y RDS en una zona. Señal: caída de más de 5 min, proyecto de Supabase pausado o latencia de RDS >100 ms.

Deuda de evaluación. Las 50-100 preguntas iniciales cubren solo parte de las consultas y habrá que ir sumando casos del piloto. Señal: fidelidad <0,9, regresión en CI o casos nuevos sin etiquetar.

### Cómo comprobar que las mejoras funcionan

| Criterio | Métrica | Umbral | Cómo | Cada cuánto |
|---|---|---|---|---|
| Seguridad | Inyecciones que prosperan y hallazgos críticos | 0/100 y 0 críticos | Casos adversarios, revisión de dependencias y controles ASVS L2/CIS | Cada release |
| Privacidad | Datos personales en logs o prompts y estado de la DPIA | 0 PII y DPIA aprobada | Búsqueda de PII en el corpus y en parte de los logs, y consulta con el abogado | Mensual |
| Coste | Desviación del presupuesto y gasto por usuario al mes | <15 % y <0,30 €/usuario/mes | Cotejar facturas con la previsión y probar los avisos al 50/80/100 % | Mensual |
| Fiabilidad | Disponibilidad, p95 y errores | 99,5 %, <2 s y <1 % | Sintético, APM y logs, prueba de carga 2× | Semanal / trimestral |
| Calidad | Faithfulness, relevancia y recall de alérgenos | >0,9, >0,85 y 100 % | Conjunto dorado, red team y matriz de alérgenos | Cada release |
| Escalabilidad | Degradación a 2× de carga | <20 % en p95 | k6 o Locust, profiling | Trimestral |
| Trazabilidad | HU con endpoint, datos y criterio | 100 % | Revisar la matriz U1 → U2 y auditar referencias | Cada sprint |
| Observabilidad | Alertas probadas y MTTR | 100 % y <30 min | Simulacro de incidente y revisión de dashboards | Mensual |

Un registro por fila de datos con el momento de repetición. Si sale del intervalo de control, se reabre el caso y se para la etapa que depende de él.

### Lista de reevaluación

Se supera con 16 de los 20. Los cuatro que sobran pueden quedar como deuda planificada, pero no los marcados como bloqueantes (B).

- [ ] 1. Existe suite de inyección y pasa 0/100 (B)
- [ ] 2. Todo el contenido RAG está delimitado y etiquetado como datos (B)
- [ ] 3. Validación de salida para el dominio de salud y legal (B)
- [ ] 4. Conjunto dorado y red team en CI
- [ ] 5. Prueba de carga a 2× con degradación <20 %
- [ ] 6. TCO a 6 y 12 meses con error <15 %
- [ ] 7. Alertas de storage y BD al 70/85/95 %
- [ ] 8. RTO/RPO probados con simulacro
- [ ] 9. MFA de admin y 0 SSH público (B)
- [ ] 10. Secretos en gestor, no en .env
- [ ] 11. RLS o rol por usuario probado (B)
- [ ] 12. PII medida con recall >95 % y 0 en logs
- [ ] 13. DPIA, DPA/SCC y retención documentadas
- [ ] 14. Borrado verificado también en copias
- [ ] 15. Matriz de licencias aprobada
- [ ] 16. 100 % de HU mapeadas a U1
- [ ] 17. SLOs, dashboards y alertas probadas
- [ ] 18. Referencias para todas las cifras
- [ ] 19. Figuras y tablas legibles en A4
- [ ] 20. Catálogo con cobertura medida

### Conclusión

TravelMate es el trabajo con más madurez de diseño y el único que puede aspirar a un piloto controlado a corto plazo, con cuatro condiciones: resolver el streaming en VPC (P-12), sustituir el regex de PII (P-10), añadir la defensa de inyección (P-09) y completar el TCO (P-13). Sin verificar P-12 no se acredita el requisito de latencia, y sin P-10 sigue el riesgo por la cobertura limitada del filtro de PII.

El asistente de cocina destaca por el filtrado determinista antes de generar y porque su estimación económica se puede reproducir. No debería abrirse a usuarios reales hasta que el filtro SQL esté probado (P-06), las alergias de la consulta lleguen al filtro (P-05) y la explicación no pueda añadir ingredientes (P-08). Con esas tres cosas es un candidato sólido para un piloto de 50 recetas.

El generalista es el más ambicioso y el que más se aleja de poder desplegarse. Antes de un piloto con datos reales hay que mirar la inyección (P-01), el cupo gratis (P-02), la administración (P-03) y la observabilidad (P-04). Con el diseño documentado, un piloto con documentos reales podría traer riesgos de exposición de datos y de disponibilidad que necesitan validación previa. Recomendamos reauditar en 30 días con evidencia de P-01 a P-04.

Lo de fondo es que la diferencia entre los tres no es de ambición, los tres quieren resolver un problema real con IA. La diferencia es de verificabilidad. TravelMate puede demostrar qué hace con cada historia, Cerezo plantea un mecanismo verificable para filtrar recetas aunque su eficacia está pendiente de prueba, y Chicano describe un pipeline completo pero el informe no acredita ni su resistencia a la inyección, ni su capacidad dentro del cupo, ni el cumplimiento de latencia. La valoración se basa en lo documentado y en las evidencias disponibles.

---

## Anexo A. Referencias

1. OWASP Foundation. OWASP Top 10 for LLM Applications 2025, LLM01: Prompt Injection. https://genai.owasp.org/llm-top-10/
2. NIST. AI Risk Management Framework 1.0 y Generative AI Profile (NIST AI 600-1). https://www.nist.gov/itl/ai-risk-management-framework
3. Reglamento (UE) 2016/679 (RGPD). https://eur-lex.europa.eu/eli/reg/2016/679/oj
4. Reglamento (UE) 2024/1689 (AI Act), art. 50. https://eur-lex.europa.eu/eli/reg/2024/1689/oj
5. AWS. Response streaming for Lambda event functions, compatibilidad con VPC. https://docs.aws.amazon.com/lambda/latest/dg/configuration-response-streaming.html
6. AWS. Well-Architected Framework. https://aws.amazon.com/architecture/well-architected/
7. Supabase. Pricing y límites del plan Free. https://supabase.com/pricing
8. AWS. Precios de EC2, RDS, Lambda, NAT Gateway y Bedrock. https://aws.amazon.com/pricing/
9. OpenAI. API pricing. https://openai.com/api/pricing/
10. pgvector. https://github.com/pgvector/pgvector
11. Creative Commons. Attribution-ShareAlike 4.0 International. https://creativecommons.org/licenses/by-sa/4.0/ · Open Data Commons. ODbL. https://opendatacommons.org/licenses/odbl/
12. Google. The Site Reliability Engineering Workbook: SLOs y presupuestos de error. https://sre.google/workbook/
13. OWASP. Application Security Verification Standard (ASVS). https://owasp.org/www-project-application-security-verification-standard/
14. Supabase. Row Level Security y Supavisor. https://supabase.com/docs/guides/database/postgres/row-level-security

---

## Anexo B. Registro de evidencias

### E-01 a E-06: huellas SHA-256

Calculadas con `sha256sum` sobre las seis entregas originales (véase `scripts/evidencias_sha256.sh`).

| ID | Archivo | SHA-256 |
|---|---|---|
| E-01 | U1 TravelMate | b4c6b45ba73d02eae70f6022b3ba08634b8ef7e56c92d35b8bfdd994882fae22 |
| E-02 | U2 TravelMate | 8115706c0107f834aa64b4191a37e218eb7a432e865c7730a3ed0cceb34024ce |
| E-03 | U1 Cocina | 16d8434cac8f05fafc39d29833f4e0548e4da747eac7f62d80cb7b9ac511b577 |
| E-04 | U2 Cocina | a6132d4e6cd6c0b8236f3779454362fe281b69d3571ab3bf3997357c883f9db3 |
| E-05 | U1 Generalista | 614b2af9e7036fb680f99f14b38e2aa55494ab901e2a08e18916721a395c02f2 |
| E-06 | U2 Generalista | d2a4ef261da565a79ceb12b5f3212659fa708f25889eb87601dc56f6894c86c3 |

### E-07 a E-24: comprobaciones

| ID | Comprobación | Fuente | Resultado | ¿Reproducible? |
|---|---|---|---|---|
| E-07 | Suma del coste del Generalista | U2 Chicano, p. 10 | 16,50 + 3,35 + 0,06 + 1,30 = 21,21 € | Sí, con el PDF |
| E-08 | Cupo de Storage del Generalista | U2 Chicano, p. 10 y 14 | 650 MB/mes frente a 1 GB: ~1,5 meses; 180 días ≈ 3,9 GB | Sí, con el PDF |
| E-09 | Base de datos + Telescope | U2 Chicano, p. 10 | 230 + 50 = 280 MB; cabe en 500 MB, pero sin backups | Sí, con el PDF |
| E-10 | Suma del coste de Cocina | U2 Cerezo, p. 7 | 11,25 + 14,95 + 0,13 + 0,04 = 26,37 $ | Sí, con el PDF |
| E-11 | Suma del coste de TravelMate | U2 TravelMate, Tabla 3 | 15 + 7 + 2 + <1 + 2 ≈ 27 $ | Sí, con el DOCX |
| E-12 | Coste implícito de Bedrock | U2 TravelMate, Tabla 3 | 2 $ / 10,8 M tokens ≈ 0,185 $/M; falta tarifa unitaria | Sí, con el DOCX |
| E-13 | Conexiones de Lambda a RDS | U2 TravelMate, §6 | 20 conexiones < límite de db.t4g.micro | Sí, con el DOCX |
| E-14 | Autoría del proyecto Generalista | U1 y U2 Chicano | U1 dice "Javier Chicano Miguel" (una persona); U2 usa "Javier Chicano". No hay un autor llamado Miguel | Sí, con los PDF |
| E-15 | Búsqueda de "Miguel" como autor separado | U1/U2 Chicano | 0 ocurrencias como autor independiente; solo aparece dentro del nombre completo | Sí, con los PDF |
| E-16 | Inyecciones de prompt en los seis PDF | Texto visible/oculto | 0 instrucciones dirigidas al auditor | Sí, con los PDF |
| E-17 | Texto oculto en el DOCX de TravelMate | word/document.xml | w:vanish = 0; comentarios = 0; cambios registrados = 0; colores solo negro/gris | Sí, con el DOCX |
| E-18 | Referencias del Generalista | U2 Chicano, documento completo | 0 entradas de bibliografía | Sí, con el PDF |
| E-19 | HU del Generalista | U2 Chicano, p. 10-12 | 6 HU (HU-00 a HU-05); faltan feedback, consentimiento y borrado de cuenta | Sí, con el PDF |
| E-20 | HU de Cocina | U2 Cerezo, Tabla 7 | 8 HU (HU1 a HU8) | Sí, con el PDF |
| E-21 | HU de TravelMate | U2 TravelMate, Tabla 4 | 6 HU (HU-01 a HU-06) | Sí, con el DOCX |
| E-22 | Tabla de conexiones del Generalista | U2 Chicano, p. 6 | La tabla se sale del margen derecho; hay columnas cortadas | Sí, con el PDF |
| E-23 | Figura 2 de TravelMate | U2 TravelMate, §2.2 | Reducida a ~170 × 50 mm; el texto de los servicios es ilegible | Sí, con el DOCX |
| E-24 | Pruebas de carga, conjunto dorado y red team | Los tres documentos | 0 pruebas de carga, 0 conjuntos dorados y 0 red team documentados | Sí, con los PDF/DOCX |
