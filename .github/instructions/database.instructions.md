---
applyTo: "back/src/app/infrastructure/**"
---
# Persistencia

## Objetivo y alcance
Guardar muestras con integridad en SQLite en el sistema local de reconocimiento.

## Responsabilidades y reglas obligatorias
SQLAlchemy controla las transacciones y Alembic mantiene el esquema. Se permite usar AES-GCM con nonce aleatorio y clave versionada externa. Se prohíbe guardar la clave junto a la base o recrear una base previa.

## Decisión y consecuencias
En este diseño, la búsqueda exacta necesita descifrar los vectores en RAM y escala linealmente.

## Ejemplo
```mermaid
flowchart LR
Persona --> Muestras --> AES_GCM --> SQLite
Claves --> AES_GCM
```
