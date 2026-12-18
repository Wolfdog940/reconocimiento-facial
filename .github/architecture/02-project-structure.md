# Estructura

## Objetivo y alcance
Ubicar módulos en back/src/app en el sistema local de reconocimiento.

## Responsabilidades y reglas obligatorias
bootstrap cablea, domain contiene reglas, application coordina, presentation traduce HTTP e infrastructure implementa los adaptadores. Se permite agrupar por operación dentro de cada capa. Se prohíbe definir esquemas HTTP en el dominio.

## Decisión y consecuencias
En este diseño, las pruebas en back/tests corresponden a su nivel de aislamiento.

## Ejemplo
```mermaid
flowchart LR
bootstrap --> presentation
bootstrap --> infrastructure
```
