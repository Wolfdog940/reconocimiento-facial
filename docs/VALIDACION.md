# Validación

Todas las pruebas que escriben usan directorios temporales. Las fotografías de prueba se descargan con SHA-256 mediante assets.py. La ilustración de reposo de la pantalla principal solo representa una malla genérica.

| Operación | Ejecución automatizada | Pendiente de comprobación física |
|---|---|---|
|Acceso|Creación inicial, cookie, cierre, origen, autorización, credencial incorrecta y límite de intentos|Permisos en el equipo de destino|
|Estado y eventos|Estado, secuencia SSE reanudada, contrato de error y desconexión|Proxy HTTPS de destino|
|Imagen|Retratos individuales y parejas en la misma imagen, desconocidos, ausencia de rostros, formato, tamaño, versiones de modelo|Calibración con población y cámaras previstas|
|Vídeo|WebSocket real, fotograma binario, errores y múltiples caras. Pruebas de entrada, salida y cambio de pista|Cruces, luz variable y desconexión física|
|Sesiones|Consentimiento, aislamiento, caducidad, bloqueo, cancelación, sesión incompleta y cambio de persona|Giro real de 360 grados de la dirección de la mirada|
|Cobertura|Reglas geométricas con vectores controlados, posición frontal con fotografías reales y vídeo de pose inmóvil|Confirmar que cada giro real ilumina el sector esperado|
|Personas|Alta, consulta, nombre, búsqueda, conflicto, sustitución, cascada, persistencia y disponibilidad inmediata|Revisión de la foto frontal tras un escaneo humano|
|Fallo de escritura|Restricción real en SQLite, error 503, integridad de la ficha y reintento|Recuperación ante falta de espacio en el sistema de destino|
|Interfaz|Vitest, React Testing Library, inspección de AST y Playwright en escritorio y móvil|Safari, móviles reales y lectores de pantalla|

La prueba HTTP de guardado toma el vector real de una fotografía y prepara directamente las direcciones pendientes en la sesión aislada. Así verifica almacenamiento y reconocimiento inmediato. No demuestra el recorrido angular completo por cámara. La prueba de Chrome usa una cámara virtual Y4M que mantiene una imagen fija. Exige avance a movimiento y cobertura cero sin girar. Las pruebas no inyectan resultados en el motor de producción.

## Protocolo manual con consentimiento

1. Abrir la aplicación en localhost. Probar denegación del permiso, concederlo y seleccionar el dispositivo. Verificar inicio y parada mediante el indicador de la cámara.
2. En Registrar aceptar el tratamiento. Probar fuera del centro, muy lejos, cerca, poca luz, desenfoque y un segundo rostro. Comprobar que no avanzan segmentos inválidos.
3. Mirar de frente. Girar lentamente la nariz hacia arriba, derecha, abajo e izquierda, incluyendo diagonales. No girar el cuello en una vuelta completa. Probar el orden inverso y saltar una dirección. Comprobar el cursor frente al espejo y la persistencia de huecos hasta cubrirlos.
4. Introducir otro rostro durante el recorrido. Comprobar rechazo y retomar con el inicial. Al completar, confirmar vídeo parado, anillo verde, foto y nombre. Verificar reinicio, cancelación y guardado.
5. Con dos registros y otra persona sin registrar, probar vídeo e imagen con todas las personas. Verificar cuadros, seguimiento al cruzarse y etiqueta Desconocido. Cambiar nombre, repetir una ficha, borrar y volver a analizar.
6. Medir tiempos con el perfil automático y con cada perfil forzado. Verificar el proveedor de /api/health en el equipo CUDA. Probar la interrupción de red y la reconexión.

## Calibración

En un conjunto separado, con permiso de las personas y condiciones representativas, anotar puntuaciones genuinas e impostoras de pares conocidos. Evitar usar la misma captura para registro y evaluación. Para cada umbral calcular falsas aceptaciones sobre intentos impostores y falsos rechazos sobre intentos genuinos. Elegir según el coste de esos dos errores, repetir por perfil y validar en otro conjunto. El valor inicial 0,48 es orientativo. No representa una tasa validada de acierto.
