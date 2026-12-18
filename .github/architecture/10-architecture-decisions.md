# Decisiones

## Objetivo y alcance
Validar la diversidad angular con movimiento real en el sistema local de reconocimiento.

## Responsabilidades y reglas obligatorias
MediaPipe mide la orientación y ArcFace calcula la identidad. Se permite volver a intentar el sector que falta. Se prohíbe dar por válido un sector por tiempo transcurrido.

## Decisión y consecuencias
En este diseño, se requiere una cámara RGB y la pose no demuestra presencia física.

## Ejemplo
```mermaid
flowchart LR
Captura --> Pose --> Calidad --> Identidad --> Sector --> Guardar
```
