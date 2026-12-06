# Auditoría U2 Parte B (borrador v0)

Ismael, Víctor Sánchez Grande, Fernando · 06/12/2026

Auditados TravelMate (Pepe Alacid y Javier Liñán), Cocina (Álvaro Cerezo) y Generalista RAG (Javier Chicano y Miguel). (Ismael)

Son 22 hallazgos: 4 críticos, 9 altos, 8 medios y 1 bajo. Antes de cualquier piloto hay tres cosas que no podemos dejar pasar: en TravelMate hay que medir el primer token desde la VPC antes de fijar fecha, en Cocina hay que ver qué devuelve el filtro a un usuario con alergias pero sin perfil, y en el Generalista hay que comprobar qué espacio ocupa cada lote y qué texto recupera el modelo. (Víctor)

Se han mirado seis entregas, las U1 y U2 de cada proyecto. TravelMate es un asistente de viajes con RAG sobre OSM, Wikivoyage y OpenTripMap, con itinerarios, preferencias, fuentes y panel. Cocina propone recetas según dieta, alergias, tiempo y despensa, con catálogo revisado y un filtro SQL de alérgenos. El Generalista RAG es un asistente general con ingesta de PDF, audio y vídeo, perfil persistente, pgvector y panel analítico. Las páginas de TravelMate están contadas abriendo el DOCX con LibreOffice. (Ismael)

Dentro del alcance está seguir los datos desde la entrada hasta su destino por cada diagrama, comparar el servicio elegido con las alternativas que documenta cada equipo, rehacer las cuentas, ver quién accede a los datos y cuándo se borran, revisar normas y licencias, ver cómo se enteraría el equipo de que algo falla y buscar para cada HU de U1 su sitio en U2 y la prueba que la cierra. Fuera quedan ejecutar código, pentest real, despliegue, medir en producción, comparar modelos o proveedores por nuestra cuenta, negociar precios, dictamen jurídico vinculante, pruebas de carga reales y valoración comercial. (Víctor)

Los criterios y pesos son estos: escalabilidad un 20 %, costes un 15 %, seguridad y privacidad un 25 %, trazabilidad un 15 %, cobertura de HU un 15 % y fiabilidad y rendimiento un 10 %. Pesa más seguridad y privacidad porque hay alergias y documentos subidos por usuarios. La escala va de 0 a 5, con total ponderado y un decimal. (Ismael)

El método son seis pasos: inventario y hash, lectura y extracción con pdftotext y pdfminer y luego vuelta a las páginas para diagramas y tablas, cruce de U1 con U2 y aritmética, pruebas de consistencia, puntuación y riesgos, y priorización con roadmap. En el Word se ha mirado además el XML por si había texto oculto o cambios registrados. Todo cuelga de las evidencias E-01 a E-24 del anexo B. (Víctor)

La severidad se reparte así: crítica cuando el piloto se para si falla una condición obligatoria o el diseño pone en riesgo directo la seguridad, la salud o los datos; alta cuando hay que cerrarlo antes de abrir a usuarios reales; media cuando hay que contar con ello en el piloto y resolverlo antes de ampliar el uso; y baja cuando se arregla durante el piloto y suele ser de lectura o referencias. Con las entregas solo se analiza el diseño, porque plazos, precios que no se dan o disponibilidad de modelo piden datos de despliegue. (Ismael)

TravelMate saca un 3,9 porque su tabla de historias lleva de cada HU al diseño. Cocina saca un 3,6 y también se llega a la prueba con la Tabla 7. El Generalista saca un 2,5: hay un dibujo del camino de un archivo, pero luego hay que ir buscando uno por uno qué requisito de U1 resuelve cada paso. Comprobado a mano, TravelMate da 3,925, Cocina 3,60 y Generalista 2,50. (Víctor)

En TravelMate se puede coger una historia, buscarla en la Tabla 4 y encontrar endpoint, datos y criterio de hecho. Los permisos están Lambda por Lambda, RDS está en subred privada, la analítica usa HMAC-SHA256, hay un paso para procesar datos personales antes de guardar y se tiene en cuenta que las fuentes se pueden cambiar. Los hallazgos van de F-T1 a F-T6, con F-T1 como crítica por dónde se genera el primer token. (Ismael)

En Cocina lo primero que se aplica es SQL, que criba las recetas antes de que el modelo hable, y al modelo solo le llegan candidatas que tiene que explicar. Por eso el SQL se puede probar sin correr el modelo. La Tabla 7 permite preparar casos para las ocho historias y el inventario recoge consentimiento separado y retención. Los hallazgos van de F-C1 a F-C7, con F-C1 como crítica por lo que queda en la p. 8. (Víctor)

En el Generalista el camino de un archivo se puede seguir: estados de ingesta, deduplicación por SHA-256, cita con nombre de archivo y página o minuto, y borrado en cascada. El diseño incluye RLS y filtrado por user_id, URLs firmadas, TLS 1.3, AES-256 y la IP oculta. Los hallazgos van de F-G1 a F-G9, con F-G1 y F-G2 como críticas: de la subida al contexto y qué llena primero el plan. (Ismael)

Hay cosas que se repiten en los tres: las fuentes que llegan al modelo, la segunda factura, las pruebas que faltan, un servicio que cae, la primera alarma y los datos cuando ya no hacen falta. (Víctor)

Las cuentas están rehechas una por una. En el Generalista, 16,50 + 3,35 + 0,06 + 1,30 son 21,21 €, y los 650 MB al mes frente a 1 GB gratis dan algo más de mes y medio. En Cocina, 11,25 + 14,95 + 0,13 + 0,04 son 26,37 $. En TravelMate, 15 + 7 + 2 + <1 + 2 dan unos 27 $, y 20 Lambdas concurrentes con 1 conexión cada una son 20 conexiones, que caben en la db.t4g.micro. (Ismael)

Las propuestas se priorizan por impacto y esfuerzo de 1 a 5, y salen de P-01 a P-18. La hoja de ruta va en tres tramos: 0-30 días, 30-90 días y 90-180 días. La idea es que el piloto pruebe primero la configuración actual y que los menús, mapas o reservas solo lleguen después de tener resultados de seguridad, coste y calidad. (Víctor)

Al cierre quedan riesgos: inyección indirecta, dependencia de proveedor, calidad de fuentes abiertas, revisión humana, datos de salud y RGPD, puntos únicos y cupo, y deuda de evaluación. (Ismael)

La lista de reevaluación son 20 controles y se supera con 16 de los 20. TravelMate es el trabajo con más madurez de diseño y el único que puede aspirar a un piloto controlado a corto plazo. El asistente de cocina destaca por el filtrado determinista antes de generar y porque su estimación económica se puede reproducir. El generalista es el más ambicioso y el que más se aleja de poder desplegarse. La diferencia entre los tres no es de ambición, es de verificabilidad. (Víctor)
