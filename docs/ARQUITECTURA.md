# Arquitectura de Iris

## Navegador

Las normas prioritarias están en [front/AGENTS.md](../front/AGENTS.md). `main.jsx` monta React, `App.jsx` reúne los proveedores y `router/Router.jsx` declara las rutas de React Router. El enrutamiento hash permite actualizar directamente una pantalla en un servidor estático. El estado de la sesión vive en Access. Su contexto se limita a las rutas hijas.

| Página | Componentes que compone | Piezas superiores que estos reutilizan |
|---|---|---|
|RecognitionPage|Recognition y Privacy. Recognition delega en RecognitionHeading, Preview, Overlay, Mesh, CameraControls, Results y EngineStatus|PageHeading, Panel, Action, Notice, Status y EmptyState|
|ScanPage|ScanSession organiza el registro. Scanner controla consentimiento, instrucciones, Dial y ScanForm|Panel, Notice, Field y Action|
|PeoplePage|PeopleHeading y Directory. El directorio compone SearchPeople, PeopleList, Person, Pagination y Edit|PageHeading, Panel, Field, EmptyState, Action, Modal y Notice|

Los componentes de acceso componen AppHeader, PageContainer y Modal. Los diálogos utilizan MUI, con tema claro y oscuro en theme. Tailwind aporta utilidades de composición. Los stores Zustand guardan las preferencias de cámara y tema. Escaneo, vídeo, credenciales y fotografías quedan fuera de la persistencia del navegador. La prueba de arquitectura prohíbe JSX de negocio en páginas, dependencias de dominios en componentes globales y transporte directo en componentes.

Los servicios por funcionalidad gestionan los endpoints específicos. Los módulos comunes en services atienden HTTP y cámara. La vista previa se refleja solo en pantalla. El fotograma de registro usa el recorte central cuadrado. El vídeo de reconocimiento conserva la relación de aspecto. Los cuadros se proyectan sobre el rectángulo real del vídeo.

## FastAPI y ejecución

```mermaid
flowchart LR
  React -->|sesión, registro y personas| REST
  React -->|un JPEG por respuesta| WS
  SSE -->|salud| React
  REST --> Service
  WS --> RecognitionPipeline
  Service --> RegistrationPipeline
  Service --> RecognitionPipeline
  RecognitionPipeline --> FacePipeline
  RegistrationPipeline --> FacePipeline
  FacePipeline --> Vision
  Vision -.-> Worker
  Worker --> SCRFD --> Alineacion --> ArcFace
  Worker --> MediaPipe
  RegistrationPipeline --> Scan --> SQLite
  RecognitionPipeline --> Matriz --> Tracker
```

- **domain** contiene los valores, errores, métrica, seguimiento y reglas de aceptación de muestras. Solo usa Python estándar.
- **application** contiene puertos, acceso, sesiones y casos de uso. La plantilla abstracta `FacePipeline.process` delega el análisis de imagen al puerto Vision. `RecognitionPipeline.consume` consulta las coincidencias y conserva un Tracker por socket. `RegistrationPipeline.consume` valida la identidad y actualiza Scan. Su método save verifica la cobertura de nuevo y espera al commit en otro hilo.
- **infrastructure/vision** ejecuta SCRFD, supresión de duplicados, alineación por cinco puntos, normalización, redes de reconocimiento ONNX y Face Landmarker en un proceso aislado. No se cargan modelos por petición. Hasta tres trabajos aceptados simultáneamente, incluido el activo. Tiempo máximo de espera de inferencia de 30 s. La cola devuelve 429 al saturarse. El cliente adapta la cadencia y reconecta con espera creciente. Un fallo fatal del proceso requiere reiniciar el servicio. Una imagen inválida solo afecta a esa operación.
- **infrastructure/persistence** contiene SQLAlchemy y migraciones Alembic. SQLite almacena perfiles y muestras en tablas relacionadas. La clave externa lleva borrado en cascada. Un bloqueo de escritura protege la coherencia entre el commit y la galería en RAM. La búsqueda compara exactamente todas las plantillas en NumPy. Coste lineal según el número de muestras. La lectura inicial descifra los perfiles. Las claves versionadas AES-256-GCM permanecen fuera del directorio de datos. El código de seguridad gestiona Argon2id y autenticación de los campos cifrados.
- **presentation** procesa HTTP, WebSocket y SSE. **bootstrap** conecta dependencias, ciclo de vida, seguridad y errores. La instancia se ejecuta con un único trabajador HTTP. Sesiones, seguimiento y caché se perderían o divergirían entre varias réplicas. Un despliegue distribuido requiere sustituir esos adaptadores.

## Criterios de decisión

Al arrancar se calienta el detector SCRFD ligero y se cronometra la media de tres pasadas de 384 píxeles. La CPU usa entre uno y cuatro hilos por sesión según los núcleos lógicos disponibles. CUDA se intenta cuando está instalado y habilitado. Los cortes de selección son heurísticos y se pueden sustituir por un perfil explícito.

| Perfil | Tiempo base | Detector | Identidad |
|---|---|---|---|
|light|26 ms o más|500M|MobileFaceNet|
|balanced|Desde 8 hasta menos de 26 ms|2.5G|MobileFaceNet|
|top|Menos de 8 ms|10G|MobileFaceNet y ResNet50|

La elección del modelo se realiza al arrancar. La resolución se reajusta cada ocho fotogramas de vídeo o escaneo según la latencia suavizada, entre 320 y 640 px. El perfil superior pondera un 70 % el coseno ResNet50 y un 30 % el de MobileFaceNet cuando ambos lados contienen los dos vectores. En los demás casos se usa la representación común. Para añadir la segunda representación a un perfil antiguo, repetir el registro en nivel superior.

Por persona se combina el 60 % del mejor coseno con el 40 % de la media de los tres mejores. Se rechazan puntuaciones inferiores al umbral y empates próximos con una diferencia inferior a 0,035. El seguimiento asocia por similitud y proximidad, suaviza los cuadros, retiene las pistas hasta 700 ms y exige una segunda observación para cambiar de etiqueta. Puede conservar una etiqueta previa durante una lectura débil. Al eliminar la ficha se invalida su pista.

## Escaneo

La pose se calcula con la matriz tridimensional de MediaPipe. Se requieren un rostro, nitidez, luz suficiente, resolución, centrado, detección fiable y concordancia entre puntos del detector y de la malla. El contraste local de ojos y boca y el desacuerdo entre puntos permiten detectar algunas oclusiones. No garantizan encontrarlas todas.

La referencia frontal admite giros de hasta 10 grados e inclinación vertical de hasta 12. Se corrige el cero con la primera muestra. La dirección del cursor se obtiene con atan2 del giro horizontal invertido para el espejo y de la elevación vertical, escalados por 18 y 14 grados. El anillo tiene 16 direcciones con seis marcas gráficas por dirección. Se valida un radio de 0,62 a 2,05 con límites de giro y balanceo. No se impone el sentido de recorrido.

Una muestra necesita calidad mínima de 0,55 y representación normalizada. Las muestras siguientes deben parecerse a la inicial con coseno mínimo de 0,38. Cada orientación acumula calidad hasta 0,72 y la frontal hasta 0,78. Una toma muy buena puede bastar. Una intermedia exige información adicional y se rechazan duplicados casi idénticos en el mismo ángulo. Al completar se detiene el flujo y se solicita el nombre. En disco solo se conserva el retrato frontal de mayor calidad y las plantillas con su metadato angular. No hay prueba de vida ni sensores de profundidad.
