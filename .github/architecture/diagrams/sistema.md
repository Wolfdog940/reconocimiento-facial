## Arquitectura general
```mermaid
flowchart LR
un fallo de inferencia se aísla en otro proceso para conservar la API
```
## Arquitectura hexagonal
```mermaid
flowchart LR
el guardado requiere una sesión completa incluso fuera de HTTP
```
## Estructura
```mermaid
flowchart LR
las pruebas en back/tests corresponden a su nivel de aislamiento
```
## Dependencias
```mermaid
flowchart LR
un import prohibido bloquea CI
```
## Acceso
```mermaid
flowchart LR
el reinicio invalida sesiones y capturas pendientes
```
## Rendimiento
```mermaid
flowchart LR
los excesos se rechazan con 429 y el cliente puede reintentar
```
## Persistencia
```mermaid
flowchart LR
la búsqueda exacta necesita descifrar los vectores en RAM y escala linealmente
```
## Transportes
```mermaid
flowchart LR
los eventos no necesitan Redis ni historial compartido
```
## Calidad
```mermaid
flowchart LR
los umbrales de dominio 95, aplicación 90, infraestructura 85 y presentación 90 se verifican por capa
```
## Despliegue
```mermaid
flowchart LR
la ampliación horizontal requiere externalizar las sesiones y sustituir el adaptador SQLite
```
## Decisiones
```mermaid
flowchart LR
se requiere una cámara RGB y la pose no demuestra presencia física
```
## Constitución
```mermaid
flowchart LR
los cambios requieren revisar permisos y persistencia
```
## Amenazas
```mermaid
flowchart LR
siguen existiendo riesgos de repetición de vídeo, falsos positivos y lectura de memoria por un administrador del equipo
```
## Cumplimiento
```mermaid
flowchart LR
la protección de rama requiere un repositorio remoto configurado
```
