---
applyTo: "back/tests/**"
---
# Calidad

## Objetivo y alcance
Detectar regresiones antes de integrar en el sistema local de reconocimiento.

## Responsabilidades y reglas obligatorias
CI ejecuta pytest con SQLite temporal, auditoría, Ruff, mypy y pruebas de interfaz. Se permite medir líneas y ramas con cobertura global mínima del 90 %. Se prohíbe debilitar aserciones o excluir ramas para pasar.

## Decisión y consecuencias
En este diseño, los umbrales de dominio 95, aplicación 90, infraestructura 85 y presentación 90 se verifican por capa.

## Ejemplo
```mermaid
flowchart LR
Commit --> Analisis --> Pytest --> Cobertura --> Playwright
```
