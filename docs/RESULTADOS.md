# Captura de vídeo el 21 de diciembre de 2026

En Chrome con Playwright se comparó la preparación del JPEG en el navegador.
La fuente fue un vídeo virtual a 1280 × 720 generado con la imagen de prueba
`astronaut.png`. Cada tamaño se midió en dos series de 30 capturas con cuatro
capturas previas de calentamiento por serie, invirtiendo el orden de los tamaños.
La calidad JPEG fue 0,88 en ambos casos.

| JPEG | Tiempo medio de captura y codificación | Tamaño del fotograma |
|---|---:|---:|
| 960 × 540 | 23,5 ms | 87 493 bytes |
| 640 × 360 | 16,4 ms | 48 828 bytes |

El segundo tamaño corresponde al detector a 320 o 384 en CPU ligera o equilibrada.
Estos tiempos excluyen el transporte y el análisis del servidor. El ahorro varía
con el contenido, el navegador y la resolución elegida por Iris.

En una comprobación separada del motor se compararon los JPEG de ancho fijo y
adaptado con las dos caras de prueba a dos escalas, en las seis resoluciones del
detector y con ambos perfiles CPU. Se detectaron ambas caras en las 24 parejas.
La similitud coseno mínima entre vectores de la misma cara fue 0,954. Esta
muestra limitada no permite estimar la precisión en cámaras físicas.

# Rendimiento del motor el 20 de diciembre de 2026

En el i5-8250U se comparó la espera activa original de ONNX Runtime con
`session.intra_op.allow_spinning=0`. Los tiempos son medias por fotograma.
El tiempo de CPU suma el trabajo de todos los hilos del proceso y puede superar
el tiempo transcurrido.

| Perfil CPU | Latencia anterior | Latencia nueva | CPU anterior | CPU nueva |
|---|---:|---:|---:|---:|
| Ligero | 264,0 ms | 149,5 ms | 1604,5 ms | 391,6 ms |
| Equilibrado | 408,3 ms | 196,7 ms | 2380,9 ms | 447,3 ms |

Se usaron cuatro hilos, el detector a 384 y un JPEG de 960 × 540 con las dos
caras de prueba de `tests/conftest.py`, calidad 88. Para cada combinación se
hicieron dos series en orden inverso entre sí, con dos imágenes de calentamiento
y ocho medidas por serie. Se cronometró `Engine.analyze` en modo vídeo con
`perf_counter` y `process_time`. En todos los casos se obtuvieron dos rostros
con vectores válidos y expresiones. La prueba excluye cámara, navegador y red.
Los tiempos dependen de la carga del equipo. No se midió CUDA.

El arranque normal tras la optimización eligió el perfil equilibrado en CPU
con cuatro hilos, 18,6 ms de calibración y resolución inicial 384. Las 37
pruebas del servidor pasaron con 94,59 % de líneas y 90,00 % de ramas cubiertas.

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
