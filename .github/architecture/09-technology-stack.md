# Despliegue

## Objetivo y alcance
Reproducir el entorno local en el sistema local de reconocimiento.

## Responsabilidades y reglas obligatorias
Vite genera los recursos estáticos y FastAPI sirve el mismo origen. Se permite un trabajador HTTP con un subproceso de inferencia. Se prohíbe compartir sesiones volátiles entre réplicas.

## Decisión y consecuencias
En este diseño, la ampliación horizontal requiere externalizar las sesiones y sustituir el adaptador SQLite.

## Ejemplo
```mermaid
flowchart LR
React --> Uvicorn --> ONNXRuntime
Uvicorn --> Volumen
```
