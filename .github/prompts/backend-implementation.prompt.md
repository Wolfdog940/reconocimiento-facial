Examina el cambio, aplica las siguientes condiciones y aporta evidencia de pruebas y riesgos pendientes.

# Arquitectura general

## Objetivo y alcance
Procesar rostros localmente con consentimiento previo al registro en el sistema local de reconocimiento.

## Responsabilidades y reglas obligatorias
El navegador controla cámara e interacción. FastAPI coordina y limita la carga. Se permite cargar modelos en el proceso principal. Se prohíbe enviar imágenes a servicios externos.

## Decisión y consecuencias
En este diseño, un fallo de inferencia se aísla en otro proceso para conservar la API.

## Ejemplo
```mermaid
flowchart LR
Navegador --> FastAPI --> Aplicacion --> SQLite
FastAPI --> ProcesoONNX
```
