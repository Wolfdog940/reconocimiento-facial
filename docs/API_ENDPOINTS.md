# API de Iris
Mismo origen en /api. Esquema en /openapi.json. JSON salvo imágenes binarias. Toda operación requiere la cookie HttpOnly iris excepto salud, estado y acceso. La sesión dura una hora.

| Método | Ruta | Entrada y resultado |
|---|---|---|
|GET|/health|Estado de SQLite, proveedor, hilos, resolución, perfil, latencia de calibración y umbral|
|GET|/session|configured indica si existe una contraseña y authenticated si la cookie sigue vigente|
|POST|/session|password de 12 a 128 caracteres y setup booleano verdadero solo en primer uso. Devuelve cookie|
|DELETE|/session|Invalida sesión y escaneos pendientes, 204|
|POST|/scans|consent verdadero y target UUID opcional para repetir. Devuelve 201 y progreso|
|GET|/scans/{id}|Progreso con phase center, move o done, covered, total, angle en grados desde arriba en sentido horario, pose en grados, hint y count|
|POST|/scans/{id}/frames|JPEG binario, devuelve progreso. Una corrección de postura es una respuesta 200 con hint|
|POST|/scans/{id}/finish|Valida y añade photo JPEG como data URL. Todavía no escribe en disco|
|DELETE|/scans/{id}|Cancela, 204|
|POST|/people|scan UUID y name de 1 a 80 caracteres. Valida de nuevo y guarda o sustituye atómicamente el destino del escaneo. 201|
|GET|/people|q opcional y page desde 1. Devuelve total e items de hasta 12 personas|
|GET, PATCH, DELETE|/people/{id}|Ficha, modificación con name o borrado en cascada 204|
|DELETE|/people/{id}/expressions|Sin cuerpo. Reinicia los recuentos de la ficha indicada. Devuelve 204 incluso si ya estaban vacíos. Requiere sesión y UUID válido.|
|POST|/recognize|JPEG, PNG o WebP binario, máximo 8 MiB y 16 MP|
|WS|/video|Una imagen binaria por respuesta. Cierre 1008 para sesión u origen no autorizado y 1013 al alcanzar el límite|
|GET|/events|SSE health con instantánea periódica y secuencia reanudable con Last-Event-ID. No hay historial|

En reconocimiento, faces contiene track, box normalizada [izquierda, arriba, ancho, alto], known, name y score de similitud o null sin referencias. Los identificadores de seguimiento solo valen para la conexión. Los vectores nunca salen por la API.

Cada rostro incluye `expression`, con valor nulo si no se identifica o no hay
clasificación válida. Las fichas incluyen `expressions`, un mapa de recuentos
acumulados por etiqueta. Las claves ausentes equivalen a cero. Las etiquetas son
`happy`, `neutral`, `surprised`, `sad`, `angry`, `fearful` y `disgust`.
Se suma una observación por identidad e imagen o como máximo una por segundo
por identidad y conexión de vídeo. El reinicio usa los errores comunes 401,
403, 404, 422 y 503 y conserva la ficha, las muestras y el rol.

## Errores
Cada fallo contiene detail en castellano, code, status y requestId. Los fallos de un fotograma WS siguen este mismo contrato.

| HTTP | code | Acción |
|---|---|---|
|401|ACCESO_REQUERIDO|Volver a iniciar sesión|
|403|ACCESO_DENEGADO|Revisar contraseña, consentimiento u origen|
|404|NO_ENCONTRADO|Comprobar UUID o iniciar otra sesión de escaneo|
|409|ESCANEO_INCOMPLETO|Capturar direcciones pendientes|
|409|CONFLICTO|Revisar alta duplicada o configuración previa|
|409|ROSTRO_DISTINTO|Usar el mismo rostro que en la ficha|
|413|IMAGEN_GRANDE|Reducir tamaño|
|422|IMAGEN_INVALIDA|Usar una imagen válida|
|422,405|DATOS_INVALIDOS|Revisar campos, tipos y método|
|429|SATURADO|Esperar y reintentar|
|500|ERROR_INTERNO|Consultar referencia en registro técnico|
|503|BASE_DATOS_NO_DISPONIBLE|Revisar disco, esquema y permisos|
|503|CIFRADO_INVALIDO|Revisar integridad y restaurar claves correctas|
|503|MOTOR_NO_DISPONIBLE|Revisar modelos, tiempo de inferencia y reiniciar si murió el proceso|
