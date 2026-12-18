---
applyTo: "back/**"
---
# Rendimiento

## Objetivo y alcance
Limitar la presión sobre CPU y memoria en el sistema local de reconocimiento.

## Responsabilidades y reglas obligatorias
El cliente envía un JPEG por respuesta y el servidor acota los trabajos admitidos. Se permite reducir la frecuencia ante latencia. Se prohíbe crear una cola de vídeo sin límite.

## Decisión y consecuencias
En este diseño, los excesos se rechazan con 429 y el cliente puede reintentar.

## Ejemplo
```mermaid
flowchart LR
Video --> JPEG --> Cola --> Worker --> Resultado
```
