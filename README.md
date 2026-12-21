# Iris · Reconocimiento facial local

Aplicación web en castellano para identificar varias caras en vídeo o imagen, registrar rostros por orientación y administrar fichas. El servidor escucha en el equipo local y usa SQLite. Las imágenes de reconocimiento se procesan en memoria.

**Uso previsto de investigación no comercial.** Los [modelos preentrenados de InsightFace](https://github.com/deepinsight/insightface/blob/master/python-package/docs/model_zoo.md) requieren autorización adicional para otros usos. El escáner RGB necesita consentimiento y no constituye una prueba de vida ni un método de autenticación fuerte.

## Inicio rápido en Windows

Se requieren Python 3.13 de 64 bits, Node 22.14 o superior de la rama 22 y npm. Desde la raíz del proyecto, en PowerShell, ejecutar la primera vez

```powershell
py -3.13 install.py --dev
```

El instalador usa un entorno propio en back/.venv. Resuelve la variante de ONNX Runtime, instala las dependencias fijadas, comprueba los modelos y compila React. Descarga unos 692 MB de archivos de modelos la primera vez. La variante NVIDIA requiere espacio adicional para CUDA y cuDNN. La opción --dev incluye pruebas y sus fotografías públicas. En instalaciones de uso local puede omitirse.

Si ya tenías Iris instalado antes de incorporar las expresiones, ejecuta una vez
`back\.venv\Scripts\python.exe back\assets.py` y recompila la interfaz con
`npm.cmd --prefix front run build`. El arranque añade la columna de estadísticas
a las fichas existentes, que empiezan sin detecciones.

Para iniciar el servicio después de instalar

```powershell
py -3.13 start.py --background
```

Abrir [Iris en este equipo](http://127.0.0.1:8000). Esperar unos segundos mientras carga los modelos. El lanzador imprime el identificador de proceso y guarda el diagnóstico en `.local/server.log`. Para ejecutar en primer plano, usar `py -3.13 start.py` y detener con Ctrl+C. Para detener la ejecución en segundo plano desde PowerShell, comprobar el identificador del servidor con `Get-NetTCPConnection -LocalPort 8000 -State Listen` y detener ese proceso de Iris con `Stop-Process -Id <identificador>` tras finalizar las operaciones. No iniciar dos instancias contra los mismos datos.

En Linux usar `python3.13` en lugar de `py -3.13`, con libGL, GLib, libgomp y libportaudio disponibles. No se necesita montar una base de datos. El primer inicio crea `back/data/iris.sqlite` y el directorio independiente de claves `~/.iris-local`. Tras configurar el acceso, la ausencia de la base o de las claves se trata como incidencia de recuperación.

## Uso

1. Pulsar el candado para configurar la contraseña local de administración, de 12 a 128 caracteres. No existe una contraseña por defecto. Completar el primer acceso en un equipo de confianza antes de dejarlo disponible para otras personas.
2. En **Reconocimiento**, seleccionar la cámara e iniciarla o cargar un JPEG, PNG o WebP. La API acepta hasta 8 MiB y 16 megapíxeles. La vista en vídeo se muestra en espejo. Una galería vacía produce Desconocido y sin puntuación.
3. En **Registrar**, leer el consentimiento y aceptarlo para activar la cámara. Mirar de frente y mover la cabeza despacio hacia las marcas grises. La posición se calcula a partir de la imagen. Se permiten pausas y cambios de sentido. Los sectores verdes corresponden a muestras aceptadas.
4. Al completar, revisar la fotografía, indicar el nombre y guardar. La ficha participa en la siguiente consulta. Las capturas pendientes caducan tras cinco minutos de inactividad. Al cancelar se descartan.
5. En **Personas**, buscar por nombre, revisar calidad, muestras y cobertura, editar, repetir el escaneo completo o eliminar. Repetir sustituye las muestras al guardar. El borrado elimina el perfil, su foto y sus muestras de la base activa.
6. Cerrar la sesión con el botón superior. La sesión de administración dura una hora.

La cámara requiere permiso del navegador y un contexto seguro. Para desarrollo local funcionan localhost y 127.0.0.1. La aplicación no publica el puerto en la red local. Un dispositivo móvil físico necesita un origen HTTPS configurado, con proxy compatible con WebSockets y SSE. No exponer la configuración inicial en una red compartida.

## Expresiones faciales

En **Reconocimiento**, al iniciar la cámara verás un icono y el nombre de la
expresión estimada debajo del recuadro de cada persona identificada, también
en pantalla completa. En **Personas** puedes consultar el número de detecciones y el
porcentaje de cada categoría sobre el total de esa ficha. Por ejemplo, 3 sonrisas
clasificadas como alegría entre 12 detecciones representan el 25 %. Los porcentajes
se redondean a un decimal. Son frecuencias de las etiquetas del modelo y no
demuestran el estado emocional de la persona.

Con el consentimiento de las personas registradas, se cuenta una muestra por
persona en cada imagen y como máximo una por segundo en cada conexión de vídeo.
Se excluyen desconocidos, registro e inicio de sesión. Solo se guardan recuentos
cifrados, sin imágenes nuevas ni cronología. El resumen de sesión es independiente.
Los recuentos se mantienen al cerrar Iris, editar la ficha o repetir el escaneo.
Para empezar de cero pulsa el icono de flecha circular junto a **Expresiones**
y confirma **Reiniciar**. Solo se borran las estadísticas de esa persona.
Eliminar la ficha también elimina sus estadísticas.

## Rendimiento automático

El perfil se elige con medidas del detector al arrancar. Se puede consultar el proveedor, el tiempo base, los hilos y la resolución en [estado](http://127.0.0.1:8000/api/health). La resolución y la frecuencia de envío se adaptan durante el uso. Una cámara produce como máximo una solicitud en curso. El proceso de inferencia es independiente del servidor HTTP. Las operaciones de persistencia se ejecutan en hilos y el guardado se confirma tras completar la transacción.

| Nivel | Modelo en uso |
|---|---|
| Ligero | SCRFD 500M y MobileFaceNet |
| Equilibrado | SCRFD 2.5G y MobileFaceNet |
| Alto rendimiento | SCRFD 10G, MobileFaceNet y ResNet50 |

En reconocimiento en directo, el navegador usa la resolución que comunica el
motor al iniciar y en cada actualización de estado. En CPU con perfil ligero
o equilibrado, el ancho máximo del JPEG es 1,5 veces la resolución del detector,
con un mínimo de 640 y un máximo de 960 píxeles. Con CUDA, perfil alto o sin
datos del motor, se mantiene el límite de 960. El vídeo conserva sus proporciones
y nunca se amplía. La vista previa, las fotos subidas, el registro y el acceso
facial conservan su resolución habitual.

El instalador busca un controlador NVIDIA con CUDA 13 mediante nvidia-smi. Se puede forzar `py -3.13 install.py --gpu --dev` o `--cpu --dev`. Se instala una sola variante de ONNX Runtime. El paquete de GPU incluye bibliotecas específicas de NVIDIA. En caso de incompatibilidad, revisar el [proveedor CUDA de ONNX Runtime](https://onnxruntime.ai/docs/execution-providers/CUDA-ExecutionProvider.html) y comprobar el proveedor activo. La GPU integrada Intel de este equipo utiliza el perfil CPU. La selección de GPU no garantiza una velocidad determinada.

## Configuración

Se puede copiar `.env.example` a `.env` y reiniciar. Las rutas relativas del lanzamiento local parten de back.

| Variable | Finalidad |
|---|---|
| IRIS_PROFILE | auto, light, balanced o top |
| IRIS_GPU | auto intenta CUDA si está disponible. 0 usa CPU |
| IRIS_THRESHOLD | Umbral inicial 0.48 entre 0 y 1. La similitud no es una probabilidad |
| IRIS_ORIGINS | Lista de orígenes permitidos separados por comas |
| IRIS_DATA | Carpeta de la base SQLite |
| IRIS_KEYS | Carpeta protegida para claves y hash de administración |
| IRIS_HEARTBEAT | Periodo SSE en segundos, por defecto 15 |

### Datos y recuperación

El nombre, la foto y los vectores están cifrados con AES-256-GCM. La orientación, la calidad, las fechas, el modelo y los identificadores permanecen consultables. La galería descifrada reside en la memoria del servidor. Proteger la cuenta del sistema y la carpeta de claves. No enviar claves, fotos ni bases a Git.

Detener el servicio antes de hacer una copia consistente de la carpeta de datos y respaldar las claves por separado, con acceso restringido. Mantener todos los archivos de clave versionados, admin.hash e initialized. Eliminar las claves impide recuperar los registros. Restaurar siempre el conjunto correspondiente a la misma instalación en ubicaciones de recuperación independientes y verificar antes de sustituir datos. Para rotar la clave de futuras escrituras, con el servicio detenido y habiendo hecho copia, abrir Python en back con PYTHONPATH=src e invocar `Vault(ruta_de_claves, existing=True).rotate()` desde app.infrastructure.security, pasando un pathlib.Path. Las claves antiguas siguen siendo necesarias para leer el histórico. El borrado de la base activa no elimina respaldos externos.

## Desarrollo y comprobación

```powershell
Set-Location back
.venv/Scripts/python assets.py --tests
.venv/Scripts/ruff check src tests
.venv/Scripts/ruff format --check src tests
.venv/Scripts/mypy src
.venv/Scripts/python -m pytest
.venv/Scripts/python coverage_gate.py
.venv/Scripts/python -m pip_audit --no-deps --disable-pip -r dev.txt
Set-Location ../front
npm.cmd run lint
npm.cmd run test
npm.cmd run build
npm.cmd run test:e2e
npm.cmd audit
```

Playwright usa Chrome instalado en Windows y Chromium en Linux. Instalar el navegador de pruebas en Linux con `npx playwright install --with-deps chromium`. Los servidores de pruebas usan los puertos 8765 (galería vacía) y 8766 (expresiones) con bases y secretos temporales independientes. La prueba de arquitectura de frontend comprueba las importaciones y el JSX de las páginas.

Para desarrollo con recarga, mantener el backend activo en el puerto 8000 y ejecutar `npm.cmd run dev` en front. Acceder por http://localhost:5173. Vite redirige /api y los WebSockets al backend. En Visual Studio Code, seleccionar el intérprete de back/.venv y utilizar las configuraciones Iris de FastAPI y React en .vscode. Para publicar cambios en el servidor local recompilar front y reiniciar el servicio.

## Docker Compose

Desde la raíz, `docker compose up --build` prepara FastAPI y Nginx en el puerto local 8000. Los volúmenes datos y claves son independientes de la instalación nativa. Para una máquina NVIDIA compatible con Docker y su runtime de GPU, usar `docker compose -f compose.yaml -f compose.gpu.yaml up --build`. Detener con `docker compose down` conservando los volúmenes. No publicar imágenes que incorporen pesos sin disponer de los permisos correspondientes.

## Documentación

- [Arquitectura, modelos y criterios del escáner](docs/ARQUITECTURA.md)
- [Contrato de la API y errores](docs/API_ENDPOINTS.md)
- [Pruebas, calibración y protocolo físico](docs/VALIDACION.md)
- [Versiones y licencias declaradas](docs/DEPENDENCIAS.md)
- [Reglas del frontend](front/AGENTS.md) y [reglas del backend](back/AGENTS.md)

El código de InsightFace y los pesos tienen condiciones diferentes. El proyecto consume pesos ONNX descargados del distribuidor oficial, verificados por SHA-256, sin compilar la extensión Python de InsightFace. La [documentación de Face Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker) describe las matrices de pose. La malla de reposo procede de [MediaPipe](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/modules/face_geometry/data/canonical_face_model.obj) y se acompaña de su licencia en front/src/assets. Antes de redistribuir, verificar también las condiciones del archivo .task, las bibliotecas NVIDIA opcionales y los componentes de terceros de OpenCV. Las imágenes de pruebas proceden de scikit-image y Matplotlib. Las URLs precisas están en back/assets.py.
