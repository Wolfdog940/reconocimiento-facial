# Comprobaciones locales del 18 de diciembre de 2026

Equipo Windows con Intel Core i5-8250U y gráfica Intel UHD 620. Python 3.13.2, Node 22.14.0 y SQLite local. El arranque de verificación con IRIS_PROFILE automático eligió balanced, cuatro hilos y resolución inicial 384. La medida del detector ligero en ese arranque fue 19,8 ms. Es una medida de calibración, no la latencia completa.

| Control | Resultado |
|---|---|
|pytest con SQLite aislada|30 pruebas superadas|
|Cobertura de líneas|1.061 de 1.118, 94,90 %|
|Cobertura de ramas|214 de 242, 88,43 %|
|Cobertura combinada|93,75 %|
|Cobertura combinada por capa|Dominio 99,58 %, aplicación 99,06 %, infraestructura 91,42 %, presentación 91,84 %|
|ML en CPU|Perfiles light, balanced y top con dos fotografías en una imagen y embeddings válidos|
|Rendimiento de referencia|Mediana de 104 ms para dos caras en ocho fotogramas locales con light en una ejecución. Sin navegador ni red, sensible a otras cargas|
|Integridad del guardado|Un trigger en una base temporal forzó el rechazo del cambio. La API devolvió 503 y conservó la ficha previa|
|Ruff y mypy|Sin errores en el código verificado|
|Vitest y React Testing Library|18 pruebas superadas, incluido el contrato de arquitectura|
|Playwright|2 recorridos superados, escritorio y móvil emulado en Chrome con cámara virtual|
|Vite y ESLint|Compilación y lint correctos|
|Dependencias|uv pip check correcto, npm audit y pip-audit sin vulnerabilidades conocidas en los conjuntos consultados|
|Docker Compose|Configuración CPU y combinación GPU válidas con docker compose config de Compose 5.8.1|
|Servicio local|Respuesta correcta en /, /api/health y /api/session. Credencial pendiente de crear por su titular|

## Límites

- El escaneo completo con una persona en movimiento y las pruebas de campo requieren [validación física](VALIDACION.md). El umbral inicial y los cortes de calidad no están calibrados para un conjunto representativo.
- La instalación no dispone de GPU NVIDIA ni de Docker Engine. No se han ejecutado CUDA ni los contenedores.
- El directorio no tenía repositorio Git ni remoto. Se incluye el workflow de validación. La ejecución en GitHub Actions y la protección de rama requieren el repositorio de destino.
- El reconocimiento parte de imágenes RGB. No resuelve la suplantación por repetición y no debe emplearse como única prueba de identidad. Las pruebas no certifican ausencia de fallos en todos los entornos.
