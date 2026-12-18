---
applyTo: "back/src/app/presentation/**"
---
# Transportes

## Objetivo y alcance
Separar consultas, vídeo y eventos en el sistema local de reconocimiento.

## Responsabilidades y reglas obligatorias
REST gestiona los recursos, WebSocket recibe vídeo y SSE publica salud sin imágenes. Se permite reanudar instantáneas de salud desde Last-Event-ID. Se prohíbe emitir biometría en eventos de salud.

## Decisión y consecuencias
En este diseño, los eventos no necesitan Redis ni historial compartido.

## Ejemplo
```mermaid
flowchart LR
HTTP --> CasoDeUso --> Respuesta
SSE --> Salud --> Instantanea
WebSocket --> Reconocer
```
