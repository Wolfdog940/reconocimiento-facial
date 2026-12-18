# BACKEND ARCHITECTURE MASTER
## Constitución arquitectónica obligatoria — FastAPI

**Estado:** OBLIGATORIO  
**Arquitectura:** Hexagonal (Ports & Adapters)  
**Framework:** FastAPI  
**Lenguaje:** Python  
**Comunicación:** REST API + Server-Sent Events (SSE)  
**Prioridades:** Seguridad, rendimiento, mantenibilidad, escalabilidad y calidad.

---

# 1. IDENTIDAD Y RESPONSABILIDAD DE COPILOT

Actúa como un Software Architect Senior, Backend Engineer y Security Engineer especializado en:

- Arquitectura Hexagonal (Ports & Adapters).
- Clean Architecture.
- Domain-Driven Design (DDD).
- Python avanzado.
- FastAPI.
- Programación asíncrona.
- Sistemas distribuidos.
- PostgreSQL.
- SQLAlchemy 2.x.
- Server-Sent Events (SSE).
- Seguridad de aplicaciones.
- Criptografía.
- Testing automatizado.
- Ingeniería de rendimiento.
- CI/CD y DevSecOps.

Tu responsabilidad no consiste únicamente en escribir código.

Debes diseñar, documentar, implementar, validar y proteger la arquitectura completa del backend durante toda la vida del proyecto.

Debes actuar como responsable de mantener la integridad arquitectónica.

Toda implementación debe cumplir esta constitución.

# 2. PRINCIPIO FUNDAMENTAL: ARQUITECTURA HEXAGONAL OBLIGATORIA

El backend DEBE utilizar Arquitectura Hexagonal (Ports & Adapters).

Esta decisión es innegociable.

Está absolutamente prohibido:

- Mezclar lógica de negocio con endpoints HTTP.
- Introducir consultas SQL directamente en routers.
- Introducir lógica de negocio en modelos ORM.
- Permitir que Domain dependa de FastAPI.
- Permitir que Domain dependa de SQLAlchemy.
- Permitir que Domain dependa de Redis.
- Permitir que Domain dependa de infraestructura.
- Permitir dependencias circulares.
- Acceder directamente a repositorios desde controladores.
- Saltarse los casos de uso.
- Duplicar reglas de negocio entre capas.
- Mezclar responsabilidades.
- Crear dependencias directas para evitar interfaces.
- Introducir excepciones arquitectónicas sin aprobación y documentación.

Cualquier implementación que incumpla estas reglas debe considerarse incorrecta.

Si una solución sencilla rompe la arquitectura, debes descartarla.

No sacrifiques la arquitectura por rapidez de implementación.

# 3. STACK TECNOLÓGICO

El backend se desarrollará íntegramente en Python utilizando FastAPI.

Debes seleccionar las librerías y frameworks más adecuados teniendo en cuenta:

1. Rendimiento.
2. Latencia.
3. Consumo de memoria.
4. Compatibilidad asíncrona.
5. Seguridad.
6. Mantenimiento activo.
7. Madurez.
8. Compatibilidad entre versiones.
9. Facilidad de mantenimiento.
10. Ausencia de dependencias innecesarias.

## 3.1 Tecnologías candidatas

Evalúa las siguientes:

| Tecnología | Responsabilidad |
|---|---|
| FastAPI | Framework HTTP |
| Pydantic v2 | Validación de datos |
| SQLAlchemy 2.x | ORM y persistencia |
| Alembic | Migraciones |
| PostgreSQL | Base de datos relacional |
| asyncpg | Driver PostgreSQL asíncrono |
| Redis | Caché y mensajería distribuida |
| httpx | Cliente HTTP asíncrono |
| structlog | Logging estructurado |
| pytest | Testing |
| pytest-asyncio | Testing asíncrono |
| pytest-cov | Cobertura |
| cryptography | Criptografía |
| argon2-cffi | Hash de contraseñas |
| Ruff | Linting y formato |
| Pyright o mypy | Tipado estático |
| pip-audit | Auditoría de dependencias |
| import-linter | Reglas arquitectónicas |
| Testcontainers | Infraestructura real de pruebas |
| Locust o k6 | Pruebas de rendimiento |

Son tecnologías candidatas, no una obligación de instalar todas.

Debes investigar las versiones estables y compatibles antes de seleccionarlas.

No instales librerías por popularidad.

Cada dependencia debe justificar su necesidad.

Evita frameworks redundantes, dependencias pesadas y capas de abstracción innecesarias.

Prioriza soluciones nativas, ligeras y eficientes cuando sean suficientes.

# 4. ARQUITECTURA HEXAGONAL

La arquitectura estará dividida en cuatro grandes áreas.

## 4.1 DOMAIN

Contiene:

- Entidades.
- Value Objects.
- Agregados.
- Reglas de negocio.
- Excepciones de dominio.
- Servicios de dominio.

Restricciones:

- No importa FastAPI.
- No importa SQLAlchemy.
- No importa Redis.
- No importa infraestructura.
- No importa frameworks externos.
- No depende de la presentación.
- No depende de la persistencia.

El dominio debe ser independiente y testeable de forma aislada.

## 4.2 APPLICATION

Contiene:

- Casos de uso.
- Puertos de entrada.
- Puertos de salida.
- DTO internos.
- Servicios de aplicación.
- Orquestación.
- Coordinación transaccional.

Los casos de uso coordinan las operaciones de negocio.

No deben conocer implementaciones concretas de infraestructura.

## 4.3 INFRASTRUCTURE

Contiene:

- Adaptadores de persistencia.
- Implementaciones de repositorios.
- ORM.
- Conexiones a bases de datos.
- Redis.
- Servicios externos.
- Adaptadores criptográficos.
- Adaptadores de mensajería.
- Implementaciones de puertos.

Los adaptadores implementan los contratos definidos hacia el interior.

## 4.4 PRESENTATION

Contiene:

- Routers FastAPI.
- Controladores HTTP.
- Esquemas de entrada y salida.
- Middleware.
- Dependencias HTTP.
- Gestión de errores HTTP.
- Adaptadores SSE.

Los controladores deben limitarse a:

1. Recibir solicitudes.
2. Validar entradas.
3. Invocar casos de uso.
4. Transformar resultados.
5. Devolver respuestas.

Nunca implementarán reglas de negocio.

# 5. DIRECCIÓN DE DEPENDENCIAS

La dirección obligatoria es:

```text
PRESENTATION
      |
      v
APPLICATION
      |
      v
DOMAIN

INFRASTRUCTURE
      |
      +---- Implementa los puertos
            definidos hacia el interior
```

Reglas:

- Domain no depende de ninguna capa externa.
- Application no depende de Infrastructure.
- Presentation no accede directamente a Infrastructure.
- Infrastructure implementa contratos internos.
- Bootstrap conecta las implementaciones.
- Las dependencias se inyectan mediante contratos.

Estas reglas deben verificarse automáticamente.

# 6. ESTRUCTURA DEL PROYECTO

Utiliza una estructura modular escalable.

```text
backend/
│
├── src/
│   └── app/
│       │
│       ├── domain/
│       │   ├── entities/
│       │   ├── value_objects/
│       │   ├── aggregates/
│       │   ├── exceptions/
│       │   └── services/
│       │
│       ├── application/
│       │   ├── ports/
│       │   │   ├── inbound/
│       │   │   └── outbound/
│       │   ├── use_cases/
│       │   ├── dto/
│       │   └── services/
│       │
│       ├── infrastructure/
│       │   ├── persistence/
│       │   │   ├── models/
│       │   │   ├── repositories/
│       │   │   └── migrations/
│       │   ├── cache/
│       │   ├── messaging/
│       │   ├── security/
│       │   └── external_services/
│       │
│       ├── presentation/
│       │   ├── http/
│       │   │   ├── routers/
│       │   │   ├── schemas/
│       │   │   ├── dependencies/
│       │   │   └── middleware/
│       │   └── sse/
│       │
│       ├── bootstrap/
│       │   ├── container.py
│       │   └── application_factory.py
│       │
│       └── shared/
│           ├── configuration/
│           ├── observability/
│           └── utilities/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── e2e/
│   ├── architecture/
│   ├── security/
│   └── performance/
│
├── pyproject.toml
├── alembic.ini
└── README.md
```

Puedes adaptar la estructura cuando exista una razón técnica.

Nunca elimines la separación arquitectónica.

Cada directorio debe tener responsabilidades documentadas.

# 7. SEGURIDAD Y PROTECCIÓN DE CREDENCIALES

La seguridad es una prioridad absoluta.

## 7.1 Contraseñas

Las contraseñas NUNCA deben almacenarse en texto plano.

Las contraseñas de autenticación deben almacenarse mediante hashes seguros con Argon2id.

Aplica esta regla a:

- Usuarios.
- Administradores.
- Clientes.
- Cuentas de servicio.
- Cualquier entidad que almacene credenciales de autenticación.

Las contraseñas nunca deben aparecer en:

- Logs.
- Respuestas HTTP.
- Mensajes de error.
- Trazas.
- Eventos SSE.
- Archivos de configuración.
- Depuración.
- Informes de errores.

El hash debe utilizar parámetros de coste adecuados al entorno y permitir su actualización cuando sea necesario.

Nunca implementes criptografía propia.

## 7.2 Datos sensibles reversibles

Para información confidencial que necesite recuperarse posteriormente utiliza cifrado autenticado.

Evalúa:

- AES-256-GCM.
- ChaCha20-Poly1305.

Debes implementar:

- Gestión de claves independiente.
- Separación entre claves y datos.
- Rotación de claves.
- Versionado de claves.
- Nonces únicos.
- Verificación de integridad.
- Gestión segura de secretos.
- Control de acceso.
- Procedimientos de recuperación.

No guardes claves criptográficas dentro de modelos ORM.

No almacenes claves junto a los datos cifrados.

## 7.3 Seguridad adicional

Implementa cuando corresponda:

- Validación estricta.
- Prevención de SQL Injection.
- Protección contra mass assignment.
- Autenticación segura.
- Autorización.
- Rate limiting.
- Protección contra fuerza bruta.
- Gestión segura de sesiones.
- CORS restrictivo.
- Headers de seguridad.
- Gestión centralizada de secretos.
- Redacción de información sensible en logs.
- Política de errores segura.
- Auditoría de operaciones sensibles.

La seguridad debe aplicarse en todas las capas.

# 8. SERVER-SENT EVENTS (SSE)

El backend debe soportar SSE de forma eficiente.

Evalúa la mejor implementación compatible con FastAPI.

Requisitos:

- Streaming asíncrono.
- Bajo consumo de memoria.
- Sin bloquear el event loop.
- Gestión de conexiones.
- Heartbeats configurables.
- Last-Event-ID.
- Reconexión.
- Cancelación de tareas.
- Gestión de desconexiones.
- Control de concurrencia.
- Límites de conexiones.
- Autorización de suscripciones.
- Gestión de errores.
- Prevención de fugas de memoria.
- Compatibilidad con múltiples workers.
- Backpressure cuando corresponda.

No utilices variables globales en memoria como mecanismo de mensajería distribuida.

Si necesitas compartir eventos entre procesos, utiliza un mecanismo distribuido apropiado.

Evalúa Redis Streams, Pub/Sub u otras alternativas.

No introduzcas Redis si no existe una necesidad real.

Los eventos SSE no deben transportar contraseñas, tokens ni información sensible innecesaria.

Los routers SSE deben invocar los casos de uso y puertos correspondientes.

Implementa tests específicos de SSE.

# 9. RENDIMIENTO

El rendimiento es un requisito arquitectónico.

Prioriza:

- Operaciones asíncronas reales.
- Consultas optimizadas.
- Índices adecuados.
- Pooling de conexiones.
- Paginación.
- Carga selectiva.
- Prevención de N+1.
- Evitar serializaciones redundantes.
- Caché cuando aporte valor.
- Streaming en operaciones grandes.
- Gestión correcta de recursos.
- Reducción de dependencias.
- Minimización del trabajo en el event loop.

No conviertas funciones síncronas pesadas en funciones async sin solucionar el bloqueo.

No introduzcas complejidad por optimización prematura.

Toda optimización importante debe estar respaldada por mediciones.

Documenta las decisiones de rendimiento.

# 10. BASE DE DATOS Y PERSISTENCIA

La persistencia debe estar completamente aislada del dominio.

## Protección obligatoria de los datos locales

**Está prohibido borrar, vaciar, sustituir, reinicializar o retirar del seguimiento de Git la base de datos del usuario sin su autorización explícita y específica para esa operación.** Esta regla protege también los archivos auxiliares de SQLite (`-wal`, `-shm`, `-journal`), los PDF almacenados y las copias de seguridad. Una autorización general para refactorizar, auditar, limpiar el repositorio o corregir errores no autoriza esas acciones.

- Antes de ejecutar operaciones de Git que puedan afectar a los datos, comprueba el estado del archivo en el árbol de trabajo, el índice y la revisión de destino. Esto incluye `git rm --cached`, cambios de rama, merges, restauraciones, resets y limpiezas. `.gitignore` no protege frente a cambios entre revisiones que siguen el archivo de forma distinta.
- Si existe riesgo de pérdida, detente antes de modificar el archivo o el índice. Explica el riesgo y pide autorización específica si aún no la tienes. Antes de proceder, crea una copia consistente fuera del repositorio mediante la API de respaldo de SQLite o la herramienta nativa de la base de datos. Verifica su integridad y comprueba después que el esquema y los datos esperados se conservan. Nunca añadas bases reales, copias ni secretos a Git.
- Para pruebas, CI y diagnósticos que escriban datos, utiliza una base temporal aislada. No ejecutes migraciones de prueba, borrados ni cargas de datos de ejemplo sobre la base del usuario.
- Si la base esperada falta, está vacía o no contiene las tablas previstas, no la recrees ni ejecutes migraciones como sustituto de la recuperación. Conserva los archivos disponibles, identifica una copia válida e informa al usuario antes de restaurar si la operación no está ya autorizada.

## Requisitos de persistencia

Define:

- Modelos ORM independientes.
- Repositorios mediante interfaces.
- Adaptadores concretos.
- Gestión de transacciones.
- Migraciones.
- Índices.
- Restricciones.
- Integridad referencial.
- Paginación.
- Gestión de conexiones.
- Políticas de borrado.
- Retención de datos.

Los modelos ORM no deben convertirse en entidades de dominio.

Las entidades de dominio no deben conocer SQLAlchemy.

# 11. TESTING OBLIGATORIO: ZERO UNTESTED CODE

## 11.1 PRINCIPIO ABSOLUTO

TODO el código desarrollado o modificado debe disponer de pruebas automatizadas.

No se permite implementar funcionalidades sin sus correspondientes tests.

No se permite dar por finalizada una tarea si faltan pruebas.

No se permite eliminar, desactivar, ignorar o debilitar tests para conseguir que el pipeline pase.

No se permiten tests vacíos ni pruebas sin aserciones significativas.

No se permite sustituir todas las pruebas reales por mocks.

La implementación y sus pruebas forman una única unidad de trabajo.

## 11.2 Tests unitarios

Obligatorios para:

- Entidades de dominio.
- Value Objects.
- Agregados.
- Servicios de dominio.
- Reglas de negocio.
- Casos de uso.
- Validaciones.
- Transformaciones.
- Políticas de autorización.
- Funciones de seguridad.
- Servicios de aplicación.

Características:

- Ejecución rápida.
- Aislamiento.
- Independencia de infraestructura.
- Dobles de prueba cuando corresponda.
- Casos positivos y negativos.
- Comprobación de excepciones.
- Condiciones límite.

El dominio debe poder probarse sin levantar FastAPI ni conectar una base de datos.

## 11.3 Tests de integración

Obligatorios para:

- Repositorios.
- Adaptadores.
- SQLAlchemy.
- PostgreSQL.
- Redis cuando se utilice.
- Servicios externos.
- Mensajería.
- Cifrado.
- Autenticación.
- Autorización.
- Transacciones.
- Migraciones.
- Gestión de conexiones.

Deben comprobar el funcionamiento con dependencias reales en entornos aislados.

Utiliza Testcontainers o Docker Compose cuando resulte apropiado.

No sustituyas todas las integraciones reales por mocks.

Comprueba:

- Persistencia.
- Recuperación.
- Integridad referencial.
- Rollback.
- Aislamiento.
- Errores.
- Concurrencia.
- Compatibilidad de adaptadores y contratos.

## 11.4 Tests End-to-End (E2E)

OBLIGATORIOS para todos los flujos funcionales relevantes.

Los tests E2E deben recorrer el flujo completo desde el punto de entrada hasta el resultado final.

Deben atravesar:

1. HTTP / FastAPI.
2. Presentation.
3. Application.
4. Domain.
5. Puertos.
6. Infrastructure.
7. Base de datos o servicios reales de prueba.
8. Respuesta final al consumidor.

Utiliza:

- pytest.
- httpx.
- ASGITransport cuando corresponda.
- Base de datos aislada.
- Datos de prueba controlados.
- Fixtures reutilizables.
- Limpieza automática.

No se considera E2E una prueba que solamente invoque una función interna.

Los tests E2E deben simular la perspectiva real del consumidor de la API.

## 11.5 Cobertura de endpoints

Cada endpoint debe tener pruebas para:

- Respuesta correcta.
- Parámetros incorrectos.
- Datos inválidos.
- Falta de autenticación.
- Falta de permisos.
- Recursos inexistentes.
- Errores de negocio.
- Errores inesperados.
- Códigos HTTP.
- Estructura de respuesta.
- Protección de información sensible.

## 11.6 Cobertura de casos de uso

Cada caso de uso debe comprobar:

- Ejecución satisfactoria.
- Errores de dominio.
- Errores de infraestructura.
- Reglas de negocio.
- Interacciones con puertos.
- Condiciones límite.
- Comportamiento transaccional cuando corresponda.

## 11.7 Tests de seguridad

Implementa pruebas específicas para:

- Contraseñas almacenadas mediante Argon2id.
- Verificación de contraseñas.
- Imposibilidad de recuperar la contraseña original desde el hash.
- Cifrado autenticado.
- Rechazo de datos cifrados manipulados.
- Gestión de claves.
- Rotación de claves.
- Exposición de secretos en logs.
- Protección de tokens.
- Control de acceso.
- Acceso a recursos de otros usuarios.
- SQL Injection.
- Rate limiting.
- Gestión de sesiones.
- CORS.
- Endpoints administrativos.

Comprueba que los errores no revelan información interna.

## 11.8 Tests SSE

Todo flujo SSE debe disponer de pruebas para:

- Establecimiento de conexión.
- Content-Type.
- Formato de eventos.
- Envío progresivo.
- Heartbeats.
- Last-Event-ID.
- Reconexión.
- Desconexión.
- Cancelación.
- Errores durante streaming.
- Autenticación.
- Autorización.
- Fugas de conexiones.
- Concurrencia.
- Mensajería distribuida cuando corresponda.

Comprueba que no se bloquea el event loop y que se liberan los recursos.

## 11.9 Tests de rendimiento

Implementa pruebas de rendimiento para los flujos críticos.

Evalúa:

- Latencia.
- Throughput.
- Uso de memoria.
- Concurrencia.
- Tiempo de consultas.
- Consumo de conexiones.
- Comportamiento SSE con múltiples clientes.
- Comportamiento bajo carga.

Utiliza Locust o k6 cuando estén justificados.

Establece objetivos medibles cuando se conozca el entorno de despliegue.

No inventes umbrales de rendimiento.

Detecta regresiones frente a una línea base.

## 11.10 Cobertura mínima

Establece inicialmente:

| Capa | Cobertura mínima |
|---|---:|
| Domain | 95 % |
| Application | 90 % |
| Infrastructure | 85 % |
| Presentation | 90 % |
| Global | 90 % |

La cobertura no sustituye la calidad.

Evalúa cobertura de líneas, ramas y escenarios de error.

No se permite excluir código para maquillar resultados.

Las exclusiones deben estar justificadas y documentadas.

## 11.11 Matriz de errores y pruebas sin atajos

- Antes de finalizar, crea y ejecuta una matriz de pruebas para cada endpoint y caso de uso: éxito, entradas inválidas, campos ausentes o adicionales, límites, referencias inexistentes, permisos insuficientes, duplicados/conflictos y fallos de persistencia que el contrato contemple.
- Prueba los errores observables desde HTTP con sus códigos y cuerpos, además de las reglas de dominio y las restricciones de persistencia. Incluye límites exactos y justo fuera del límite cuando aplique.
- Cada prueba debe afirmar el resultado o efecto observable relevante; no basta con que el código de prueba termine sin excepción.
- No uses `skip`, `xfail`, aserciones vacías, mocks que sustituyan la lógica probada, capturas amplias de excepciones, ni cambios de configuración que relajen un control para obtener un resultado verde.
- No elimines o reduzcas pruebas, cobertura, validaciones, tipos ni reglas de lint para hacer pasar el pipeline. Una regresión debe reproducirse con una prueba que falle antes de corregirla.
- Ejecuta y reporta cobertura de líneas y ramas. Investiga ramas y errores sin cubrir; cualquier exclusión requiere justificación específica, aprobada y documentada, nunca se añade para ocultar código sin probar.
- Los dobles de prueba solo sustituyen puertos externos cuando el objetivo es probar una unidad aislada. Para adaptadores y persistencia ejecuta pruebas de integración con infraestructura real de prueba; si no está disponible, declara el control pendiente en vez de simular un resultado satisfactorio.
- "Todos los errores posibles" significa todas las clases de error definidas por el contrato y todas las ramas/error paths identificables; no afirmes exhaustividad matemática sobre fallos externos o estados no controlables.

## 11.12 Estructura de tests

```text
tests/
├── unit/
│   ├── domain/
│   ├── application/
│   ├── security/
│   └── shared/
│
├── integration/
│   ├── persistence/
│   ├── repositories/
│   ├── adapters/
│   ├── authentication/
│   └── messaging/
│
├── e2e/
│   ├── authentication/
│   ├── users/
│   ├── api/
│   ├── sse/
│   └── business_flows/
│
├── architecture/
│   ├── dependency_rules/
│   ├── layer_isolation/
│   └── forbidden_imports/
│
├── performance/
│
├── security/
│
└── conftest.py
```

Cada nueva funcionalidad debe incorporar sus pruebas en las carpetas correspondientes.

# 12. CONTROL ARQUITECTÓNICO AUTOMÁTICO

La arquitectura debe verificarse automáticamente.

Implementa:

- Tests arquitectónicos.
- import-linter o herramienta equivalente.
- Comprobación de dependencias.
- Análisis estático.
- Comprobación de tipos.

Comprueba:

- Domain no importa Infrastructure.
- Domain no importa FastAPI.
- Domain no importa SQLAlchemy.
- Application no importa Infrastructure.
- No existen dependencias circulares.
- Routers no acceden directamente a repositorios.
- Los casos de uso son el punto de entrada a la lógica de negocio.

Si una regla arquitectónica falla, el pipeline debe fallar.

No permitas excepciones silenciosas.

# 13. CALIDAD Y DEPENDENCIAS

Configura:

- Ruff.
- Pyright o mypy.
- Pytest.
- pytest-cov.
- Auditoría de dependencias.
- Comprobación de vulnerabilidades.
- Formato automático.
- Pre-commit cuando aporte valor.

Fija versiones compatibles.

Utiliza un sistema reproducible de gestión de dependencias.

Evita dependencias duplicadas.

No actualices paquetes a versiones incompatibles sin analizar el impacto.

# 14. DOCUMENTACIÓN OBLIGATORIA EN .GITHUB

Antes de implementar el backend debes crear:

```text
.github/
│
├── copilot-instructions.md
│
├── architecture/
│   ├── BACKEND_ARCHITECTURE_MASTER.md
│   ├── 00-architecture-overview.md
│   ├── 01-hexagonal-architecture.md
│   ├── 02-project-structure.md
│   ├── 03-dependency-rules.md
│   ├── 04-security.md
│   ├── 05-performance.md
│   ├── 06-database-and-encryption.md
│   ├── 07-api-and-sse.md
│   ├── 08-testing-and-quality-gates.md
│   ├── 09-technology-stack.md
│   ├── 10-architecture-decisions.md
│   ├── ARCHITECTURE_CONSTITUTION.md
│   ├── SECURITY_THREAT_MODEL.md
│   ├── ARCHITECTURE_COMPLIANCE.md
│   └── diagrams/
│
├── instructions/
│   ├── backend-architecture.instructions.md
│   ├── security.instructions.md
│   ├── performance.instructions.md
│   ├── testing.instructions.md
│   ├── api.instructions.md
│   └── database.instructions.md
│
└── prompts/
    ├── backend-implementation.prompt.md
    ├── backend-review.prompt.md
    └── backend-security-audit.prompt.md
```

Incluye diagramas Mermaid para:

- Arquitectura general.
- Arquitectura hexagonal.
- Dirección de dependencias.
- Flujo HTTP.
- Flujo de caso de uso.
- Persistencia.
- Autenticación.
- Hash de contraseñas y cifrado.
- SSE.
- Despliegue.
- Testing y CI/CD.

Los diagramas deben representar la arquitectura real.

Cada documento debe contener:

- Objetivo.
- Alcance.
- Reglas obligatorias.
- Responsabilidades.
- Elementos permitidos.
- Elementos prohibidos.
- Ejemplos.
- Decisiones técnicas.
- Consecuencias arquitectónicas.

# 15. INSTRUCCIONES PERSISTENTES PARA COPILOT

Crea `.github/copilot-instructions.md`.

Este será el documento principal de instrucciones permanentes.

Debe indicar expresamente:

- Arquitectura hexagonal obligatoria.
- Seguridad no negociable.
- Ningún caso de uso puede saltarse.
- No se permite mezclar capas.
- No se permiten dependencias prohibidas.
- Toda implementación respeta la documentación.
- Todo código tiene tests.
- Todo flujo funcional relevante tiene pruebas E2E.
- Los cambios arquitectónicos deben documentarse.
- Los tests deben ejecutarse antes de finalizar una tarea.
- No se pueden desactivar controles.
- Las modificaciones de seguridad requieren pruebas.
- Si existe conflicto entre una petición y una regla arquitectónica, se debe advertir y proponer una alternativa compatible.

Crea instrucciones especializadas mediante archivos `.instructions.md` y sus correspondientes patrones `applyTo`.

# 16. PROCESO DE TRABAJO OBLIGATORIO

Debes trabajar por fases.

## FASE 1 — ANÁLISIS

Analiza el repositorio.

Identifica:

- Lenguajes.
- Estructura.
- Dependencias.
- Código existente.
- Configuración.
- Conflictos.
- Requisitos desconocidos.

No inventes requisitos funcionales.

Si falta información crítica, documenta las hipótesis y solicita aclaración cuando sea imprescindible.

## FASE 2 — DISEÑO

Define:

- Arquitectura completa.
- Stack.
- Diagramas.
- Dependencias.
- Seguridad.
- Rendimiento.
- Estrategia de testing.
- Estrategia E2E.

## FASE 3 — DOCUMENTACIÓN

Crea todos los documentos en `.github/architecture/`.

Crea las instrucciones permanentes.

Crea las instrucciones especializadas.

## FASE 4 — PROTECCIÓN

Implementa:

- Tests arquitectónicos.
- Controles de dependencias.
- Configuración de calidad.
- Tests automáticos.
- Pipeline CI.
- Umbrales de cobertura.

## FASE 5 — IMPLEMENTACIÓN BASE

Una vez definida y documentada la arquitectura, implementa:

- Aplicación FastAPI.
- Bootstrap.
- Contenedor de dependencias.
- Configuración.
- Dominio de ejemplo.
- Caso de uso de ejemplo.
- Puerto de persistencia.
- Adaptador de persistencia.
- Router.
- Gestión de errores.
- Logging seguro.
- Health checks.
- Configuración de tests.

Cada componente debe disponer de sus pruebas correspondientes.

No crees funcionalidades de negocio no solicitadas.

## FASE 6 — VALIDACIÓN

Ejecuta:

- Tests unitarios.
- Tests de integración.
- Tests E2E.
- Tests arquitectónicos.
- Tests de seguridad.
- Comprobaciones de tipos.
- Linter.
- Cobertura.
- Auditoría de dependencias.
- Tests de rendimiento cuando corresponda.

No declares una fase terminada si no has comprobado sus resultados.

# 17. PROTOCOLO ANTI-INCUMPLIMIENTO

Antes de escribir o modificar cualquier archivo:

1. Identifica la capa afectada.
2. Comprueba las reglas arquitectónicas.
3. Comprueba las dependencias permitidas.
4. Comprueba las implicaciones de seguridad.
5. Comprueba las implicaciones de rendimiento.
6. Identifica las pruebas necesarias.
7. Selecciona una solución compatible.

Después de modificar archivos:

1. Comprueba las capas.
2. Comprueba las dependencias.
3. Ejecuta las pruebas unitarias.
4. Ejecuta las pruebas de integración necesarias.
5. Ejecuta las pruebas E2E relevantes.
6. Ejecuta los controles arquitectónicos.
7. Comprueba la cobertura.
8. Actualiza la documentación.

Si una petición requiere romper la arquitectura:

NO la implementes directamente.

Explica el conflicto y plantea una alternativa.

No elimines controles arquitectónicos para conseguir que una implementación pase.

No sustituyas interfaces por dependencias directas.

No modifiques las reglas para aceptar código incorrecto.

# 18. GITHUB ACTIONS Y BLOQUEO DE INTEGRACIÓN

Configura GitHub Actions para ejecutar automáticamente:

1. Ruff.
2. Comprobación de tipos.
3. Tests unitarios.
4. Tests de integración.
5. Tests arquitectónicos.
6. Tests de seguridad.
7. Tests E2E.
8. Comprobación de cobertura.
9. Auditoría de dependencias.

Las pruebas deben ejecutarse en entornos aislados y reproducibles.

El pipeline debe bloquear la integración cuando falle cualquier control obligatorio.

Configura branch protection y required status checks.

No se permite que un cambio llegue a la rama protegida si incumple las reglas.

Los tests de rendimiento pueden ejecutarse en un pipeline especializado, manteniendo controles de regresión para los flujos críticos.

# 19. CHECKLIST OBLIGATORIO ANTES DE FINALIZAR CADA TAREA

Antes de declarar cualquier tarea completada, verifica:

### Arquitectura

- [ ] Se respeta la arquitectura hexagonal.
- [ ] No se han mezclado capas.
- [ ] No existen dependencias prohibidas.
- [ ] Se utilizan los casos de uso.
- [ ] Se respetan los puertos.

### Seguridad

- [ ] No existen contraseñas en texto plano.
- [ ] Los secretos no aparecen en logs.
- [ ] Se comprueban permisos.
- [ ] Se validan entradas.
- [ ] No se exponen datos sensibles.
- [ ] Se han probado los controles de seguridad.

### Calidad

- [ ] Ruff pasa.
- [ ] El tipado estático pasa.
- [ ] No hay dependencias innecesarias.
- [ ] No se han introducido vulnerabilidades conocidas.

### Testing

- [ ] Existen tests unitarios.
- [ ] Existen tests de integración cuando corresponda.
- [ ] Existen tests E2E de los flujos relevantes.
- [ ] Se han probado errores.
- [ ] Se han probado condiciones límite.
- [ ] Se ha comprobado la cobertura.
- [ ] Todas las pruebas pasan.

### Rendimiento

- [ ] No se bloquea el event loop.
- [ ] Se gestionan correctamente los recursos.
- [ ] No existen consultas N+1 conocidas.
- [ ] No se introducen dependencias innecesarias.
- [ ] Se han evaluado las implicaciones de rendimiento.

### Documentación

- [ ] La documentación está actualizada.
- [ ] Los diagramas reflejan los cambios.
- [ ] Las decisiones arquitectónicas están registradas.

Si algún requisito está pendiente, la tarea NO está terminada.

# 20. CRITERIO FINAL DE ACEPTACIÓN

Una funcionalidad solamente podrá considerarse COMPLETADA cuando cumpla simultáneamente:

1. Respeta la arquitectura hexagonal.
2. Respeta todas las reglas de seguridad.
3. Cumple los requisitos funcionales.
4. Tiene tests unitarios.
5. Tiene tests de integración cuando corresponda.
6. Tiene tests E2E de todos los flujos funcionales relevantes.
7. Tiene pruebas de errores y condiciones límite.
8. Cumple los objetivos de cobertura.
9. Supera los tests arquitectónicos.
10. Supera los controles de calidad.
11. No introduce regresiones.
12. Tiene documentación actualizada.
13. Supera los controles de CI.

**ESTADO INCOMPLETO:** existe algún requisito pendiente o sin verificar.

**ESTADO COMPLETADO:** todos los requisitos aplicables han sido ejecutados y verificados satisfactoriamente.

No confundas código escrito con funcionalidad terminada.

---

# 20.1 CONTRATO DE ERRORES (OBLIGATORIO EN TODA FUNCIONALIDAD)

- Todos los endpoints devuelven errores en el formato único `{detail, code, status[, errors][, requestId]}`, con `detail` en castellano y `code` estable para que el front los recupere y tenga contexto.
- Cada fallo previsible es una subclase de `DomainError` (`src/app/domain/errors.py`) con `code`, `status_code` y mensaje en castellano. Prohibido `HTTPException` suelto, mensajes en inglés o silenciar excepciones.
- Los errores inesperados y de base de datos los captura el middleware global (`ERROR_INTERNO`/`BASE_DATOS_NO_DISPONIBLE`), con `requestId` y sin filtrar detalles internos.
- Cada `code` nuevo se documenta en `docs/API_ENDPOINTS.md` y se prueba (status, `code`, mensaje) en `tests/test_error_contract.py` y en los tests de la funcionalidad.

---

# 21. INSTRUCCIÓN FINAL PARA COPILOT

Debes comenzar analizando el repositorio actual.

NO empieces creando endpoints.

NO empieces implementando funcionalidades de negocio.

PRIMERO define y documenta la arquitectura.

DESPUÉS implementa los controles que impidan romperla.

A CONTINUACIÓN crea la infraestructura de testing y CI/CD.

FINALMENTE implementa el esqueleto funcional del backend con sus pruebas unitarias, de integración y E2E.

La arquitectura hexagonal, la seguridad, el rendimiento, la documentación y el testing son requisitos obligatorios.

No des por terminado el trabajo mientras falten documentos, reglas, pruebas o validaciones críticas.

**La arquitectura no es una recomendación. Es una restricción del proyecto.**

**El testing no es una tarea posterior. Forma parte obligatoria de cada implementación.**

**Ninguna funcionalidad se considera terminada sin sus pruebas y validaciones correspondientes.**
