# ARCHITECTURE SOURCE OF TRUTH — OBLIGATORIA

Estas instrucciones sustituyen íntegramente cualquier texto posterior, ejemplo anterior o convención heredada que contradiga esta sección.

## Jerarquía de componentes y páginas — contrato prioritario

Toda pantalla se construye en **tres niveles obligatorios**. Este contrato prevalece sobre cualquier ejemplo o permiso más amplio del resto del archivo.

1. **Componentes superiores reutilizables** en `src/components/<Nombre>/<Nombre>.jsx` y sus estilos en `<Nombre>.css` cuando los necesite. Son las piezas base de interfaz que comparten las funcionalidades. Por ejemplo, `PageContainer`, `PageHeading`, `Panel`, `Field`, `Action`, `Modal`, `Notice` y `EmptyState`. Reciben datos, contenidos y acciones por props. No conocen entidades, servicios, endpoints ni reglas del negocio. Antes de crear una pieza, comprueba si puedes reutilizar o ampliar una existente.
2. **Componentes propios de cada funcionalidad** en `src/<funcionalidad>/components/<Nombre>/<Nombre>.jsx`. Construyen las secciones de la pantalla **a partir de los componentes superiores reutilizables**. Aquí viven los controles, títulos, acciones, formularios, listados, estados de carga y error, diálogos, interacción y coordinación. Divide por responsabilidad. Un coordinador puede compartir estado entre secciones y delegar la interfaz en componentes hijos con props explícitas. Está prohibido trasladar toda la página a un único componente monolítico. El código de acceso a datos se encapsula en los servicios de la funcionalidad.
3. **Páginas exclusivamente de composición** en `src/<funcionalidad>/pages/<Nombre>Page.jsx`. Solo importan y renderizan componentes creados en la carpeta `components/` de **esa misma funcionalidad**. Como máximo se admiten fragmentos y `div` sencillos para agrupar o separar componentes. Incluso los componentes superiores reutilizables se usan desde los componentes de la funcionalidad, nunca directamente desde la página. No se admiten importaciones de otras funcionalidades, MUI, servicios, router, stores, hooks, estilos ni utilidades en la página. Prohibidos los textos visibles, controles HTML, condicionales, operaciones, estado, efectos, handlers, callbacks, transformaciones de props, llamadas o lógica de cualquier tipo.

### Ejemplo obligatorio de composición

```jsx
import PeopleHeading from "../components/PeopleHeading/PeopleHeading";
import Directory from "../components/Directory/Directory";

export default function PeoplePage() {
  return (
    <>
      <PeopleHeading />
      <Directory />
    </>
  );
}
```

`PeopleHeading` compone `PageHeading` y `Action` de `src/components/`. `Directory` coordina los datos y delega búsqueda, listado, paginación y edición en componentes específicos. Una página que contiene directamente `<Button>`, `<Panel>`, un título, un formulario o una llamada a un servicio incumple la regla, aunque el control sea de una biblioteca de UI.

### Dependencias confirmadas y control

El usuario ha solicitado expresamente **React Router DOM, Material UI, Zustand y Tailwind CSS**. Centraliza declaraciones de rutas en `src/router/`, el tema MUI en `src/theme/` y las preferencias compartidas en stores Zustand en `src/store/`. Los componentes usan selectores específicos. Mantén fuera de los stores persistentes las credenciales, fotografías, vectores y vídeo. El router no contiene cabeceras, formularios, estado de pantalla ni acceso a datos.

Ejecuta la prueba estructural de `tests/unit/architecture.test.js` junto con las pruebas de comportamiento. La prueba inspecciona el árbol sintáctico de las páginas, sus importaciones y la reutilización de las piezas superiores. Revisa también que las secciones estén bien separadas y que cada control conserve su comportamiento.

## Estructura obligatoria

```text
src/
├── components/                 # Componentes reutilizables por varias partes
│   └── <Componente>/
│       ├── <Componente>.jsx
│       └── <Componente>.css
├── <funcionalidad>/            # Ejemplos: home, contact, dashboard
│   ├── components/             # Componentes exclusivos de la funcionalidad
│   │   └── <Componente>/
│   │       ├── <Componente>.jsx
│   │       └── <Componente>.css
│   ├── styles/                 # Estilos de página o de composición compartidos por esa funcionalidad
│   ├── services/               # Servicios exclusivos de esa funcionalidad
│   └── pages/                  # Páginas compuestas por componentes
├── router/                     # Configuración central de React Router
├── services/                   # Servicios compartidos por varias funcionalidades
├── store/                      # Stores Zustand compartidos
├── theme/                      # Tema claro/oscuro MUI
├── styles/                     # Estilos globales mínimos
├── assets/                     # Recursos compartidos
├── App.jsx                     # Renderiza la aplicación y el router
└── main.jsx                    # Punto de entrada React
```

## Reglas de composición

- Todo el código de la aplicación vive bajo `src/`; no crear una jerarquía paralela.
- Cada funcionalidad vive directamente bajo `src/<funcionalidad>/`, nunca bajo `src/features/`.
- Cada funcionalidad puede tener `components/`, `styles/`, `pages/` y `services/`.
- `services/` es opcional: créala dentro de cada funcionalidad cuando esa funcionalidad necesite servicios, sean llamadas a endpoints u otras operaciones propias. Por ejemplo, un servicio exclusivo de Home va en `src/home/services/`. No crees carpetas `services/` vacías.
- Los servicios exclusivos de una funcionalidad viven en `src/<funcionalidad>/services/`; los servicios realmente compartidos viven en `src/services/`.
- Cuando se solicite crear o integrar endpoints, las funciones específicas de esos endpoints se implementan en `src/<funcionalidad>/services/` (por ejemplo, `ofertas/services/ofertasService.js`), no dentro de páginas ni componentes.
- Cada función de endpoint encapsula la llamada HTTP, recibe como argumentos explícitos los parámetros o datos necesarios y devuelve la respuesta procesada. Debe propagar los errores de forma explícita; no ocultarlos ni devolver respuestas de éxito simuladas.
- Los servicios que no son endpoints encapsulan operaciones o lógica reutilizable propia de su funcionalidad, en lugar de concentrarla en páginas o componentes.
- Un servicio es un módulo de datos/operaciones, no de interfaz: puede realizar solicitudes HTTP, validar y normalizar respuestas o ejecutar operaciones de negocio propias de su funcionalidad. No contiene JSX, componentes React, hooks, estado de pantalla, handlers ni mensajes visuales.
- Los componentes de funcionalidad importan y llaman las funciones de servicio que necesitan, pasándoles los parámetros correspondientes. Las páginas no llaman servicios ni endpoints.
- Los componentes de funcionalidad gestionan la interacción y los estados de interfaz (carga, resultado y error), pero no duplican la lógica de acceso a datos ni realizan directamente llamadas HTTP a endpoints.
- `src/services/` se reserva para transporte HTTP y utilidades de datos realmente compartidos por varias funcionalidades. No colocar allí endpoints ni operaciones de negocio que pertenezcan a una sola funcionalidad.
- La presentación y el estado de pantalla pertenecen a los componentes; el acceso a datos y la normalización/operación de negocio pertenecen a los servicios. Así se evita que páginas y componentes dupliquen solicitudes o reglas de datos.
- Cada componente específico puede tener su propio directorio con un archivo JSX y un archivo CSS.
- Los estilos generales de una página pueden vivir en `src/<funcionalidad>/styles/`.
- Los componentes de una funcionalidad usan componentes reutilizables de `src/components/` cuando corresponda.
- Una página de `src/<funcionalidad>/pages/` es exclusivamente una capa de composición: renderiza exclusivamente componentes de su propia carpeta funcional y, como máximo, fragmentos o div de separación.
- Las secciones visuales significativas, formularios, listados, resultados y diálogos propios de una funcionalidad se implementan como componentes en su `components/`, no como bloques extensos de JSX ni como componentes declarados dentro del archivo de la página.
- Los archivos `src/<funcionalidad>/pages/*Page.jsx` no contienen hooks, estado, efectos, llamadas a servicios, transformaciones de datos, callbacks de interacción ni funciones que devuelvan JSX. La lógica de coordinación de una pantalla vive en componentes de esa funcionalidad.
- Los componentes de coordinación dividen la pantalla entre componentes específicos por sección; poseen el estado y las acciones que les corresponden y pasan datos y callbacks explícitos por props. No se debe trasladar una página a un único componente monolítico.
- En el JSX de las páginas solo se renderizan componentes de su propia funcionalidad, fragmentos y div de separación. Encabezados, mensajes de carga o estado, botones, campos, tablas, paginación y diálogos van dentro de componentes; tampoco se crean funciones que devuelvan bloques JSX en la página.
- Los componentes específicos pueden utilizar componentes globales verdaderamente reutilizables; no se deben colocar componentes de negocio en `src/components/` solo porque se compartan entre páginas.
- Antes de sustituir o integrar una funcionalidad existente, identificar y conservar sus controles y comportamientos. Si la API no los admite, no simular su aplicación: comunicar la limitación y acordar con el usuario cómo proceder.
- `src/components/` contiene únicamente componentes realmente reutilizables y agnósticos del negocio.
- No crear `src/features/`, `src/layouts/`, `src/pages/` globales ni componentes de funcionalidad fuera de su carpeta.
- Las rutas se definen exclusivamente en `src/router/`. Las páginas no crean `BrowserRouter` ni llaman a `<Routes>`.
- `src/App.jsx` renderiza el router principal y proveedores globales; no registra rutas ni contiene la vista completa.
- Los layouts compartidos se representan como componentes superiores en `src/components/` y se componen fuera de las páginas. No crear `src/layouts/`.

### Contrato obligatorio de páginas y componentes

- Cada archivo `src/<funcionalidad>/pages/<Nombre>Page.jsx` es una capa de composición, no un lugar para implementar flujos.
- Una página no declara ni usa hooks (`useState`, `useEffect`, `useCallback`, stores), no llama servicios, no transforma datos y no define handlers ni callbacks.
- La página solo renderiza componentes propios de su funcionalidad, fragmentos y div de separación. Los títulos, descripciones, controles y componentes superiores se usan exclusivamente desde los componentes específicos.
- No renderizar directamente en una página controles o secciones de interfaz: encabezados, estados de carga/error, botones, campos, tablas, paginación, formularios, resultados o diálogos. Cada uno pertenece a un componente.
- El estado de interfaz, los efectos, las acciones del usuario, la coordinación del flujo y las llamadas a servicios viven en componentes de la funcionalidad. Los componentes hijos reciben por props los datos, el estado derivado y los callbacks que necesitan; no deben depender de variables ocultas en la página.
- Dividir una pantalla en componentes por responsabilidad visual o funcional. Un componente coordinador puede conectar estado y servicios con esas secciones, pero no debe absorber toda la UI en un bloque JSX monolítico.
- Si un componente de negocio se usa desde varias funcionalidades, ubicarlo en el módulo funcional que es dueño del dominio y reutilizarlo desde allí. No trasladarlo a `src/components/`; esa carpeta es exclusivamente para UI genérica y agnóstica del negocio.
- Al crear o modificar una pantalla, comprobar antes de terminar que el archivo `pages/*Page.jsx` cumple todo lo siguiente:
  1. No contiene hooks, imports de servicios/stores, lógica de negocio, transformaciones ni handlers.
  2. Su JSX está formado por componentes de su propia carpeta funcional y, como máximo, fragmentos y div de separación.
  3. Los coordinadores de la funcionalidad pasan datos y callbacks a sus hijos. La página no declara ni transforma datos o callbacks.
  4. Las secciones y diálogos de la funcionalidad viven en `src/<funcionalidad>/components/` y tienen pruebas de comportamiento observables.

## JavaScript, dependencias y scaffold

- JavaScript con JSX es obligatorio.
- No crear ni conservar `.ts`, `.tsx`, `tsconfig*.json`, `vite.config.ts`, ni dependencias de TypeScript.
- No ejecutar `npm create`, `npx create-*`, `npm init vite` ni cualquier generador sin confirmar primero lenguaje, framework, JavaScript/JSX, gestor de paquetes y dependencias.
- Nunca aceptar silenciosamente una variante TypeScript ni opciones por defecto que cambien lenguaje o arquitectura.
- Antes de instalar cualquier dependencia, revisar `package.json` y comprobar si ya existe una solución.
- React Router DOM, Material UI y Zustand solo se usan si están solicitados o ya forman parte del proyecto.
- Tailwind no se instala ni configura hasta solicitud expresa del usuario.

## Estado, tema y estilos

- Zustand solo se usa para estado global compartido y pequeño.
- Usar selectores específicos; no suscribir componentes al store completo sin necesidad.
- Mantener estado local con `useState` cuando solo afecte a un componente.
- Los estilos específicos viven junto al componente o en `src/<funcionalidad>/styles/` según su alcance.
- Evitar CSS global salvo reset, variables, tipografía y reglas base compartidas.
- El tema claro/oscuro se gestiona en `src/theme/` y el estado persistido queda en `src/store/`.

## Testing obligatorio

Toda implementación funcional debe incluir pruebas reales y legítimas para el elemento o funcionalidad añadida.

### Testing unitario y de integración

- Crear tests para componentes reutilizables, componentes de funcionalidad, páginas, router, stores y utilidades afectadas.
- Cubrir valores normales, límites, estados vacíos, estados de error, entradas inválidas y acciones principales.
- Probar comportamiento observable y accesibilidad básica; no probar únicamente implementación interna.
- Validar integración real entre página, componentes, router y store cuando sea aplicable.
- Usar React Testing Library y Vitest con un entorno DOM realista.
- No falsear resultados: no alterar assertions, desactivar tests, eliminar casos que fallen, usar mocks engañosos ni afirmar éxito sin ejecutar.
- Los mocks solo pueden aislar servicios externos o dependencias imposibles de ejecutar; deben declararse y no sustituir el comportamiento de la funcionalidad bajo prueba.

### Testing end-to-end

- Crear pruebas E2E con Playwright para los recorridos principales.
- Cubrir carga inicial, navegación, rutas válidas e inválidas, interacción con botones, tema claro/oscuro y persistencia del tema.
- Ejecutar al menos escritorio y móvil cuando el cambio tenga impacto visual o responsive.
- Usar selectores accesibles y observables por usuario (`role`, `label`, texto o navegación), no selectores frágiles internos.
- No introducir esperas arbitrarias ni sleeps; usar expectativas y condiciones de Playwright.
- Mantener el servidor E2E real y detenerlo limpiamente después de la prueba.

### Archivos y scripts

- Los tests unitarios pueden vivir junto al componente como `<nombre>.test.jsx`, junto a su módulo, o en `tests/unit/` cuando aporten claridad.
- Los tests E2E viven en `tests/e2e/`.
- Mantener scripts reales como `test`, `test:watch`, `test:e2e`, `build` y `lint`.
- Añadir Playwright solo si el usuario solicita explícitamente E2E o este repositorio no lo tenga.

## Auditoría de arquitectura y buenas prácticas

En cada auditoría del frontend, indica el alcance y revisa tanto el cumplimiento de estas instrucciones como el comportamiento de los flujos afectados. Sigue el recorrido desde la interfaz hasta los servicios, el estado y la persistencia.

- Arquitectura. Comprueba la responsabilidad de cada capa, la dirección de las dependencias entre funcionalidades, los ciclos, la cohesión de los módulos y la duplicación de lógica. Justifica las propuestas de división por responsabilidades concretas.
- React y datos. Revisa efectos y su limpieza, suscripciones, cancelación de solicitudes, respuestas fuera de orden, cambios de sesión, errores y estados de carga y vacío.
- Mantenibilidad y privacidad. Revisa contratos de API, configuración compartida, código sin uso, separación de simulaciones, tratamiento de entradas externas y conservación de datos locales durante las migraciones.
- Interfaz. Comprueba navegación por teclado, foco, nombres accesibles, avisos, diseño adaptable y rendimiento. Distingue los problemas medidos de las hipótesis.
- Pruebas. Verifica que las pruebas ejercitan el comportamiento real, incluidos fallos, límites y transiciones. Comprueba que los mocks reflejan los contratos y que las pruebas asíncronas alcanzan la condición que pretenden validar.

Ordena los hallazgos por impacto. Para cada uno aporta ubicación, evidencia, consecuencia y recomendación. Distingue incumplimientos, riesgos pendientes de reproducir y mejoras opcionales. Indica qué revisaste, qué ejecutaste y qué quedó sin verificar. Una suite en verde no sustituye esta revisión.

## Validación obligatoria

- Antes de cualquier modificación, leer estas instrucciones y revisar `package.json` y `src/`.
- Después de modificar código, ejecutar y verificar `npm run test`, `npm run test:e2e`, `npm run build` y `npm run lint`.
- Si el entorno no permite Playwright o no hay navegador instalado, instalarlo solo si la ejecución lo exige y señalar cualquier limitación real sin falsearla.
- Ninguna tarea se considera terminada solo por escribir el código.
- Resumir archivos modificados y decisiones arquitectónicas al terminar.
