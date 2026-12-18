---
applyTo: "back/**"
---
# Arquitectura hexagonal

## Objetivo y alcance
Aislar la lógica de reconocimiento y alta en el sistema local de reconocimiento.

## Responsabilidades y reglas obligatorias
FacePipeline define el flujo común y delega la decisión final. Se permite inyectar el motor y el catálogo por puertos. Se prohíbe importar ORM en el dominio.

## Decisión y consecuencias
En este diseño, el guardado requiere una sesión completa incluso fuera de HTTP.

## Ejemplo
```mermaid
flowchart LR
Presentacion --> Aplicacion --> Dominio
Infraestructura -. implementa .-> Puertos
```
