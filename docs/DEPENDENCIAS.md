# Inventario de dependencias directas

El clasificador de expresiones usa los pesos [Progressive Teacher de OpenCV Zoo](https://github.com/opencv/opencv_zoo/tree/main/models/facial_expression_recognition)
(MobileFaceNet, julio de 2022, Apache 2.0). El instalador comprueba el SHA-256
antes de guardar `back/models/expressions.onnx`. ONNX Runtime recibe la misma
cara alineada de 112 × 112 píxeles que el codificador de identidad, en RGB
normalizado a [-1, 1]. Se conserva la clase de mayor puntuación.

Metadatos locales de la instalación CPU de desarrollo. Algunos paquetes incluyen componentes con avisos adicionales. Revisar los archivos de licencia del paquete antes de distribuir.

|Paquete|Versión|Licencia declarada|
|---|---|---|
|alembic|1.20.1|MIT|
|argon2-cffi|25.1.0|MIT|
|cryptography|51.0.1|Apache-2.0 OR BSD-3-Clause|
|fastapi|0.168.3|MIT|
|mediapipe|0.10.35|Apache 2.0|
|numpy|2.5.5|BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0|
|onnxruntime|1.32.0|MIT License|
|opencv-contrib-python|4.14.0.94|Apache 2.0|
|pillow|13.0.0|MIT-CMU|
|python-dotenv|1.2.4|BSD-3-Clause|
|sqlalchemy|2.0.59|MIT|
|uvicorn|0.58.0|BSD-3-Clause|
|websockets|17.4|BSD-3-Clause|
|httpx2|2.18.1|BSD-3-Clause|
|pytest|9.2.0|MIT|
|pytest-cov|7.1.0|MIT|
|ruff|0.17.8|MIT|
|mypy|2.5.0|MIT|
|pip-audit|2.10.1| Apache Software License|
|@emotion/react|11.14.0|MIT|
|@emotion/styled|11.14.1|MIT|
|@mui/material|7.3.11|MIT|
|framer-motion|12.43.0|MIT|
|lucide-react|1.94.0|ISC|
|react|19.3.1|MIT|
|react-dom|19.3.1|MIT|
|react-router-dom|7.18.8|MIT|
|zustand|5.1.0|MIT|
|@babel/parser|7.29.20|MIT|
|@eslint/js|9.39.5|MIT|
|@playwright/test|1.66.1|Apache-2.0|
|@tailwindcss/vite|4.3.5|MIT|
|@testing-library/react|16.3.3|MIT|
|@vitejs/plugin-react|5.2.0|MIT|
|eslint|9.39.5|MIT|
|eslint-plugin-react|7.37.5|MIT|
|eslint-plugin-react-hooks|5.2.0|MIT|
|globals|17.15.0|MIT|
|jsdom|27.4.0|MIT|
|prettier|3.10.3|MIT|
|tailwindcss|4.3.5|MIT|
|vite|7.3.8|MIT|
|vitest|4.1.12|MIT|
