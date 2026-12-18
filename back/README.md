# Backend de Iris

FastAPI se construye con la factoría `app.bootstrap.factory:create`. Usar el lanzador de la raíz, que configura la ruta de importación y la cola WebSocket. La migración de SQLite se ejecuta en la apertura con una conexión de SQLAlchemy inyectada en Alembic.

- [Instalación, ejecución y copia de seguridad](../README.md)
- [API](../docs/API_ENDPOINTS.md)
- [Diseño de puertos y adaptadores](../docs/ARQUITECTURA.md)
- [Matriz de validación](../docs/VALIDACION.md)
