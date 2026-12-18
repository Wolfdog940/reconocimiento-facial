Examina el cambio, aplica las siguientes condiciones y aporta evidencia de pruebas y riesgos pendientes.

# Dependencias

## Objetivo y alcance
Evitar ciclos y accesos laterales en el sistema local de reconocimiento.

## Responsabilidades y reglas obligatorias
La prueba de arquitectura inspecciona el árbol de importaciones. Se permite contratos internos con Protocol. Se prohíbe usar el repositorio desde una ruta.

## Decisión y consecuencias
En este diseño, un import prohibido bloquea CI.

## Ejemplo
```mermaid
flowchart LR
presentation --> application --> domain
infrastructure --> application
```
