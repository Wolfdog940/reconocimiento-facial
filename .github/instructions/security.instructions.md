---
applyTo: "back/**"
---
# Acceso

## Objetivo y alcance
Proteger los datos y la gestión en el sistema local de reconocimiento.

## Responsabilidades y reglas obligatorias
La API verifica origen, limita intentos y emite una sesión HttpOnly temporal. Se permite consulta anónima de salud sin datos biométricos. Se prohíbe registrar sin consentimiento o escribir secretos en logs.

## Decisión y consecuencias
En este diseño, el reinicio invalida sesiones y capturas pendientes.

## Ejemplo
```mermaid
flowchart LR
Operador --> Argon2id --> Cookie --> Autorizacion
```
