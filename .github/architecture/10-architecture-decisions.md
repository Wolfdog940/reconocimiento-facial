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

## Expresiones por persona

El proceso de visión reutiliza la cara alineada para ejecutar Progressive Teacher
en imágenes y vídeo. El reconocimiento vincula la etiqueta al identificador de
la coincidencia actual antes de suavizar la presentación. Los rostros desconocidos
o ambiguos, el alta y el acceso facial quedan fuera del historial.

Se cuenta una observación por persona e imagen y como máximo una por segundo
por persona y conexión de vídeo. Se elige la coincidencia más fuerte si se repite
una identidad. El repositorio actualiza los contadores cifrados en una transacción
y publica los cambios en memoria tras confirmar. La migración 0003 añade una
columna opcional. Editar o reescanear conserva el historial. Solo el reinicio
manual autenticado o el borrado de la ficha lo elimina. Los porcentajes miden
frecuencias de clasificación y no permiten conocer el estado emocional.

Las pruebas cubren muestreo, persistencia, aislamiento, errores, reconocimiento
real por HTTP y WebSocket y el diálogo de reinicio en escritorio y móvil.
