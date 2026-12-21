# Rendimiento

## Objetivo y alcance
Limitar la presión sobre CPU y memoria en el sistema local de reconocimiento.

## Responsabilidades y reglas obligatorias
El cliente envía un JPEG por respuesta y el servidor acota los trabajos admitidos. Se permite reducir la frecuencia ante latencia. Se prohíbe crear una cola de vídeo sin límite.

## Decisión y consecuencias
En este diseño, los excesos se rechazan con 429 y el cliente puede reintentar.

El adaptador de visión usa una sesión ONNX por modelo. En CPU los hilos de
una sesión esperan sin consumir ciclos mientras trabaja otra. Se mantiene el
número de hilos calculado por `threads()`, la calibración del detector y la
resolución adaptativa. CUDA conserva la prioridad cuando está disponible.
La comparación de rendimiento usa imágenes de prueba, el mismo perfil y la
misma resolución, midiendo tanto tiempo de proceso como latencia por imagen.

## Ejemplo
```mermaid
flowchart LR
Video --> JPEG --> Cola --> Worker --> Resultado
```
